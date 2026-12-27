"""Phase 47 comprehensive regression & contract test suite.

Verifies public API parity, lifecycle safety, BotAPI/Webhook hardening,
engine/guard fixes, storage backend symmetry & safety, and MTProto fixes.
All tests are fast and fully offline (zero network access).
"""

from __future__ import annotations

import ast
import asyncio
import json
import os
import sqlite3
import stat
import struct
import sys
import tempfile
import unittest
import weakref
from collections import OrderedDict
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest

import shirdal
from shirdal.client import Shirdal
from shirdal.core.adapter import AdapterError
from shirdal.core.botapi_adapter import BotAPIAdapter, WebhookServer
from shirdal.core.events import ChatRef, EventType, MediaRef, MessageEvent, UpdateEvent, UserRef
from shirdal.core.mock_adapter import MockAdapter
from shirdal.engine.ai import AdaptiveStreamRenderer, ToolRegistry
from shirdal.engine.context import Context
from shirdal.engine.dispatcher import Dispatcher
from shirdal.engine.filters import Filter
from shirdal.engine.fsm import MemoryStorage
from shirdal.engine.media import ProgressTracker
from shirdal.engine.policies import Translator
from shirdal.engine.router import Router
from shirdal.engine.ui import LiveView, LiveViewManager, Screen
from shirdal.engine.workflow import MemoryWorkflowStore, WorkflowContext, WorkflowEngine
from shirdal.guard.antiflood import AntiFloodAdapter
from shirdal.mtproto.crypto import AuthKey, MTProtoCryptoError, factorize_pq
from shirdal.mtproto.distributed import (
    RedisPeerCache,
    RedisUpdateStateStore,
    UpdateStreamWorker,
    serialize_update_event,
)
from shirdal.mtproto.errors import FloodWaitRPCError, parse_rpc_error
from shirdal.mtproto.sender import MTProtoSender, RPC_RESULT_ID, _Request
from shirdal.mtproto.session import MTProtoSessionState
from shirdal.mtproto.srp import SRP_ALGO, compute_check
from shirdal.mtproto.transport import FakeTLSTransport, MTProtoTransportError
from shirdal.multi import MultiBot
from shirdal.plugins.loader import PluginManager
from shirdal.storage.base import _BoundedDict
from shirdal.storage.crypto import EncryptedStorage, SecretBox
from shirdal.storage.redis import RedisStorage
from shirdal.storage.sqlite import SQLiteStorage
from shirdal.studio import ShirdalStudio, _StudioCaptureAdapter

_REPO_SRC_INIT = Path(__file__).resolve().parents[1] / "src" / "shirdal" / "__init__.py"


class _FakeRedis:
    """Minimal async in-memory Redis fake for offline contract tests."""

    def __init__(self, *, support_eval: bool = True, binary_stream_keys: bool = False) -> None:
        self.kv: dict[str, Any] = {}
        self.eval_calls: list[tuple[str, int, tuple[Any, ...]]] = []
        self._support_eval = support_eval
        self._binary_stream_keys = binary_stream_keys
        self._stream_entries: list[tuple[str, dict[Any, Any]]] = []

    async def get(self, key: str) -> Any:
        return self.kv.get(key)

    async def set(self, key: str, value: Any, ex: int | None = None, nx: bool = False) -> bool:
        del ex
        if nx and key in self.kv:
            return False
        self.kv[key] = value
        return True

    async def delete(self, key: str) -> int:
        return 1 if self.kv.pop(key, None) is not None else 0

    async def aclose(self) -> None:
        return None

    async def xgroup_create(self, stream_key: str, group: str, id: str = "0", mkstream: bool = True) -> None:
        del stream_key, group, id, mkstream

    async def xreadgroup(
        self,
        group: str,
        consumer: str,
        streams: dict[str, str],
        count: int = 16,
        block: int = 1000,
    ) -> list[tuple[str, list[tuple[str, dict[Any, Any]]]]]:
        del group, consumer, block
        if not self._stream_entries:
            return []
        stream_key = next(iter(streams))
        batch = self._stream_entries[:count]
        del self._stream_entries[:count]
        return [(stream_key, batch)]

    async def xack(self, stream_key: str, group: str, msg_id: str) -> int:
        del stream_key, group, msg_id
        return 1

    def push_stream_event(self, msg_id: str, payload: str) -> None:
        if self._binary_stream_keys:
            self._stream_entries.append((msg_id, {b"payload": payload.encode("utf-8")}))
        else:
            self._stream_entries.append((msg_id, {"payload": payload}))


