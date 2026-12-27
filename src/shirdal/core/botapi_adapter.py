from __future__ import annotations

import asyncio
import concurrent.futures
import functools
import hmac
import html
import http.client
import logging
import queue
import json
import mimetypes
import re
import ssl
import uuid
from collections.abc import Sequence
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any, AsyncIterator
from urllib.parse import unquote, urlparse

from shirdal.core.adapter import AdapterError, FloodWaitError

logger = logging.getLogger("shirdal.botapi")
_SAFE_RETRY_METHODS = frozenset({
    "getUpdates", "getMe", "getFile", "getWebhookInfo", "getMyCommands",
    "getMyName", "getMyDescription", "getMyShortDescription",
    "getMyDefaultAdministratorRights", "getMyStarBalance", "getAvailableGifts",
    "getChat", "getChatAdministrators", "getChatMemberCount", "getChatMember",
    "getUserProfilePhotos",
})
from shirdal.core.runtime import RuntimeProfile
from shirdal.core.events import (
    ChatAction,
    ChatRef,
    EventType,
    MediaRef,
    MessageEvent,
    UpdateEvent,
    UserRef,
)

try:
    import msgspec as _msgspec  # type: ignore[import-not-found]

    def _json_dumps(obj: Any) -> bytes:
        return _msgspec.json.encode(obj)

    def _json_loads(data: bytes) -> Any:
        return _msgspec.json.decode(data)
except ImportError:

    def _json_dumps(obj: Any) -> bytes:
        return json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    def _json_loads(data: bytes) -> Any:
        return json.loads(data.decode("utf-8"))

try:
    import aiohttp as _aiohttp  # type: ignore[import-not-found]
except ImportError:
    _aiohttp = None


_PARSE_MODE_MAP = {
    "html": "HTML",
    "markdown": "MarkdownV2",
    "md": "MarkdownV2",
    "markdownv2": "MarkdownV2",
}




class ButtonStyle(StrEnum):
    """Official Telegram Bot API 9.4+ button styles."""

    PRIMARY = "primary"
    SUCCESS = "success"
    DANGER = "danger"


_VALID_BUTTON_STYLES = {s.value for s in ButtonStyle}


def _normalize_button_style(style: ButtonStyle | str | None) -> str | None:
    if style is None:
        return None
    normalized = str(style).strip().lower()
    if normalized not in _VALID_BUTTON_STYLES:
        raise ValueError(
            f"Invalid button style {style!r}. Expected one of: primary, success, danger."
        )
    return normalized


def custom_emoji(emoji_id: str, fallback: str = "✨") -> str:
    """Render a Telegram Premium/Custom Emoji tag for HTML parse_mode."""
    eid = str(emoji_id).strip()
    if not eid:
        raise ValueError("emoji_id must not be empty.")
    return f'<tg-emoji emoji-id="{html.escape(eid, quote=True)}">{html.escape(fallback)}</tg-emoji>'


def custom_emoji_entity(offset: int, length: int, emoji_id: str) -> dict[str, Any]:
    """Build a raw Telegram MessageEntity dict for a custom emoji."""
    eid = str(emoji_id).strip()
    if not eid:
        raise ValueError("emoji_id must not be empty.")
    return {
        "type": "custom_emoji",
        "offset": int(offset),
        "length": int(length),
        "custom_emoji_id": eid,
    }


def date_time(unix_time: int, fallback: str = "", *, format: str | None = None) -> str:
    """Render a Telegram Bot API 9.5+ <tg-time> HTML tag for localized date/time."""
    ts = int(unix_time)
    text = html.escape(fallback) if fallback else str(ts)
    if format is not None:
        return f'<tg-time unix="{ts}" format="{html.escape(format, quote=True)}">{text}</tg-time>'
    return f'<tg-time unix="{ts}">{text}</tg-time>'


def date_time_entity(
    offset: int,
    length: int,
    unix_time: int,
    *,
    format: str | None = None,
) -> dict[str, Any]:
    """Build a raw Telegram Bot API 9.5+ MessageEntity dict for date_time."""
    ent: dict[str, Any] = {
        "type": "date_time",
        "offset": int(offset),
        "length": int(length),
        "unix_time": int(unix_time),
    }
    if format is not None:
        ent["date_time_format"] = format
    return ent


def rich_message(
    *,
    html: str | None = None,
    markdown: str | None = None,
    blocks: Sequence[dict[str, Any]] | None = None,
    media: Sequence[dict[str, Any]] | None = None,
    is_rtl: bool | None = None,
    skip_entity_detection: bool | None = None,
) -> dict[str, Any]:
    """Build a Telegram Bot API 10.1+ InputRichMessage dictionary."""
    provided = sum(x is not None for x in (html, markdown, blocks))
    if provided != 1:
        raise ValueError(
            "InputRichMessage requires exactly one of: html, markdown, or blocks."
        )
    obj: dict[str, Any] = {}
    if html is not None:
        obj["html"] = html
    elif markdown is not None:
        obj["markdown"] = markdown
    else:
        obj["blocks"] = list(blocks or [])
    if media is not None:
        obj["media"] = list(media)
    if is_rtl is not None:
        obj["is_rtl"] = bool(is_rtl)
    if skip_entity_detection is not None:
        obj["skip_entity_detection"] = bool(skip_entity_detection)
    return obj


def rich_heading(text: str, size: int = 1) -> dict[str, Any]:
    """Build an InputRichBlockSectionHeading block (size 1-6)."""
    if not 1 <= int(size) <= 6:
        raise ValueError("Heading size must be between 1 and 6.")
    return {"type": "heading", "text": text, "size": int(size)}


def rich_paragraph(text: str) -> dict[str, Any]:
    """Build an InputRichBlockParagraph block."""
    return {"type": "paragraph", "text": text}


def rich_code(text: str, *, language: str | None = None) -> dict[str, Any]:
    """Build an InputRichBlockPreformatted code block."""
    blk: dict[str, Any] = {"type": "pre", "text": text}
    if language is not None:
        blk["language"] = language
    return blk


def rich_footer(text: str) -> dict[str, Any]:
    """Build an InputRichBlockFooter block."""
    return {"type": "footer", "text": text}


def rich_divider() -> dict[str, Any]:
    """Build an InputRichBlockDivider block."""
    return {"type": "divider"}


def rich_math(expression: str) -> dict[str, Any]:
    """Build an InputRichBlockMathematicalExpression block."""
    return {"type": "mathematical_expression", "expression": expression}


def rich_thinking(text: str = "Thinking...") -> dict[str, Any]:
    """Build a draft-only InputRichBlockThinking block for sendRichMessageDraft."""
    return {"type": "thinking", "text": text}


def rich_blockquote(
    content: str | Sequence[dict[str, Any]],
    *,
    credit: str | None = None,
    expandable: bool = False,
) -> dict[str, Any]:
    """Build a blockquote or expandable_blockquote InputRichBlock."""
    if expandable:
        blk: dict[str, Any] = {
            "type": "expandable_blockquote",
            "blocks": [rich_paragraph(content)] if isinstance(content, str) else list(content),
        }
    else:
        blk = {
            "type": "blockquote",
            "blocks": [rich_paragraph(content)] if isinstance(content, str) else list(content),
        }
    if credit is not None:
        blk["credit"] = credit
    return blk


def rich_details(
    summary: str,
    blocks: Sequence[dict[str, Any]],
    *,
    is_open: bool = False,
) -> dict[str, Any]:
    """Build a collapsible InputRichBlockDetails block."""
    blk: dict[str, Any] = {
        "type": "details",
        "summary": summary,
        "blocks": list(blocks),
    }
    if is_open:
        blk["is_open"] = True
    return blk


def rich_table(
    rows: Sequence[Sequence[dict[str, Any] | str]],
    *,
    headers: Sequence[dict[str, Any] | str] | None = None,
    caption: str | None = None,
    bordered: bool = True,
    striped: bool = True,
    compact: bool = False,
) -> dict[str, Any]:
    """Build an InputRichBlockTable block."""
    cells: list[list[dict[str, Any]]] = []
    if headers is not None:
        cells.append(
            [{"text": c, "is_header": True} if isinstance(c, str) else {**c, "is_header": True} for c in headers]
        )
    for row in rows:
        cells.append(
            [{"text": c} if isinstance(c, str) else dict(c) for c in row]
        )
    blk: dict[str, Any] = {
        "type": "table",
        "cells": cells,
        "is_bordered": bordered,
        "is_striped": striped,
        "is_compact": compact,
    }
    if caption is not None:
        blk["caption"] = caption
    return blk


def rich_buttons(
    buttons: Sequence[dict[str, Any]],
    *,
    align: str | None = None,
) -> dict[str, Any]:
    """Build an InputRichBlockButtons block (1-8 RichMessageButton items)."""
    blk: dict[str, Any] = {"type": "buttons", "buttons": list(buttons)}
    if align is not None:
        blk["align"] = align
    return blk


def button(
    text: str,
    callback_data: str | None = None,
    *,
    url: str | None = None,
    style: ButtonStyle | str | None = None,
    icon_custom_emoji_id: str | None = None,
    icon: str | None = None,
    disabled: bool = False,
    web_app_url: str | None = None,
    copy_text: str | None = None,
    switch_inline_query: str | None = None,
    switch_inline_query_current_chat: str | None = None,
) -> dict[str, Any]:
    """Build an InlineKeyboardButton dictionary (supports Bot API 9.4+ colors & custom emoji)."""
    btn: dict[str, Any] = {"text": text}
    if callback_data is not None:
        btn["callback_data"] = callback_data
    if url is not None:
        btn["url"] = url
    norm_style = _normalize_button_style(style)
    if norm_style is not None:
        btn["style"] = norm_style
    emoji_id = icon_custom_emoji_id if icon_custom_emoji_id is not None else icon
    if emoji_id is not None:
        btn["icon_custom_emoji_id"] = str(emoji_id).strip()
    if disabled:
        btn["disabled"] = True
    if web_app_url is not None:
        btn["web_app"] = {"url": web_app_url}
    if copy_text is not None:
        btn["copy_text"] = {"text": copy_text}
    if switch_inline_query is not None:
        btn["switch_inline_query"] = switch_inline_query
    if switch_inline_query_current_chat is not None:
        btn["switch_inline_query_current_chat"] = switch_inline_query_current_chat
    return btn


def inline_keyboard(
    rows: Sequence[Sequence[dict[str, Any]]],
    *,
    force_reply: bool | None = None,
) -> dict[str, Any]:
    """Build an InlineKeyboardMarkup dictionary."""
    markup: dict[str, Any] = {"inline_keyboard": [list(row) for row in rows]}
    if force_reply is not None:
        markup["force_reply"] = bool(force_reply)
    return markup


def reply_button(
    text: str,
    *,
    style: ButtonStyle | str | None = None,
    icon_custom_emoji_id: str | None = None,
    icon: str | None = None,
    request_contact: bool = False,
    request_location: bool = False,
    web_app_url: str | None = None,
) -> dict[str, Any]:
    """Build a KeyboardButton dictionary (supports Bot API 9.4+ colors & custom emoji)."""
    btn: dict[str, Any] = {"text": text}
    norm_style = _normalize_button_style(style)
    if norm_style is not None:
        btn["style"] = norm_style
    emoji_id = icon_custom_emoji_id if icon_custom_emoji_id is not None else icon
    if emoji_id is not None:
        btn["icon_custom_emoji_id"] = str(emoji_id).strip()
    if request_contact:
        btn["request_contact"] = True
    if request_location:
        btn["request_location"] = True
    if web_app_url is not None:
        btn["web_app"] = {"url": web_app_url}
    return btn


def reply_keyboard(
    rows: Sequence[Sequence[dict[str, Any] | str]],
    *,
    resize_keyboard: bool = True,
    one_time_keyboard: bool = False,
    is_persistent: bool = False,
    input_field_placeholder: str | None = None,
    selective: bool = False,
    force_reply: bool | None = None,
) -> dict[str, Any]:
    """Build a ReplyKeyboardMarkup dictionary."""
    keyboard_rows: list[list[dict[str, Any]]] = []
    for row in rows:
        keyboard_rows.append(
            [{"text": cell} if isinstance(cell, str) else dict(cell) for cell in row]
        )
    markup: dict[str, Any] = {
        "keyboard": keyboard_rows,
        "resize_keyboard": resize_keyboard,
    }
    if one_time_keyboard:
        markup["one_time_keyboard"] = True
    if is_persistent:
        markup["is_persistent"] = True
    if input_field_placeholder is not None:
        markup["input_field_placeholder"] = input_field_placeholder
    if selective:
        markup["selective"] = True
    if force_reply is not None:
        markup["force_reply"] = bool(force_reply)
    return markup


