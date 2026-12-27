from __future__ import annotations

import asyncio
import tempfile
import typing
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from shirdal.client import Shirdal
from shirdal.core.botapi_adapter import BotAPIAdapter, WebhookServer
from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.engine.context import Context
from shirdal.engine.policies import require_role
from shirdal.mtproto.tl_runtime import get_schema


class TestAuditFixes(unittest.TestCase):
    def test_guest_message_in_default_allowed_updates(self) -> None:
        api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
        self.assertIn("guest_message", api._allowed_updates)

    def test_encode_multipart_accepts_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "hello.txt"
            p.write_bytes(b"hello-world")
            body = BotAPIAdapter._encode_multipart(
                "BOUNDARY123",
                {"caption": "hi"},
                {"document": ("hello.txt", p, "text/plain")},
            )
            self.assertIn(b"hello-world", body)
            self.assertIn(b'filename="hello.txt"', body)

    def test_widget_query_preserves_message_and_chat(self) -> None:
        api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
        upd = {
            "update_id": 1,
            "widget_query": {
                "id": "wq_1",
                "from": {"id": 42, "first_name": "Ali"},
                "data": "click:1",
                "message": {
                    "message_id": 77,
                    "chat": {"id": -10012345, "type": "supergroup", "title": "Devs"},
                    "date": 1700000000,
                    "text": "widget msg",
                },
            },
        }
        event = api._normalize_update(upd)
        assert event is not None and event.message is not None
        self.assertEqual(event.type, EventType.CALLBACK_QUERY)
        self.assertEqual(event.message.id, 77)
        self.assertEqual(event.message.chat.id, -10012345)
        self.assertEqual(event.message.chat.type, "supergroup")
        assert event.message.sender is not None
        self.assertEqual(event.message.sender.id, 42)
        self.assertEqual(event.message.callback_id, "wq_1")
        self.assertEqual(event.message.callback_data, "click:1")

    def test_shared_widget_query_preserves_chat_and_message_id(self) -> None:
        api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
        upd = {
            "update_id": 2,
            "shared_widget_query": {
                "id": "swq_2",
                "from": {"id": 42},
                "chat": {"id": -100999, "type": "group", "title": "Team"},
                "message_id": 55,
                "data": "act",
            },
        }
        event = api._normalize_update(upd)
        assert event is not None and event.message is not None
        self.assertEqual(event.message.id, 55)
        self.assertEqual(event.message.chat.id, -100999)
        self.assertEqual(event.message.chat.type, "group")

    def test_shirdal_type_hints_import_classvar(self) -> None:
        hints = typing.get_type_hints(Shirdal)
        self.assertIn("_gc_frozen_once", hints)

    def test_botapi_reconnect_recreates_executor_and_drains_sentinel(self) -> None:
        async def run() -> None:
            api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False, http_backend="stdlib")
            with patch.object(api, "_poll_loop", new=AsyncMock(return_value=None)):
                await api.connect()
                await api.disconnect()
                self.assertTrue(api._executor_shutdown)
                # Put a normal event after the sentinel to verify sentinel is drained
                sample = UpdateEvent(
                    type=EventType.RAW,
                    message=MessageEvent(id=1, chat=ChatRef(id=1), sender=UserRef(id=1)),
                )
                api._queue.put_nowait(sample)
                await api.connect()
                self.assertFalse(api._executor_shutdown)
                got = api._queue.get_nowait()
                self.assertIs(got, sample)
                await api.disconnect()

        asyncio.run(run())

    def test_signal_shutdown_does_not_deadlock_on_full_queue(self) -> None:
        api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
        api._queue = asyncio.Queue(maxsize=1)
        api._queue.put_nowait(UpdateEvent(type=EventType.RAW))
        api._signal_shutdown()
        self.assertIsNone(api._queue.get_nowait())

    def test_webhook_server_stop_does_not_deadlock_on_full_queue(self) -> None:
        async def run() -> None:
            api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
            srv = WebhookServer(api, host="127.0.0.1", port=0, max_queue_size=1, workers=1)
            await srv.start()
            assert srv._work_queue is not None
            # Saturate queue
            srv._work_queue.put_nowait({"update_id": 1})
            await asyncio.wait_for(srv.stop(), timeout=3.0)

        asyncio.run(run())

    def test_webhook_server_invalid_content_length_and_secret(self) -> None:
        async def run() -> None:
            api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
            srv = WebhookServer(api, host="127.0.0.1", port=0, secret_token="s3cr3t")
            await srv.start()
            try:
                # Wrong secret -> 403
                r, w = await asyncio.open_connection("127.0.0.1", srv.bound_port)
                w.write(
                    b"POST /webhook HTTP/1.1\r\nHost: localhost\r\n"
                    b"X-Telegram-Bot-Api-Secret-Token: wrong\r\n"
                    b"Content-Length: 2\r\n\r\n{}"
                )
                await w.drain()
                resp = await r.read()
                w.close()
                self.assertIn(b"403 Forbidden", resp)

                # Invalid content-length -> 400 invalid content-length
                r, w = await asyncio.open_connection("127.0.0.1", srv.bound_port)
                w.write(
                    b"POST /webhook HTTP/1.1\r\nHost: localhost\r\n"
                    b"X-Telegram-Bot-Api-Secret-Token: s3cr3t\r\n"
                    b"Content-Length: abc\r\n\r\n"
                )
                await w.drain()
                resp = await r.read()
                w.close()
                self.assertIn(b"400 Bad Request", resp)
                self.assertIn(b"invalid content-length", resp)
            finally:
                await srv.stop()

        asyncio.run(run())

    def test_require_role_awaits_task(self) -> None:
        async def run() -> None:
            async def fetch_roles(_ctx: Context) -> set[str]:
                await asyncio.sleep(0)
                return {"admin"}

            def resolver(ctx: Context) -> asyncio.Task[set[str]]:
                return asyncio.create_task(fetch_roles(ctx))

            @require_role("admin", resolver=resolver)
            async def handler(_ctx: Context) -> str:
                return "ok"

            msg = MessageEvent(id=1, chat=ChatRef(id=1), sender=UserRef(id=1))
            ctx = Context(msg, BotAPIAdapter(bot_token="123456:TEST", fetch_me=False))
            self.assertEqual(await handler(ctx), "ok")

        asyncio.run(run())

    def test_mtproto_schema_layer_237(self) -> None:
        schema = get_schema()
        self.assertGreaterEqual(schema.layer, 237)
        self.assertGreater(len(schema.ctors), 1700)
        self.assertGreater(len(schema.funcs), 900)

    def test_plugin_unload_removes_exact_sys_modules_key(self) -> None:
        import sys
        from shirdal.core.mock_adapter import MockAdapter
        from shirdal.plugins.loader import PluginManager

        async def run() -> None:
            bot = Shirdal(adapter=MockAdapter())
            with tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / "sample_plug.py"
                p.write_text("def setup(bot):\n    pass\n", encoding="utf-8")
                pm = PluginManager(bot, tmp)
                await pm.load_plugin(p)
                expected_key = f"shirdal_plugin_{id(bot):x}_sample_plug"
                self.assertIn(expected_key, sys.modules)
                self.assertTrue(await pm.unload_plugin("sample_plug"))
                self.assertNotIn(expected_key, sys.modules)

        asyncio.run(run())

    def test_encode_multipart_escapes_headers_and_crlf(self) -> None:
        body = BotAPIAdapter._encode_multipart(
            "BND",
            {'fi"eld\r\n': "val"},
            {'do"c\r\n': ('a"b\r\n.txt', b"data", "text/plain\r\nX-Evil: 1")},
        )
        self.assertNotIn(b"\r\nX-Evil:", body)
        self.assertIn(b'name="fi\\"eld"', body)
        self.assertIn(b'filename="a\\"b.txt"', body)

    def test_fsm_key_normalization(self) -> None:
        from shirdal.storage.base import normalize_fsm_key
        from shirdal.storage.redis import RedisStorage

        self.assertEqual(normalize_fsm_key((1, 2)), (1, 2, 0))
        self.assertEqual(normalize_fsm_key((1, 2, 0)), (1, 2, 0))
        self.assertEqual(normalize_fsm_key((1, 2, 9)), (1, 2, 9))

        rs = RedisStorage(client=object())
        self.assertEqual(rs._fsm_key((1, 2)), rs._fsm_key((1, 2, 0)))
        self.assertNotEqual(rs._fsm_key((1, 2)), rs._fsm_key((1, 2, 5)))

    def test_adaptive_rate_limiter_deduplicated(self) -> None:
        from shirdal.guard.antiflood import AdaptiveRateLimiter as GuardLimiter
        from shirdal.mtproto.sender import AdaptiveRateLimiter as SenderLimiter

        self.assertIs(GuardLimiter, SenderLimiter)

    def test_yasinql_storage_exported_from_top_level(self) -> None:
        import shirdal

        self.assertIn("YasinQLStorage", shirdal.__all__)

    def test_sender_resend_all_increments_resends_and_disconnect_drains_queue(self) -> None:
        from shirdal.mtproto.sender import MTProtoSender, _Request
        from shirdal.mtproto.session import MTProtoSessionState

        async def run() -> None:
            sender = MTProtoSender(MTProtoSessionState(), rsa_keys=[])
            loop = asyncio.get_running_loop()
            req = _Request(payload=b"\x01\x02\x03\x04", future=loop.create_future(), msg_id=1)
            sender._pending[1] = req
            with patch.object(sender, "_send_request", new=AsyncMock(return_value=None)):
                await sender._resend_all()
            self.assertEqual(req.resends, 1)

            queued_fut: asyncio.Future[bytes] = loop.create_future()
            queued_req = _Request(payload=b"\x01\x02\x03\x04", future=queued_fut)
            sender._send_queue.put_nowait((0, 0, queued_req))
            sender.transport.close = AsyncMock(return_value=None)  # type: ignore[method-assign]
            await sender.disconnect()
            self.assertTrue(queued_fut.done())
            with self.assertRaises(ConnectionError):
                queued_fut.result()

        asyncio.run(run())

    def test_padded_intermediate_and_obfuscated_frame_size_cap(self) -> None:
        import struct
        from shirdal.mtproto.transport import (
            MTProtoTransportError,
            Obfuscated2Transport,
            TCPIntermediatePaddedTransport,
        )

        async def run() -> None:
            huge_hdr = struct.pack("<I", 17 * 1024 * 1024)
            t1 = TCPIntermediatePaddedTransport("127.0.0.1", 443)
            with patch.object(t1, "_read_exact", new=AsyncMock(return_value=huge_hdr)):
                with self.assertRaises(MTProtoTransportError):
                    await t1.recv()

            t2 = Obfuscated2Transport("127.0.0.1", 443, inner="intermediate")
            with patch.object(t2, "_read_obfuscated", new=AsyncMock(return_value=huge_hdr)):
                with self.assertRaises(MTProtoTransportError):
                    await t2.recv()

        asyncio.run(run())

    def test_mock_adapter_disconnect_does_not_hang_on_full_queue(self) -> None:
        from shirdal.core.mock_adapter import MockAdapter

        async def run() -> None:
            ad = MockAdapter()
            ad._queue = asyncio.Queue(maxsize=1)
            ad._queue.put_nowait(UpdateEvent(type=EventType.RAW))
            await ad.disconnect()
            self.assertIsNone(ad._queue.get_nowait())

        asyncio.run(run())

    def test_encrypted_storage_weak_locks_cleanup(self) -> None:
        import gc
        from shirdal.engine.fsm import MemoryStorage
        from shirdal.storage.crypto import EncryptedStorage

        async def run() -> None:
            store = EncryptedStorage(MemoryStorage(), b"secret-key-32-bytes-long-123456")
            await store.update_data((1, 2), foo="bar")
            await store.clear((1, 2))
            gc.collect()
            self.assertEqual(len(store._key_locks), 0)

        asyncio.run(run())