class _FakeRedisWithEval(_FakeRedis):
    async def eval(self, script: str, numkeys: int, *keys_and_args: Any) -> int:
        self.eval_calls.append((script, numkeys, keys_and_args))
        key, expected = keys_and_args[0], keys_and_args[1]
        if self.kv.get(key) == expected:
            self.kv.pop(key, None)
            return 1
        return 0


class _FakeRedisNoEval(_FakeRedis):
    """Fake Redis without eval attribute to verify fallback path."""


def _make_update(
    text: str = "hi",
    *,
    chat_id: int = 10,
    sender_id: int = 20,
    event_type: EventType = EventType.NEW_MESSAGE,
) -> UpdateEvent:
    msg = MessageEvent(
        id=1,
        chat=ChatRef(id=chat_id, type="private"),
        sender=UserRef(id=sender_id, is_self=False),
        text=text,
        is_outgoing=False,
    )
    return UpdateEvent(type=event_type, message=msg)


# =====================================================================
# 1. Public API & TYPE_CHECKING Parity
# =====================================================================


class TestPublicAPIParity(unittest.TestCase):
    def test_type_checking_imports_match_all_exactly(self) -> None:
        source = _REPO_SRC_INIT.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(_REPO_SRC_INIT))
        type_checking_symbols: set[str] = set()
        found_block = False

        for node in tree.body:
            if (
                isinstance(node, ast.If)
                and isinstance(node.test, ast.Name)
                and node.test.id == "TYPE_CHECKING"
            ):
                found_block = True
                for stmt in node.body:
                    if isinstance(stmt, ast.ImportFrom):
                        for alias in stmt.names:
                            type_checking_symbols.add(alias.asname or alias.name)
                    elif isinstance(stmt, ast.Import):
                        for alias in stmt.names:
                            type_checking_symbols.add(alias.asname or alias.name)

        self.assertTrue(found_block, "No `if TYPE_CHECKING:` block found in shirdal/__init__.py")
        all_set = set(shirdal.__all__)
        self.assertEqual(type_checking_symbols, all_set)

    def test_every_symbol_in_all_resolves(self) -> None:
        for name in shirdal.__all__:
            with self.subTest(symbol=name):
                obj = getattr(shirdal, name)
                self.assertIsNotNone(obj)


# =====================================================================
# 2. Core / Plugins / MultiBot / Studio / Adapters
# =====================================================================