class BotAPIAdapter:
    """Zero-dependency, Keep-Alive Telegram Bot API adapter for shirdal."""

    def __init__(
        self,
        bot_token: str,
        *,
        base_url: str = "https://api.telegram.org",
        poll_timeout: int = 30,
        allowed_updates: Sequence[str] | None = None,
        pool_size: int | None = None,
        fetch_me: bool = True,
        http_backend: str = "auto",
    ) -> None:
        token = bot_token.strip()
        if not token or ":" not in token:
            raise AdapterError("Invalid bot_token format. Expected '<id>:<secret>'.")

        self.bot_token = token
        parsed = urlparse(base_url.rstrip("/"))
        self._scheme = parsed.scheme or "https"
        self._host = parsed.hostname or "api.telegram.org"
        self._port = parsed.port or (443 if self._scheme == "https" else 80)
        self._base_path = f"{parsed.path}/bot{token}"
        self._file_path = f"{parsed.path}/file/bot{token}"

        self._poll_timeout = max(1, int(poll_timeout))
        self._allowed_updates = list(
            allowed_updates
            or (
                "message",
                "edited_message",
                "channel_post",
                "edited_channel_post",
                "callback_query",
                "inline_query",
                "pre_checkout_query",
                "shipping_query",
                "chat_join_request",
                "message_reaction",
                "message_reaction_count",
                "my_chat_member",
                "chat_member",
                "chat_boost",
                "removed_chat_boost",
                "business_connection",
                "business_message",
                "edited_business_message",
                "deleted_business_messages",
                "purchased_paid_media",
                "guest_message",
                "managed_bot",
                "widget_query",
                "shared_widget_query",
                "stopped_message_generation",
            )
        )
        auto_prof = RuntimeProfile.auto()
        self._pool_size = max(1, int(pool_size if pool_size is not None else auto_prof.http_pool_size))
        self._ssl_ctx = ssl.create_default_context() if self._scheme == "https" else None
        if http_backend not in ("auto", "aiohttp", "stdlib"):
            raise ValueError("http_backend must be 'auto', 'aiohttp', or 'stdlib'")
        self._use_aiohttp = (
            (_aiohttp is not None) if http_backend == "auto" else (http_backend == "aiohttp" and _aiohttp is not None)
        )
        self._aiohttp_session: Any = None
        self._aiohttp_lock: asyncio.Lock | None = None
        self._executor = concurrent.futures.ThreadPoolExecutor(
            max_workers=max(self._pool_size, 4),
            thread_name_prefix="shirdal-http",
        )
        self._executor_shutdown = False

        self._conn_pool: queue.LifoQueue[http.client.HTTPConnection] = queue.LifoQueue(
            maxsize=self._pool_size
        )
        self._poll_conn: http.client.HTTPConnection | None = None

        self._queue: asyncio.Queue[UpdateEvent | None] = asyncio.Queue(maxsize=auto_prof.webhook_queue_size)
        self._poller_task: asyncio.Task[Any] | None = None
        self._connected = False
        self._offset = 0
        self._fetch_me = fetch_me
        self.bot_id: int | None = None
        self.bot_username: str | None = None
        self.bot_full_info: dict[str, Any] | None = None

    @property
    def is_connected(self) -> bool:
        return self._connected

    def _new_connection(self, timeout: float) -> http.client.HTTPConnection:
        if self._scheme == "https":
            return http.client.HTTPSConnection(
                self._host,
                self._port,
                timeout=timeout,
                context=self._ssl_ctx,
            )
        return http.client.HTTPConnection(self._host, self._port, timeout=timeout)

    def _scrub_token(self, text: str) -> str:
        if self.bot_token and self.bot_token in text:
            return text.replace(self.bot_token, "<REDACTED>")
        return text

    @staticmethod
    def _escape_disposition_value(value: str) -> str:
        return value.replace("\r", "").replace("\n", "").replace("\\", "\\\\").replace('"', '\\"')

    def _parse_response(self, method: str, status: int, data: Any) -> Any:
        if not isinstance(data, dict):
            raise AdapterError(
                f"Telegram Bot API returned unexpected payload ({method}): {type(data).__name__}",
                error_code=status or None,
            )
        if not data.get("ok", False):
            params = data.get("parameters") or {}
            retry_after = params.get("retry_after")
            raw_desc = data.get("description")
            desc = self._scrub_token(str(raw_desc)) if raw_desc is not None else None
            if status == 429 or retry_after is not None:
                raise FloodWaitError(float(retry_after or 1), desc)
            err_code = int(data.get("error_code") or status or 0) or None
            raise AdapterError(
                f"Telegram Bot API error ({method}): {desc if desc is not None else status}",
                error_code=err_code,
            )
        return data.get("result")

    def _request_sync(
        self,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        files: dict[str, tuple[str, bytes | Path, str]] | None = None,
        timeout: float = 30.0,
        dedicated_conn: http.client.HTTPConnection | None = None,
    ) -> Any:
        path = f"{self._base_path}/{method}"
        headers: dict[str, str] = {"Connection": "keep-alive"}
        body: bytes

        boundary = f"----ShirdalBoundary{uuid.uuid4().hex}" if files else ""
        if files:
            headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
            body = b""
        else:
            headers["Content-Type"] = "application/json"
            body = _json_dumps(payload or {})

        conn = dedicated_conn
        borrowed = False
        is_poll_conn = dedicated_conn is not None and dedicated_conn is self._poll_conn
        if conn is None:
            try:
                conn = self._conn_pool.get_nowait()
                conn.timeout = timeout
                if getattr(conn, "sock", None) is not None:
                    conn.sock.settimeout(timeout)
            except queue.Empty:
                conn = self._new_connection(timeout)
            borrowed = True

        can_retry = method in _SAFE_RETRY_METHODS or method.startswith("get")
        max_attempts = 2 if can_retry else 1
        conn_ok = False
        try:
            for attempt in range(max_attempts):
                try:
                    if files:
                        self._send_multipart_streaming(
                            conn, path, boundary, payload or {}, files, headers
                        )
                    else:
                        conn.request("POST", path, body=body, headers=headers)
                    resp = conn.getresponse()
                    raw = resp.read()
                    status = resp.status
                    resp_conn_hdr = ""
                    if hasattr(resp, "getheader"):
                        resp_conn_hdr = (resp.getheader("Connection") or "").lower()
                    conn_ok = (not getattr(resp, "will_close", False)) and (resp_conn_hdr != "close")
                    break
                except AttributeError:
                    if self._connected:
                        raise
                    raise AdapterError(
                        f"Bot API request cancelled ({method}): connection closed"
                    ) from None
                except (http.client.HTTPException, OSError):
                    conn.close()
                    if attempt + 1 >= max_attempts:
                        raise
                    conn = self._new_connection(timeout)
                    if is_poll_conn:
                        self._poll_conn = conn
            try:
                data = _json_loads(raw)
            except ValueError as exc:
                conn_ok = False
                if status == 429:
                    raise FloodWaitError(1.0, f"Telegram Bot API rate limit ({method})") from None
                raise AdapterError(
                    f"Bot API request failed ({method}): {self._scrub_token(str(exc))}"
                ) from None
        except (http.client.HTTPException, OSError, ValueError) as exc:
            conn_ok = False
            raise AdapterError(
                f"Bot API request failed ({method}): {self._scrub_token(str(exc))}"
            ) from None
        finally:
            if borrowed:
                if conn_ok:
                    try:
                        self._conn_pool.put_nowait(conn)
                    except queue.Full:
                        conn.close()
                else:
                    conn.close()
            elif not conn_ok:
                conn.close()
                if is_poll_conn and self._poll_conn is conn:
                    self._poll_conn = None

        return self._parse_response(method, status, data)

    @staticmethod
    def _encode_multipart(
        boundary: str,
        fields: dict[str, Any],
        files: dict[str, tuple[str, bytes | Path, str]],
    ) -> bytes:
        chunks: list[bytes] = []
        b = boundary.encode("ascii")
        for key, value in fields.items():
            if value is None:
                continue
            if isinstance(value, bool):
                val_str = "true" if value else "false"
            elif isinstance(value, (dict, list)):
                val_str = _json_dumps(value).decode("utf-8")
            else:
                val_str = str(value)
            chunks.append(
                b"--"
                + b
                + b'\r\nContent-Disposition: form-data; name="'
                + BotAPIAdapter._escape_disposition_value(key).encode("utf-8")
                + b'"\r\n\r\n'
                + val_str.encode("utf-8")
                + b"\r\n"
            )
        for field_name, (filename, content, mime) in files.items():
            raw_content = content.read_bytes() if isinstance(content, Path) else content
            safe_mime = mime.replace("\r", "").replace("\n", "")
            chunks.append(
                b"--"
                + b
                + b'\r\nContent-Disposition: form-data; name="'
                + BotAPIAdapter._escape_disposition_value(field_name).encode("utf-8")
                + b'"; filename="'
                + BotAPIAdapter._escape_disposition_value(filename).encode("utf-8")
                + b'"\r\nContent-Type: '
                + safe_mime.encode("latin-1", errors="replace")
                + b"\r\n\r\n"
                + raw_content
                + b"\r\n"
            )
        chunks.append(b"--" + b + b"--\r\n")
        return b"".join(chunks)

    @staticmethod
    def _send_multipart_streaming(
        conn: http.client.HTTPConnection,
        path: str,
        boundary: str,
        fields: dict[str, Any],
        files: dict[str, tuple[str, bytes | Path, str]],
        headers: dict[str, str],
        chunk_size: int = 65536,
    ) -> None:
        """Stream multipart/form-data in fixed chunks without concatenating large files in RAM."""
        b = boundary.encode("ascii")
        prefix_parts: list[bytes] = []
        for key, value in fields.items():
            if value is None:
                continue
            if isinstance(value, bool):
                val_str = "true" if value else "false"
            elif isinstance(value, (dict, list)):
                val_str = _json_dumps(value).decode("utf-8")
            else:
                val_str = str(value)
            prefix_parts.append(
                b"--"
                + b
                + b'\r\nContent-Disposition: form-data; name="'
                + BotAPIAdapter._escape_disposition_value(key).encode("utf-8")
                + b'"\r\n\r\n'
                + val_str.encode("utf-8")
                + b"\r\n"
            )

        file_segments: list[tuple[bytes, bytes | Path, bytes]] = []
        total_len = sum(len(p) for p in prefix_parts)
        for field_name, (filename, content, mime) in files.items():
            safe_field = BotAPIAdapter._escape_disposition_value(field_name)
            safe_name = BotAPIAdapter._escape_disposition_value(filename)
            safe_mime = mime.replace("\r", "").replace("\n", "")
            head = (
                b"--"
                + b
                + b'\r\nContent-Disposition: form-data; name="'
                + safe_field.encode("utf-8")
                + b'"; filename="'
                + safe_name.encode("utf-8")
                + b'"\r\nContent-Type: '
                + safe_mime.encode("latin-1", "replace")
                + b"\r\n\r\n"
            )
            tail = b"\r\n"
            content_len = content.stat().st_size if isinstance(content, Path) else len(content)
            file_segments.append((head, content, tail))
            total_len += len(head) + content_len + len(tail)

        closing = b"--" + b + b"--\r\n"
        total_len += len(closing)

        conn.putrequest("POST", path)
        for hk, hv in headers.items():
            conn.putheader(hk, hv)
        conn.putheader("Content-Length", str(total_len))
        conn.endheaders()

        for p in prefix_parts:
            conn.send(p)
        for head, content, tail in file_segments:
            conn.send(head)
            if isinstance(content, Path):
                with content.open("rb") as fh:
                    while True:
                        chunk = fh.read(chunk_size)
                        if not chunk:
                            break
                        conn.send(chunk)
            else:
                mv = memoryview(content)
                for off in range(0, len(content), chunk_size):
                    conn.send(mv[off : off + chunk_size])
            conn.send(tail)
        conn.send(closing)

    async def call(
        self,
        method: str,
        payload: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        """Public Bot API method call (accepts a payload dict or keyword arguments)."""
        data = dict(payload) if payload is not None else {}
        if kwargs:
            data.update(kwargs)
        return await self._call(method, data or None)

    async def _get_aiohttp_session(self) -> Any:
        if self._aiohttp_lock is None:
            self._aiohttp_lock = asyncio.Lock()
        async with self._aiohttp_lock:
            if self._aiohttp_session is None or self._aiohttp_session.closed:
                connector = _aiohttp.TCPConnector(
                    limit=max(self._pool_size * 4, 32),
                    ttl_dns_cache=300,
                    ssl=self._ssl_ctx if self._ssl_ctx is not None else False,
                )
                self._aiohttp_session = _aiohttp.ClientSession(
                    connector=connector,
                    json_serialize=lambda obj: _json_dumps(obj).decode("utf-8"),
                )
            return self._aiohttp_session

    async def _request_aiohttp(
        self,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        files: dict[str, tuple[str, bytes | Path, str]] | None = None,
        timeout: float = 30.0,
    ) -> Any:
        session = await self._get_aiohttp_session()
        url = f"{self._scheme}://{self._host}:{self._port}{self._base_path}/{method}"
        req_timeout = _aiohttp.ClientTimeout(total=timeout)
        try:
            if files:
                form = _aiohttp.FormData()
                for key, value in (payload or {}).items():
                    if value is None:
                        continue
                    if isinstance(value, bool):
                        val_str = "true" if value else "false"
                    elif isinstance(value, (dict, list)):
                        val_str = _json_dumps(value).decode("utf-8")
                    else:
                        val_str = str(value)
                    form.add_field(key, val_str)
                opened_handles: list[Any] = []
                try:
                    for field_name, (filename, content, mime) in files.items():
                        if isinstance(content, Path):
                            fh = content.open("rb")
                            opened_handles.append(fh)
                            form.add_field(field_name, fh, filename=filename, content_type=mime)
                        else:
                            form.add_field(field_name, content, filename=filename, content_type=mime)
                    async with session.post(url, data=form, timeout=req_timeout) as resp:
                        status = resp.status
                        raw = await resp.read()
                finally:
                    for fh in opened_handles:
                        try:
                            fh.close()
                        except OSError:
                            pass
            else:
                body = _json_dumps(payload or {})
                async with session.post(
                    url,
                    data=body,
                    headers={"Content-Type": "application/json"},
                    timeout=req_timeout,
                ) as resp:
                    status = resp.status
                    raw = await resp.read()
            try:
                data = _json_loads(raw)
            except ValueError as exc:
                if status == 429:
                    raise FloodWaitError(1.0, f"Telegram Bot API rate limit ({method})") from None
                raise AdapterError(
                    f"Bot API request failed ({method}): {self._scrub_token(str(exc))}"
                ) from None
        except FloodWaitError:
            raise
        except Exception as exc:
            raise AdapterError(
                f"Bot API request failed ({method}): {self._scrub_token(str(exc))}"
            ) from None

        return self._parse_response(method, status, data)

    async def _call(
        self,
        method: str,
        payload: dict[str, Any] | None = None,
        *,
        files: dict[str, tuple[str, bytes | Path, str]] | None = None,
        timeout: float = 30.0,
    ) -> Any:
        if not isinstance(method, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", method):
            raise AdapterError(f"Invalid Bot API method name: {method!r}")
        if self._use_aiohttp:
            return await self._request_aiohttp(method, payload, files=files, timeout=timeout)
        loop = asyncio.get_running_loop()
        fn = functools.partial(
            self._request_sync,
            method,
            payload,
            files=files,
            timeout=timeout,
        )
        return await loop.run_in_executor(self._executor, fn)

    async def __aenter__(self) -> BotAPIAdapter:
        await self.connect()
        return self

    async def __aexit__(self, *_: Any) -> None:
        await self.disconnect()

    def _signal_shutdown(self) -> None:
        try:
            self._queue.put_nowait(None)
        except asyncio.QueueFull:
            try:
                _ = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
            try:
                self._queue.put_nowait(None)
            except asyncio.QueueFull:
                pass

    def _drain_shutdown_sentinels(self) -> None:
        kept: list[UpdateEvent] = []
        while True:
            try:
                item = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            if item is not None:
                kept.append(item)
        for item in kept:
            try:
                self._queue.put_nowait(item)
            except asyncio.QueueFull:
                break

    async def connect(self) -> None:
        if self._connected:
            return
        if self._executor_shutdown:
            self._executor = concurrent.futures.ThreadPoolExecutor(
                max_workers=max(self._pool_size, 4),
                thread_name_prefix="shirdal-http",
            )
            self._executor_shutdown = False
        self._drain_shutdown_sentinels()
        if self._fetch_me:
            try:
                await self.get_me()
            except Exception:
                await self.disconnect()
                raise
        self._connected = True
        self._poll_conn = self._new_connection(float(self._poll_timeout + 10))
        self._poller_task = asyncio.create_task(self._poll_loop())

    async def disconnect(self) -> None:
        self._connected = False
        if self._poller_task is not None:
            self._poller_task.cancel()
        if self._poll_conn is not None:
            try:
                self._poll_conn.close()
            except Exception:
                pass
            self._poll_conn = None
        if self._poller_task is not None:
            try:
                await asyncio.wait_for(self._poller_task, timeout=1.0)
            except (asyncio.CancelledError, TimeoutError):
                pass
            self._poller_task = None

        while True:
            try:
                self._conn_pool.get_nowait().close()
            except queue.Empty:
                break

        if self._aiohttp_session is not None and not self._aiohttp_session.closed:
            await self._aiohttp_session.close()
            self._aiohttp_session = None

        if getattr(self, "_executor", None) is not None and not self._executor_shutdown:
            self._executor.shutdown(wait=False)
            self._executor_shutdown = True

        self._signal_shutdown()

    async def _poll_loop(self) -> None:
        backoff = 1.0
        loop = asyncio.get_running_loop()
        while self._connected:
            try:
                if self._poll_conn is None and self._connected:
                    self._poll_conn = self._new_connection(float(self._poll_timeout + 10))
                fn = functools.partial(
                    self._request_sync,
                    "getUpdates",
                    {
                        "offset": self._offset,
                        "timeout": self._poll_timeout,
                        "allowed_updates": self._allowed_updates,
                    },
                    timeout=float(self._poll_timeout + 10),
                    dedicated_conn=self._poll_conn,
                )
                updates = await loop.run_in_executor(self._executor, fn)
                backoff = 1.0
                if isinstance(updates, list):
                    for upd in updates:
                        upd_id = int(upd.get("update_id", 0)) if isinstance(upd, dict) else 0
                        event = self._normalize_update(upd)
                        if event is not None:
                            await self._queue.put(event)
                        if upd_id >= self._offset:
                            self._offset = upd_id + 1
            except FloodWaitError as exc:
                await asyncio.sleep(exc.seconds)
            except asyncio.CancelledError:
                raise
            except AdapterError as exc:
                if exc.error_code in (401, 409):
                    logger.error(
                        "Fatal Bot API polling error (%s): %s. Stopping polling.",
                        exc.error_code,
                        exc,
                    )
                    self._connected = False
                    self._signal_shutdown()
                    break
                logger.warning("Bot API polling error: %s (retrying in %.1fs)", exc, backoff)
                await asyncio.sleep(backoff)
                backoff = min(30.0, backoff * 2.0)
            except Exception as exc:
                logger.warning("Unexpected polling error: %s (retrying in %.1fs)", exc, backoff)
                await asyncio.sleep(backoff)
                backoff = min(30.0, backoff * 2.0)

    def _normalize_update(self, upd: dict[str, Any]) -> UpdateEvent | None:
        if not isinstance(upd, dict):
            return None
        for msg_key, ev_type in (
            ("message", EventType.NEW_MESSAGE),
            ("guest_message", EventType.NEW_MESSAGE),
            ("edited_message", EventType.EDIT_MESSAGE),
            ("channel_post", EventType.NEW_MESSAGE),
            ("edited_channel_post", EventType.EDIT_MESSAGE),
            ("business_message", EventType.NEW_MESSAGE),
            ("edited_business_message", EventType.EDIT_MESSAGE),
        ):
            if msg_key in upd:
                sub = upd[msg_key]
                if not isinstance(sub, dict):
                    return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
                return UpdateEvent(
                    type=ev_type,
                    message=self._normalize_message(sub),
                    raw=upd,
                )
        if "deleted_business_messages" in upd:
            dbm = upd["deleted_business_messages"]
            if not isinstance(dbm, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            chat_raw = dbm.get("chat") if isinstance(dbm.get("chat"), dict) else {}
            msg_ids = dbm.get("message_ids") if isinstance(dbm.get("message_ids"), list) else []
            msg = MessageEvent(
                id=0,
                chat=ChatRef(
                    id=int(chat_raw.get("id", 0)),
                    type=str(chat_raw.get("type", "private")),
                    title=chat_raw.get("title") or chat_raw.get("username"),
                ),
                sender=None,
                deleted_ids=[int(x) for x in msg_ids],
                raw=dbm,
            )
            return UpdateEvent(type=EventType.DELETE_MESSAGE, message=msg, raw=upd)
        if "widget_query" in upd or "shared_widget_query" in upd:
            wq = upd.get("widget_query") if isinstance(upd.get("widget_query"), dict) else upd.get("shared_widget_query")
            if not isinstance(wq, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            msg_raw = wq.get("message")
            from_raw = wq.get("from") if isinstance(wq.get("from"), dict) else {}
            uid = int(from_raw.get("id", 0))
            if isinstance(msg_raw, dict) and msg_raw:
                msg = self._normalize_message(msg_raw)
                if uid:
                    msg.sender = UserRef(
                        id=uid,
                        username=from_raw.get("username"),
                        first_name=from_raw.get("first_name"),
                        is_self=self.bot_id is not None and uid == self.bot_id,
                    )
                msg.callback_id = str(wq.get("id", ""))
                msg.callback_data = wq.get("data")
                msg.raw = wq
            else:
                chat_raw = wq.get("chat")
                if isinstance(chat_raw, dict) and chat_raw:
                    chat = ChatRef(
                        id=int(chat_raw.get("id", uid)),
                        type=str(chat_raw.get("type", "private")),
                        title=chat_raw.get("title") or chat_raw.get("username"),
                    )
                else:
                    chat = ChatRef(id=uid, type="private")
                msg = MessageEvent(
                    id=int(wq.get("message_id", 0)),
                    chat=chat,
                    sender=UserRef(
                        id=uid,
                        username=from_raw.get("username"),
                        first_name=from_raw.get("first_name"),
                        is_self=self.bot_id is not None and uid == self.bot_id,
                    ) if uid else None,
                    callback_id=str(wq.get("id", "")),
                    callback_data=wq.get("data"),
                    raw=wq,
                )
            return UpdateEvent(type=EventType.CALLBACK_QUERY, message=msg, raw=upd)
        if "stopped_message_generation" in upd:
            smg = upd["stopped_message_generation"]
            if not isinstance(smg, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            chat_raw = smg.get("chat") if isinstance(smg.get("chat"), dict) else {}
            msg = MessageEvent(
                id=int(smg.get("message_id", 0)),
                chat=ChatRef(id=int(chat_raw.get("id", 0)), type=str(chat_raw.get("type", "private"))),
                sender=None,
                raw=smg,
            )
            return UpdateEvent(type=EventType.RAW, message=msg, raw=upd)
        if "managed_bot" in upd or "business_connection" in upd or "purchased_paid_media" in upd:
            return UpdateEvent(type=EventType.RAW, raw=upd)
        if "message_reaction_count" in upd:
            mrc = upd["message_reaction_count"]
            if not isinstance(mrc, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            chat_raw = mrc.get("chat") if isinstance(mrc.get("chat"), dict) else {}
            msg = MessageEvent(
                id=int(mrc.get("message_id", 0)),
                chat=ChatRef(id=int(chat_raw.get("id", 0)), type=str(chat_raw.get("type", "private"))),
                sender=None,
                raw=mrc,
            )
            return UpdateEvent(type=EventType.MESSAGE_REACTION, message=msg, raw=upd)
        if "chat_boost" in upd or "removed_chat_boost" in upd:
            cb = upd.get("chat_boost") if isinstance(upd.get("chat_boost"), dict) else upd.get("removed_chat_boost")
            if not isinstance(cb, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            chat_raw = cb.get("chat") if isinstance(cb.get("chat"), dict) else {}
            msg = MessageEvent(
                id=0,
                chat=ChatRef(id=int(chat_raw.get("id", 0)), type=str(chat_raw.get("type", "supergroup"))),
                sender=None,
                raw=cb,
            )
            return UpdateEvent(type=EventType.CHAT_MEMBER, message=msg, raw=upd)
        if "callback_query" in upd:
            cb = upd["callback_query"]
            if not isinstance(cb, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            msg_raw = cb.get("message") if isinstance(cb.get("message"), dict) else {}
            from_raw = cb.get("from") if isinstance(cb.get("from"), dict) else None
            msg = self._normalize_message(msg_raw) if msg_raw else MessageEvent(
                id=0,
                chat=ChatRef(id=int((from_raw or {}).get("id", 0)), type="private"),
                sender=None,
            )
            if from_raw is not None:
                uid = int(from_raw.get("id", 0))
                msg.sender = UserRef(
                    id=uid,
                    username=from_raw.get("username"),
                    first_name=from_raw.get("first_name"),
                    is_self=self.bot_id is not None and uid == self.bot_id,
                )
            msg.callback_id = str(cb.get("id", ""))
            msg.callback_data = cb.get("data")
            msg.inline_message_id = cb.get("inline_message_id")
            if msg.callback_data is not None:
                msg.text = msg.callback_data
            msg.raw = cb
            return UpdateEvent(type=EventType.CALLBACK_QUERY, message=msg, raw=upd)
        if "inline_query" in upd:
            iq = upd["inline_query"]
            if not isinstance(iq, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            from_raw = iq.get("from") if isinstance(iq.get("from"), dict) else {}
            uid = int(from_raw.get("id", 0))
            sender = UserRef(
                id=uid,
                username=from_raw.get("username"),
                first_name=from_raw.get("first_name"),
                is_self=self.bot_id is not None and uid == self.bot_id,
            )
            qtext = str(iq.get("query") or "")
            msg = MessageEvent(
                id=0,
                chat=ChatRef(id=uid, type="private"),
                sender=sender,
                text=qtext,
                inline_query_id=str(iq.get("id", "")),
                inline_query=qtext,
                raw=iq,
            )
            return UpdateEvent(type=EventType.INLINE_QUERY, message=msg, raw=upd)
        if "pre_checkout_query" in upd:
            pcq = upd["pre_checkout_query"]
            if not isinstance(pcq, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            from_raw = pcq.get("from") if isinstance(pcq.get("from"), dict) else {}
            uid = int(from_raw.get("id", 0))
            sender = UserRef(
                id=uid,
                username=from_raw.get("username"),
                first_name=from_raw.get("first_name"),
                is_self=self.bot_id is not None and uid == self.bot_id,
            )
            msg = MessageEvent(
                id=0,
                chat=ChatRef(id=uid, type="private"),
                sender=sender,
                text=str(pcq.get("invoice_payload") or ""),
                raw=pcq,
            )
            return UpdateEvent(type=EventType.PRE_CHECKOUT_QUERY, message=msg, raw=upd)
        if "shipping_query" in upd:
            sq = upd["shipping_query"]
            if not isinstance(sq, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            from_raw = sq.get("from") if isinstance(sq.get("from"), dict) else {}
            uid = int(from_raw.get("id", 0))
            sender = UserRef(
                id=uid,
                username=from_raw.get("username"),
                first_name=from_raw.get("first_name"),
                is_self=self.bot_id is not None and uid == self.bot_id,
            )
            msg = MessageEvent(
                id=0,
                chat=ChatRef(id=uid, type="private"),
                sender=sender,
                text=str(sq.get("invoice_payload") or ""),
                raw=sq,
            )
            return UpdateEvent(type=EventType.SHIPPING_QUERY, message=msg, raw=upd)
        if "chat_join_request" in upd:
            cjr = upd["chat_join_request"]
            if not isinstance(cjr, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            chat_raw = cjr.get("chat") if isinstance(cjr.get("chat"), dict) else {}
            from_raw = cjr.get("from") if isinstance(cjr.get("from"), dict) else {}
            uid = int(from_raw.get("id", 0))
            sender = UserRef(
                id=uid,
                username=from_raw.get("username"),
                first_name=from_raw.get("first_name"),
                is_self=self.bot_id is not None and uid == self.bot_id,
            )
            msg = MessageEvent(
                id=0,
                chat=ChatRef(
                    id=int(chat_raw.get("id", 0)),
                    type=str(chat_raw.get("type", "supergroup")),
                    title=chat_raw.get("title") or chat_raw.get("username"),
                ),
                sender=sender,
                text=str(cjr.get("bio") or ""),
                raw=cjr,
            )
            return UpdateEvent(type=EventType.CHAT_JOIN_REQUEST, message=msg, raw=upd)
        if "message_reaction" in upd:
            mr = upd["message_reaction"]
            if not isinstance(mr, dict):
                return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
            chat_raw = mr.get("chat") if isinstance(mr.get("chat"), dict) else {}
            user_raw = mr.get("user") if isinstance(mr.get("user"), dict) else {}
            actor_chat = mr.get("actor_chat") if isinstance(mr.get("actor_chat"), dict) else {}
            if user_raw:
                uid = int(user_raw.get("id", 0))
                sender = UserRef(
                    id=uid,
                    username=user_raw.get("username"),
                    first_name=user_raw.get("first_name"),
                    is_self=self.bot_id is not None and uid == self.bot_id,
                )
            elif actor_chat:
                cid = int(actor_chat.get("id", 0))
                sender = UserRef(
                    id=cid,
                    username=actor_chat.get("username"),
                    first_name=actor_chat.get("title") or actor_chat.get("username"),
                    is_self=self.bot_id is not None and cid == self.bot_id,
                )
            else:
                sender = None
            msg = MessageEvent(
                id=int(mr.get("message_id", 0)),
                chat=ChatRef(
                    id=int(chat_raw.get("id", 0)),
                    type=str(chat_raw.get("type", "private")),
                    title=chat_raw.get("title") or chat_raw.get("username"),
                ),
                sender=sender,
                raw=mr,
            )
            return UpdateEvent(type=EventType.MESSAGE_REACTION, message=msg, raw=upd)
        for member_key in ("my_chat_member", "chat_member"):
            if member_key in upd:
                cm = upd[member_key]
                if not isinstance(cm, dict):
                    return UpdateEvent(type=EventType.RAW, message=None, raw=upd)
                chat_raw = cm.get("chat") if isinstance(cm.get("chat"), dict) else {}
                from_raw = cm.get("from") if isinstance(cm.get("from"), dict) else {}
                uid = int(from_raw.get("id", 0))
                sender = (
                    UserRef(
                        id=uid,
                        username=from_raw.get("username"),
                        first_name=from_raw.get("first_name"),
                        is_self=self.bot_id is not None and uid == self.bot_id,
                    )
                    if from_raw
                    else None
                )
                msg = MessageEvent(
                    id=0,
                    chat=ChatRef(
                        id=int(chat_raw.get("id", 0)),
                        type=str(chat_raw.get("type", "private")),
                        title=chat_raw.get("title") or chat_raw.get("username"),
                    ),
                    sender=sender,
                    raw=cm,
                )
                return UpdateEvent(type=EventType.CHAT_MEMBER, message=msg, raw=upd)
        return UpdateEvent(type=EventType.RAW, message=None, raw=upd)

    def _normalize_message(self, msg: dict[str, Any]) -> MessageEvent:
        chat_raw = msg.get("chat") or {}
        chat = ChatRef(
            id=int(chat_raw.get("id", 0)),
            type=str(chat_raw.get("type", "private")),
            title=chat_raw.get("title") or chat_raw.get("username"),
        )
        from_raw = msg.get("from")
        sender: UserRef | None = None
        if isinstance(from_raw, dict):
            uid = int(from_raw.get("id", 0))
            sender = UserRef(
                id=uid,
                username=from_raw.get("username"),
                first_name=from_raw.get("first_name"),
                is_self=self.bot_id is not None and uid == self.bot_id,
            )

        media = self._extract_media(msg)
        reply_raw = msg.get("reply_to_message")
        reply_to_id = int(reply_raw["message_id"]) if isinstance(reply_raw, dict) and "message_id" in reply_raw else None
        ts = msg.get("date")
        dt = datetime.fromtimestamp(int(ts), tz=timezone.utc) if ts is not None else datetime.now(timezone.utc)

        thread_raw = msg.get("message_thread_id")
        message_thread_id = int(thread_raw) if thread_raw is not None else None
        return MessageEvent(
            id=int(msg.get("message_id", 0)),
            chat=chat,
            sender=sender,
            text=msg.get("text") or msg.get("caption") or "",
            media=media,
            reply_to_id=reply_to_id,
            message_thread_id=message_thread_id,
            is_outgoing=sender.is_self if sender is not None else False,
            date=dt,
            raw=msg,
        )

    @staticmethod
    def _extract_media(msg: dict[str, Any]) -> MediaRef | None:
        if "photo" in msg and msg["photo"]:
            largest = msg["photo"][-1]
            return MediaRef(
                media_type="photo",
                file_id=largest.get("file_id"),
                file_size=largest.get("file_size"),
            )
        for key in ("video", "video_note", "document", "voice", "audio", "sticker", "animation"):
            item = msg.get(key)
            if isinstance(item, dict):
                return MediaRef(
                    media_type="video" if key == "animation" else key,
                    file_id=item.get("file_id"),
                    mime_type=item.get("mime_type"),
                    file_name=item.get("file_name"),
                    file_size=item.get("file_size"),
                )
        return None

    @staticmethod
    def _map_parse_mode(parse_mode: str | None) -> str | None:
        if not parse_mode:
            return None
        return _PARSE_MODE_MAP.get(parse_mode.lower(), parse_mode)

    async def invoke(self, method: str, **params: Any) -> Any:
        return await self._call(method, params)

    async def listen(self) -> AsyncIterator[UpdateEvent]:
        while True:
            event = await self._queue.get()
            if event is None:
                break
            yield event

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
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            **kwargs,
        }
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if disable_preview:
            payload["link_preview_options"] = {"is_disabled": True}
        if silent:
            payload["disable_notification"] = True
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        res = await self._call("sendMessage", payload)
        return self._normalize_message(res)

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str = "",
        *,
        parse_mode: str | None = "html",
        disable_preview: bool = False,
        reply_markup: dict[str, Any] | None = None,
        rich_message: dict[str, Any] | None = None,
        inline_message_id: str | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        payload: dict[str, Any] = (
            {"inline_message_id": inline_message_id, **kwargs}
            if inline_message_id
            else {"chat_id": chat_id, "message_id": message_id, **kwargs}
        )
        if rich_message is not None:
            payload["rich_message"] = rich_message
        else:
            payload["text"] = text
            pm = self._map_parse_mode(parse_mode)
            if pm:
                payload["parse_mode"] = pm
        if disable_preview:
            payload["link_preview_options"] = {"is_disabled": True}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        try:
            res = await self._call("editMessageText", payload)
        except AdapterError as exc:
            if "message is not modified" in str(exc).lower():
                res = True
            else:
                raise
        if isinstance(res, dict):
            return self._normalize_message(res)
        return MessageEvent(
            id=int(message_id),
            chat=ChatRef(id=int(chat_id) if str(chat_id).lstrip("-").isdigit() else 0, type="private"),
            sender=None,
            text=text,
            inline_message_id=inline_message_id,
        )

    async def answer_inline_query(
        self,
        inline_query_id: str,
        results: list[dict[str, Any]],
        *,
        cache_time: int = 0,
        is_personal: bool = True,
        next_offset: str = "",
    ) -> bool:
        payload: dict[str, Any] = {
            "inline_query_id": inline_query_id,
            "results": results,
            "cache_time": int(cache_time),
            "is_personal": bool(is_personal),
        }
        if next_offset:
            payload["next_offset"] = next_offset
        return bool(await self._call("answerInlineQuery", payload))

    async def delete_messages(
        self,
        chat_id: int | str,
        message_ids: list[int],
        *,
        revoke: bool = True,
    ) -> int:
        if not message_ids:
            return 0
        try:
            await self._call("deleteMessages", {"chat_id": chat_id, "message_ids": message_ids})
            return len(message_ids)
        except FloodWaitError:
            raise
        except AdapterError as exc:
            if exc.error_code not in (400, 404, None):
                raise
            deleted = 0
            for mid in message_ids:
                await self._call("deleteMessage", {"chat_id": chat_id, "message_id": mid})
                deleted += 1
            return deleted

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
        duration: int | None = None,
        width: int | None = None,
        height: int | None = None,
        supports_streaming: bool | None = None,
        title: str | None = None,
        performer: str | None = None,
        reply_markup: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        del progress
        payload: dict[str, Any] = {"chat_id": chat_id, **kwargs}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if caption is not None:
            payload["caption"] = caption
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if duration is not None:
            payload["duration"] = duration
        if width is not None:
            payload["width"] = width
        if height is not None:
            payload["height"] = height
        if supports_streaming is not None:
            payload["supports_streaming"] = supports_streaming
        if title is not None:
            payload["title"] = title
        if performer is not None:
            payload["performer"] = performer

        files: dict[str, tuple[str, bytes | Path, str]] = {}
        if thumbnail is not None:
            if isinstance(thumbnail, bytes):
                files["thumbnail"] = ("thumbnail.jpg", thumbnail, "image/jpeg")
            else:
                tp = Path(str(thumbnail))
                if tp.exists() and tp.is_file():
                    tmime = mimetypes.guess_type(tp.name)[0] or "image/jpeg"
                    files["thumbnail"] = (tp.name, tp, tmime)
                else:
                    payload["thumbnail"] = str(thumbnail)

        type_map = {
            "photo": ("sendPhoto", "photo"),
            "video": ("sendVideo", "video"),
            "audio": ("sendAudio", "audio"),
            "document": ("sendDocument", "document"),
            "voice": ("sendVoice", "voice"),
            "video_note": ("sendVideoNote", "video_note"),
            "animation": ("sendAnimation", "animation"),
            "sticker": ("sendSticker", "sticker"),
        }

        if isinstance(media, bytes):
            method, field = type_map.get(media_type or "document", ("sendDocument", "document"))
            files[field] = ("file.bin", media, "application/octet-stream")
            res = await self._call(method, payload, files=files, timeout=120.0)
            return self._normalize_message(res)

        path_str = str(media)
        p = Path(path_str)
        if p.exists() and p.is_file():
            mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            if media_type in type_map:
                method, field = type_map[media_type]
            elif mime.startswith("image/"):
                method, field = "sendPhoto", "photo"
            elif mime.startswith("video/"):
                method, field = "sendVideo", "video"
            elif mime.startswith("audio/"):
                method, field = "sendAudio", "audio"
            else:
                method, field = "sendDocument", "document"
            files[field] = (p.name, p, mime)
            res = await self._call(method, payload, files=files, timeout=120.0)
            return self._normalize_message(res)

        method, field = type_map.get(media_type or "document", ("sendDocument", "document"))
        payload[field] = path_str
        res = await self._call(method, payload, files=files or None, timeout=120.0)
        return self._normalize_message(res)

    async def send_album(
        self,
        chat_id: int | str,
        media_items: Sequence[str | Path | bytes],
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> list[MessageEvent]:
        if not media_items:
            return []

        pm = self._map_parse_mode(parse_mode)
        input_media: list[dict[str, Any]] = []
        files: dict[str, tuple[str, bytes | Path, str]] = {}

        for idx, item in enumerate(media_items):
            entry: dict[str, Any] = {"type": "document"}
            if idx == 0 and caption is not None:
                entry["caption"] = caption
                if pm:
                    entry["parse_mode"] = pm

            if isinstance(item, bytes):
                key = f"file_{idx}"
                files[key] = (f"file_{idx}.bin", item, "application/octet-stream")
                entry["media"] = f"attach://{key}"
            else:
                p = Path(str(item))
                if p.exists() and p.is_file():
                    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
                    if mime.startswith("image/"):
                        entry["type"] = "photo"
                    elif mime.startswith("video/"):
                        entry["type"] = "video"
                    elif mime.startswith("audio/"):
                        entry["type"] = "audio"
                    key = f"file_{idx}"
                    files[key] = (p.name, p, mime)
                    entry["media"] = f"attach://{key}"
                else:
                    entry["media"] = str(item)
            input_media.append(entry)

        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "media": input_media,
        }
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}

        res = await self._call("sendMediaGroup", payload, files=files or None, timeout=120.0)
        return [self._normalize_message(m) for m in (res or [])]

    async def download_media(
        self,
        message: MessageEvent,
        *,
        destination: str | Path | None = None,
        progress: Any = None,
        thumbnail: bool = False,
    ) -> Path | bytes:
        del progress
        if thumbnail:
            raw_msg = message.raw if isinstance(message.raw, dict) else {}
            file_id = None
            if isinstance(raw_msg.get("photo"), list) and raw_msg["photo"]:
                file_id = raw_msg["photo"][0].get("file_id")
            if not file_id:
                for key in ("video", "document", "animation", "audio", "sticker", "video_note"):
                    item = raw_msg.get(key)
                    if isinstance(item, dict):
                        thumb_obj = item.get("thumbnail") or item.get("thumb") or {}
                        if isinstance(thumb_obj, dict) and thumb_obj.get("file_id"):
                            file_id = thumb_obj["file_id"]
                            break
            if not file_id:
                thumb_obj = raw_msg.get("thumbnail") or raw_msg.get("thumb") or {}
                if isinstance(thumb_obj, dict):
                    file_id = thumb_obj.get("file_id")
            if not file_id:
                raise AdapterError("Message has no downloadable thumbnail")
        else:
            if message.media is None or not message.media.file_id:
                raise AdapterError("Message has no downloadable Bot API file_id")
            file_id = message.media.file_id

        file_info = await self._call("getFile", {"file_id": file_id})
        if not isinstance(file_info, dict):
            raise AdapterError("Bot API getFile did not return a valid object")
        remote_path = str(file_info.get("file_path") or "").lstrip("/")
        decoded_path = unquote(remote_path)
        if (
            not remote_path
            or any(ch in remote_path for ch in ("\\", "?", "#", "\r", "\n"))
            or any(ch in decoded_path for ch in ("\\", "?", "#", "\r", "\n"))
            or ".." in remote_path.split("/")
            or ".." in decoded_path.split("/")
        ):
            raise AdapterError("Bot API getFile did not return a valid file_path")

        def _download_sync(dest_path: Path | None) -> Path | bytes:
            conn = self._new_connection(120.0)
            try:
                conn.request("GET", f"{self._file_path}/{remote_path}")
                resp = conn.getresponse()
                if resp.status != 200:
                    raise AdapterError(f"Failed to download file: HTTP {resp.status}", error_code=resp.status)
                if dest_path is None:
                    return resp.read()
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                with dest_path.open("wb") as fh:
                    while True:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        fh.write(chunk)
                return dest_path
            except (http.client.HTTPException, OSError, ValueError) as exc:
                raise AdapterError(
                    f"Failed to download file: {self._scrub_token(str(exc))}"
                ) from None
            finally:
                conn.close()

        dest = Path(destination) if destination is not None else None
        return await asyncio.to_thread(_download_sync, dest)

    async def send_reaction(
        self,
        chat_id: int | str,
        message_id: int,
        emoji: str | None,
    ) -> None:
        reaction = [{"type": "emoji", "emoji": emoji}] if emoji else []
        await self._call(
            "setMessageReaction",
            {"chat_id": chat_id, "message_id": message_id, "reaction": reaction},
        )

    async def send_chat_action(
        self,
        chat_id: int | str,
        action: ChatAction | str,
    ) -> None:
        act = str(action)
        if act == ChatAction.CANCEL:
            return
        await self._call("sendChatAction", {"chat_id": chat_id, "action": act})

    async def pin_message(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        silent: bool = True,
    ) -> None:
        await self._call(
            "pinChatMessage",
            {
                "chat_id": chat_id,
                "message_id": message_id,
                "disable_notification": silent,
            },
        )

    async def ban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        payload: dict[str, Any] = {"chat_id": chat_id, "user_id": user_id}
        if until_date is not None:
            payload["until_date"] = until_date
        await self._call("banChatMember", payload)

    async def unban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        await self._call("unbanChatMember", {"chat_id": chat_id, "user_id": user_id})

    async def mute_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "user_id": user_id,
            "permissions": {
                "can_send_messages": False,
                "can_send_audios": False,
                "can_send_documents": False,
                "can_send_photos": False,
                "can_send_videos": False,
                "can_send_video_notes": False,
                "can_send_voice_notes": False,
                "can_send_polls": False,
                "can_send_other_messages": False,
                "can_add_web_page_previews": False,
            },
        }
        if until_date is not None:
            payload["until_date"] = until_date
        await self._call("restrictChatMember", payload)

    async def kick_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        await self._call("banChatMember", {"chat_id": chat_id, "user_id": user_id})
        await self._call("unbanChatMember", {"chat_id": chat_id, "user_id": user_id})

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        res = await self._call("getChat", {"chat_id": chat_id})
        return ChatRef(
            id=int(res.get("id", 0)),
            type=str(res.get("type", "private")),
            title=res.get("title") or res.get("username"),
        )

    async def answer_callback(
        self,
        callback_id: str,
        text: str | None = None,
        *,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int | None = None,
    ) -> bool:
        payload: dict[str, Any] = {
            "callback_query_id": callback_id,
            "show_alert": show_alert,
        }
        if text is not None:
            payload["text"] = text
        if url is not None:
            payload["url"] = url
        if cache_time is not None:
            payload["cache_time"] = cache_time
        return bool(await self._call("answerCallbackQuery", payload))

    async def send_ephemeral_message(
        self,
        chat_id: int | str | None,
        text: str,
        *,
        receiver_user_id: int | None = None,
        callback_query_id: str | None = None,
        replace_callback_query_message: bool = False,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        reply_markup: dict[str, Any] | None = None,
    ) -> MessageEvent:
        """Send a Bot API 10.2+ ephemeral message visible only to a specific user."""
        ephemeral_params: dict[str, Any] = {}
        if receiver_user_id is not None:
            ephemeral_params["receiver_user_id"] = int(receiver_user_id)
        if callback_query_id is not None:
            ephemeral_params["callback_query_id"] = str(callback_query_id)
        if replace_callback_query_message:
            ephemeral_params["replace_callback_query_message"] = True
        if not ephemeral_params:
            raise ValueError(
                "Either receiver_user_id or callback_query_id must be provided for ephemeral messages."
            )

        payload: dict[str, Any] = {
            "text": text,
            "ephemeral_message_parameters": ephemeral_params,
        }
        if chat_id is not None:
            payload["chat_id"] = chat_id
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        res = await self._call("sendMessage", payload)
        return self._normalize_message(res)

    async def edit_ephemeral_message(
        self,
        chat_id: int | str,
        ephemeral_message_id: int,
        text: str,
        *,
        receiver_user_id: int | None = None,
        parse_mode: str | None = "html",
        reply_markup: dict[str, Any] | None = None,
    ) -> bool:
        """Edit an existing Bot API 10.2+ ephemeral message."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "ephemeral_message_id": int(ephemeral_message_id),
            "text": text,
        }
        if receiver_user_id is not None:
            payload["receiver_user_id"] = int(receiver_user_id)
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        res = await self._call("editEphemeralMessageText", payload)
        return bool(res)

    async def delete_ephemeral_message(
        self,
        chat_id: int | str,
        ephemeral_message_id: int,
        *,
        receiver_user_id: int | None = None,
    ) -> bool:
        """Delete a Bot API 10.2+ ephemeral message."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "ephemeral_message_id": int(ephemeral_message_id),
        }
        if receiver_user_id is not None:
            payload["receiver_user_id"] = int(receiver_user_id)
        return bool(await self._call("deleteEphemeralMessage", payload))

    async def send_message_draft(
        self,
        chat_id: int | str,
        draft_id: int,
        text: str,
        *,
        message_thread_id: int | None = None,
        parse_mode: str | None = "html",
        can_stop: bool = False,
        keep_on_stop: bool = False,
    ) -> bool:
        """Stream a partial message draft (Bot API 9.3 / 9.5 / 10.3)."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "draft_id": int(draft_id),
            "text": text,
        }
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if can_stop:
            payload["can_stop"] = True
        if keep_on_stop:
            payload["keep_on_stop"] = True
        res = await self._call("sendMessageDraft", payload)
        return bool(res)

    async def set_chat_member_tag(
        self,
        chat_id: int | str,
        user_id: int | str,
        tag: str | None = None,
    ) -> bool:
        """Set or clear a member's text tag in a group (Bot API 9.5+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "user_id": user_id}
        if tag is not None:
            payload["tag"] = tag
        res = await self._call("setChatMemberTag", payload)
        return bool(res)

    async def create_forum_topic(
        self,
        chat_id: int | str,
        name: str,
        *,
        icon_color: int | None = None,
        icon_custom_emoji_id: str | None = None,
    ) -> dict[str, Any]:
        """Create a forum topic in a supergroup or private chat (Bot API 9.4+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "name": name}
        if icon_color is not None:
            payload["icon_color"] = int(icon_color)
        if icon_custom_emoji_id is not None:
            payload["icon_custom_emoji_id"] = str(icon_custom_emoji_id)
        res = await self._call("createForumTopic", payload)
        return dict(res) if isinstance(res, dict) else {"result": res}

    async def edit_forum_topic(
        self,
        chat_id: int | str,
        message_thread_id: int,
        *,
        name: str | None = None,
        icon_custom_emoji_id: str | None = None,
    ) -> bool:
        """Edit a forum topic's name or icon."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_thread_id": int(message_thread_id),
        }
        if name is not None:
            payload["name"] = name
        if icon_custom_emoji_id is not None:
            payload["icon_custom_emoji_id"] = str(icon_custom_emoji_id)
        return bool(await self._call("editForumTopic", payload))

    async def close_forum_topic(self, chat_id: int | str, message_thread_id: int) -> bool:
        """Close an open forum topic."""
        return bool(
            await self._call(
                "closeForumTopic",
                {"chat_id": chat_id, "message_thread_id": int(message_thread_id)},
            )
        )

    async def reopen_forum_topic(self, chat_id: int | str, message_thread_id: int) -> bool:
        """Reopen a closed forum topic."""
        return bool(
            await self._call(
                "reopenForumTopic",
                {"chat_id": chat_id, "message_thread_id": int(message_thread_id)},
            )
        )

    async def delete_forum_topic(self, chat_id: int | str, message_thread_id: int) -> bool:
        """Delete a forum topic along with all its messages."""
        return bool(
            await self._call(
                "deleteForumTopic",
                {"chat_id": chat_id, "message_thread_id": int(message_thread_id)},
            )
        )

    async def unpin_all_forum_topic_messages(
        self,
        chat_id: int | str,
        message_thread_id: int,
    ) -> bool:
        """Clear the list of pinned messages in a forum topic."""
        return bool(
            await self._call(
                "unpinAllForumTopicMessages",
                {"chat_id": chat_id, "message_thread_id": int(message_thread_id)},
            )
        )

    async def get_forum_topic_icon_stickers(self) -> list[dict[str, Any]]:
        """Get custom emoji stickers usable as forum topic icons."""
        res = await self._call("getForumTopicIconStickers", {})
        return list(res) if isinstance(res, list) else []

    # ── Gifts (Bot API 8.0+) ────────────────────────────────────────

    async def get_available_gifts(self) -> list[dict[str, Any]]:
        """Return the list of gifts that can be sent by the bot."""
        res = await self._call("getAvailableGifts", {})
        if isinstance(res, dict) and isinstance(res.get("gifts"), list):
            return list(res["gifts"])
        return list(res) if isinstance(res, list) else []

    async def send_gift(
        self,
        gift_id: str,
        *,
        user_id: int | None = None,
        chat_id: int | str | None = None,
        pay_for_upgrade: bool | None = None,
        text: str | None = None,
        text_parse_mode: str | None = None,
        text_entities: Sequence[dict[str, Any]] | None = None,
    ) -> bool:
        """Send a gift to a user or channel chat."""
        if user_id is None and chat_id is None:
            raise ValueError("Either user_id or chat_id must be provided.")
        payload: dict[str, Any] = {"gift_id": str(gift_id)}
        if user_id is not None:
            payload["user_id"] = int(user_id)
        if chat_id is not None:
            payload["chat_id"] = chat_id
        if pay_for_upgrade is not None:
            payload["pay_for_upgrade"] = bool(pay_for_upgrade)
        if text is not None:
            payload["text"] = text
        pm = self._map_parse_mode(text_parse_mode)
        if pm:
            payload["text_parse_mode"] = pm
        if text_entities is not None:
            payload["text_entities"] = list(text_entities)
        return bool(await self._call("sendGift", payload))

    async def gift_premium_subscription(
        self,
        user_id: int,
        month_count: int,
        star_count: int,
        *,
        text: str | None = None,
        text_parse_mode: str | None = None,
        text_entities: Sequence[dict[str, Any]] | None = None,
    ) -> bool:
        """Gift a Telegram Premium subscription to a user using Stars."""
        payload: dict[str, Any] = {
            "user_id": int(user_id),
            "month_count": int(month_count),
            "star_count": int(star_count),
        }
        if text is not None:
            payload["text"] = text
        pm = self._map_parse_mode(text_parse_mode)
        if pm:
            payload["text_parse_mode"] = pm
        if text_entities is not None:
            payload["text_entities"] = list(text_entities)
        return bool(await self._call("giftPremiumSubscription", payload))

    # ── Stories (Business Stories, Bot API 9.0+) ────────────────────

    async def post_story(
        self,
        business_connection_id: str,
        content: dict[str, Any],
        active_period: int,
        *,
        caption: str | None = None,
        parse_mode: str | None = None,
        caption_entities: Sequence[dict[str, Any]] | None = None,
        areas: Sequence[dict[str, Any]] | None = None,
        post_to_chat_page: bool | None = None,
        protect_content: bool | None = None,
    ) -> dict[str, Any]:
        """Post a story on behalf of a managed business account."""
        payload: dict[str, Any] = {
            "business_connection_id": str(business_connection_id),
            "content": dict(content),
            "active_period": int(active_period),
        }
        if caption is not None:
            payload["caption"] = caption
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if caption_entities is not None:
            payload["caption_entities"] = list(caption_entities)
        if areas is not None:
            payload["areas"] = list(areas)
        if post_to_chat_page is not None:
            payload["post_to_chat_page"] = bool(post_to_chat_page)
        if protect_content is not None:
            payload["protect_content"] = bool(protect_content)
        res = await self._call("postStory", payload)
        return dict(res) if isinstance(res, dict) else {"result": res}

    async def edit_story(
        self,
        business_connection_id: str,
        story_id: int,
        content: dict[str, Any],
        *,
        caption: str | None = None,
        parse_mode: str | None = None,
        caption_entities: Sequence[dict[str, Any]] | None = None,
        areas: Sequence[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Edit a previously posted business story."""
        payload: dict[str, Any] = {
            "business_connection_id": str(business_connection_id),
            "story_id": int(story_id),
            "content": dict(content),
        }
        if caption is not None:
            payload["caption"] = caption
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if caption_entities is not None:
            payload["caption_entities"] = list(caption_entities)
        if areas is not None:
            payload["areas"] = list(areas)
        res = await self._call("editStory", payload)
        return dict(res) if isinstance(res, dict) else {"result": res}

    async def delete_story(self, business_connection_id: str, story_id: int) -> bool:
        """Delete a story previously posted by the bot on behalf of a business account."""
        return bool(
            await self._call(
                "deleteStory",
                {
                    "business_connection_id": str(business_connection_id),
                    "story_id": int(story_id),
                },
            )
        )

    # ── Business Features (Bot API 7.2+ / 9.0+) ─────────────────────

    async def get_business_connection(self, business_connection_id: str) -> dict[str, Any]:
        """Get information about the connection of the bot with a business account."""
        res = await self._call(
            "getBusinessConnection",
            {"business_connection_id": str(business_connection_id)},
        )
        return dict(res) if isinstance(res, dict) else {"result": res}

    async def read_business_message(
        self,
        business_connection_id: str,
        chat_id: int | str,
        message_id: int,
    ) -> bool:
        """Mark an incoming business message as read."""
        return bool(
            await self._call(
                "readBusinessMessage",
                {
                    "business_connection_id": str(business_connection_id),
                    "chat_id": chat_id,
                    "message_id": int(message_id),
                },
            )
        )

    async def delete_business_messages(
        self,
        business_connection_id: str,
        message_ids: Sequence[int],
    ) -> bool:
        """Delete messages on behalf of a business account."""
        return bool(
            await self._call(
                "deleteBusinessMessages",
                {
                    "business_connection_id": str(business_connection_id),
                    "message_ids": [int(m) for m in message_ids],
                },
            )
        )

    async def set_business_account_name(
        self,
        business_connection_id: str,
        first_name: str,
        *,
        last_name: str | None = None,
    ) -> bool:
        """Change the first and last name of a managed business account."""
        payload: dict[str, Any] = {
            "business_connection_id": str(business_connection_id),
            "first_name": first_name,
        }
        if last_name is not None:
            payload["last_name"] = last_name
        return bool(await self._call("setBusinessAccountName", payload))

    async def set_business_account_username(
        self,
        business_connection_id: str,
        *,
        username: str | None = None,
    ) -> bool:
        """Change the username of a managed business account."""
        payload: dict[str, Any] = {"business_connection_id": str(business_connection_id)}
        if username is not None:
            payload["username"] = username
        return bool(await self._call("setBusinessAccountUsername", payload))

    async def set_business_account_bio(
        self,
        business_connection_id: str,
        *,
        bio: str | None = None,
    ) -> bool:
        """Change the bio of a managed business account."""
        payload: dict[str, Any] = {"business_connection_id": str(business_connection_id)}
        if bio is not None:
            payload["bio"] = bio
        return bool(await self._call("setBusinessAccountBio", payload))

    async def set_business_account_gift_settings(
        self,
        business_connection_id: str,
        show_gift_button: bool,
        accepted_gift_types: dict[str, Any],
    ) -> bool:
        """Change privacy settings pertaining to incoming gifts in a business account."""
        return bool(
            await self._call(
                "setBusinessAccountGiftSettings",
                {
                    "business_connection_id": str(business_connection_id),
                    "show_gift_button": bool(show_gift_button),
                    "accepted_gift_types": dict(accepted_gift_types),
                },
            )
        )

    async def get_business_account_star_balance(
        self,
        business_connection_id: str,
    ) -> dict[str, Any]:
        """Return the amount of Telegram Stars owned by a managed business account."""
        res = await self._call(
            "getBusinessAccountStarBalance",
            {"business_connection_id": str(business_connection_id)},
        )
        return dict(res) if isinstance(res, dict) else {"result": res}

    async def get_business_account_gifts(
        self,
        business_connection_id: str,
        *,
        exclude_unsaved: bool | None = None,
        exclude_saved: bool | None = None,
        exclude_unlimited: bool | None = None,
        exclude_limited: bool | None = None,
        exclude_unique: bool | None = None,
        sort_by_price: bool | None = None,
        offset: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """Return the gifts received and owned by a managed business account."""
        payload: dict[str, Any] = {"business_connection_id": str(business_connection_id)}
        for key, val in (
            ("exclude_unsaved", exclude_unsaved),
            ("exclude_saved", exclude_saved),
            ("exclude_unlimited", exclude_unlimited),
            ("exclude_limited", exclude_limited),
            ("exclude_unique", exclude_unique),
            ("sort_by_price", sort_by_price),
        ):
            if val is not None:
                payload[key] = bool(val)
        if offset is not None:
            payload["offset"] = str(offset)
        if limit is not None:
            payload["limit"] = int(limit)
        res = await self._call("getBusinessAccountGifts", payload)
        return dict(res) if isinstance(res, dict) else {"result": res}

    async def convert_gift_to_stars(
        self,
        business_connection_id: str,
        owned_gift_id: str,
    ) -> bool:
        """Convert a regular gift owned by a business account to Telegram Stars."""
        return bool(
            await self._call(
                "convertGiftToStars",
                {
                    "business_connection_id": str(business_connection_id),
                    "owned_gift_id": str(owned_gift_id),
                },
            )
        )

    async def upgrade_gift(
        self,
        business_connection_id: str,
        owned_gift_id: str,
        *,
        keep_original_details: bool | None = None,
        star_count: int | None = None,
    ) -> bool:
        """Upgrade a regular gift owned by a business account to a unique gift."""
        payload: dict[str, Any] = {
            "business_connection_id": str(business_connection_id),
            "owned_gift_id": str(owned_gift_id),
        }
        if keep_original_details is not None:
            payload["keep_original_details"] = bool(keep_original_details)
        if star_count is not None:
            payload["star_count"] = int(star_count)
        return bool(await self._call("upgradeGift", payload))

    async def transfer_gift(
        self,
        business_connection_id: str,
        owned_gift_id: str,
        new_owner_chat_id: int,
        *,
        star_count: int | None = None,
    ) -> bool:
        """Transfer an owned unique gift to another user."""
        payload: dict[str, Any] = {
            "business_connection_id": str(business_connection_id),
            "owned_gift_id": str(owned_gift_id),
            "new_owner_chat_id": int(new_owner_chat_id),
        }
        if star_count is not None:
            payload["star_count"] = int(star_count)
        return bool(await self._call("transferGift", payload))

    async def set_my_settings(
        self,
        *,
        can_join_groups: bool | None = None,
        can_read_all_group_messages: bool | None = None,
        is_inline: bool | None = None,
        inline_query_placeholder: str | None = None,
        needs_inline_query_location: bool | None = None,
        has_topics_enabled: bool | None = None,
        has_topic_sidebar: bool | None = None,
        callback_query_mode: str | None = None,
        **extra: Any,
    ) -> bool:
        """Update bot settings via Bot API 10.5+ setMySettings."""
        payload: dict[str, Any] = dict(extra)
        for key, val in (
            ("can_join_groups", can_join_groups),
            ("can_read_all_group_messages", can_read_all_group_messages),
            ("is_inline", is_inline),
            ("needs_inline_query_location", needs_inline_query_location),
            ("has_topics_enabled", has_topics_enabled),
            ("has_topic_sidebar", has_topic_sidebar),
        ):
            if val is not None:
                payload[key] = bool(val)
        if inline_query_placeholder is not None:
            payload["inline_query_placeholder"] = str(inline_query_placeholder)
        if callback_query_mode is not None:
            payload["callback_query_mode"] = str(callback_query_mode)
        res = await self._call("setMySettings", payload)
        return bool(res)

    async def set_webhook(
        self,
        url: str,
        *,
        secret_token: str | None = None,
        drop_pending_updates: bool = False,
        allowed_updates: Sequence[str] | None = None,
        max_connections: int | None = None,
    ) -> bool:
        """Configure Telegram Bot API webhook endpoint."""
        payload: dict[str, Any] = {
            "url": url,
            "allowed_updates": list(allowed_updates or self._allowed_updates),
        }
        if secret_token is not None:
            payload["secret_token"] = secret_token
        if drop_pending_updates:
            payload["drop_pending_updates"] = True
        if max_connections is not None:
            payload["max_connections"] = int(max_connections)
        res = await self._call("setWebhook", payload)
        return bool(res)

    async def delete_webhook(self, *, drop_pending_updates: bool = False) -> bool:
        """Remove the configured Telegram Bot API webhook."""
        payload: dict[str, Any] = {}
        if drop_pending_updates:
            payload["drop_pending_updates"] = True
        res = await self._call("deleteWebhook", payload)
        return bool(res)

    @staticmethod
    def _resolve_rich_payload(
        rich_msg: dict[str, Any] | None,
        *,
        html: str | None,
        markdown: str | None,
        blocks: Sequence[dict[str, Any]] | None,
        media: Sequence[dict[str, Any]] | None = None,
        is_rtl: bool | None = None,
        skip_entity_detection: bool | None = None,
    ) -> dict[str, Any]:
        if rich_msg is not None:
            return dict(rich_msg)
        return rich_message(
            html=html,
            markdown=markdown,
            blocks=blocks,
            media=media,
            is_rtl=is_rtl,
            skip_entity_detection=skip_entity_detection,
        )

    async def send_rich_message(
        self,
        chat_id: int | str,
        rich_msg: dict[str, Any] | None = None,
        *,
        html: str | None = None,
        markdown: str | None = None,
        blocks: Sequence[dict[str, Any]] | None = None,
        media: Sequence[dict[str, Any]] | None = None,
        is_rtl: bool | None = None,
        skip_entity_detection: bool | None = None,
        reply_to: int | None = None,
        reply_markup: dict[str, Any] | None = None,
        ephemeral_message_parameters: dict[str, Any] | None = None,
        message_thread_id: int | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
    ) -> MessageEvent:
        """Send a structured Bot API 10.1+ Rich Message."""
        rm_obj = self._resolve_rich_payload(
            rich_msg,
            html=html,
            markdown=markdown,
            blocks=blocks,
            media=media,
            is_rtl=is_rtl,
            skip_entity_detection=skip_entity_detection,
        )
        payload: dict[str, Any] = {"chat_id": chat_id, "rich_message": rm_obj}
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if ephemeral_message_parameters is not None:
            payload["ephemeral_message_parameters"] = ephemeral_message_parameters
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        if disable_notification:
            payload["disable_notification"] = True
        if protect_content:
            payload["protect_content"] = True
        res = await self._call("sendRichMessage", payload)
        return self._normalize_message(res)

    async def send_rich_message_draft(
        self,
        chat_id: int | str,
        draft_id: int,
        rich_msg: dict[str, Any] | None = None,
        *,
        html: str | None = None,
        markdown: str | None = None,
        blocks: Sequence[dict[str, Any]] | None = None,
        is_rtl: bool | None = None,
        message_thread_id: int | None = None,
        can_stop: bool = False,
        keep_on_stop: bool = False,
    ) -> bool:
        """Stream a partial Bot API 10.1+ Rich Message draft."""
        rm_obj = self._resolve_rich_payload(
            rich_msg,
            html=html,
            markdown=markdown,
            blocks=blocks,
            is_rtl=is_rtl,
        )
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "draft_id": int(draft_id),
            "rich_message": rm_obj,
        }
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        if can_stop:
            payload["can_stop"] = True
        if keep_on_stop:
            payload["keep_on_stop"] = True
        res = await self._call("sendRichMessageDraft", payload)
        return bool(res)

    async def get_me(self) -> dict[str, Any]:
        """Fetch BotFullInfo (Bot API 10.5+) and refresh cached bot metadata."""
        me = await self._call("getMe")
        if isinstance(me, dict):
            self.bot_full_info = me
            self.bot_id = int(me.get("id", 0)) or None
            self.bot_username = me.get("username")
            return me
        return {}

    async def get_my_star_balance(self) -> dict[str, Any]:
        """Return the bot's current Telegram Stars balance (Bot API 9.1+)."""
        res = await self._call("getMyStarBalance")
        return res if isinstance(res, dict) else {}

    async def send_checklist(
        self,
        business_connection_id: str,
        chat_id: int | str,
        checklist: dict[str, Any],
        *,
        disable_notification: bool = False,
        protect_content: bool = False,
        reply_to: int | None = None,
        reply_markup: dict[str, Any] | None = None,
    ) -> MessageEvent:
        """Send an interactive checklist on behalf of a business account (Bot API 9.1+)."""
        payload: dict[str, Any] = {
            "business_connection_id": business_connection_id,
            "chat_id": chat_id,
            "checklist": checklist,
        }
        if disable_notification:
            payload["disable_notification"] = True
        if protect_content:
            payload["protect_content"] = True
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        res = await self._call("sendChecklist", payload)
        return self._normalize_message(res)

    async def edit_message_checklist(
        self,
        business_connection_id: str,
        chat_id: int | str,
        message_id: int,
        checklist: dict[str, Any],
        *,
        reply_markup: dict[str, Any] | None = None,
    ) -> MessageEvent:
        """Edit an existing checklist message (Bot API 9.1+)."""
        payload: dict[str, Any] = {
            "business_connection_id": business_connection_id,
            "chat_id": chat_id,
            "message_id": int(message_id),
            "checklist": checklist,
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        res = await self._call("editMessageChecklist", payload)
        return self._normalize_message(res)

    async def approve_suggested_post(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        send_date: int | None = None,
    ) -> bool:
        """Approve a suggested post in a channel direct messages chat (Bot API 9.2+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "message_id": int(message_id)}
        if send_date is not None:
            payload["send_date"] = int(send_date)
        return bool(await self._call("approveSuggestedPost", payload))

    async def decline_suggested_post(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        comment: str | None = None,
    ) -> bool:
        """Decline a suggested post in a channel direct messages chat (Bot API 9.2+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "message_id": int(message_id)}
        if comment is not None:
            payload["comment"] = comment
        return bool(await self._call("declineSuggestedPost", payload))

    async def get_managed_bot_token(self, user_id: int) -> str:
        """Get the token of a managed bot created for this bot (Bot API 9.6+)."""
        res = await self._call("getManagedBotToken", {"user_id": int(user_id)})
        return str(res)

    async def replace_managed_bot_token(self, user_id: int) -> str:
        """Revoke and regenerate the token of a managed bot (Bot API 9.6+)."""
        res = await self._call("replaceManagedBotToken", {"user_id": int(user_id)})
        return str(res)

    async def save_prepared_keyboard_button(
        self,
        user_id: int,
        button: dict[str, Any],
    ) -> dict[str, Any]:
        """Store a keyboard button for a Mini App request (Bot API 9.6+)."""
        res = await self._call(
            "savePreparedKeyboardButton",
            {"user_id": int(user_id), "button": button},
        )
        return res if isinstance(res, dict) else {}

    async def send_poll(
        self,
        chat_id: int | str,
        question: str,
        options: Sequence[dict[str, Any] | str],
        *,
        is_anonymous: bool | None = None,
        poll_type: str | None = None,
        allows_multiple_answers: bool | None = None,
        allows_revoting: bool | None = None,
        shuffle_options: bool | None = None,
        allow_adding_options: bool | None = None,
        hide_results_until_closes: bool | None = None,
        correct_option_ids: Sequence[int] | None = None,
        explanation: str | None = None,
        explanation_parse_mode: str | None = None,
        description: str | None = None,
        question_parse_mode: str | None = None,
        media: dict[str, Any] | None = None,
        members_only: bool | None = None,
        country_codes: Sequence[str] | None = None,
        open_period: int | None = None,
        close_date: int | None = None,
        is_closed: bool | None = None,
        message_thread_id: int | None = None,
        reply_to: int | None = None,
        reply_markup: dict[str, Any] | None = None,
        ephemeral_message_parameters: dict[str, Any] | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
    ) -> MessageEvent:
        """Send a standard or Mighty Poll (Bot API 9.6 - 10.3+)."""
        norm_opts = [{"text": o} if isinstance(o, str) else dict(o) for o in options]
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "question": question,
            "options": norm_opts,
        }
        if poll_type is not None:
            payload["type"] = poll_type
        qpm = self._map_parse_mode(question_parse_mode)
        if qpm:
            payload["question_parse_mode"] = qpm
        if explanation is not None:
            payload["explanation"] = explanation
        epm = self._map_parse_mode(explanation_parse_mode)
        if epm:
            payload["explanation_parse_mode"] = epm
        if description is not None:
            payload["description"] = description
        if media is not None:
            payload["media"] = media
        if correct_option_ids is not None:
            payload["correct_option_ids"] = [int(i) for i in correct_option_ids]
        if country_codes is not None:
            payload["country_codes"] = list(country_codes)
        for k, v in (
            ("is_anonymous", is_anonymous),
            ("allows_multiple_answers", allows_multiple_answers),
            ("allows_revoting", allows_revoting),
            ("shuffle_options", shuffle_options),
            ("allow_adding_options", allow_adding_options),
            ("hide_results_until_closes", hide_results_until_closes),
            ("members_only", members_only),
            ("is_closed", is_closed),
        ):
            if v is not None:
                payload[k] = bool(v)
        if open_period is not None:
            payload["open_period"] = int(open_period)
        if close_date is not None:
            payload["close_date"] = int(close_date)
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if ephemeral_message_parameters is not None:
            payload["ephemeral_message_parameters"] = ephemeral_message_parameters
        if disable_notification:
            payload["disable_notification"] = True
        if protect_content:
            payload["protect_content"] = True
        res = await self._call("sendPoll", payload)
        return self._normalize_message(res)

    async def answer_guest_query(
        self,
        guest_query_id: str,
        *,
        result: dict[str, Any] | None = None,
        text: str | None = None,
        rich_message: dict[str, Any] | None = None,
        parse_mode: str | None = None,
        reply_markup: dict[str, Any] | None = None,
        **extra: Any,
    ) -> MessageEvent:
        """Reply to a guest_message update in a chat the bot has not joined (Bot API 10.0+)."""
        if result is None:
            imc: dict[str, Any] = {}
            if text is not None:
                imc["message_text"] = text
            if rich_message is not None:
                imc["rich_message"] = rich_message
            pm = self._map_parse_mode(parse_mode)
            if pm:
                imc["parse_mode"] = pm
            result = {
                "type": "article",
                "id": "guest_reply",
                "title": "Reply",
                "input_message_content": imc,
            }
            if reply_markup is not None:
                result["reply_markup"] = reply_markup
        payload: dict[str, Any] = {"guest_query_id": guest_query_id, "result": result, **extra}
        res = await self._call("answerGuestQuery", payload)
        if isinstance(res, dict) and "inline_message_id" in res and "message_id" not in res:
            return MessageEvent(
                id=0,
                chat=ChatRef(id=0, type="private"),
                sender=None,
                text=text or "",
                inline_message_id=res.get("inline_message_id"),
                is_outgoing=True,
                raw=res,
            )
        return self._normalize_message(res)

    async def send_live_photo(
        self,
        chat_id: int | str,
        photo: str,
        video: str,
        *,
        caption: str | None = None,
        parse_mode: str | None = None,
        message_thread_id: int | None = None,
        reply_to: int | None = None,
        reply_markup: dict[str, Any] | None = None,
        ephemeral_message_parameters: dict[str, Any] | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
    ) -> MessageEvent:
        """Send a Live Photo (paired still photo + motion video) (Bot API 10.0+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "photo": photo, "video": video}
        if caption is not None:
            payload["caption"] = caption
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if ephemeral_message_parameters is not None:
            payload["ephemeral_message_parameters"] = ephemeral_message_parameters
        if disable_notification:
            payload["disable_notification"] = True
        if protect_content:
            payload["protect_content"] = True
        res = await self._call("sendLivePhoto", payload)
        return self._normalize_message(res)

    async def delete_message_reaction(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        user_id: int | None = None,
        sender_chat_id: int | None = None,
        reaction: Sequence[dict[str, Any]] | None = None,
    ) -> bool:
        """Delete a user's or chat's reaction from a message (Bot API 10.0+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "message_id": int(message_id)}
        if user_id is not None:
            payload["user_id"] = int(user_id)
        if sender_chat_id is not None:
            payload["sender_chat_id"] = int(sender_chat_id)
        if reaction is not None:
            payload["reaction"] = list(reaction)
        return bool(await self._call("deleteMessageReaction", payload))

    async def delete_all_message_reactions(
        self,
        chat_id: int | str,
        message_id: int,
    ) -> bool:
        """Clear all reactions on a message (Bot API 10.0+)."""
        return bool(
            await self._call(
                "deleteAllMessageReactions",
                {"chat_id": chat_id, "message_id": int(message_id)},
            )
        )

    async def answer_chat_join_request_query(
        self,
        chat_join_request_query_id: str,
        *,
        result: str | None = None,
        approve: bool = True,
    ) -> bool:
        """Answer a join request verification query (Bot API 10.1+): result in {'approve','decline','queue'}."""
        action = result if result is not None else ("approve" if approve else "decline")
        payload: dict[str, Any] = {
            "chat_join_request_query_id": chat_join_request_query_id,
            "result": action,
        }
        return bool(await self._call("answerChatJoinRequestQuery", payload))

    async def send_chat_join_request_web_app(
        self,
        chat_join_request_query_id: str,
        web_app_url: str,
        *,
        text: str | None = None,
    ) -> bool:
        """Send a verification Web App for a chat join request query (Bot API 10.1+)."""
        payload: dict[str, Any] = {
            "chat_join_request_query_id": chat_join_request_query_id,
            "web_app_url": web_app_url,
        }
        if text is not None:
            payload["text"] = text
        return bool(await self._call("sendChatJoinRequestWebApp", payload))

    async def send_widget(
        self,
        chat_id: int | str | None,
        html: str,
        *,
        width: int | None = None,
        height: int | None = None,
        public_data: str | None = None,
        chat_data: str | None = None,
        data: str | None = None,
        caption: str | None = None,
        parse_mode: str | None = None,
        allow_queries: bool | None = None,
        is_shared: bool | None = None,
        message_thread_id: int | None = None,
        reply_to: int | None = None,
        reply_markup: dict[str, Any] | None = None,
        ephemeral_message_parameters: dict[str, Any] | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        **extra: Any,
    ) -> MessageEvent:
        """Send an interactive HTML Widget message (Bot API 10.4+)."""
        payload: dict[str, Any] = {"html": html, **extra}
        if chat_id is not None:
            payload["chat_id"] = chat_id
        if width is not None:
            payload["width"] = int(width)
        if height is not None:
            payload["height"] = int(height)
        if public_data is not None:
            payload["public_data"] = public_data
        effective_chat_data = chat_data if chat_data is not None else data
        if effective_chat_data is not None:
            payload["chat_data"] = effective_chat_data
        if caption is not None:
            payload["caption"] = caption
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if allow_queries is not None:
            payload["allow_queries"] = bool(allow_queries)
        if is_shared is not None:
            payload["is_shared"] = bool(is_shared)
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if ephemeral_message_parameters is not None:
            payload["ephemeral_message_parameters"] = ephemeral_message_parameters
        if disable_notification:
            payload["disable_notification"] = True
        if protect_content:
            payload["protect_content"] = True
        res = await self._call("sendWidget", payload)
        return self._normalize_message(res)

    async def send_shared_widget(
        self,
        chat_id: int | str,
        widget_id: str,
        *,
        chat_data: str | None = None,
        public_data: str | None = None,
        data: str | None = None,
        caption: str | None = None,
        parse_mode: str | None = None,
        allow_queries: bool | None = None,
        message_thread_id: int | None = None,
        reply_to: int | None = None,
        reply_markup: dict[str, Any] | None = None,
        disable_notification: bool = False,
        protect_content: bool = False,
        **extra: Any,
    ) -> MessageEvent:
        """Send a shared HTML Widget instance (Bot API 10.4+)."""
        payload: dict[str, Any] = {"chat_id": chat_id, "widget_id": widget_id, **extra}
        effective_chat_data = chat_data if chat_data is not None else data
        if effective_chat_data is not None:
            payload["chat_data"] = effective_chat_data
        if public_data is not None:
            payload["public_data"] = public_data
        if caption is not None:
            payload["caption"] = caption
        pm = self._map_parse_mode(parse_mode)
        if pm:
            payload["parse_mode"] = pm
        if allow_queries is not None:
            payload["allow_queries"] = bool(allow_queries)
        if message_thread_id is not None:
            payload["message_thread_id"] = int(message_thread_id)
        if reply_to is not None:
            payload["reply_parameters"] = {"message_id": reply_to}
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if disable_notification:
            payload["disable_notification"] = True
        if protect_content:
            payload["protect_content"] = True
        res = await self._call("sendSharedWidget", payload)
        return self._normalize_message(res)

    async def answer_widget_query(
        self,
        widget_query_id: str,
        *,
        data: str | None = None,
        **extra: Any,
    ) -> bool:
        """Answer an incoming WidgetQuery or SharedWidgetQuery (Bot API 10.4+)."""
        payload: dict[str, Any] = {"widget_query_id": widget_query_id, **extra}
        if data is not None:
            payload["data"] = data
        return bool(await self._call("answerWidgetQuery", payload))

    async def edit_message_widget_data(
        self,
        chat_id: int | str | None = None,
        message_id: int | None = None,
        data: str | None = None,
        *,
        chat_data: str | None = None,
        public_data: str | None = None,
        inline_message_id: str | None = None,
    ) -> MessageEvent | bool:
        """Update the JSON/string state of a sent HTML Widget (Bot API 10.4+)."""
        payload: dict[str, Any] = (
            {"inline_message_id": inline_message_id}
            if inline_message_id
            else {"chat_id": chat_id, "message_id": int(message_id or 0)}
        )
        effective_chat_data = chat_data if chat_data is not None else data
        if effective_chat_data is not None:
            payload["chat_data"] = effective_chat_data
        if public_data is not None:
            payload["public_data"] = public_data
        res = await self._call("editMessageWidgetData", payload)
        if isinstance(res, bool):
            return res
        return self._normalize_message(res)

    async def edit_shared_widget_data(
        self,
        widget_id: str,
        public_data: str,
        *,
        cache_time: int | None = None,
    ) -> bool:
        """Update the state of a shared HTML Widget (Bot API 10.4+)."""
        payload: dict[str, Any] = {"widget_id": widget_id, "public_data": public_data}
        if cache_time is not None:
            payload["cache_time"] = int(cache_time)
        return bool(await self._call("editSharedWidgetData", payload))

    async def get_managed_bot_access_settings(self, user_id: int) -> dict[str, Any]:
        """Get access settings for a managed bot (Bot API 10.5+)."""
        res = await self._call("getManagedBotAccessSettings", {"user_id": int(user_id)})
        return res if isinstance(res, dict) else {}

    async def set_managed_bot_access_settings(
        self, user_id: int, settings: dict[str, Any]
    ) -> bool:
        """Update access settings for a managed bot (Bot API 10.5+)."""
        return bool(
            await self._call(
                "setManagedBotAccessSettings", {"user_id": int(user_id), **settings}
            )
        )

    async def get_user_personal_chat_messages(
        self, user_id: int, *, offset: int | None = None, limit: int | None = None
    ) -> list[MessageEvent]:
        """Fetch messages from a user's personal chat (Bot API 10.5+)."""
        payload: dict[str, Any] = {"user_id": int(user_id)}
        if offset is not None:
            payload["offset"] = int(offset)
        if limit is not None:
            payload["limit"] = int(limit)
        res = await self._call("getUserPersonalChatMessages", payload)
        if isinstance(res, list):
            return [self._normalize_message(m) for m in res if isinstance(m, dict)]
        return []

    async def get_user_profile_audios(
        self, user_id: int, *, offset: int | None = None, limit: int | None = None
    ) -> dict[str, Any]:
        """Get a list of profile audios for a user (Bot API 9.4+)."""
        payload: dict[str, Any] = {"user_id": int(user_id)}
        if offset is not None:
            payload["offset"] = int(offset)
        if limit is not None:
            payload["limit"] = int(limit)
        res = await self._call("getUserProfileAudios", payload)
        return res if isinstance(res, dict) else {}

    async def repost_story(
        self,
        business_connection_id: str,
        from_chat_id: int | str,
        from_story_id: int,
        active_period: int,
        *,
        post_to_chat_page: bool | None = None,
        protect_content: bool | None = None,
    ) -> dict[str, Any]:
        """Repost a story on behalf of a business account (Bot API 9.x+)."""
        payload: dict[str, Any] = {
            "business_connection_id": business_connection_id,
            "from_chat_id": from_chat_id,
            "from_story_id": int(from_story_id),
            "active_period": int(active_period),
        }
        if post_to_chat_page is not None:
            payload["post_to_chat_page"] = bool(post_to_chat_page)
        if protect_content is not None:
            payload["protect_content"] = bool(protect_content)
        res = await self._call("repostStory", payload)
        return res if isinstance(res, dict) else {}

    async def get_unique_gift(self, name: str) -> dict[str, Any]:
        """Look up a collectible UniqueGift by its slug/name (Bot API 10.4+)."""
        res = await self._call("getUniqueGift", {"name": name})
        return res if isinstance(res, dict) else {}

    async def delete_business_account_gift(
        self,
        business_connection_id: str,
        owned_gift_id: str,
    ) -> bool:
        """Delete a regular gift from a connected business account (Bot API 10.4+)."""
        return bool(
            await self._call(
                "deleteBusinessAccountGift",
                {
                    "business_connection_id": business_connection_id,
                    "owned_gift_id": owned_gift_id,
                },
            )
        )

    async def answer_callback_query(
        self,
        callback_query_id: str,
        *,
        text: str | None = None,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int | None = None,
    ) -> bool:
        """Unified alias for :meth:`answer_callback`."""
        return await self.answer_callback(
            callback_query_id,
            text=text,
            show_alert=show_alert,
            url=url,
            cache_time=cache_time,
        )

    def create_webhook_server(
        self,
        *,
        host: str = "0.0.0.0",
        port: int = 8080,
        path: str = "/webhook",
        secret_token: str | None = None,
    ) -> WebhookServer:
        """Create a zero-dependency asyncio WebhookServer bound to this adapter."""
        prof = RuntimeProfile.auto()
        return WebhookServer(
            self,
            host=host,
            port=port,
            path=path,
            secret_token=secret_token,
            max_queue_size=prof.webhook_queue_size,
            workers=prof.webhook_workers,
        )


class WebhookServer:
    """Zero-dependency asyncio HTTP/1.1 webhook server with bounded worker queue."""

    def __init__(
        self,
        adapter: BotAPIAdapter,
        *,
        host: str = "0.0.0.0",
        port: int = 8080,
        path: str = "/webhook",
        secret_token: str | None = None,
        max_body_bytes: int = 2 * 1024 * 1024,
        max_queue_size: int = 4096,
        workers: int = 8,
    ) -> None:
        self.adapter = adapter
        self.host = host
        self.port = int(port)
        self.path = "/" + path.lstrip("/")
        if secret_token is not None and secret_token == "":
            raise ValueError("secret_token must be non-empty when provided.")
        self.secret_token = secret_token
        self.max_body_bytes = max_body_bytes
        self.max_queue_size = max(1, int(max_queue_size))
        self.workers = max(1, int(workers))
        self._server: asyncio.AbstractServer | None = None
        self._work_queue: asyncio.Queue[dict[str, Any] | None] | None = None
        self._worker_tasks: list[asyncio.Task[Any]] = []

    @property
    def bound_port(self) -> int:
        if self._server and self._server.sockets:
            return int(self._server.sockets[0].getsockname()[1])
        return self.port

    async def _worker_loop(self, q: asyncio.Queue[dict[str, Any] | None]) -> None:
        while True:
            update = await q.get()
            try:
                if update is None:
                    return
                try:
                    event = self.adapter._normalize_update(update)
                    if event is not None:
                        await self.adapter._queue.put(event)
                except asyncio.CancelledError:
                    raise
                except Exception:
                    logger.exception("Failed to process webhook update")
            finally:
                q.task_done()

    async def start(self) -> None:
        if self._server is not None:
            return
        self._work_queue = asyncio.Queue(maxsize=self.max_queue_size)
        self._worker_tasks = [
            asyncio.create_task(self._worker_loop(self._work_queue))
            for _ in range(self.workers)
        ]
        self._server = await asyncio.start_server(
            self._handle_client,
            self.host,
            self.port,
        )

    async def stop(self) -> None:
        if self._server is None:
            return
        self._server.close()
        await self._server.wait_closed()
        self._server = None
        if self._work_queue is not None:
            try:
                await asyncio.wait_for(self._work_queue.join(), timeout=2.0)
            except (TimeoutError, asyncio.CancelledError):
                pass
            for _ in self._worker_tasks:
                try:
                    self._work_queue.put_nowait(None)
                except asyncio.QueueFull:
                    break
        if self._worker_tasks:
            done, pending = await asyncio.wait(self._worker_tasks, timeout=2.0)
            for task in pending:
                task.cancel()
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)
            self._worker_tasks.clear()
        self._work_queue = None

    async def _write_response(
        self,
        writer: asyncio.StreamWriter,
        status: int,
        reason: str,
        payload: dict[str, Any],
    ) -> None:
        body = _json_dumps(payload)
        head = (
            f"HTTP/1.1 {status} {reason}\r\n"
            "Content-Type: application/json\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n\r\n"
        ).encode("ascii")
        writer.write(head + body)
        await writer.drain()

    async def _handle_client(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        try:
            raw_head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), timeout=10.0)
        except Exception:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
            return

        try:
            header_text = raw_head.decode("latin-1")
            lines = header_text.split("\r\n")
            request_line = lines[0].split()
            if len(request_line) < 2:
                await self._write_response(writer, 400, "Bad Request", {"ok": False, "error": "malformed request"})
                return
            method, req_target = request_line[0].upper(), request_line[1].split("?", 1)[0]

            headers: dict[str, str] = {}
            content_length_seen = False
            transfer_encoding_seen = False
            for line in lines[1:]:
                if ":" in line:
                    k, v = line.split(":", 1)
                    key = k.strip().lower()
                    val = v.strip()
                    if key == "content-length":
                        if content_length_seen:
                            await self._write_response(
                                writer, 400, "Bad Request", {"ok": False, "error": "duplicate content-length"}
                            )
                            return
                        content_length_seen = True
                    elif key == "transfer-encoding":
                        transfer_encoding_seen = True
                    headers[key] = val

            if req_target == "/health" and method == "GET":
                await self._write_response(writer, 200, "OK", {"ok": True, "status": "healthy"})
                return

            if req_target != self.path:
                await self._write_response(writer, 404, "Not Found", {"ok": False, "error": "not found"})
                return

            if method != "POST":
                await self._write_response(writer, 405, "Method Not Allowed", {"ok": False, "error": "method not allowed"})
                return

            if self.secret_token:
                got_secret = headers.get("x-telegram-bot-api-secret-token") or ""
                if not hmac.compare_digest(
                    got_secret.encode("utf-8"), self.secret_token.encode("utf-8")
                ):
                    await self._write_response(writer, 403, "Forbidden", {"ok": False, "error": "invalid secret token"})
                    return

            if transfer_encoding_seen:
                await self._write_response(
                    writer,
                    400,
                    "Bad Request",
                    {"ok": False, "error": "transfer-encoding not supported"},
                )
                return

            raw_content_length = headers.get("content-length", "0")
            try:
                content_length = int(raw_content_length)
            except ValueError:
                await self._write_response(writer, 400, "Bad Request", {"ok": False, "error": "invalid content-length"})
                return
            if content_length < 0 or content_length > self.max_body_bytes:
                await self._write_response(writer, 413, "Payload Too Large", {"ok": False, "error": "payload too large"})
                return

            body = await asyncio.wait_for(reader.readexactly(content_length), timeout=10.0) if content_length else b"{}"
            update = _json_loads(body)
            if not isinstance(update, dict):
                await self._write_response(writer, 400, "Bad Request", {"ok": False, "error": "expected json object"})
                return

            if self._work_queue is not None:
                try:
                    self._work_queue.put_nowait(update)
                except asyncio.QueueFull:
                    await self._write_response(
                        writer,
                        503,
                        "Service Unavailable",
                        {"ok": False, "error": "webhook queue full"},
                    )
                    return
            else:
                event = self.adapter._normalize_update(update)
                if event is not None:
                    await self.adapter._queue.put(event)
            await self._write_response(writer, 200, "OK", {"ok": True})
        except Exception as exc:
            logger.warning("Webhook request error: %s", exc)
            try:
                await self._write_response(
                    writer, 400, "Bad Request", {"ok": False, "error": "bad request"}
                )
            except Exception:
                pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
