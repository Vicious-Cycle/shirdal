"""Native zero-bloat MTProto 2.0 TransportAdapter built on shirdal.mtproto.

All Telegram API calls are serialized from the official schema (``mtproto/data/api.tl``)
by :mod:`shirdal.mtproto.tl_runtime`, so constructor IDs always match the declared layer.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import hashlib
import json
import os
import struct
import getpass
import html.parser
import logging
import mimetypes
import re
import sqlite3
import time
from collections import OrderedDict
from collections.abc import AsyncIterable, AsyncIterator, Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from shirdal._fs import secure_file
from shirdal.core.runtime import RuntimeProfile
from shirdal.core.adapter import AdapterError, DeviceProfile, FloodWaitError
from shirdal.core.events import (
    ChatAction,
    ChatRef,
    EventType,
    MediaRef,
    MessageEvent,
    UpdateEvent,
    UserRef,
)
from shirdal.mtproto.auth import RSAPublicKey
from shirdal.mtproto.crypto import AuthKey
from shirdal.mtproto.files import FileTransferManager
from shirdal.mtproto.rsa_keys import TELEGRAM_RSA_KEYS
from shirdal.mtproto.sender import MTProtoSender
from shirdal.mtproto.session import MTProtoRPCError, MTProtoSessionState
from shirdal.mtproto.srp import compute_check
from shirdal.mtproto.tl_runtime import TLObject, get_schema, random_long
from shirdal.mtproto.updates import PeerCache, UpdateGapAction, UpdateStateTracker

_FLOOD_RE = re.compile(r"(?:FLOOD_WAIT|SLOWMODE_WAIT|FLOOD_PREMIUM_WAIT)_(\d+)")
_MIGRATE_RE = re.compile(r"(PHONE|USER|NETWORK|FILE|STATS)_MIGRATE_(\d+)")
_LOG = logging.getLogger("shirdal.mtproto")

TELEGRAM_DCS: dict[int, tuple[str, int]] = {
    1: ("149.154.175.53", 443),
    2: ("149.154.167.51", 443),
    3: ("149.154.175.100", 443),
    4: ("149.154.167.91", 443),
    5: ("91.108.56.130", 443),
}

_CHANNEL_OFFSET = 1_000_000_000_000
_DOWNLOAD_CHUNK = 512 * 1024
_BIG_FILE = 10 * 1024 * 1024
_MEDIA_CACHE_SIZE = 2000
_CHAT_INFO_CACHE_SIZE = 4096


class RPCError(AdapterError):
    """Telegram RPC error with code and message (e.g. 400 PEER_ID_INVALID)."""

    def __init__(self, code: int, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"MTProto RPC error [{code}]: {message}")


# --------------------------------------------------------------------- peer ids
def marked_id(peer: dict[str, Any]) -> int:
    """Convert a TL Peer to a Bot-API style id (user>0, chat<0, channel -100…)."""
    name = peer.get("_")
    if name == "peerUser":
        return int(peer["user_id"])
    if name == "peerChat":
        return -int(peer["chat_id"])
    if name == "peerChannel":
        return -(_CHANNEL_OFFSET + int(peer["channel_id"]))
    raise AdapterError(f"Unknown peer {peer!r}")


def split_marked_id(chat_id: int) -> tuple[str, int]:
    cid = int(chat_id)
    if cid > 0:
        return "user", cid
    if cid <= -_CHANNEL_OFFSET:
        return "channel", -cid - _CHANNEL_OFFSET
    return "chat", -cid


# -------------------------------------------------------------------- html mode
class _HTMLToEntities(html.parser.HTMLParser):
    _SIMPLE = {
        "b": "messageEntityBold",
        "strong": "messageEntityBold",
        "i": "messageEntityItalic",
        "em": "messageEntityItalic",
        "u": "messageEntityUnderline",
        "ins": "messageEntityUnderline",
        "s": "messageEntityStrike",
        "strike": "messageEntityStrike",
        "del": "messageEntityStrike",
        "code": "messageEntityCode",
        "tg-spoiler": "messageEntitySpoiler",
        "spoiler": "messageEntitySpoiler",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.entities: list[dict[str, Any]] = []
        self._stack: list[tuple[str, int, dict[str, Any] | None]] = []
        self._len = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        a = dict(attrs)
        if t == "br":
            self.handle_data("\n")
            return
        ent: dict[str, Any] | None = None
        if t in self._SIMPLE:
            ent = {"_": self._SIMPLE[t]}
        elif t == "pre":
            ent = {"_": "messageEntityPre", "language": a.get("language") or ""}
        elif t == "blockquote":
            ent = {"_": "messageEntityBlockquote", "collapsed": "expandable" in a}
        elif t == "tg-emoji" and a.get("emoji-id"):
            try:
                doc_id = int(a["emoji-id"] or 0)
            except ValueError:
                doc_id = 0
            if doc_id:
                ent = {"_": "messageEntityCustomEmoji", "document_id": doc_id}
        elif t == "a" and a.get("href"):
            ent = {"_": "messageEntityTextUrl", "url": a["href"]}
        if t == "code" and self._stack and self._stack[-1][0] == "pre":
            cls = a.get("class") or ""
            for token in cls.split():
                if token.startswith("language-"):
                    pre_ent = self._stack[-1][2]
                    if pre_ent is not None and not pre_ent.get("language"):
                        pre_ent["language"] = token[len("language-"):]
                    break
            ent = None
        self._stack.append((t, self._len, ent))

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == t:
                _, start, ent = self._stack.pop(i)
                length = self._len - start
                if ent is not None and length > 0:
                    if ent["_"] == "messageEntityCode" and self.entities:
                        last = self.entities[-1]
                        if last.get("_") == "messageEntityPre" and last["offset"] == start:
                            continue
                    ent.update(offset=start, length=length)
                    self.entities.append(ent)
                return

    def handle_data(self, data: str) -> None:
        self.parts.append(data)
        self._len += len(data.encode("utf-16-le")) // 2


def parse_html(text: str) -> tuple[str, list[dict[str, Any]]]:
    p = _HTMLToEntities()
    p.feed(text)
    p.close()
    ents = sorted(p.entities, key=lambda e: (e["offset"], -e["length"]))
    return "".join(p.parts), ents


_MD_TOKEN_RE = re.compile(
    r"```([A-Za-z0-9_+-]*)\n?(.*?)```"
    r"|`([^`\n]+)`"
    r"|\[([^\]]+)\]\(([^)]+)\)"
    r"|\*\*(.+?)\*\*"
    r"|\*(.+?)\*"
    r"|__(.+?)__"
    r"|_(.+?)_"
    r"|~~(.+?)~~"
    r"|~(.+?)~"
    r"|\|\|(.+?)\|\|",
    re.S,
)


def parse_markdown(text: str) -> tuple[str, list[dict[str, Any]]]:
    parts: list[str] = []
    ents: list[dict[str, Any]] = []
    pos = 0
    utf16_len = 0

    def _u16(s: str) -> int:
        return len(s.encode("utf-16-le")) // 2

    for m in _MD_TOKEN_RE.finditer(text):
        if m.start() > pos:
            plain_chunk = text[pos:m.start()]
            parts.append(plain_chunk)
            utf16_len += _u16(plain_chunk)
        g = m.groups()
        if g[1] is not None:
            content = g[1]
            ent: dict[str, Any] = {"_": "messageEntityPre", "language": g[0] or ""}
        elif g[2] is not None:
            content = g[2]
            ent = {"_": "messageEntityCode"}
        elif g[3] is not None and g[4] is not None:
            content = g[3]
            ent = {"_": "messageEntityTextUrl", "url": g[4]}
        elif g[5] is not None or g[6] is not None:
            content = g[5] if g[5] is not None else g[6]
            ent = {"_": "messageEntityBold"}
        elif g[7] is not None:
            content = g[7]
            ent = {"_": "messageEntityUnderline"}
        elif g[8] is not None:
            content = g[8]
            ent = {"_": "messageEntityItalic"}
        elif g[9] is not None or g[10] is not None:
            content = g[9] if g[9] is not None else g[10]
            ent = {"_": "messageEntityStrike"}
        else:
            content = g[11] or ""
            ent = {"_": "messageEntitySpoiler"}
        clen = _u16(content)
        if clen > 0:
            ent["offset"] = utf16_len
            ent["length"] = clen
            ents.append(ent)
        parts.append(content)
        utf16_len += clen
        pos = m.end()
    if pos < len(text):
        parts.append(text[pos:])
    return "".join(parts), ents


# ------------------------------------------------------------------- persistence
class _AuthStore:
    """Persists login + update state next to the MTProto session sqlite."""

    def __init__(self, path: Path | None) -> None:
        self.path = path
        if path is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(path)) as conn, conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS shirdal_auth (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    user_id INTEGER, is_bot INTEGER,
                    pts INTEGER, qts INTEGER, date INTEGER, seq INTEGER,
                    channel_pts TEXT)"""
            )
            cols = {row[1] for row in conn.execute("PRAGMA table_info(shirdal_auth)").fetchall()}
            if "channel_pts" not in cols:
                conn.execute("ALTER TABLE shirdal_auth ADD COLUMN channel_pts TEXT")
        secure_file(path)

    def load(self) -> tuple[int, bool, int, int, int, int] | None:
        if self.path is None or not self.path.exists():
            return None
        with contextlib.closing(sqlite3.connect(self.path)) as conn:
            try:
                row = conn.execute(
                    "SELECT user_id, is_bot, pts, qts, date, seq FROM shirdal_auth WHERE id=1"
                ).fetchone()
            except sqlite3.OperationalError:
                return None
        if row is None or row[0] is None:
            return None
        return int(row[0]), bool(row[1]), *(int(x or 0) for x in row[2:])  # type: ignore[return-value]

    def load_channel_pts(self) -> dict[int, int]:
        if self.path is None or not self.path.exists():
            return {}
        with contextlib.closing(sqlite3.connect(self.path)) as conn:
            try:
                row = conn.execute(
                    "SELECT channel_pts FROM shirdal_auth WHERE id=1"
                ).fetchone()
            except sqlite3.OperationalError:
                return {}
        if row is None or not row[0]:
            return {}
        try:
            parsed = json.loads(row[0])
            if isinstance(parsed, dict):
                return {int(k): int(v) for k, v in parsed.items()}
        except (ValueError, TypeError):
            return {}
        return {}

    def save(self, user_id: int, is_bot: bool, st: UpdateStateTracker) -> None:
        if self.path is None:
            return
        ch_pts_json = json.dumps({str(k): int(v) for k, v in st.channel_pts.items()})
        with contextlib.closing(sqlite3.connect(self.path)) as conn, conn:
            conn.execute(
                """INSERT INTO shirdal_auth (id, user_id, is_bot, pts, qts, date, seq, channel_pts)
                VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET user_id=excluded.user_id, is_bot=excluded.is_bot,
                pts=excluded.pts, qts=excluded.qts, date=excluded.date, seq=excluded.seq,
                channel_pts=excluded.channel_pts""",
                (user_id, int(is_bot), st.pts, st.qts, st.date, st.seq, ch_pts_json),
            )
        secure_file(self.path)