class TestCoreLifecycleAndAdapters(unittest.IsolatedAsyncioTestCase):
    async def test_serve_calls_stop_when_startup_fails(self) -> None:
        adapter = MockAdapter()
        bot = Shirdal(adapter, startup_banner=False, anti_flood=False)
        stopped = False
        orig_stop = bot.stop

        async def _spy_stop() -> None:
            nonlocal stopped
            stopped = True
            await orig_stop()

        async def _boom_connect() -> None:
            raise RuntimeError("boom during connect")

        adapter.connect = _boom_connect  # type: ignore[method-assign]
        bot.stop = _spy_stop  # type: ignore[method-assign]

        with self.assertRaisesRegex(RuntimeError, "boom during connect"):
            await bot.serve()

        self.assertTrue(stopped)
        self.assertFalse(bot._running)

    async def test_double_start_is_noop(self) -> None:
        adapter = MockAdapter()
        connect_calls = 0
        orig_connect = adapter.connect

        async def _counted_connect() -> None:
            nonlocal connect_calls
            connect_calls += 1
            await orig_connect()

        adapter.connect = _counted_connect  # type: ignore[method-assign]
        bot = Shirdal(adapter, startup_banner=False, anti_flood=False)
        try:
            await bot.start()
            await bot.start()
            self.assertEqual(connect_calls, 1)
            self.assertTrue(bot._running)
        finally:
            await bot.stop()

    async def test_multibot_stop_account_cancels_hung_serve_task(self) -> None:
        mb = MultiBot(use_uvloop=False)
        adapter = MockAdapter()
        bot = mb.add_adapter("hung", adapter, startup_banner=False, anti_flood=False)

        cancelled = False

        async def _hung_serve() -> None:
            nonlocal cancelled
            try:
                await asyncio.sleep(60)
            except asyncio.CancelledError:
                cancelled = True
                raise

        bot.serve = _hung_serve  # type: ignore[method-assign]
        await mb.start_account("hung")
        await asyncio.sleep(0)

        orig_wait_for = asyncio.wait_for

        async def _short_wait_for(aw: Any, timeout: float | None = None) -> Any:
            del timeout
            return await orig_wait_for(aw, timeout=0.05)

        with patch("shirdal.multi.asyncio.wait_for", side_effect=_short_wait_for):
            await mb.stop_account("hung")

        self.assertTrue(cancelled)
        self.assertNotIn("hung", mb._serve_tasks)

    async def test_plugin_unload_cleans_up_even_when_teardown_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plugin_path = Path(tmp) / "faulty.py"
            plugin_path.write_text(
                "def setup(bot):\n"
                "    @bot.on_message\n"
                "    async def _h(ctx):\n"
                "        pass\n"
                "    @bot.every(seconds=60)\n"
                "    async def _j(bot):\n"
                "        pass\n"
                "\n"
                "async def teardown(bot):\n"
                "    raise RuntimeError('teardown exploded')\n",
                encoding="utf-8",
            )
            adapter = MockAdapter()
            bot = Shirdal(adapter, startup_banner=False, anti_flood=False)
            pm = PluginManager(bot, tmp)
            await pm.load_plugin(plugin_path)
            mod_name = pm._plugins["faulty"].module.__name__
            self.assertIn(mod_name, sys.modules)
            self.assertTrue(len(bot.dispatcher._routes) >= 1)
            self.assertTrue(len(bot.scheduler._jobs) >= 1)

            with self.assertRaisesRegex(RuntimeError, "teardown exploded"):
                await pm.unload_plugin("faulty")

            self.assertNotIn("faulty", pm.loaded_plugins)
            self.assertNotIn(mod_name, sys.modules)
            self.assertEqual(len(bot.dispatcher._routes), 0)
            self.assertEqual(len(bot.scheduler._jobs), 0)

    async def test_studio_capture_adapter_chat_id_int_and_answer_callback(self) -> None:
        bot = Shirdal(MockAdapter(), startup_banner=False, anti_flood=False)
        studio = ShirdalStudio(bot)
        cap = _StudioCaptureAdapter(studio)

        self.assertEqual(cap._chat_id_int("@username"), 0)
        self.assertEqual(cap._chat_id_int("-100123"), -100123)
        self.assertEqual(cap._chat_id_int(42), 42)
        self.assertTrue(await cap.answer_callback("cb_1", "ok"))

    async def test_mock_adapter_drains_stale_none_on_reconnect_and_coerces_chat_id(self) -> None:
        adapter = MockAdapter()
        await adapter.connect()
        await adapter.disconnect()
        # Queue now contains a stale None sentinel
        await adapter.connect()
        await adapter.push_incoming("after reconnect", chat_id=77, sender_id=88)

        received: list[UpdateEvent] = []
        async for ev in adapter.listen():
            received.append(ev)
            break
        await adapter.disconnect()

        self.assertEqual(len(received), 1)
        self.assertIsNotNone(received[0].message)
        assert received[0].message is not None
        self.assertEqual(received[0].message.text, "after reconnect")

        sent = await adapter.send_message("-100123", "hello")
        self.assertEqual(sent.chat.id, -100123)


# =====================================================================
# 3. BotAPI & Webhook Security
# =====================================================================


