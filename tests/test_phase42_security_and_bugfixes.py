from __future__ import annotations

import asyncio
import http.client
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shirdal.core.adapter import AdapterError
from shirdal.core.botapi_adapter import BotAPIAdapter
from shirdal.core.events import ChatRef, EventType, MediaRef, MessageEvent, UpdateEvent, UserRef
from shirdal.core.mock_adapter import MockAdapter
from shirdal.engine.context import Context
from shirdal.engine.dispatcher import Dispatcher
from shirdal.engine.filters import regex
from shirdal.engine.fsm import FSMStrategy, MemoryStorage, resolve_fsm_key
from shirdal.mtproto.auth import _validate_dh_params
from shirdal.mtproto.crypto import MTProtoCryptoError


class TestPhase42Fixes(unittest.IsolatedAsyncioTestCase):
    def test_fsm_user_in_topic_no_xor_collision(self) -> None:
        chat_a = -1001234567890
        topic_a = 1
        chat_b = chat_a ^ (topic_a << 20) ^ (2 << 20)
        topic_b = 2
        key_a = resolve_fsm_key(FSMStrategy.USER_IN_TOPIC, chat_a, 42, topic_id=topic_a)
        key_b = resolve_fsm_key(FSMStrategy.USER_IN_TOPIC, chat_b, 42, topic_id=topic_b)
        self.assertEqual(key_a, (chat_a, 42, topic_a))
        self.assertEqual(key_b, (chat_b, 42, topic_b))
        self.assertNotEqual(key_a, key_b)

    async def test_memory_storage_ttl_and_purge(self) -> None:
        storage = MemoryStorage(ttl=0.05, sweep_interval=0.01, max_records=10)
        await storage.set_state((1, 1), "step1")
        self.assertEqual(len(storage), 1)
        await asyncio.sleep(0.08)
        removed = storage.purge_expired()
        self.assertEqual(removed, 1)
        self.assertEqual(len(storage), 0)

    async def test_poll_loop_stops_on_401_and_409(self) -> None:
        for code in (401, 409):
            adapter = BotAPIAdapter("123:ABC", http_backend="stdlib")
            adapter._connected = True
            calls = 0

            def fail_auth(*args, **kwargs):
                nonlocal calls
                calls += 1
                raise AdapterError("Unauthorized or Conflict", error_code=code)

            with patch.object(adapter, "_request_sync", side_effect=fail_auth):
                await adapter._poll_loop()
            self.assertEqual(calls, 1)
            self.assertFalse(adapter._connected)

    def test_allowed_updates_and_normalization(self) -> None:
        adapter = BotAPIAdapter("123:ABC", http_backend="stdlib")
        for req in (
            "pre_checkout_query",
            "shipping_query",
            "chat_join_request",
            "message_reaction",
            "my_chat_member",
            "chat_member",
        ):
            self.assertIn(req, adapter._allowed_updates)

        pcq = adapter._normalize_update(
            {"pre_checkout_query": {"id": "q1", "from": {"id": 99}, "invoice_payload": "sku_1"}}
        )
        self.assertIsNotNone(pcq)
        self.assertEqual(pcq.type, EventType.PRE_CHECKOUT_QUERY)
        self.assertEqual(pcq.message.text, "sku_1")

        cjr = adapter._normalize_update(
            {"chat_join_request": {"chat": {"id": -1001, "type": "supergroup"}, "from": {"id": 55}}}
        )
        self.assertIsNotNone(cjr)
        self.assertEqual(cjr.type, EventType.CHAT_JOIN_REQUEST)

        mr = adapter._normalize_update(
            {"message_reaction": {"chat": {"id": -1001, "type": "supergroup"}, "message_id": 7, "user": {"id": 55}}}
        )
        self.assertIsNotNone(mr)
        self.assertEqual(mr.type, EventType.MESSAGE_REACTION)

    def test_no_retry_on_send_message_but_retry_on_get_updates(self) -> None:
        adapter = BotAPIAdapter("123:ABC", http_backend="stdlib")

        class BrokenConn:
            def __init__(self) -> None:
                self.requests = 0

            def request(self, *args, **kwargs) -> None:
                self.requests += 1
                raise http.client.HTTPException("connection dropped after send")

            def getresponse(self):
                raise AssertionError("unreachable")

            def close(self) -> None:
                pass

        c1 = BrokenConn()
        with patch.object(adapter, "_new_connection", return_value=c1):
            with self.assertRaises(AdapterError):
                adapter._request_sync("sendMessage", {"chat_id": 1, "text": "hi"}, dedicated_conn=c1)
        self.assertEqual(c1.requests, 1)

        c2 = BrokenConn()
        c3 = BrokenConn()
        with patch.object(adapter, "_new_connection", return_value=c3):
            with self.assertRaises(AdapterError):
                adapter._request_sync("getUpdates", {"offset": 0}, dedicated_conn=c2)
        self.assertEqual(c2.requests, 1)
        self.assertEqual(c3.requests, 1)

    async def test_streaming_upload_and_download_no_full_ram(self) -> None:
        adapter = BotAPIAdapter("123:ABC", http_backend="stdlib")
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.bin"
            src.write_bytes(b"hello-stream-" * 100)
            captured_files = {}

            def fake_req(method, payload=None, *, files=None, timeout=30.0, dedicated_conn=None):
                captured_files.update(files or {})
                return {"message_id": 10, "chat": {"id": 1, "type": "private"}, "date": 1700000000}

            with patch.object(adapter, "_request_sync", side_effect=fake_req):
                await adapter.send_media(1, src)
            self.assertIn("document", captured_files)
            self.assertIsInstance(captured_files["document"][1], Path)

    async def test_ask_releases_semaphore_and_passes_middleware(self) -> None:
        adapter = MockAdapter()
        disp = Dispatcher(max_concurrency=1)
        other_ran = asyncio.Event()
        ask_resolved = False

        blocked_users: set[int] = set()

        async def block_mw(ctx: Context, next_handler):
            if ctx.sender_id in blocked_users:
                return None
            return await next_handler(ctx)

        disp.add_middleware(block_mw)

        async def ask_handler(ctx: Context) -> None:
            nonlocal ask_resolved
            reply = await ctx.ask("Enter name:", timeout=1.0)
            ask_resolved = reply.text == "real_answer"

        async def ping_handler(ctx: Context) -> None:
            other_ran.set()

        disp.register(regex(r"^start$"), ask_handler)
        disp.register(regex(r"^ping$"), ping_handler)

        await disp.dispatch(
            UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=1, chat=ChatRef(id=10), sender=UserRef(id=100), text="start"),
            ),
            adapter,
        )
        await asyncio.sleep(0.02)

        # Even with max_concurrency=1, another user's handler must NOT be blocked while user 100 is in ctx.ask()
        await disp.dispatch(
            UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=2, chat=ChatRef(id=20), sender=UserRef(id=200), text="ping"),
            ),
            adapter,
        )
        await asyncio.wait_for(other_ran.wait(), timeout=0.5)

        # Blocked user's reply to ask() must be stopped by middleware
        blocked_users.add(100)
        await disp.dispatch(
            UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=3, chat=ChatRef(id=10), sender=UserRef(id=100), text="spam"),
            ),
            adapter,
        )
        await asyncio.sleep(0.02)
        self.assertFalse(ask_resolved)

        # Unblock and send real answer
        blocked_users.discard(100)
        await disp.dispatch(
            UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=4, chat=ChatRef(id=10), sender=UserRef(id=100), text="real_answer"),
            ),
            adapter,
        )
        await asyncio.sleep(0.05)
        self.assertTrue(ask_resolved)

    def test_queue_bounded_and_dh_validation(self) -> None:
        adapter = BotAPIAdapter("123:ABC", http_backend="stdlib")
        self.assertGreater(adapter._queue.maxsize, 0)

        with self.assertRaises(MTProtoCryptoError):
            _validate_dh_params((1 << 2047) + 981, 3)  # composite 2048-bit integer

        with self.assertRaises(MTProtoCryptoError):
            _validate_dh_params(17, 3)  # too small

    async def test_dispatcher_stop_on_match(self) -> None:
        adapter = MockAdapter()
        disp = Dispatcher(stop_on_match=True)
        hits: list[str] = []

        async def h1(ctx: Context) -> None:
            hits.append("h1")

        async def h2(ctx: Context) -> None:
            hits.append("h2")

        disp.register(regex(r"^hello$"), h1)
        disp.register(regex(r"^hello$"), h2)
        await disp.dispatch(
            UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=1, chat=ChatRef(id=1), sender=UserRef(id=1), text="hello"),
            ),
            adapter,
        )
        await asyncio.sleep(0.02)
        self.assertEqual(hits, ["h1"])