# ======================================================================= adapter
class NativeMTProtoAdapter:
    """Native MTProto 2.0 TransportAdapter implementing shirdal's TransportAdapter protocol.

    First run with ``session_path`` asks for phone number, login code and 2FA password
    (or uses ``bot_token``) and stores the session; later runs log in silently.
    """

    def __init__(
        self,
        api_id: int,
        api_hash: str,
        *,
        session_path: str | Path | None = None,
        dc_id: int = 2,
        host: str | None = None,
        port: int = 443,
        auth_key: AuthKey | bytes | None = None,
        server_salt: int = 0,
        bot_token: str | None = None,
        phone: str | Callable[[], str] | None = None,
        code_callback: Callable[[], str] | None = None,
        password: str | Callable[[], str] | None = None,
        auto_login: bool | None = None,
        device: DeviceProfile | None = None,
        rsa_keys: list[RSAPublicKey] | None = None,
        rpc_timeout: float = 20.0,
        ping_interval: float = 30.0,
        auto_reconnect: bool = True,
        proxy: str | dict[str, Any] | None = None,
        skip_missed_updates: bool = False,
        transport_mode: str = "abridged",
        fallback_modes: tuple[str, ...] | list[str] = (),
        mtproxy_secret: bytes | str | None = None,
        faketls_domain: str | None = None,
    ) -> None:
        self.api_id = int(api_id)
        self.api_hash = api_hash
        self.bot_token = bot_token
        self.phone = phone
        self.code_callback = code_callback
        self.password = password
        self.device = device or DeviceProfile.desktop()
        self.session_path = Path(session_path) if session_path is not None else None
        self.rsa_keys = rsa_keys or list(TELEGRAM_RSA_KEYS)
        self.rpc_timeout = float(rpc_timeout)
        self.auto_login = (
            auto_login if auto_login is not None else (self.session_path is not None or bool(bot_token))
        )
        self._ping_interval = float(ping_interval)
        self._auto_reconnect = auto_reconnect
        self._custom_host = host is not None
        self.proxy = proxy
        self.skip_missed_updates = bool(skip_missed_updates)
        self.transport_mode = transport_mode
        self.fallback_modes = tuple(fallback_modes)
        self.mtproxy_secret = mtproxy_secret
        self.faketls_domain = faketls_domain

        loaded = MTProtoSessionState.load_sqlite(self.session_path) if self.session_path else None
        if loaded is not None:
            self.state = loaded
        else:
            dc_host, dc_port = TELEGRAM_DCS.get(dc_id, TELEGRAM_DCS[2])
            ak = auth_key if isinstance(auth_key, AuthKey) else (AuthKey(auth_key) if auth_key else None)
            self.state = MTProtoSessionState(
                dc_id=dc_id,
                host=host or dc_host,
                port=port if host else dc_port,
                auth_key=ak,
                server_salt=server_salt,
            )
        self.schema = get_schema()
        self.state.layer = self.schema.layer
        self._store = _AuthStore(self.session_path)
        self.peers = PeerCache(
            self.session_path.with_suffix(".peers.sqlite") if self.session_path else None
        )
        self.updates = UpdateStateTracker()
        self.files = FileTransferManager()

        self.self_id = 0
        self.is_bot = False
        self._authorized = bool(self.state.auth_key is not None and not auto_login)
        saved = self._store.load()
        if saved is not None:
            self.self_id, self.is_bot, pts, qts, date, seq = saved
            self.updates.pts, self.updates.qts, self.updates.date, self.updates.seq = pts, qts, date, seq
            self.updates.channel_pts.update(self._store.load_channel_pts())
            self._authorized = True

        self._sender = self._make_sender(self.state, main=True)
        self._file_senders: dict[int, MTProtoSender] = {}
        self._file_sender_locks: dict[int, asyncio.Lock] = {}
        self._cdn_senders: dict[int, MTProtoSender] = {}
        self._cdn_sender_locks: dict[int, asyncio.Lock] = {}
        self._queue: asyncio.Queue[UpdateEvent | None] = asyncio.Queue(maxsize=RuntimeProfile.auto().webhook_queue_size)
        self._connected = False
        self._diff_lock = asyncio.Lock()
        self._diff_rerun = False
        self._channel_diff_locks: dict[int, asyncio.Lock] = {}
        self._chat_info: OrderedDict[int, tuple[str, str | None]] = OrderedDict()
        self._media: OrderedDict[tuple[int, int], dict[str, Any]] = OrderedDict()
        self._dialogs_loaded = False
        self._all_dialogs_scanned = False
        self._bg: set[asyncio.Task[Any]] = set()

    # ------------------------------------------------------------ connection
    def _make_sender(self, state: MTProtoSessionState, *, main: bool) -> MTProtoSender:
        return MTProtoSender(
            state,
            rsa_keys=self.rsa_keys,
            wrap_first=self._wrap_init,
            on_update=self._on_raw_update if main else None,
            on_new_session=self._on_new_session if main else None,
            on_auth_key=self._save_session if main else None,
            ping_interval=self._ping_interval if main else 0,
            reconnect=self._auto_reconnect,
            proxy=self.proxy,
            transport_mode=self.transport_mode,
            fallback_modes=self.fallback_modes,
            mtproxy_secret=self.mtproxy_secret,
            faketls_domain=self.faketls_domain,
        )

    def _wrap_init(self, query: bytes) -> bytes:
        d = self.device
        init = self.schema.serialize(
            "initConnection",
            {
                "api_id": self.api_id,
                "device_model": d.device_model,
                "system_version": d.system_version,
                "app_version": d.app_version,
                "system_lang_code": d.system_lang_code,
                "lang_pack": "",
                "lang_code": d.lang_code,
                "query": query,
            },
        )
        return self.schema.serialize("invokeWithLayer", {"layer": self.schema.layer, "query": init})

    def _save_session(self) -> None:
        if self.session_path is not None and self.state.auth_key is not None:
            self.state.save_sqlite(self.session_path)

    def _save_auth(self) -> None:
        if self._authorized:
            self._store.save(self.self_id, self.is_bot, self.updates)

    @property
    def is_connected(self) -> bool:
        return self._connected and self._sender.is_connected

    @property
    def transport(self) -> Any:
        return self._sender.transport

    async def __aenter__(self) -> Any:
        await self.connect()
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.disconnect()

    async def connect(self) -> None:
        if self._connected:
            return
        await self._sender.connect()
        self._connected = True
        self._save_session()
        if not self._authorized and self.auto_login:
            await self.start()
        if self._authorized:
            self._spawn(self._initial_sync())

    async def _ensure_self_id(self) -> int:
        if self.self_id:
            return self.self_id
        res = await self.call("users.getUsers", id=[{"_": "inputUserSelf"}])
        if isinstance(res, list) and res and isinstance(res[0], dict):
            u = res[0]
            self.self_id = int(u.get("id", 0))
            self.is_bot = bool(u.get("bot", False))
            self._cache_entities([u], [])
            self._save_auth()
        return self.self_id

    async def _initial_sync(self) -> None:
        try:
            if self.updates.pts == 0:
                await self._fetch_state()
            else:
                await self.sync_updates_state()
            if self.self_id == 0 and self.session_path is not None:
                await self._ensure_self_id()
        except Exception as exc:  # noqa: BLE001
            _LOG.warning("Initial updates sync failed: %s", exc)

    async def disconnect(self) -> None:
        self._connected = False
        try:
            bg_tasks = list(self._bg)
            for t in bg_tasks:
                t.cancel()
            if bg_tasks:
                await asyncio.gather(*bg_tasks, return_exceptions=True)
            await self._sender.disconnect()
            for s in self._file_senders.values():
                await s.disconnect()
            self._file_senders.clear()
            for s in self._cdn_senders.values():
                await s.disconnect()
            self._cdn_senders.clear()
            self._save_session()
            self._save_auth()
        finally:
            self.peers.close()
            try:
                self._queue.put_nowait(None)
            except asyncio.QueueFull:
                try:
                    self._queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
                try:
                    self._queue.put_nowait(None)
                except asyncio.QueueFull:
                    pass

    def _enqueue_event(self, event: UpdateEvent) -> None:
        try:
            self._queue.put_nowait(event)
        except asyncio.QueueFull:
            with contextlib.suppress(asyncio.QueueEmpty):
                self._queue.get_nowait()
            try:
                self._queue.put_nowait(event)
            except asyncio.QueueFull:
                pass
            _LOG.warning("Update queue full; dropped oldest event and triggering sync_updates_state().")
            self._spawn(self.sync_updates_state())

    def _spawn(self, coro: Any) -> None:
        task = asyncio.create_task(coro)
        self._bg.add(task)
        task.add_done_callback(self._bg.discard)

    async def _switch_dc(self, dc_id: int) -> None:
        _LOG.info("Migrating to DC %s", dc_id)
        try:
            await self._sender.disconnect()
            dc_addr = TELEGRAM_DCS.get(dc_id)
            if dc_addr is None:
                raise AdapterError(f"Unknown Telegram DC id: {dc_id}")
            host, port = dc_addr
            self.state = MTProtoSessionState(dc_id=dc_id, host=host, port=port, layer=self.schema.layer)
            self._sender = self._make_sender(self.state, main=True)
            await self._sender.connect()
            self._save_session()
        except BaseException:
            self._connected = False
            self._file_sender_locks.clear()
            raise

    # ---------------------------------------------------------------- invoking
    async def invoke_raw(self, tl_payload: bytes, *, _sender: MTProtoSender | None = None) -> bytes:
        if not self.is_connected:
            raise AdapterError("NativeMTProtoAdapter is not connected.")
        sender = _sender or self._sender
        try:
            return await sender.invoke(tl_payload, timeout=self.rpc_timeout)
        except MTProtoRPCError as exc:
            m = _FLOOD_RE.search(exc.message)
            if m:
                raise FloodWaitError(float(m.group(1)), exc.message) from exc
            raise RPCError(exc.code, exc.message) from exc
        except (TimeoutError, ConnectionError) as exc:
            raise AdapterError(f"MTProto request failed: {exc!r}") from exc

    async def call(self, method: str, **params: Any) -> Any:
        """Invoke a Telegram API method by name, e.g. ``call("help.getConfig")``."""
        payload = self.schema.serialize(method, params)
        ret_type = self.schema.return_type(method)
        for _attempt in range(3):
            try:
                raw = await self.invoke_raw(payload)
            except RPCError as exc:
                m = _MIGRATE_RE.search(exc.message)
                if not m or m.group(1) == "FILE":
                    raise
                if self._custom_host:
                    raise
                await self._switch_dc(int(m.group(2)))
                continue
            return self._decode(raw, ret_type)
        raise AdapterError(f"{method}: too many DC migrations")

    def _decode(self, raw: bytes, ret_type: str | None) -> Any:
        try:
            return self.schema.deserialize(raw, ret_type)
        except Exception:  # noqa: BLE001
            return raw

    async def invoke(self, method: str, **params: Any) -> Any:
        if "tl_payload" in params and isinstance(params["tl_payload"], (bytes, bytearray)):
            return await self.invoke_raw(bytes(params["tl_payload"]))
        if method == "getMe":
            res = await self.call("users.getUsers", id=[{"_": "inputUserSelf"}])
            if isinstance(res, list) and res and isinstance(res[0], dict):
                u = res[0]
                if not self.self_id:
                    self.self_id = int(u.get("id", 0))
                    self.is_bot = bool(u.get("bot", False))
                    self._cache_entities([u], [])
                    self._save_auth()
                return u
            return {}
        return await self.call(method, **params)

    async def ping(self) -> float:
        """Measure raw MTProto edge round-trip latency in milliseconds."""
        return await self._sender.ping(timeout=self.rpc_timeout)

    async def invoke_with_layer(self, query: bytes) -> bytes:
        return await self.invoke_raw(self._wrap_init(query))

    # ------------------------------------------------------------------- login
    async def start(self) -> TLObject | None:
        """Log in (bot token or phone/code/2FA). Safe to call when already authorized."""
        if self._authorized:
            return None
        if self.bot_token:
            return await self.import_bot_authorization()
        phone = self._resolve_input(self.phone, "Phone number (international format): ")
        sent = await self.send_code(phone)
        code = self.code_callback() if self.code_callback else input("Login code: ").strip()
        try:
            auth = await self.sign_in(phone, sent["phone_code_hash"], code)
        except RPCError as exc:
            if "SESSION_PASSWORD_NEEDED" not in exc.message:
                raise
            pw = self._resolve_input(self.password, "2FA password: ", secret=True)
            auth = await self.check_password(pw)
        return auth

    @staticmethod
    def _resolve_input(value: Any, prompt: str, *, secret: bool = False) -> str:
        if callable(value):
            return str(value())
        if value:
            return str(value)
        return getpass.getpass(prompt) if secret else input(prompt).strip()

    async def send_code(self, phone_number: str) -> TLObject:
        res = await self.call(
            "auth.sendCode",
            phone_number=phone_number,
            api_id=self.api_id,
            api_hash=self.api_hash,
            settings={"_": "codeSettings"},
        )
        if isinstance(res, dict) and res.get("_") == "auth.sentCodeSuccess":
            self._on_authorized(res["authorization"])
        return res

    async def sign_in(self, phone_number: str, phone_code_hash: str, code: str) -> TLObject:
        res = await self.call(
            "auth.signIn",
            phone_number=phone_number,
            phone_code_hash=phone_code_hash,
            phone_code=code,
        )
        return self._on_authorized(res)

    async def check_password(self, password: str) -> TLObject:
        info = await self.call("account.getPassword")
        res = await self.call("auth.checkPassword", password=compute_check(info, password))
        return self._on_authorized(res)

    async def import_bot_authorization(self, bot_token: str | None = None) -> TLObject:
        tok = bot_token or self.bot_token
        if not tok:
            raise AdapterError("bot_token is required for import_bot_authorization.")
        res = await self.call(
            "auth.importBotAuthorization",
            flags=0,
            api_id=self.api_id,
            api_hash=self.api_hash,
            bot_auth_token=tok,
        )
        return self._on_authorized(res)

    async def export_login_token(self, *, except_ids: list[int] | None = None) -> tuple[str, int, bytes]:
        """Request a QR login token and return (tg_login_url, expires_timestamp, raw_token)."""
        res = await self.call(
            "auth.exportLoginToken",
            api_id=self.api_id,
            api_hash=self.api_hash,
            except_ids=list(except_ids or []),
        )
        kind = res.get("_") if isinstance(res, dict) else None
        if kind == "auth.loginTokenMigrateTo":
            await self._switch_dc(int(res["dc_id"]))
            res = await self.call("auth.importLoginToken", token=res["token"])
            kind = res.get("_") if isinstance(res, dict) else None
        if kind == "auth.loginTokenSuccess":
            self._on_authorized(res["authorization"])
            return "", 0, b""
        if kind != "auth.loginToken":
            raise AdapterError(f"Unexpected exportLoginToken response: {res!r}")
        token = bytes(res["token"])
        b64 = base64.urlsafe_b64encode(token).decode("ascii").rstrip("=")
        return f"tg://login?token={b64}", int(res["expires"]), token

    async def authorize_qr(
        self,
        on_qr: Callable[[str, int], Any] | None = None,
        *,
        except_ids: list[int] | None = None,
        poll_interval: float = 2.0,
        timeout: float = 120.0,
    ) -> TLObject:
        """Run interactive QR-code login loop until scanned and authorized."""
        deadline = asyncio.get_running_loop().time() + float(timeout)
        while True:
            url, expires, _ = await self.export_login_token(except_ids=except_ids)
            if not url:
                return {"_": "auth.authorization", "user": {"id": self.self_id, "bot": self.is_bot}}  # type: ignore[return-value]
            if on_qr is not None:
                res_cb = on_qr(url, expires)
                if asyncio.iscoroutine(res_cb):
                    await res_cb
            if asyncio.get_running_loop().time() >= deadline:
                raise AdapterError("QR login timed out.")
            await asyncio.sleep(min(poll_interval, max(0.2, deadline - asyncio.get_running_loop().time())))

    def _on_authorized(self, res: Any) -> TLObject:
        if not isinstance(res, dict):
            raise AdapterError(f"Unexpected authorization result: {res!r}")
        if res.get("_") == "auth.authorizationSignUpRequired":
            raise AdapterError(
                "This phone number is not registered on Telegram; sign up with an official app first."
            )
        user = res.get("user") or {}
        self.self_id = int(user.get("id", 0))
        self.is_bot = bool(user.get("bot", False))
        self._cache_entities([user], [])
        self._authorized = True
        self._save_session()
        self._save_auth()
        self._spawn(self._fetch_state())
        return res  # type: ignore[return-value]

    # ----------------------------------------------------------------- updates
    async def _fetch_state(self) -> None:
        try:
            raw_st = await self.invoke_with_layer(self.schema.serialize("updates.getState"))
            st = self._decode(raw_st, "updates.State")
        except Exception:  # noqa: BLE001
            st = await self.call("updates.getState")
        if isinstance(st, dict):
            self.updates.pts, self.updates.qts = st["pts"], st["qts"]
            self.updates.date, self.updates.seq = st["date"], st["seq"]
            self._save_auth()

    def _on_new_session(self) -> None:
        if not self._authorized:
            return
        if self.skip_missed_updates:
            self._spawn(self._fetch_state())
        elif self.updates.pts:
            self._spawn(self.sync_updates_state())

    async def sync_updates_state(self) -> None:
        """Recover missed updates via updates.getDifference.

        If a sync is already running, remember that another was requested and run once more
        when it finishes: a message that hit a pts gap *during* the running sync is not in
        its result, and would otherwise be dropped until some later update re-triggers a sync.
        """
        if self._diff_lock.locked():
            self._diff_rerun = True
            return
        async with self._diff_lock:
            for _ in range(4):
                self._diff_rerun = False
                await self._sync_updates_once()
                if not self._diff_rerun:
                    break

    async def _sync_updates_once(self) -> None:
        try:
            if self.updates.pts == 0:
                await self._fetch_state()
                return
            for _ in range(50):
                diff = await self.call(
                    "updates.getDifference",
                    pts=self.updates.pts,
                    date=self.updates.date,
                    qts=self.updates.qts,
                )
                kind = diff.get("_") if isinstance(diff, dict) else None
                if kind == "updates.differenceEmpty":
                    self.updates.date, self.updates.seq = diff["date"], diff["seq"]
                    break
                if kind == "updates.differenceTooLong":
                    self.updates.pts = diff["pts"]
                    break
                if kind not in ("updates.difference", "updates.differenceSlice"):
                    break
                self._cache_entities(diff["users"], diff["chats"])
                for msg in diff["new_messages"]:
                    await self._emit_message(msg, EventType.NEW_MESSAGE, is_historical=True)
                for upd in diff["other_updates"]:
                    await self._handle_update(upd, check_pts=False, is_historical=True)
                st = diff["state"] if kind == "updates.difference" else diff["intermediate_state"]
                self.updates.pts, self.updates.qts = st["pts"], st["qts"]
                self.updates.date, self.updates.seq = st["date"], st["seq"]
                if kind == "updates.difference":
                    break
            self._save_auth()
        except Exception as exc:  # noqa: BLE001
            _LOG.warning("Failed to sync updates state: %s", exc)

    async def _sync_channel(self, channel_id: int) -> None:
        lock = self._channel_diff_locks.setdefault(channel_id, asyncio.Lock())
        async with lock:
            rec = self.peers.get("channel", channel_id)
            pts = self.updates.channel_pts.get(channel_id, 0)
            if rec is None or pts == 0:
                return
            try:
                for _ in range(20):
                    diff = await self.call(
                        "updates.getChannelDifference",
                        channel={"_": "inputChannel", "channel_id": channel_id, "access_hash": rec.access_hash},
                        filter={"_": "channelMessagesFilterEmpty"},
                        pts=pts,
                        limit=100,
                    )
                    kind = diff.get("_")
                    if kind == "updates.channelDifferenceEmpty":
                        self.updates.channel_pts[channel_id] = diff["pts"]
                        self._save_auth()
                        return
                    if kind == "updates.channelDifferenceTooLong":
                        self._cache_entities(diff["users"], diff["chats"])
                        self.updates.channel_pts[channel_id] = diff["dialog"].get("pts") or pts
                        self._save_auth()
                        return
                    self._cache_entities(diff["users"], diff["chats"])
                    for msg in diff["new_messages"]:
                        await self._emit_message(msg, EventType.NEW_MESSAGE, is_historical=True)
                    for upd in diff["other_updates"]:
                        await self._handle_update(upd, check_pts=False, is_historical=True)
                    pts = diff["pts"]
                    self.updates.channel_pts[channel_id] = pts
                    self._save_auth()
                    if diff.get("final"):
                        return
            except Exception as exc:  # noqa: BLE001
                _LOG.warning("getChannelDifference(%s) failed: %s", channel_id, exc)

    async def _on_raw_update(self, body: bytes) -> None:
        try:
            obj = self.schema.deserialize(body)
        except Exception:  # noqa: BLE001
            self._enqueue_event(UpdateEvent(type=EventType.RAW, raw=body))
            return
        if isinstance(obj, dict):
            await self._handle_updates(obj)

    async def _handle_updates(self, obj: dict[str, Any], *, emit: bool = True) -> None:
        kind = obj.get("_")
        if kind == "updatesTooLong":
            self._spawn(self.sync_updates_state())
        elif kind == "updateShortMessage":
            msg = {
                "_": "message",
                "out": obj["out"],
                "id": obj["id"],
                "from_id": {"_": "peerUser", "user_id": self.self_id if obj["out"] else obj["user_id"]},
                "peer_id": {"_": "peerUser", "user_id": obj["user_id"]},
                "message": obj["message"],
                "date": obj["date"],
                "reply_to": obj.get("reply_to"),
                "entities": obj.get("entities"),
            }
            if self._apply_pts(obj["pts"], obj["pts_count"]) and emit:
                await self._emit_message(msg, EventType.NEW_MESSAGE)
        elif kind == "updateShortChatMessage":
            msg = {
                "_": "message",
                "out": obj["out"],
                "id": obj["id"],
                "from_id": {"_": "peerUser", "user_id": obj["from_id"]},
                "peer_id": {"_": "peerChat", "chat_id": obj["chat_id"]},
                "message": obj["message"],
                "date": obj["date"],
                "reply_to": obj.get("reply_to"),
                "entities": obj.get("entities"),
            }
            if self._apply_pts(obj["pts"], obj["pts_count"]) and emit:
                await self._emit_message(msg, EventType.NEW_MESSAGE)
        elif kind == "updateShort":
            await self._handle_update(obj["update"], emit=emit)
        elif kind in ("updates", "updatesCombined"):
            self._cache_entities(obj.get("users", []), obj.get("chats", []))
            gap_detected = False
            for upd in obj.get("updates", []):
                if not await self._handle_update(upd, emit=emit):
                    gap_detected = True
            if obj.get("seq"):
                if self.updates.apply_seq(int(obj["seq"]), obj.get("seq_start")) is UpdateGapAction.GAP_DETECTED:
                    gap_detected = True
                    self._spawn(self.sync_updates_state())
            if obj.get("date") and not gap_detected:
                self.updates.date = obj["date"]
        elif kind == "updateShortSentMessage":
            self._apply_pts(obj["pts"], obj["pts_count"])
        elif emit:
            self._enqueue_event(UpdateEvent(type=EventType.RAW, raw=obj))

    def _apply_pts(self, pts: int, count: int, channel_id: int | None = None) -> bool:
        if channel_id is None:
            res = self.updates.apply_common_pts(pts, count)
        else:
            res = self.updates.apply_channel_pts(channel_id, pts, count)
        if res is UpdateGapAction.GAP_DETECTED:
            if channel_id is None:
                self._spawn(self.sync_updates_state())
            else:
                self._spawn(self._sync_channel(channel_id))
            return False
        return res is UpdateGapAction.APPLIED

    async def _handle_update(
        self,
        upd: dict[str, Any],
        *,
        check_pts: bool = True,
        emit: bool = True,
        is_historical: bool = False,
    ) -> bool:
        kind = upd.get("_")
        if kind in ("updateNewMessage", "updateEditMessage"):
            ok = self._apply_pts(upd["pts"], upd["pts_count"]) if check_pts else True
            if ok and emit:
                et = EventType.NEW_MESSAGE if kind == "updateNewMessage" else EventType.EDIT_MESSAGE
                await self._emit_message(upd["message"], et, is_historical=is_historical)
            return ok
        elif kind in ("updateNewChannelMessage", "updateEditChannelMessage"):
            msg = upd["message"]
            peer = msg.get("peer_id") or {}
            ch_id = int(peer.get("channel_id", 0))
            ok = self._apply_pts(upd["pts"], upd["pts_count"], ch_id) if check_pts and ch_id else True
            if ok and emit:
                et = EventType.NEW_MESSAGE if kind == "updateNewChannelMessage" else EventType.EDIT_MESSAGE
                await self._emit_message(msg, et, is_historical=is_historical)
            return ok
        elif kind == "updateDeleteMessages":
            ok = self._apply_pts(upd["pts"], upd["pts_count"]) if check_pts else True
            if ok and emit:
                await self._emit_delete(0, upd["messages"], raw=upd, is_historical=is_historical)
            return ok
        elif kind == "updateDeleteChannelMessages":
            ch_id = int(upd["channel_id"])
            ok = self._apply_pts(upd["pts"], upd["pts_count"], ch_id) if check_pts else True
            if ok and emit:
                await self._emit_delete(
                    -(_CHANNEL_OFFSET + ch_id), upd["messages"], raw=upd, is_historical=is_historical
                )
            return ok
        elif kind == "updateChannelTooLong":
            self._spawn(self._sync_channel(int(upd["channel_id"])))
            return False
        elif kind in ("updateBotCallbackQuery", "updateInlineBotCallbackQuery") and emit:
            raw_data = upd.get("data")
            cb_data = raw_data.decode("utf-8", errors="replace") if isinstance(raw_data, (bytes, bytearray)) else (str(raw_data) if raw_data is not None else None)
            uid = int(upd.get("user_id") or 0)
            peer = upd.get("peer")
            cid = marked_id(peer) if isinstance(peer, dict) else uid
            mid = int(upd.get("msg_id") or 0) if isinstance(upd.get("msg_id"), int) else 0
            ev_msg = MessageEvent(
                id=mid,
                chat=ChatRef(id=cid),
                sender=UserRef(id=uid),
                callback_id=str(upd.get("query_id", "")),
                callback_data=cb_data,
                raw=upd,
            )
            self._enqueue_event(UpdateEvent(type=EventType.CALLBACK_QUERY, message=ev_msg, raw=upd, is_historical=is_historical))
        elif kind == "updateBotInlineQuery" and emit:
            uid = int(upd.get("user_id") or 0)
            ev_msg = MessageEvent(
                id=0,
                chat=ChatRef(id=uid, type="private"),
                sender=UserRef(id=uid),
                inline_query_id=str(upd.get("query_id", "")),
                inline_query=str(upd.get("query") or ""),
                raw=upd,
            )
            self._enqueue_event(UpdateEvent(type=EventType.INLINE_QUERY, message=ev_msg, raw=upd, is_historical=is_historical))
        elif kind == "updateBotPrecheckoutQuery" and emit:
            uid = int(upd.get("user_id") or 0)
            ev_msg = MessageEvent(id=0, chat=ChatRef(id=uid, type="private"), sender=UserRef(id=uid), raw=upd)
            self._enqueue_event(UpdateEvent(type=EventType.PRE_CHECKOUT_QUERY, message=ev_msg, raw=upd, is_historical=is_historical))
        elif kind == "updateBotShippingQuery" and emit:
            uid = int(upd.get("user_id") or 0)
            ev_msg = MessageEvent(id=0, chat=ChatRef(id=uid, type="private"), sender=UserRef(id=uid), raw=upd)
            self._enqueue_event(UpdateEvent(type=EventType.SHIPPING_QUERY, message=ev_msg, raw=upd, is_historical=is_historical))
        elif kind == "updateBotChatInviteRequester" and emit:
            uid = int(upd.get("user_id") or 0)
            peer = upd.get("peer")
            cid = marked_id(peer) if isinstance(peer, dict) else uid
            ev_msg = MessageEvent(id=0, chat=ChatRef(id=cid), sender=UserRef(id=uid), raw=upd)
            self._enqueue_event(UpdateEvent(type=EventType.CHAT_JOIN_REQUEST, message=ev_msg, raw=upd, is_historical=is_historical))
        elif kind == "updateMessageReactions" and emit:
            peer = upd.get("peer")
            cid = marked_id(peer) if isinstance(peer, dict) else 0
            ev_msg = MessageEvent(id=int(upd.get("msg_id") or 0), chat=ChatRef(id=cid), sender=None, raw=upd)
            self._enqueue_event(UpdateEvent(type=EventType.MESSAGE_REACTION, message=ev_msg, raw=upd, is_historical=is_historical))
        elif kind in ("updateChatParticipant", "updateChannelParticipant") and emit:
            if kind == "updateChannelParticipant":
                cid = -(_CHANNEL_OFFSET + int(upd.get("channel_id") or 0))
            else:
                cid = -int(upd.get("chat_id") or 0)
            uid = int(upd.get("user_id") or 0)
            ev_msg = MessageEvent(id=0, chat=ChatRef(id=cid), sender=UserRef(id=uid) if uid else None, raw=upd)
            self._enqueue_event(UpdateEvent(type=EventType.CHAT_MEMBER, message=ev_msg, raw=upd, is_historical=is_historical))
        elif emit:
            self._enqueue_event(UpdateEvent(type=EventType.RAW, raw=upd, is_historical=is_historical))
        return True

    async def _emit_delete(
        self,
        chat_id: int,
        ids: list[int],
        *,
        raw: dict[str, Any] | None = None,
        is_historical: bool = False,
    ) -> None:
        del_list = [int(i) for i in ids]
        for mid in del_list:
            ev = MessageEvent(
                id=mid,
                chat=ChatRef(id=chat_id),
                sender=None,
                deleted_ids=del_list,
                raw=raw,
            )
            self._enqueue_event(
                UpdateEvent(
                    type=EventType.DELETE_MESSAGE,
                    message=ev,
                    raw=raw,
                    is_historical=is_historical,
                )
            )

    async def _emit_message(
        self, msg: dict[str, Any], et: EventType, *, is_historical: bool = False
    ) -> None:
        ev = self._to_message_event(msg)
        if ev is not None:
            self._enqueue_event(
                UpdateEvent(type=et, message=ev, raw=msg, is_historical=is_historical)
            )

    def _to_message_event(self, msg: dict[str, Any]) -> MessageEvent | None:
        if msg.get("_") != "message":
            return None  # messageEmpty / messageService
        peer = msg["peer_id"]
        chat_id = marked_id(peer)
        ptype = peer["_"]
        ctype, title = self._chat_info.get(chat_id, (None, None))
        if ctype is None:
            ctype = {"peerUser": "private", "peerChat": "group", "peerChannel": "supergroup"}[ptype]
        out = bool(msg.get("out"))
        from_peer = msg.get("from_id")
        if from_peer is not None:
            sender_id = marked_id(from_peer)
        elif ptype == "peerUser":
            sender_id = self.self_id if out else chat_id
        else:
            sender_id = chat_id  # channel post / anonymous admin
        urec = self.peers.get("user", sender_id) if sender_id > 0 else None
        sender_name = self._chat_info.get(sender_id, (None, None))[1]
        sender = UserRef(
            id=sender_id,
            username=urec.username if urec else None,
            first_name=sender_name,
            is_self=out or (sender_id == self.self_id and self.self_id != 0),
        )
        reply_to = msg.get("reply_to") or {}
        reply_to_sender_id: int | None = None
        reply_peer = reply_to.get("reply_to_peer_id")
        if isinstance(reply_peer, dict) and "_" in reply_peer:
            reply_to_sender_id = marked_id(reply_peer)
        else:
            reply_from = reply_to.get("reply_from")
            if isinstance(reply_from, dict):
                rf_peer = reply_from.get("from_id")
                if isinstance(rf_peer, dict) and "_" in rf_peer:
                    reply_to_sender_id = marked_id(rf_peer)
        media = msg.get("media")
        media_ref = self._media_ref(media) if media else None
        if media_ref is not None and isinstance(media, dict):
            self._remember_media(chat_id, int(msg["id"]), media)
        thread_id = reply_to.get("reply_to_top_id")
        if thread_id is None and reply_to.get("forum_topic"):
            thread_id = reply_to.get("reply_to_msg_id")
        return MessageEvent(
            id=int(msg["id"]),
            chat=ChatRef(id=chat_id, type=ctype, title=title),
            sender=sender,
            text=msg.get("message") or "",
            media=media_ref,
            reply_to_id=reply_to.get("reply_to_msg_id"),
            reply_to_sender_id=reply_to_sender_id,
            message_thread_id=int(thread_id) if thread_id is not None else None,
            is_outgoing=out or (self.self_id != 0 and chat_id == self.self_id and sender_id == self.self_id),
            date=datetime.fromtimestamp(int(msg.get("date") or time.time()), tz=UTC),
            raw=msg,
        )

    # ------------------------------------------------------------- peer cache
    def _remember_chat_info(self, chat_id: int, ctype: str, title: str | None) -> None:
        self._chat_info[chat_id] = (ctype, title)
        self._chat_info.move_to_end(chat_id)
        while len(self._chat_info) > _CHAT_INFO_CACHE_SIZE:
            self._chat_info.popitem(last=False)

    def _cache_entities(self, users: list[dict[str, Any]], chats: list[dict[str, Any]]) -> None:
        for u in users:
            if u.get("_") != "user":
                continue
            uid = int(u["id"])
            name = " ".join(x for x in (u.get("first_name"), u.get("last_name")) if x) or None
            self._remember_chat_info(uid, "private", name)
            ahash = u.get("access_hash")
            if ahash is not None and not u.get("min"):
                self.peers.put("user", uid, ahash, u.get("username"))
        for c in chats:
            kind = c.get("_")
            if kind in ("chat", "chatForbidden"):
                cid = int(c["id"])
                self._remember_chat_info(-cid, "group", c.get("title"))
                self.peers.put("chat", cid, 0)
            elif kind in ("channel", "channelForbidden"):
                cid = int(c["id"])
                ctype = "channel" if c.get("broadcast") else "supergroup"
                self._remember_chat_info(-(_CHANNEL_OFFSET + cid), ctype, c.get("title"))
                ahash = c.get("access_hash")
                if ahash is not None and not c.get("min"):
                    self.peers.put("channel", cid, ahash, c.get("username"))

    async def _load_dialogs(self) -> None:
        if self._dialogs_loaded:
            return
        self._dialogs_loaded = True
        try:
            res = await self.call(
                "messages.getDialogs",
                offset_date=0,
                offset_id=0,
                offset_peer={"_": "inputPeerEmpty"},
                limit=200,
                hash=0,
            )
            if isinstance(res, dict):
                self._cache_entities(res.get("users", []), res.get("chats", []))
        except Exception as exc:  # noqa: BLE001
            _LOG.debug("getDialogs failed: %s", exc)

    async def _find_peer_in_dialogs(self, ptype: str, pid: int, *, max_pages: int = 60) -> bool:
        """Page through all dialogs (100 per page) until ``(ptype, pid)`` is cached.

        ``_load_dialogs`` only reads the first 200 dialogs once; peers beyond that
        never got an ``access_hash`` and every request failed with ``PEER_ID_INVALID``.
        """
        offset_date, offset_id = 0, 0
        offset_peer: dict[str, Any] = {"_": "inputPeerEmpty"}
        for _ in range(max_pages):
            res = await self.call(
                "messages.getDialogs",
                offset_date=offset_date,
                offset_id=offset_id,
                offset_peer=offset_peer,
                limit=100,
                hash=0,
            )
            if not isinstance(res, dict):
                return False
            self._cache_entities(res.get("users", []), res.get("chats", []))
            if self.peers.get(ptype, pid) is not None:
                return True
            dialogs = res.get("dialogs") or []
            if len(dialogs) < 100:
                return False
            last = dialogs[-1]
            top = int(last.get("top_message", 0))
            offset_id = top
            offset_peer = self._peer_to_input(last["peer"])
            offset_date = 0
            for m in res.get("messages") or []:
                if isinstance(m, dict) and int(m.get("id", -1)) == top:
                    offset_date = int(m.get("date", 0))
                    break
            await asyncio.sleep(0.4)
        return False

    async def resolve_username(self, username: str) -> TLObject:
        res = await self.call("contacts.resolveUsername", username=username.lstrip("@"))
        self._cache_entities(res.get("users", []), res.get("chats", []))
        return res

    async def _input_peer(self, chat_id: int | str) -> dict[str, Any]:
        if isinstance(chat_id, str):
            s = chat_id.strip()
            if s.lower() in ("me", "self"):
                return {"_": "inputPeerSelf"}
            if not s.lstrip("-").isdigit():
                rec = self.peers.get_by_username(s)
                if rec is None:
                    res = await self.resolve_username(s)
                    return self._peer_to_input(res["peer"])
                return self._rec_to_input(rec.peer_type, rec.peer_id, rec.access_hash)
            chat_id = int(s)
        cid = int(chat_id)
        if cid == self.self_id and cid:
            return {"_": "inputPeerSelf"}
        ptype, pid = split_marked_id(cid)
        if ptype == "chat":
            return {"_": "inputPeerChat", "chat_id": pid}
        rec = self.peers.get(ptype, pid)
        if rec is None:
            await self._load_dialogs()
            rec = self.peers.get(ptype, pid)
        if rec is None and not self._all_dialogs_scanned:
            tried = self.__dict__.setdefault("_deep_peer_tried", {})
            now = time.monotonic()
            if now - tried.get((ptype, pid), -1e9) > 300:
                tried[(ptype, pid)] = now
                try:
                    found = await self._find_peer_in_dialogs(ptype, pid)
                    if not found:
                        self._all_dialogs_scanned = True
                except FloodWaitError:
                    pass
                rec = self.peers.get(ptype, pid)
        if rec is None:
            _LOG.warning(
                "No access_hash cached for peer %s; trying access_hash=0 "
                "(receive a message from it first or address it by @username).",
                cid,
            )
            return self._rec_to_input(ptype, pid, 0)
        return self._rec_to_input(ptype, pid, rec.access_hash)

    def _peer_to_input(self, peer: dict[str, Any]) -> dict[str, Any]:
        ptype, pid = split_marked_id(marked_id(peer))
        rec = self.peers.get(ptype, pid)
        return self._rec_to_input(ptype, pid, rec.access_hash if rec else 0)

    @staticmethod
    def _rec_to_input(ptype: str, pid: int, ahash: int) -> dict[str, Any]:
        if ptype == "user":
            return {"_": "inputPeerUser", "user_id": pid, "access_hash": ahash}
        if ptype == "channel":
            return {"_": "inputPeerChannel", "channel_id": pid, "access_hash": ahash}
        return {"_": "inputPeerChat", "chat_id": pid}

    @staticmethod
    def _as_input_channel(peer: dict[str, Any]) -> dict[str, Any]:
        if peer["_"] != "inputPeerChannel":
            raise AdapterError("This operation requires a supergroup or channel.")
        return {"_": "inputChannel", "channel_id": peer["channel_id"], "access_hash": peer["access_hash"]}

    @staticmethod
    def _as_input_user(peer: dict[str, Any]) -> dict[str, Any]:
        if peer["_"] == "inputPeerSelf":
            return {"_": "inputUserSelf"}
        if peer["_"] != "inputPeerUser":
            raise AdapterError("Expected a user peer.")
        return {"_": "inputUser", "user_id": peer["user_id"], "access_hash": peer["access_hash"]}

    # ---------------------------------------------------------------- results
    def _text_and_entities(self, text: str, parse_mode: str | None) -> tuple[str, list[dict[str, Any]] | None]:
        pm = parse_mode.lower() if parse_mode else ""
        if pm == "html":
            plain, ents = parse_html(text)
            return plain, ents or None
        if pm in ("markdown", "markdownv2", "md"):
            plain, ents = parse_markdown(text)
            return plain, ents or None
        return text, None

    def _sent_message_id(self, res: Any, rid: int) -> int | None:
        if not isinstance(res, dict):
            return None
        if res.get("_") == "updateShortSentMessage":
            return int(res["id"])
        for upd in res.get("updates", []) if res.get("_") in ("updates", "updatesCombined") else []:
            if upd.get("_") == "updateMessageID" and int(upd.get("random_id", 0)) == rid:
                return int(upd["id"])
        if res.get("_") == "updateShort":
            res = {"updates": [res["update"]]}
        for upd in res.get("updates", []):
            m = upd.get("message")
            if isinstance(m, dict) and "id" in m:
                return int(m["id"])
        return None

    async def _absorb(self, res: Any) -> None:
        """Apply pts/peers from an Updates result without re-emitting our own messages."""
        if isinstance(res, dict) and res.get("_", "").startswith("update"):
            await self._handle_updates(res, emit=False)

    def _local_event(
        self, chat_id: int | str, peer: dict[str, Any], mid: int, text: str, reply_to: int | None
    ) -> MessageEvent:
        cid = chat_id if isinstance(chat_id, int) else self._marked_from_input(peer)
        ctype = self._chat_info.get(cid, (None, None))[0] or (
            "private" if cid > 0 else ("group" if cid > -_CHANNEL_OFFSET else "supergroup")
        )
        return MessageEvent(
            id=mid,
            chat=ChatRef(id=cid, type=ctype),
            sender=UserRef(id=self.self_id, is_self=True),
            text=text,
            reply_to_id=reply_to,
            is_outgoing=True,
        )

    def _marked_from_input(self, peer: dict[str, Any]) -> int:
        k = peer["_"]
        if k == "inputPeerUser":
            return int(peer["user_id"])
        if k == "inputPeerChat":
            return -int(peer["chat_id"])
        if k == "inputPeerChannel":
            return -(_CHANNEL_OFFSET + int(peer["channel_id"]))
        return self.self_id

    # --------------------------------------------------------------- messages
    @staticmethod
    def _to_tl_style(btn: dict[str, Any]) -> dict[str, Any] | None:
        style_val = btn.get("style")
        icon_id = btn.get("icon_custom_emoji_id")
        if not style_val and not icon_id:
            return None
        st: dict[str, Any] = {"_": "keyboardButtonStyle"}
        if style_val == "primary":
            st["bg_primary"] = True
        elif style_val == "danger":
            st["bg_danger"] = True
        elif style_val == "success":
            st["bg_success"] = True
        if icon_id is not None:
            try:
                st["icon"] = int(icon_id)
            except (TypeError, ValueError):
                pass
        return st

    @classmethod
    def _to_tl_reply_markup(cls, reply_markup: dict[str, Any] | None) -> dict[str, Any] | None:
        if not isinstance(reply_markup, dict) or not reply_markup:
            return None
        if reply_markup.get("remove_keyboard"):
            return {"_": "replyKeyboardHide", "selective": bool(reply_markup.get("selective"))}
        if reply_markup.get("force_reply"):
            out: dict[str, Any] = {
                "_": "replyKeyboardForceReply",
                "single_use": bool(reply_markup.get("one_time_keyboard")),
                "selective": bool(reply_markup.get("selective")),
            }
            if reply_markup.get("input_field_placeholder"):
                out["placeholder"] = str(reply_markup["input_field_placeholder"])
            return out
        if "inline_keyboard" in reply_markup:
            rows: list[dict[str, Any]] = []
            for row in reply_markup.get("inline_keyboard") or []:
                tl_btns: list[dict[str, Any]] = []
                for btn in row:
                    if not isinstance(btn, dict):
                        continue
                    text = str(btn.get("text", ""))
                    if btn.get("disabled"):
                        btype: dict[str, Any] = {"_": "inlineButtonTypeDisabled"}
                    elif btn.get("url"):
                        btype = {"_": "inlineButtonTypeUrl", "url": str(btn["url"])}
                    elif isinstance(btn.get("web_app"), dict) and btn["web_app"].get("url"):
                        btype = {"_": "inlineButtonTypeWebView", "url": str(btn["web_app"]["url"])}
                    elif "callback_data" in btn and btn["callback_data"] is not None:
                        cb = btn["callback_data"]
                        btype = {
                            "_": "inlineButtonTypeCallback",
                            "data": cb if isinstance(cb, bytes) else str(cb).encode("utf-8"),
                        }
                    elif "switch_inline_query_current_chat" in btn and btn["switch_inline_query_current_chat"] is not None:
                        btype = {
                            "_": "inlineButtonTypeSwitchInline",
                            "same_peer": True,
                            "query": str(btn["switch_inline_query_current_chat"]),
                        }
                    elif "switch_inline_query" in btn and btn["switch_inline_query"] is not None:
                        btype = {
                            "_": "inlineButtonTypeSwitchInline",
                            "same_peer": False,
                            "query": str(btn["switch_inline_query"]),
                        }
                    elif isinstance(btn.get("copy_text"), dict):
                        btype = {"_": "inlineButtonTypeCopy", "copy_text": str(btn["copy_text"].get("text", ""))}
                    elif btn.get("callback_game") is not None:
                        btype = {"_": "inlineButtonTypeGame"}
                    elif btn.get("pay"):
                        btype = {"_": "inlineButtonTypeBuy"}
                    else:
                        btype = {"_": "inlineButtonTypeCallback", "data": b""}
                    tl_btn: dict[str, Any] = {"_": "keyboardInlineButton", "text": text, "type": btype}
                    st = cls._to_tl_style(btn)
                    if st is not None:
                        tl_btn["style"] = st
                    tl_btns.append(tl_btn)
                rows.append({"_": "keyboardInlineButtonRow", "buttons": tl_btns})
            return {"_": "replyInlineMarkup", "rows": rows}
        if "keyboard" in reply_markup:
            kb_rows: list[dict[str, Any]] = []
            for row in reply_markup.get("keyboard") or []:
                tl_btns = []
                for btn in row:
                    if isinstance(btn, str):
                        tl_btns.append({"_": "keyboardButton", "text": btn, "type": {"_": "buttonTypeDefault"}})
                        continue
                    if not isinstance(btn, dict):
                        continue
                    text = str(btn.get("text", ""))
                    if btn.get("request_contact"):
                        btype = {"_": "buttonTypeRequestPhone"}
                    elif btn.get("request_location"):
                        btype = {"_": "buttonTypeRequestGeoLocation"}
                    elif btn.get("request_poll") is not None:
                        rp = btn["request_poll"]
                        btype = {"_": "buttonTypeRequestPoll", "quiz": rp.get("type") == "quiz" if isinstance(rp, dict) else None}
                    elif isinstance(btn.get("web_app"), dict) and btn["web_app"].get("url"):
                        btype = {"_": "buttonTypeSimpleWebView", "url": str(btn["web_app"]["url"])}
                    else:
                        btype = {"_": "buttonTypeDefault"}
                    tl_btn = {"_": "keyboardButton", "text": text, "type": btype}
                    st = cls._to_tl_style(btn)
                    if st is not None:
                        tl_btn["style"] = st
                    tl_btns.append(tl_btn)
                kb_rows.append({"_": "keyboardButtonRow", "buttons": tl_btns})
            out_kb: dict[str, Any] = {
                "_": "replyKeyboardMarkup",
                "rows": kb_rows,
                "resize": bool(reply_markup.get("resize_keyboard")),
                "single_use": bool(reply_markup.get("one_time_keyboard")),
                "selective": bool(reply_markup.get("selective")),
                "persistent": bool(reply_markup.get("is_persistent")),
            }
            if reply_markup.get("input_field_placeholder"):
                out_kb["placeholder"] = str(reply_markup["input_field_placeholder"])
            return out_kb
        return None

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        disable_preview: bool = False,
        silent: bool = False,
        reply_markup: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        peer = await self._input_peer(chat_id)
        plain, ents = self._text_and_entities(text, parse_mode)
        rid = random_long()
        no_webpage = bool(disable_preview or kwargs.get("disable_web_page_preview"))
        tl_markup = self._to_tl_reply_markup(reply_markup)
        res = await self.call(
            "messages.sendMessage",
            peer=peer,
            reply_to={"_": "inputReplyToMessage", "reply_to_msg_id": reply_to} if reply_to else None,
            message=plain,
            random_id=rid,
            entities=ents,
            no_webpage=no_webpage or None,
            silent=bool(silent) or None,
            reply_markup=tl_markup,
        )
        await self._absorb(res)
        mid = self._sent_message_id(res, rid) or 0
        return self._local_event(chat_id, peer, mid, plain, reply_to)

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        disable_preview: bool = False,
        reply_markup: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        peer = await self._input_peer(chat_id)
        plain, ents = self._text_and_entities(text, parse_mode)
        no_webpage = bool(disable_preview or kwargs.get("disable_web_page_preview"))
        tl_markup = self._to_tl_reply_markup(reply_markup)
        res = await self.call(
            "messages.editMessage",
            peer=peer,
            id=int(message_id),
            message=plain,
            entities=ents,
            no_webpage=no_webpage or None,
            reply_markup=tl_markup,
        )
        await self._absorb(res)
        return self._local_event(chat_id, peer, int(message_id), plain, None)

    async def delete_messages(
        self,
        chat_id: int | str,
        message_ids: list[int],
        *,
        revoke: bool = True,
    ) -> int:
        if not message_ids:
            return 0
        peer = await self._input_peer(chat_id)
        ids = [int(i) for i in message_ids]
        deleted = 0
        for start in range(0, len(ids), 100):
            chunk = ids[start : start + 100]
            if peer["_"] == "inputPeerChannel":
                res = await self.call("channels.deleteMessages", channel=self._as_input_channel(peer), id=chunk)
                ch = int(peer["channel_id"])
                if isinstance(res, dict) and "pts" in res:
                    self._apply_pts(res["pts"], res["pts_count"], ch)
            else:
                res = await self.call("messages.deleteMessages", revoke=revoke, id=chunk)
                if isinstance(res, dict) and "pts" in res:
                    self._apply_pts(res["pts"], res["pts_count"])
            deleted += int(res.get("pts_count", len(chunk))) if isinstance(res, dict) else len(chunk)
        return deleted

    async def get_history_ids(
        self,
        chat_id: int | str,
        *,
        limit: int = 100,
        offset_id: int = 0,
        only_outgoing: bool = False,
    ) -> list[int]:
        """Fetch real message IDs from chat history (newest to oldest)."""
        peer = await self._input_peer(chat_id)
        expected_cid = self._marked_from_input(peer)
        collected: list[int] = []
        cur_offset = int(offset_id)
        target = max(1, int(limit))
        while len(collected) < target:
            batch = min(100, target - len(collected)) if not only_outgoing else 100
            res = await self.call(
                "messages.getHistory",
                peer=peer,
                offset_id=cur_offset,
                offset_date=0,
                add_offset=0,
                limit=batch,
                max_id=0,
                min_id=0,
                hash=0,
            )
            if not isinstance(res, dict):
                break
            self._cache_entities(res.get("users", []), res.get("chats", []))
            msgs = res.get("messages") or []
            if not msgs:
                break
            for m in msgs:
                if not isinstance(m, dict) or "id" not in m:
                    continue
                mid = int(m["id"])
                cur_offset = mid
                mp = m.get("peer_id")
                if isinstance(mp, dict) and marked_id(mp) != expected_cid:
                    continue
                if only_outgoing and not m.get("out"):
                    continue
                collected.append(mid)
                if len(collected) >= target:
                    break
            if len(msgs) < batch:
                break
        return collected

    async def get_reply_sender_id(self, chat_id: int | str, reply_to_msg_id: int) -> int | None:
        """Resolve the sender user/chat ID of a replied-to message."""
        peer = await self._input_peer(chat_id)
        if peer["_"] == "inputPeerChannel":
            res = await self.call(
                "channels.getMessages",
                channel=self._as_input_channel(peer),
                id=[{"_": "inputMessageID", "id": int(reply_to_msg_id)}],
            )
        else:
            res = await self.call("messages.getMessages", id=[{"_": "inputMessageID", "id": int(reply_to_msg_id)}])
        if not isinstance(res, dict):
            return None
        self._cache_entities(res.get("users", []), res.get("chats", []))
        for m in res.get("messages") or []:
            if isinstance(m, dict) and int(m.get("id", 0)) == int(reply_to_msg_id):
                fp = m.get("from_id")
                if isinstance(fp, dict):
                    return marked_id(fp)
                p = m.get("peer_id")
                if isinstance(p, dict) and p.get("_") == "peerUser":
                    return self.self_id if m.get("out") and self.self_id else marked_id(p)
        return None

    # ------------------------------------------------------------------ media
    def _make_save_part(self) -> Any:
        async def _save_part(file_id: int, part: int, total: int, chunk: bytes, is_big: bool) -> bool:
            for _attempt in range(5):
                try:
                    if is_big:
                        await self.call(
                            "upload.saveBigFilePart",
                            file_id=file_id,
                            file_part=part,
                            file_total_parts=total,
                            bytes=chunk,
                        )
                    else:
                        await self.call("upload.saveFilePart", file_id=file_id, file_part=part, bytes=chunk)
                    return True
                except FloodWaitError as exc:
                    await asyncio.sleep(exc.seconds + 1.0)
            return False

        return _save_part

    @staticmethod
    def _to_input_file(up: Any, name: str) -> dict[str, Any]:
        if up.is_big:
            return {"_": "inputFileBig", "id": up.file_id, "parts": up.parts, "name": name}
        return {
            "_": "inputFile",
            "id": up.file_id,
            "parts": up.parts,
            "name": name,
            "md5_checksum": up.md5_checksum or "",
        }

    async def _upload(self, media: str | Path | bytes, progress: Any = None) -> tuple[dict[str, Any], str, str]:
        save_part = self._make_save_part()
        if isinstance(media, bytes):
            name = "upload.bin"
            up = await self.files.upload_bytes(media, name, save_part, progress=progress, big_threshold=_BIG_FILE)
        else:
            p = Path(media)
            name = p.name
            up = await self.files.upload_file(p, save_part, progress=progress, big_threshold=_BIG_FILE)
        mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
        return self._to_input_file(up, name), name, mime

    async def _upload_stream(
        self,
        stream: AsyncIterable[bytes],
        total_size: int | None,
        name: str,
        *,
        progress: Any = None,
        mime_type: str | None = None,
    ) -> tuple[dict[str, Any], str, str]:
        save_part = self._make_save_part()
        up = await self.files.upload_stream(
            stream, total_size, name, save_part, progress=progress, big_threshold=_BIG_FILE
        )
        mime = mime_type or mimetypes.guess_type(name)[0] or "application/octet-stream"
        return self._to_input_file(up, name), name, mime

    @staticmethod
    def _input_media(
        input_file: dict[str, Any],
        name: str,
        mime: str,
        *,
        supports_streaming: bool = True,
        duration: float = 0.0,
        width: int = 0,
        height: int = 0,
        as_document: bool = False,
    ) -> dict[str, Any]:
        if not as_document and mime in ("image/jpeg", "image/png"):
            return {"_": "inputMediaUploadedPhoto", "file": input_file}
        attrs: list[dict[str, Any]] = [{"_": "documentAttributeFilename", "file_name": name}]
        if mime.startswith("video/"):
            attrs.append(
                {
                    "_": "documentAttributeVideo",
                    "supports_streaming": supports_streaming,
                    "duration": float(duration),
                    "w": int(width),
                    "h": int(height),
                }
            )
        return {
            "_": "inputMediaUploadedDocument",
            "file": input_file,
            "mime_type": mime,
            "attributes": attrs,
        }

    async def send_media(
        self,
        chat_id: int | str,
        media: str | Path | bytes,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        progress: Any = None,
        media_type: str | None = None,
        thumbnail: str | Path | bytes | None = None,
        supports_streaming: bool | None = True,
        duration: float | int | None = 0.0,
        width: int | None = 0,
        height: int | None = 0,
        title: str | None = None,
        performer: str | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        del media_type, thumbnail, title, performer, kwargs
        peer = await self._input_peer(chat_id)
        input_file, name, mime = await self._upload(media, progress)
        plain, ents = self._text_and_entities(caption or "", parse_mode)
        rid = random_long()
        media_kw: dict[str, Any] = dict(
            supports_streaming=True if supports_streaming is None else bool(supports_streaming),
            duration=float(duration or 0.0),
            width=int(width or 0),
            height=int(height or 0),
        )
        try:
            res = await self.call(
                "messages.sendMedia",
                peer=peer,
                reply_to={"_": "inputReplyToMessage", "reply_to_msg_id": reply_to} if reply_to else None,
                media=self._input_media(input_file, name, mime, **media_kw),
                message=plain,
                random_id=rid,
                entities=ents,
            )
        except RPCError as exc:
            if "PHOTO_INVALID_DIMENSIONS" not in exc.message:
                raise
            res = await self.call(
                "messages.sendMedia",
                peer=peer,
                reply_to={"_": "inputReplyToMessage", "reply_to_msg_id": reply_to} if reply_to else None,
                media=self._input_media(input_file, name, mime, as_document=True, **media_kw),
                message=plain,
                random_id=rid,
                entities=ents,
            )
        await self._absorb(res)
        mid = self._sent_message_id(res, rid) or 0
        return self._local_event(chat_id, peer, mid, plain, reply_to)

    async def send_stream(
        self,
        chat_id: int | str,
        stream: AsyncIterable[bytes],
        total_size: int | None = None,
        *,
        file_name: str = "video.mp4",
        mime_type: str | None = None,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        supports_streaming: bool = True,
        duration: float = 0.0,
        width: int = 0,
        height: int = 0,
        progress: Any = None,
    ) -> MessageEvent:
        """Stream an async byte source directly to Telegram with minimal RAM usage."""
        peer = await self._input_peer(chat_id)
        input_file, name, mime = await self._upload_stream(
            stream, total_size, file_name, progress=progress, mime_type=mime_type
        )
        plain, ents = self._text_and_entities(caption or "", parse_mode)
        rid = random_long()
        media_kw: dict[str, Any] = dict(
            supports_streaming=supports_streaming,
            duration=duration,
            width=width,
            height=height,
        )
        try:
            res = await self.call(
                "messages.sendMedia",
                peer=peer,
                reply_to={"_": "inputReplyToMessage", "reply_to_msg_id": reply_to} if reply_to else None,
                media=self._input_media(input_file, name, mime, **media_kw),
                message=plain,
                random_id=rid,
                entities=ents,
            )
        except RPCError as exc:
            if "PHOTO_INVALID_DIMENSIONS" not in exc.message:
                raise
            res = await self.call(
                "messages.sendMedia",
                peer=peer,
                reply_to={"_": "inputReplyToMessage", "reply_to_msg_id": reply_to} if reply_to else None,
                media=self._input_media(input_file, name, mime, as_document=True, **media_kw),
                message=plain,
                random_id=rid,
                entities=ents,
            )
        await self._absorb(res)
        mid = self._sent_message_id(res, rid) or 0
        return self._local_event(chat_id, peer, mid, plain, reply_to)

    async def send_album(
        self,
        chat_id: int | str,
        media_items: Sequence[str | Path | bytes],
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> list[MessageEvent]:
        peer = await self._input_peer(chat_id)
        singles: list[dict[str, Any]] = []
        rids: list[int] = []
        for idx, item in enumerate(media_items):
            input_file, name, mime = await self._upload(item)
            uploaded = await self.call(
                "messages.uploadMedia", peer=peer, media=self._input_media(input_file, name, mime)
            )
            if uploaded.get("_") == "messageMediaPhoto":
                p = uploaded["photo"]
                im = {"_": "inputMediaPhoto", "id": {"_": "inputPhoto", "id": p["id"], "access_hash": p["access_hash"], "file_reference": p["file_reference"]}}
            else:
                d = uploaded["document"]
                im = {"_": "inputMediaDocument", "id": {"_": "inputDocument", "id": d["id"], "access_hash": d["access_hash"], "file_reference": d["file_reference"]}}
            plain, ents = self._text_and_entities(caption or "", parse_mode) if idx == 0 else ("", None)
            rid = random_long()
            rids.append(rid)
            singles.append({"_": "inputSingleMedia", "media": im, "random_id": rid, "message": plain, "entities": ents})
        res = await self.call(
            "messages.sendMultiMedia",
            peer=peer,
            reply_to={"_": "inputReplyToMessage", "reply_to_msg_id": reply_to} if reply_to else None,
            multi_media=singles,
        )
        await self._absorb(res)
        out: list[MessageEvent] = []
        for idx, rid in enumerate(rids):
            mid = self._sent_message_id(res, rid) or 0
            out.append(self._local_event(chat_id, peer, mid, caption or "" if idx == 0 else "", reply_to))
        return out

    @staticmethod
    def _media_ref(media: dict[str, Any]) -> MediaRef | None:
        kind = media.get("_")
        if kind == "messageMediaPhoto" and (media.get("photo") or {}).get("_") == "photo":
            p = media["photo"]
            return MediaRef(media_type="photo", file_id=f"photo:{p['id']}", mime_type="image/jpeg")
        if kind == "messageMediaDocument" and (media.get("document") or {}).get("_") == "document":
            d = media["document"]
            mtype, fname = "document", None
            for a in d.get("attributes", []):
                an = a.get("_")
                if an == "documentAttributeFilename":
                    fname = a["file_name"]
                elif an == "documentAttributeVideo":
                    mtype = "video"
                elif an == "documentAttributeAudio":
                    mtype = "voice" if a.get("voice") else "audio"
                elif an == "documentAttributeSticker":
                    mtype = "sticker"
            return MediaRef(
                media_type=mtype,
                file_id=f"doc:{d['id']}",
                mime_type=d.get("mime_type"),
                file_name=fname,
                file_size=d.get("size"),
            )
        return None

    def _remember_media(self, chat_id: int, mid: int, media: dict[str, Any]) -> None:
        self._media[(chat_id, mid)] = media
        self._media.move_to_end((chat_id, mid))
        while len(self._media) > _MEDIA_CACHE_SIZE:
            self._media.popitem(last=False)

    async def _fetch_message_media(self, chat_id: int, mid: int) -> dict[str, Any] | None:
        peer = await self._input_peer(chat_id)
        if peer["_"] == "inputPeerChannel":
            res = await self.call(
                "channels.getMessages",
                channel=self._as_input_channel(peer),
                id=[{"_": "inputMessageID", "id": mid}],
            )
        else:
            res = await self.call("messages.getMessages", id=[{"_": "inputMessageID", "id": mid}])
        self._cache_entities(res.get("users", []), res.get("chats", []))
        for m in res.get("messages", []):
            if m.get("id") == mid and m.get("media"):
                return m["media"]
        return None

    @staticmethod
    def _file_location(media: dict[str, Any]) -> tuple[dict[str, Any], int, int]:
        if media.get("_") == "messageMediaPhoto":
            p = media.get("photo")
            if not isinstance(p, dict) or p.get("_") != "photo":
                raise AdapterError("Photo is unavailable or expired.")
            sizes = [s for s in p.get("sizes", []) if s.get("_") in ("photoSize", "photoSizeProgressive")]
            if not sizes:
                raise AdapterError("Photo has no downloadable sizes.")
            best = max(
                sizes,
                key=lambda s: (
                    int(s.get("w") or 0) * int(s.get("h") or 0),
                    s.get("size") or max(s.get("sizes") or [0]),
                ),
            )
            size = best.get("size") or max(best.get("sizes") or [0])
            loc = {
                "_": "inputPhotoFileLocation",
                "id": p["id"],
                "access_hash": p["access_hash"],
                "file_reference": p["file_reference"],
                "thumb_size": best["type"],
            }
            return loc, int(p["dc_id"]), int(size)
        if media.get("_") == "messageMediaDocument":
            d = media.get("document")
            if not isinstance(d, dict) or d.get("_") != "document":
                raise AdapterError("Document is unavailable or expired.")
            loc = {
                "_": "inputDocumentFileLocation",
                "id": d["id"],
                "access_hash": d["access_hash"],
                "file_reference": d["file_reference"],
                "thumb_size": "",
            }
            return loc, int(d["dc_id"]), int(d.get("size") or 0)
        raise AdapterError(f"Unsupported media type for download: {media.get('_')}")

    async def _file_sender(self, dc_id: int) -> MTProtoSender | None:
        if dc_id == self.state.dc_id or self._custom_host:
            return None
        lock = self._file_sender_locks.setdefault(dc_id, asyncio.Lock())
        async with lock:
            return await self._file_sender_locked(dc_id)

    async def _file_sender_locked(self, dc_id: int) -> MTProtoSender | None:
        sender = self._file_senders.get(dc_id)
        if sender is not None and sender.is_connected:
            return sender
        if sender is not None:
            try:
                await sender.disconnect()
            except Exception:  # noqa: BLE001
                pass
            self._file_senders.pop(dc_id, None)
        dc_addr = TELEGRAM_DCS.get(dc_id)
        if dc_addr is None:
            raise AdapterError(f"Unknown Telegram DC id: {dc_id}")
        host, port = dc_addr
        sender = self._make_sender(MTProtoSessionState(dc_id=dc_id, host=host, port=port), main=False)
        await sender.connect()
        for _attempt in range(5):
            try:
                exported = await self.call("auth.exportAuthorization", dc_id=dc_id)
                break
            except FloodWaitError as exc:
                await asyncio.sleep(exc.seconds + 1.0)
        else:
            await sender.disconnect()
            raise AdapterError(f"auth.exportAuthorization failed after retries for DC {dc_id}")
        await self.invoke_raw(
            self.schema.serialize(
                "auth.importAuthorization", {"id": exported["id"], "bytes": exported["bytes"]}
            ),
            _sender=sender,
        )
        self._file_senders[dc_id] = sender
        return sender

    async def _cdn_sender(self, dc_id: int) -> MTProtoSender:
        lock = self._cdn_sender_locks.setdefault(dc_id, asyncio.Lock())
        async with lock:
            sender = self._cdn_senders.get(dc_id)
            if sender is not None and sender.is_connected:
                return sender
            if sender is not None:
                try:
                    await sender.disconnect()
                except Exception:  # noqa: BLE001
                    pass
                self._cdn_senders.pop(dc_id, None)
            dc_addr = TELEGRAM_DCS.get(dc_id)
            if dc_addr is None:
                raise AdapterError(f"Unknown Telegram CDN DC id: {dc_id}")
            host, port = dc_addr
            sender = self._make_sender(MTProtoSessionState(dc_id=dc_id, host=host, port=port), main=False)
            await sender.connect()
            self._cdn_senders[dc_id] = sender
            return sender

    async def download_media(
        self,
        message: MessageEvent,
        *,
        destination: str | Path | None = None,
        progress: Any = None,
        thumbnail: bool = False,
        **kwargs: Any,
    ) -> Path | bytes:
        del thumbnail, kwargs
        media = self._media.get((message.chat.id, message.id))
        if media is None and isinstance(message.raw, dict):
            media = message.raw.get("media")
        if media is None:
            media = await self._fetch_message_media(message.chat.id, message.id)
        if media is None:
            raise AdapterError("Message has no downloadable media.")
        loc, dc_id, total = self._file_location(media)
        sender = await self._file_sender(dc_id)
        cdn_state: dict[str, Any] = {}
        cdn_lock = asyncio.Lock()

        async def _get_part(offset: int, limit: int) -> bytes:
            nonlocal sender
            while True:
                if cdn_state:
                    cdn_payload = self.schema.serialize(
                        "upload.getCdnFile",
                        {"file_token": cdn_state["token"], "offset": offset, "limit": limit},
                    )
                    raw_cdn = await self.invoke_raw(cdn_payload, _sender=cdn_state["sender"])
                    cdn_res = self.schema.deserialize(raw_cdn, "upload.CdnFile")
                    if cdn_res.get("_") == "upload.cdnFileReuploadNeeded":
                        await self.call(
                            "upload.reuploadCdnFile",
                            file_token=cdn_state["token"],
                            request_token=cdn_res["request_token"],
                        )
                        continue
                    ct: bytes = cdn_res["bytes"]
                    if not ct:
                        return b""
                    iv_int = (int.from_bytes(cdn_state["iv"], "big") + (offset // 16)) & ((1 << 128) - 1)
                    ctr_iv = iv_int.to_bytes(16, "big")
                    from shirdal.mtproto.crypto import _shircrypt  # type: ignore[attr-defined]
                    if _shircrypt is not None and hasattr(_shircrypt, "ctr256_crypt"):
                        chunk = bytes(_shircrypt.ctr256_crypt(ct, cdn_state["key"], ctr_iv))
                    else:
                        try:
                            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
                            dec = Cipher(algorithms.AES(cdn_state["key"]), modes.CTR(ctr_iv)).decryptor()
                            chunk = dec.update(ct) + dec.finalize()
                        except ImportError as exc:
                            raise AdapterError("CDN decryption requires shircrypt or cryptography.") from exc
                    # Verify CDN file hashes (SHA-256 per sub-slice of length h_limit)
                    hashes_map: dict[int, tuple[int, bytes]] = cdn_state.setdefault("hashes", {})
                    slice_off = 0
                    while slice_off < len(chunk):
                        abs_off = offset + slice_off
                        if abs_off not in hashes_map:
                            fetched_hashes = await self.call(
                                "upload.getCdnFileHashes",
                                file_token=cdn_state["token"],
                                offset=abs_off,
                            )
                            if isinstance(fetched_hashes, list):
                                for fh in fetched_hashes:
                                    if isinstance(fh, dict) and "offset" in fh and "limit" in fh and "hash" in fh:
                                        hashes_map[int(fh["offset"])] = (int(fh["limit"]), bytes(fh["hash"]))
                        hash_entry = hashes_map.get(abs_off)
                        if hash_entry is None:
                            raise AdapterError(f"Missing CDN hash entry at offset {abs_off}")
                        h_limit, expected_hash = hash_entry
                        if h_limit <= 0:
                            raise AdapterError(f"Invalid CDN hash limit {h_limit} at offset {abs_off}")
                        piece = chunk[slice_off : slice_off + h_limit]
                        actual_hash = hashlib.sha256(piece).digest()
                        if actual_hash != expected_hash:
                            raise AdapterError(f"CDN hash mismatch at offset {abs_off}")
                        slice_off += len(piece)
                    return chunk

                payload = self.schema.serialize(
                    "upload.getFile", {"location": loc, "offset": offset, "limit": limit}
                )
                try:
                    raw = await self.invoke_raw(payload, _sender=sender)
                except FloodWaitError as exc:
                    await asyncio.sleep(exc.seconds + 1.0)
                    continue
                except RPCError as exc:
                    m = _MIGRATE_RE.search(exc.message)
                    if m and m.group(1) == "FILE":
                        sender = await self._file_sender(int(m.group(2)))
                        continue
                    raise
                res = self.schema.deserialize(raw, "upload.File")
                if res.get("_") == "upload.fileCdnRedirect":
                    async with cdn_lock:
                        if not cdn_state:
                            cdn_state["sender"] = await self._cdn_sender(int(res["dc_id"]))
                            cdn_state["token"] = res["file_token"]
                            cdn_state["key"] = res["encryption_key"]
                            cdn_state["iv"] = res["encryption_iv"]
                            cdn_state["hashes"] = {
                                int(fh["offset"]): (int(fh["limit"]), bytes(fh["hash"]))
                                for fh in (res.get("file_hashes") or [])
                                if isinstance(fh, dict) and "offset" in fh and "limit" in fh and "hash" in fh
                            }
                    continue
                return bytes(res["bytes"])

        if destination is not None:
            dest_path = Path(destination)
            if dest_path.is_dir():
                ref = self._media_ref(media)
                raw_name = ref.file_name if ref and ref.file_name else None
                safe_name = Path(raw_name).name if raw_name else ""
                if safe_name in ("", ".", ".."):
                    safe_name = f"{message.chat.id}_{message.id}"
                dest_path = dest_path / safe_name
            return await self.files.download_file(
                dest_path,
                _get_part,
                total_size=total or None,
                progress=progress,
            )

        out = bytearray()
        offset = 0
        while True:
            chunk = await _get_part(offset, _DOWNLOAD_CHUNK)
            if not chunk:
                break
            out += chunk
            offset += len(chunk)
            if progress is not None:
                r = progress(offset, total or offset)
                if asyncio.iscoroutine(r):
                    await r
            if len(chunk) < _DOWNLOAD_CHUNK:
                break
        return bytes(out)

    # ----------------------------------------------------------- moderation
    async def send_reaction(self, chat_id: int | str, message_id: int, emoji: str | None = None) -> None:
        peer = await self._input_peer(chat_id)
        reaction = [{"_": "reactionEmoji", "emoticon": emoji}] if emoji else []
        res = await self.call("messages.sendReaction", peer=peer, msg_id=int(message_id), reaction=reaction)
        await self._absorb(res)

    async def pin_message(self, chat_id: int | str, message_id: int, *, silent: bool = False) -> None:
        peer = await self._input_peer(chat_id)
        res = await self.call("messages.updatePinnedMessage", silent=silent, peer=peer, id=int(message_id))
        await self._absorb(res)

    async def send_chat_action(self, chat_id: int | str, action: ChatAction | str) -> None:
        peer = await self._input_peer(chat_id)
        a = str(action)
        mapping: dict[str, dict[str, Any]] = {
            "typing": {"_": "sendMessageTypingAction"},
            "cancel": {"_": "sendMessageCancelAction"},
            "upload_photo": {"_": "sendMessageUploadPhotoAction", "progress": 0},
            "upload_video": {"_": "sendMessageUploadVideoAction", "progress": 0},
            "upload_document": {"_": "sendMessageUploadDocumentAction", "progress": 0},
            "record_voice": {"_": "sendMessageRecordAudioAction"},
        }
        await self.call("messages.setTyping", peer=peer, action=mapping.get(a, mapping["typing"]))

    async def _edit_banned(self, chat_id: int | str, user_id: int | str, **rights: Any) -> None:
        peer = await self._input_peer(chat_id)
        user = await self._input_peer(user_id)
        res = await self.call(
            "channels.editBanned",
            channel=self._as_input_channel(peer),
            participant=user,
            banned_rights={"_": "chatBannedRights", "until_date": rights.pop("until_date", 0), **rights},
        )
        await self._absorb(res)

    async def ban_user(self, chat_id: int | str, user_id: int | str, *, until_date: int | None = None) -> None:
        peer = await self._input_peer(chat_id)
        if peer["_"] == "inputPeerChat":
            user = self._as_input_user(await self._input_peer(user_id))
            res = await self.call("messages.deleteChatUser", chat_id=peer["chat_id"], user_id=user)
            await self._absorb(res)
            return
        await self._edit_banned(chat_id, user_id, view_messages=True, until_date=until_date or 0)

    async def unban_user(self, chat_id: int | str, user_id: int | str) -> None:
        peer = await self._input_peer(chat_id)
        if peer["_"] == "inputPeerChat":
            return  # basic groups have no ban list
        await self._edit_banned(chat_id, user_id)

    async def mute_user(self, chat_id: int | str, user_id: int | str, *, until_date: int | None = None) -> None:
        await self._edit_banned(chat_id, user_id, send_messages=True, until_date=until_date or 0)

    async def kick_user(self, chat_id: int | str, user_id: int | str) -> None:
        await self.ban_user(chat_id, user_id)
        await self.unban_user(chat_id, user_id)

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        peer = await self._input_peer(chat_id)
        k = peer["_"]
        if k in ("inputPeerUser", "inputPeerSelf"):
            res = await self.call("users.getUsers", id=[self._as_input_user(peer)])
            self._cache_entities(res if isinstance(res, list) else [], [])
            u = res[0] if isinstance(res, list) and res else {}
            name = " ".join(x for x in (u.get("first_name"), u.get("last_name")) if x) or None
            return ChatRef(id=int(u.get("id", 0)), type="private", title=name)
        if k == "inputPeerChat":
            res = await self.call("messages.getChats", id=[peer["chat_id"]])
        else:
            res = await self.call("channels.getChannels", id=[self._as_input_channel(peer)])
        self._cache_entities([], res.get("chats", []))
        cid = self._marked_from_input(peer)
        ctype, title = self._chat_info.get(cid, ("group", None))
        return ChatRef(id=cid, type=ctype, title=title)

    # --------------------------------------------------------------- listening
    # ------------------------------------------------- forum topics & stories
    async def create_forum_topic(
        self,
        chat_id: int | str,
        title: str,
        *,
        icon_color: int | None = None,
        icon_emoji_id: int | None = None,
    ) -> Any:
        peer = await self._input_peer(chat_id)
        params: dict[str, Any] = {
            "peer": peer,
            "title": title,
            "random_id": struct.unpack("<q", os.urandom(8))[0],
        }
        if icon_color is not None:
            params["icon_color"] = int(icon_color)
        if icon_emoji_id is not None:
            params["icon_emoji_id"] = int(icon_emoji_id)
        res = await self.call("messages.createForumTopic", **params)
        await self._absorb(res)
        return res

    async def edit_forum_topic(
        self,
        chat_id: int | str,
        topic_id: int,
        *,
        title: str | None = None,
        closed: bool | None = None,
        hidden: bool | None = None,
    ) -> Any:
        peer = await self._input_peer(chat_id)
        params: dict[str, Any] = {"peer": peer, "topic_id": int(topic_id)}
        if title is not None:
            params["title"] = title
        if closed is not None:
            params["closed"] = bool(closed)
        if hidden is not None:
            params["hidden"] = bool(hidden)
        res = await self.call("messages.editForumTopic", **params)
        await self._absorb(res)
        return res

    async def close_forum_topic(self, chat_id: int | str, topic_id: int, *, closed: bool = True) -> Any:
        return await self.edit_forum_topic(chat_id, topic_id, closed=closed)

    async def get_forum_topics(self, chat_id: int | str, *, query: str = "", limit: int = 50) -> Any:
        peer = await self._input_peer(chat_id)
        return await self.call(
            "messages.getForumTopics",
            peer=peer,
            q=query,
            offset_date=0,
            offset_id=0,
            offset_topic=0,
            limit=int(limit),
        )

    async def send_story(
        self,
        chat_id: int | str,
        media: dict[str, Any],
        *,
        caption: str | None = None,
        privacy_rules: list[dict[str, Any]] | None = None,
        period: int | None = None,
        pinned: bool = False,
    ) -> Any:
        peer = await self._input_peer(chat_id)
        params: dict[str, Any] = {
            "peer": peer,
            "media": media,
            "privacy_rules": privacy_rules or [{"_": "inputPrivacyValueAllowAll"}],
            "random_id": struct.unpack("<q", os.urandom(8))[0],
        }
        if caption is not None:
            params["caption"] = caption
        if period is not None:
            params["period"] = int(period)
        if pinned:
            params["pinned"] = True
        res = await self.call("stories.sendStory", **params)
        await self._absorb(res)
        return res

    async def delete_stories(self, chat_id: int | str, story_ids: list[int]) -> Any:
        peer = await self._input_peer(chat_id)
        return await self.call("stories.deleteStories", peer=peer, id=[int(x) for x in story_ids])

    async def get_peer_stories(self, chat_id: int | str) -> Any:
        peer = await self._input_peer(chat_id)
        return await self.call("stories.getPeerStories", peer=peer)

    # ---------------------------------------------- inline, callbacks & dialogs
    async def answer_callback_query(
        self,
        query_id: int,
        *,
        message: str | None = None,
        alert: bool = False,
        url: str | None = None,
        cache_time: int = 0,
    ) -> bool:
        params: dict[str, Any] = {"query_id": int(query_id), "cache_time": int(cache_time)}
        if message is not None:
            params["message"] = message
        if alert:
            params["alert"] = True
        if url is not None:
            params["url"] = url
        return bool(await self.call("messages.setBotCallbackAnswer", **params))

    async def answer_callback(
        self,
        callback_query_id: str | int,
        text: str | None = None,
        *,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int | None = None,
    ) -> bool:
        """Unified alias for :meth:`answer_callback_query`."""
        return await self.answer_callback_query(
            int(callback_query_id),
            message=text,
            alert=show_alert,
            url=url,
            cache_time=0 if cache_time is None else int(cache_time),
        )

    async def answer_inline_query(
        self,
        query_id: int,
        results: list[dict[str, Any]],
        *,
        cache_time: int = 60,
        private: bool = False,
        next_offset: str | None = None,
    ) -> bool:
        params: dict[str, Any] = {
            "query_id": int(query_id),
            "results": results,
            "cache_time": int(cache_time),
        }
        if private:
            params["private"] = True
        if next_offset is not None:
            params["next_offset"] = next_offset
        return bool(await self.call("messages.setInlineBotResults", **params))

    async def get_inline_bot_results(
        self,
        bot: int | str,
        chat_id: int | str,
        query: str,
        *,
        offset: str = "",
    ) -> Any:
        bot_user = self._as_input_user(await self._input_peer(bot))
        peer = await self._input_peer(chat_id)
        return await self.call(
            "messages.getInlineBotResults",
            bot=bot_user,
            peer=peer,
            query=query,
            offset=offset,
        )

    async def schedule_message(
        self,
        chat_id: int | str,
        text: str,
        schedule_date: int,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> MessageEvent:
        peer = await self._input_peer(chat_id)
        msg_text, entities = self._text_and_entities(text, parse_mode)
        rid = struct.unpack("<q", os.urandom(8))[0]
        params: dict[str, Any] = {
            "peer": peer,
            "message": msg_text,
            "random_id": rid,
            "schedule_date": int(schedule_date),
        }
        if entities:
            params["entities"] = entities
        if reply_to is not None:
            params["reply_to"] = {"_": "inputReplyToMessage", "reply_to_msg_id": int(reply_to)}
        res = await self.call("messages.sendMessage", **params)
        await self._absorb(res)
        return MessageEvent(
            id=self._sent_message_id(res, rid) or 0,
            chat=ChatRef(id=self._marked_from_input(peer), type="unknown"),
            sender=None,
            text=msg_text,
            raw=res,
        )

    async def get_dialogs(self, *, limit: int = 50, offset_date: int = 0) -> Any:
        res = await self.call(
            "messages.getDialogs",
            offset_date=int(offset_date),
            offset_id=0,
            offset_peer={"_": "inputPeerEmpty"},
            limit=int(limit),
            hash=0,
        )
        if isinstance(res, dict):
            self._cache_entities(res.get("users", []), res.get("chats", []))
        return res

    async def push_update(self, event: UpdateEvent) -> None:
        await self._queue.put(event)

    async def listen(self) -> AsyncIterator[UpdateEvent]:
        while True:
            ev = await self._queue.get()
            if ev is None:
                break
            yield ev