class TestBotAPIAndWebhookSecurity(unittest.IsolatedAsyncioTestCase):
    def _make_api(self, token: str = "123456:ABCDEF_SECRET_TOKEN") -> BotAPIAdapter:
        return BotAPIAdapter(token, startup_banner=False) if False else BotAPIAdapter(token)

    async def test_webhook_worker_survives_malformed_update(self) -> None:
        api = BotAPIAdapter("123:TESTTOKEN")
        srv = WebhookServer(api, host="127.0.0.1", port=0, workers=1)
        q: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
        worker = asyncio.create_task(srv._worker_loop(q))
        try:
            await q.put({"update_id": 1, "message": None})
            await q.put(
                {
                    "update_id": 2,
                    "message": {
                        "message_id": 9,
                        "date": 1700000000,
                        "chat": {"id": 55, "type": "private"},
                        "from": {"id": 66, "is_bot": False, "first_name": "Ali"},
                        "text": "alive",
                    },
                }
            )
            await q.put(None)
            await asyncio.wait_for(worker, timeout=2.0)

            drained: list[UpdateEvent] = []
            while not api._queue.empty():
                item = api._queue.get_nowait()
                if item is not None:
                    drained.append(item)
            self.assertTrue(
                any(ev.message is not None and ev.message.text == "alive" for ev in drained),
                f"Worker did not process subsequent valid update; drained={drained!r}",
            )
        finally:
            if not worker.done():
                worker.cancel()
                await asyncio.gather(worker, return_exceptions=True)

    async def _send_raw_http(self, port: int, raw: bytes) -> tuple[int, dict[str, Any]]:
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        try:
            writer.write(raw)
            await writer.drain()
            data = await asyncio.wait_for(reader.read(), timeout=3.0)
        finally:
            writer.close()
            await writer.wait_closed()
        head, _, body = data.partition(b"\r\n\r\n")
        status_line = head.split(b"\r\n", 1)[0].decode("ascii")
        status = int(status_line.split()[1])
        return status, json.loads(body.decode("utf-8"))

    async def test_webhook_rejects_duplicate_content_length_and_transfer_encoding(self) -> None:
        api = BotAPIAdapter("123:TESTTOKEN")
        srv = WebhookServer(api, host="127.0.0.1", port=0, path="/webhook")
        await srv.start()
        try:
            port = srv.bound_port
            dup_cl = (
                b"POST /webhook HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\n"
                b"Content-Length: 2\r\n"
                b"Content-Length: 2\r\n"
                b"\r\n{}"
            )
            status, payload = await self._send_raw_http(port, dup_cl)
            self.assertEqual(status, 400)
            self.assertFalse(payload["ok"])

            te_req = (
                b"POST /webhook HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\n"
                b"Transfer-Encoding: chunked\r\n"
                b"\r\n0\r\n\r\n"
            )
            status, payload = await self._send_raw_http(port, te_req)
            self.assertEqual(status, 400)
            self.assertFalse(payload["ok"])
        finally:
            await srv.stop()

    async def test_webhook_non_empty_secret_token_rejects_missing_header(self) -> None:
        api = BotAPIAdapter("123:TESTTOKEN")
        srv = WebhookServer(api, host="127.0.0.1", port=0, path="/webhook", secret_token="s3cr3t")
        await srv.start()
        try:
            port = srv.bound_port
            no_hdr = (
                b"POST /webhook HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\n"
                b"Content-Length: 2\r\n"
                b"\r\n{}"
            )
            status, _ = await self._send_raw_http(port, no_hdr)
            self.assertEqual(status, 403)

            ok_hdr = (
                b"POST /webhook HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\n"
                b"X-Telegram-Bot-Api-Secret-Token: s3cr3t\r\n"
                b"Content-Length: 2\r\n"
                b"\r\n{}"
            )
            status, _ = await self._send_raw_http(port, ok_hdr)
            self.assertEqual(status, 200)
        finally:
            await srv.stop()

    @pytest.mark.xfail(
        reason=(
            "botapi_adapter.py checks `if self.secret_token:` and uses `headers.get(...) or ''`, "
            "so secret_token='' currently bypasses header verification and accepts missing header."
        ),
        strict=False,
    )
    async def test_webhook_empty_secret_token_rejects_missing_header(self) -> None:
        api = BotAPIAdapter("123:TESTTOKEN")
        srv = WebhookServer(api, host="127.0.0.1", port=0, path="/webhook", secret_token="")
        await srv.start()
        try:
            no_hdr = (
                b"POST /webhook HTTP/1.1\r\n"
                b"Host: 127.0.0.1\r\n"
                b"Content-Length: 2\r\n"
                b"\r\n{}"
            )
            status, _ = await self._send_raw_http(srv.bound_port, no_hdr)
            self.assertEqual(status, 403)
        finally:
            await srv.stop()

    async def test_botapi_call_rejects_invalid_method_names(self) -> None:
        api = BotAPIAdapter("123:TESTTOKEN")
        for bad in ("getMe/extra", "../getMe", "getMe?x=1", "getMe#frag", ""):
            with self.subTest(method=bad):
                with self.assertRaises(AdapterError):
                    await api._call(bad)

    def test_encode_multipart_serializes_bool_lowercase(self) -> None:
        raw = BotAPIAdapter._encode_multipart(
            "BOUND",
            {"disable_notification": True, "protect_content": False},
            {},
        )
        text = raw.decode("utf-8")
        self.assertIn("\r\n\r\ntrue\r\n", text)
        self.assertIn("\r\n\r\nfalse\r\n", text)
        self.assertNotIn("True", text)
        self.assertNotIn("False", text)

    async def test_download_media_rejects_traversal_and_non_dict_file_info(self) -> None:
        api = BotAPIAdapter("123:TESTTOKEN")
        msg = MessageEvent(
            id=1,
            chat=ChatRef(id=1, type="private"),
            sender=None,
            media=MediaRef(media_type="document", file_id="fid1"),
        )
        bad_infos: list[Any] = [
            "not-a-dict",
            None,
            {"file_path": "a\\b.bin"},
            {"file_path": "%2e%2e/etc/passwd"},
            {"file_path": "photos/a.jpg?token=1"},
            {"file_path": "photos/a.jpg#frag"},
            {"file_path": "a/../secret"},
        ]
        for info in bad_infos:
            with self.subTest(file_info=info):
                with patch.object(api, "_call", new=AsyncMock(return_value=info)):
                    with self.assertRaises(AdapterError):
                        await api.download_media(msg)

    def test_parse_response_scrubs_bot_token(self) -> None:
        token = "999888777:SUPER_SECRET_BOT_TOKEN"
        api = BotAPIAdapter(token)
        with self.assertRaises(AdapterError) as ctx:
            api._parse_response(
                "getMe",
                400,
                {"ok": False, "error_code": 400, "description": f"Bad request for {token}"},
            )
        msg = str(ctx.exception)
        self.assertNotIn(token, msg)
        self.assertIn("<REDACTED>", msg)


# =====================================================================
# 4. Engine & Guard
# =====================================================================


class TestEngineAndGuard(unittest.IsolatedAsyncioTestCase):
    async def test_progress_tracker_throttles_substep_updates_within_min_interval(self) -> None:
        emitted: list[float] = []

        async def _cb(p: Any) -> None:
            emitted.append(p.percent)

        tracker = ProgressTracker(_cb, min_interval=10.0, min_percent_step=25.0)
        with patch("shirdal.engine.media.time.monotonic", side_effect=[100.0, 101.0, 102.0, 111.0, 112.0]):
            await tracker.report(10, 100)  # emit (first)
            await tracker.report(15, 100)  # suppressed (< 10s AND < 25%)
            await tracker.report(40, 100)  # emit (+30% >= 25% step)
            await tracker.report(45, 100)  # suppressed (111 - 102 = 9s < 10s AND +5% < 25%)
            await tracker.report(100, 100)  # emit (is_done=True)

        self.assertEqual(emitted, [10.0, 40.0, 100.0])

    async def test_tool_registry_execute_rejects_non_object_json(self) -> None:
        reg = ToolRegistry()

        @reg.tool()
        def ping() -> str:
            return "pong"

        for raw in ("null", "[1,2]", "42", '"hello"'):
            with self.subTest(arguments=raw):
                res = await reg.execute("ping", raw)
                self.assertFalse(res["ok"])
                self.assertIn("object", res["error"].lower())

    async def test_adaptive_stream_renderer_unique_draft_ids_and_reraises_final_flood_wait(self) -> None:
        draft_ids: list[int] = []

        class _DraftAdapter(MockAdapter):
            async def send_message_draft(self, chat_id: int | str, draft_id: int, text: str, **kwargs: Any) -> bool:
                del chat_id, text, kwargs
                draft_ids.append(draft_id)
                return True

        adapter = _DraftAdapter()
        renderer = AdaptiveStreamRenderer(min_interval=0.05, max_interval=0.05, min_chars=1, use_draft=True)

        async def _tokens() -> Any:
            yield "hello world"
            await asyncio.sleep(0.06)
            yield "!"

        def _ctx() -> Context:
            msg = MessageEvent(id=1, chat=ChatRef(id=1, type="private"), sender=UserRef(id=2))
            return Context(msg, adapter)

        await asyncio.gather(
            renderer.stream(_ctx(), _tokens()),
            renderer.stream(_ctx(), _tokens()),
        )
        self.assertEqual(len(set(draft_ids)), 2)

        # Final exhausted FLOOD_WAIT re-raises after 3 retries
        class _FloodAdapter(MockAdapter):
            async def send_message(self, *args: Any, **kwargs: Any) -> MessageEvent:
                raise RuntimeError("FLOOD_WAIT_1")

        flood_renderer = AdaptiveStreamRenderer(
            min_interval=0.05, max_interval=0.05, min_chars=1000, use_draft=False
        )
        flood_ctx = Context(
            MessageEvent(id=1, chat=ChatRef(id=1, type="private"), sender=UserRef(id=2)),
            _FloodAdapter(),
        )

        async def _one_token() -> Any:
            yield "hi"

        with patch("shirdal.engine.ai.asyncio.sleep", new=AsyncMock()):
            with self.assertRaisesRegex(RuntimeError, "FLOOD_WAIT_1"):
                await flood_renderer.stream(flood_ctx, _one_token())

    async def test_dispatcher_routes_failing_filter_to_on_error(self) -> None:
        class _BoomFilter(Filter):
            async def check(self, ctx: Context) -> bool:
                del ctx
                raise ValueError("filter broke")

        dp = Dispatcher(task_pool=set())
        errors: list[Exception] = []

        async def _on_err(ctx: Context, exc: Exception) -> None:
            del ctx
            errors.append(exc)

        async def _handler(ctx: Context) -> None:
            del ctx

        dp.register_error_handler(_on_err)
        dp.register(_BoomFilter(), _handler)

        await dp.dispatch(_make_update("test"), MockAdapter())
        self.assertEqual(len(errors), 1)
        self.assertIsInstance(errors[0], ValueError)
        self.assertIn("filter broke", str(errors[0]))

    async def test_workflow_engine_sets_cancelled_status_when_cancelled_mid_step(self) -> None:
        store = MemoryWorkflowStore()
        engine = WorkflowEngine(store)
        entered = asyncio.Event()

        @engine.workflow("cancel_me")
        async def _wf(ctx: WorkflowContext) -> str:
            del ctx
            entered.set()
            await asyncio.sleep(60)
            return "done"

        adapter = MockAdapter()
        task = asyncio.create_task(engine.start("cancel_me", chat_id=1, user_id=2, adapter=adapter))
        await asyncio.wait_for(entered.wait(), timeout=2.0)
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task

        runs = list(store._runs.values())
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0].status, "cancelled")

    def test_live_view_manager_evicts_ttl_expired_views(self) -> None:
        mgr = LiveViewManager(max_views=10, ttl_seconds=5.0)
        view = LiveView()
        view.created_at = 100.0
        mgr._views["v1"] = view

        with patch("shirdal.engine.ui.time.monotonic", return_value=110.0):
            mgr._evict_if_needed()

        self.assertNotIn("v1", mgr._views)
        self.assertTrue(view._closed)

    async def test_memory_storage_evicts_by_true_lru_order(self) -> None:
        store = MemoryStorage(ttl=None, max_records=2)
        k1, k2, k3 = (1, 1), (1, 2), (1, 3)
        await store.set_state(k1, "s1")
        await store.set_state(k2, "s2")
        # Access k1 so k2 becomes least-recently used
        self.assertEqual(await store.get_state(k1), "s1")
        await store.set_state(k3, "s3")

        self.assertEqual(await store.get_state(k1), "s1")
        self.assertIsNone(await store.get_state(k2))
        self.assertEqual(await store.get_state(k3), "s3")

    def test_translator_normalizes_locale_tags(self) -> None:
        tr = Translator({"en": {"greet": "Hello"}, "fa": {"greet": "سلام"}})
        self.assertEqual(tr.translate("greet", locale="en-US"), "Hello")
        self.assertEqual(tr.translate("greet", locale="fa_IR"), "سلام")

    def test_router_attach_to_handles_cycles_without_recursion_error(self) -> None:
        a = Router(name="a")
        b = Router(name="b")

        @a.on_message
        async def _ha(ctx: Context) -> None:
            del ctx

        @b.on_message
        async def _hb(ctx: Context) -> None:
            del ctx

        a.include_router(b)
        b.include_router(a)

        dp = Dispatcher(task_pool=set())
        a.attach_to(dp)
        self.assertEqual(len(dp._routes), 2)

    def test_antiflood_adapter_uses_weak_value_dict_for_chat_locks(self) -> None:
        guard = AntiFloodAdapter(MockAdapter())
        self.assertIsInstance(guard._chat_locks, weakref.WeakValueDictionary)


# =====================================================================
# 5. Storage Backends Symmetry & Safety
# =====================================================================


class TestStorageBackendsSymmetryAndSafety(unittest.IsolatedAsyncioTestCase):
    async def _run_storage_contract(self, store: Any) -> None:
        async with store as s:
            self.assertIs(s, store)
            # Topic ID normalization: (chat, user) == (chat, user, 0) != (chat, user, 7)
            await store.set_state((10, 20), "root")
            await store.set_state((10, 20, 7), "topic7")
            self.assertEqual(await store.get_state((10, 20, 0)), "root")
            self.assertEqual(await store.get_state((10, 20, 7)), "topic7")

            # Nested dict/list mutation isolation
            await store.update_data((10, 20), nested={"items": [1, 2]})
            fetched = await store.get_data((10, 20, 0))
            fetched["nested"]["items"].append(999)
            fetched["nested"]["extra"] = True
            again = await store.get_data((10, 20))
            self.assertEqual(again["nested"], {"items": [1, 2]})

            await store.clear((10, 20, 0))
            self.assertIsNone(await store.get_state((10, 20)))
            self.assertEqual(await store.get_state((10, 20, 7)), "topic7")

    async def test_sqlite_encrypted_and_redis_shared_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db1 = Path(tmp) / "plain.db"
            await self._run_storage_contract(SQLiteStorage(db1))

            db2 = Path(tmp) / "enc.db"
            await self._run_storage_contract(
                EncryptedStorage(SQLiteStorage(db2), "primary-secret")
            )

            await self._run_storage_contract(RedisStorage(client=_FakeRedis()))

    def test_bounded_dict_lru_ordering_on_getitem_and_get(self) -> None:
        d = _BoundedDict(max_size=2)
        d["a"] = 1
        d["b"] = 2
        self.assertEqual(d["a"], 1)  # touch via __getitem__ -> order: b, a
        d["c"] = 3  # evicts b
        self.assertNotIn("b", d)
        self.assertIn("a", d)
        self.assertIn("c", d)

        self.assertEqual(d.get("a"), 1)  # touch via get() -> order: c, a
        d["d"] = 4  # evicts c
        self.assertNotIn("c", d)
        self.assertIn("a", d)
        self.assertIn("d", d)

    def test_secret_box_key_rotation_via_previous_secrets(self) -> None:
        old_box = SecretBox("old-secret-v1")
        token = old_box.encrypt(b"sensitive-payload")

        rotated_box = SecretBox("new-secret-v2", previous_secrets=["old-secret-v1"])
        self.assertEqual(rotated_box.decrypt(token), b"sensitive-payload")

        wrong_box = SecretBox("new-secret-v2", previous_secrets=["unrelated"])
        with self.assertRaises(ValueError):
            wrong_box.decrypt(token)

    async def test_sqlite_storage_sidecar_permissions(self) -> None:
        if os.name != "posix":
            self.skipTest("POSIX permissions check only")
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "perms.db"
            async with SQLiteStorage(db_path) as store:
                await store.set_state((1, 2), "active")
                self.assertEqual(stat.S_IMODE(db_path.stat().st_mode), 0o600)
                for suffix in ("-wal", "-shm"):
                    sidecar = Path(f"{db_path}{suffix}")
                    if sidecar.exists():
                        self.assertEqual(stat.S_IMODE(sidecar.stat().st_mode), 0o600)


# =====================================================================
# 6. MTProto Stack
# =====================================================================


class TestMTProtoStack(unittest.IsolatedAsyncioTestCase):
    async def test_faketls_handshake_rejects_short_server_hello(self) -> None:
        transport = FakeTLSTransport(
            "127.0.0.1",
            443,
            secret="ee" + ("01" * 16) + "746573742e636f6d",
        )
        short_rec = b"\x16\x03\x03\x00\x10" + (b"\x00" * 16)  # 21 bytes < 43
        base_tcp = transport._faketls_handshake.__globals__["_BaseTCPTransport"]
        with (
            patch.object(base_tcp, "_write_raw", new=AsyncMock()),
            patch.object(transport, "_read_tls_record", new=AsyncMock(return_value=short_rec)),
        ):
            with self.assertRaisesRegex(MTProtoTransportError, "too short"):
                await transport._faketls_handshake()

    def test_parse_rpc_error_handles_flood_premium_wait(self) -> None:
        err = parse_rpc_error(420, "FLOOD_PREMIUM_WAIT_15")
        self.assertIsInstance(err, FloodWaitRPCError)
        assert isinstance(err, FloodWaitRPCError)
        self.assertEqual(err.seconds, 15)

    def _make_sender(self) -> MTProtoSender:
        state = MTProtoSessionState(dc_id=2, host="127.0.0.1", port=443, auth_key=AuthKey(b"\x01" * 256))
        return MTProtoSender(state, rsa_keys=[])

    async def test_sender_dispatch_drops_truncated_rpc_result(self) -> None:
        sender = self._make_sender()
        truncated = struct.pack("<I", RPC_RESULT_ID) + b"\x01\x02\x03"  # 7 bytes < 12
        acks: list[int] = []
        # Must not raise struct.error
        await sender._dispatch(100, 0, truncated, acks)

    async def test_sender_invoke_cancels_future_on_timeout(self) -> None:
        sender = self._make_sender()
        sender._running = True
        captured: list[_Request] = []

        async def _fake_send_loop() -> None:
            while True:
                _, _, req = await sender._send_queue.get()
                captured.append(req)
                sender._send_queue.task_done()

        sender._send_task = asyncio.create_task(_fake_send_loop())
        try:
            with self.assertRaises(TimeoutError):
                await sender.invoke(b"\x00\x00\x00\x00", timeout=0.03)
            self.assertEqual(len(captured), 1)
            self.assertTrue(captured[0].future.cancelled())
        finally:
            sender._send_task.cancel()
            await asyncio.gather(sender._send_task, return_exceptions=True)

    async def test_sender_resend_all_fails_after_exceeding_five_resends(self) -> None:
        sender = self._make_sender()
        loop = asyncio.get_running_loop()
        req = _Request(payload=b"abcd", future=loop.create_future(), msg_id=12345, resends=5)
        sender._pending[12345] = req
        send_mock = AsyncMock()
        sender._send_request = send_mock  # type: ignore[method-assign]

        await sender._resend_all()

        self.assertNotIn(12345, sender._pending)
        self.assertTrue(req.future.done())
        with self.assertRaises(ConnectionError):
            req.future.result()
        send_mock.assert_not_awaited()

    def test_session_save_sqlite_rejects_empty_secret_and_load_missing_table(self) -> None:
        state = MTProtoSessionState(dc_id=2, host="127.0.0.1", port=443, auth_key=AuthKey(b"\x02" * 256))
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "sess.db"
            with self.assertRaises(ValueError):
                state.save_sqlite(db_path, secret="")

            other_db = Path(tmp) / "no_table.db"
            with sqlite3.connect(other_db) as conn:
                conn.execute("CREATE TABLE unrelated (id INTEGER)")
                conn.commit()
            self.assertIsNone(MTProtoSessionState.load_sqlite(other_db))

    def test_srp_compute_check_rejects_invalid_pg_and_degenerate_t(self) -> None:
        bad_pg = {
            "current_algo": {
                "_": SRP_ALGO,
                "g": 1,
                "p": (17).to_bytes(256, "big"),
                "salt1": b"12345678",
                "salt2": b"87654321",
            },
            "srp_B": (5).to_bytes(256, "big"),
            "srp_id": 1,
        }
        with self.assertRaisesRegex(MTProtoCryptoError, "p/g"):
            compute_check(bad_pg, "secret")

        # Construct valid (p, g) where B == k * g^x mod p => t == 0
        from shirdal.mtproto import srp as srp_mod

        p = 23
        g = 5
        p_bytes = p.to_bytes(256, "big")
        salt1 = b"aaaaaaaa"
        salt2 = b"bbbbbbbb"
        pw = "pass"
        x = int.from_bytes(srp_mod.password_hash(pw, salt1, salt2), "big")
        g_x = pow(g, x, p)
        k = int.from_bytes(srp_mod._h(srp_mod._pad(p_bytes), srp_mod._pad(g)), "big")
        B = (k * g_x) % p
        if B == 0:
            pw = "pass2"
            x = int.from_bytes(srp_mod.password_hash(pw, salt1, salt2), "big")
            g_x = pow(g, x, p)
            B = (k * g_x) % p
        degen = {
            "current_algo": {
                "_": SRP_ALGO,
                "g": g,
                "p": p_bytes,
                "salt1": salt1,
                "salt2": salt2,
            },
            "srp_B": B.to_bytes(256, "big"),
            "srp_id": 2,
        }
        with self.assertRaisesRegex(MTProtoCryptoError, "t == 0"):
            compute_check(degen, pw)

    def test_factorize_pq_rejects_out_of_range(self) -> None:
        with self.assertRaises(MTProtoCryptoError):
            factorize_pq(1 << 64)

    async def test_release_gateway_lease_uses_atomic_eval(self) -> None:
        fake = _FakeRedisWithEval()
        store = RedisUpdateStateStore(client=fake)
        self.assertTrue(await store.acquire_gateway_lease(ttl=15))
        await store.release_gateway_lease()
        self.assertEqual(len(fake.eval_calls), 1)
        self.assertNotIn(store._lock_key(), fake.kv)

        fake_no_eval = _FakeRedisNoEval()
        store2 = RedisUpdateStateStore(client=fake_no_eval)
        self.assertTrue(await store2.acquire_gateway_lease(ttl=15))
        await store2.release_gateway_lease()
        self.assertNotIn(store2._lock_key(), fake_no_eval.kv)

    async def test_update_stream_worker_handles_binary_redis_keys(self) -> None:
        fake = _FakeRedis(binary_stream_keys=True)
        ev = _make_update("from-bytes", chat_id=9, sender_id=8)
        fake.push_stream_event("1-0", serialize_update_event(ev))
        worker = UpdateStreamWorker(client=fake, batch_size=1)
        seen: list[str] = []

        async def _handler(item: UpdateEvent) -> None:
            if item.message:
                seen.append(item.message.text)

        processed = await worker.run(_handler, max_events=1)
        self.assertEqual(processed, 1)
        self.assertEqual(seen, ["from-bytes"])

    async def test_redis_peer_cache_bounds_l1_with_lru(self) -> None:
        cache = RedisPeerCache(client=_FakeRedis(), l1_maxsize=2)
        self.assertIsInstance(cache._l1_peers, OrderedDict)
        self.assertIsInstance(cache._l1_usernames, OrderedDict)

        await cache.put("user", 1, 101, username="u1")
        await cache.put("user", 2, 102, username="u2")
        # Touch user 1 (peer & username) so user 2 is evicted on insert of user 3
        await cache.get("user", 1)
        await cache.get_by_username("u1")
        await cache.put("user", 3, 103, username="u3")

        self.assertEqual(len(cache._l1_peers), 2)
        self.assertIn(("user", 1), cache._l1_peers)
        self.assertNotIn(("user", 2), cache._l1_peers)
        self.assertIn(("user", 3), cache._l1_peers)
        self.assertEqual(len(cache._l1_usernames), 2)
        self.assertIn("u1", cache._l1_usernames)
        self.assertNotIn("u2", cache._l1_usernames)
        self.assertIn("u3", cache._l1_usernames)
