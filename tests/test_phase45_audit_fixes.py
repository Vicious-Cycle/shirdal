from __future__ import annotations

import asyncio
import inspect
import unittest
from typing import Any

from shirdal import (
    AntiFloodAdapter,
    AntiFloodConfig,
    Context,
    Depends,
    EventType,
    F,
    FSMStrategy,
    MockAdapter,
    Router,
    Shirdal,
)
from shirdal.core.adapter import FloodWaitError
from shirdal.core.botapi_adapter import BotAPIAdapter
from shirdal.core.events import ChatRef, MessageEvent, UserRef
from shirdal.core.hybrid_adapter import HybridAdapter
from shirdal.core.hydrogram_adapter import HydrogramAdapter
from shirdal.core.native_mtproto_adapter import NativeMTProtoAdapter, parse_html, parse_markdown
from shirdal.core.telethon_adapter import TelethonAdapter
from shirdal.engine.ai import ToolRegistry
from shirdal.engine.workflow import RedisWorkflowStore, WorkflowRun
from shirdal.mtproto.tl_runtime import get_schema


class _RecordingBotAPI(BotAPIAdapter):
    def __init__(self) -> None:
        super().__init__(bot_token="123:ABC", fetch_me=False)
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def _call(self, method: str, payload: dict[str, Any] | None = None) -> Any:
        self.calls.append((method, dict(payload or {})))
        if method == "editEphemeralMessageText":
            return True
        if method == "answerGuestQuery":
            return {"inline_message_id": "inl_1"}
        return {"message_id": 1, "chat": {"id": 1, "type": "private"}, "text": "ok"}


class TestPhase45AuditFixes(unittest.IsolatedAsyncioTestCase):
    def test_adapter_signatures_match_context_calls(self) -> None:
        for cls in (NativeMTProtoAdapter, TelethonAdapter, HydrogramAdapter, HybridAdapter):
            sm_sig = inspect.signature(cls.send_media)
            for param in ("media_type", "thumbnail", "title", "performer"):
                self.assertIn(param, sm_sig.parameters)
            dm_sig = inspect.signature(cls.download_media)
            self.assertIn("thumbnail", dm_sig.parameters)

    async def test_user_in_topic_and_derived_context_and_router_di(self) -> None:
        adapter = MockAdapter()
        bot = Shirdal(adapter, fsm_strategy=FSMStrategy.USER_IN_TOPIC, startup_banner=False)

        m1 = MessageEvent(id=1, chat=ChatRef(id=100), sender=UserRef(id=5), message_thread_id=10)
        m2 = MessageEvent(id=2, chat=ChatRef(id=100), sender=UserRef(id=5), message_thread_id=20)
        c1 = Context(
            m1,
            adapter,
            storage=bot.dispatcher.storage,
            fsm_strategy=FSMStrategy.USER_IN_TOPIC,
            dispatcher=bot.dispatcher,
            bot=bot,
        )
        c2 = Context(
            m2,
            adapter,
            storage=bot.dispatcher.storage,
            fsm_strategy=FSMStrategy.USER_IN_TOPIC,
            dispatcher=bot.dispatcher,
            bot=bot,
        )
        await c1.state.set("topic_10")
        self.assertIsNone(await c2.state.get())
        self.assertEqual(await c1.state.get(), "topic_10")

        sent_ctx = await c1.reply("hi")
        self.assertIs(sent_ctx._dispatcher, bot.dispatcher)
        self.assertEqual(sent_ctx._fsm_strategy, FSMStrategy.USER_IN_TOPIC)
        self.assertIs(sent_ctx.bot, bot)

        router = Router("audit")
        hits: list[tuple[str, bool]] = []

        @router.use
        async def mw(ctx: Context, next_fn: Any) -> Any:
            return await next_fn(ctx)

        def dep_fn(ctx: Context) -> str:
            return f"chat:{ctx.chat_id}"

        @router.on(F.text == "run")
        async def h(ctx: Context, dep: str = Depends(dep_fn), bot: Any = None) -> None:
            hits.append((dep, bot is not None))

        router.attach_to(bot.dispatcher)
        ev = await adapter.push_incoming("run", chat_id=55, sender_id=7, is_outgoing=False)
        await bot.dispatcher.dispatch(ev, adapter)
        await asyncio.sleep(0.02)
        self.assertEqual(hits, [("chat:55", True)])

    async def test_native_mtproto_tl_markup_updates_and_parsers(self) -> None:
        schema = get_schema()
        markup = NativeMTProtoAdapter._to_tl_reply_markup(
            {"inline_keyboard": [[{"text": "Go", "callback_data": "x", "style": "primary"}]]}
        )
        raw = schema.serialize(
            "messages.sendMessage",
            {"peer": {"_": "inputPeerSelf"}, "message": "hi", "random_id": 1, "reply_markup": markup},
        )
        self.assertGreater(len(raw), 0)

        plain_h, ents_h = parse_html('<pre><code class="language-python">a=1</code></pre>')
        self.assertEqual(plain_h, "a=1")
        self.assertEqual(ents_h[0]["language"], "python")

        plain_m, ents_m = parse_markdown("**b** `c`")
        self.assertEqual(plain_m, "b c")
        self.assertEqual(len(ents_m), 2)

        ad = NativeMTProtoAdapter(api_id=1, api_hash="a", bot_token="1:abc")
        await ad._handle_update(
            {
                "_": "updateBotCallbackQuery",
                "query_id": 123,
                "user_id": 9,
                "peer": {"_": "peerUser", "user_id": 9},
                "msg_id": 1,
                "chat_instance": 1,
                "data": b"btn",
            }
        )
        ev = await ad._queue.get()
        self.assertIsNotNone(ev)
        assert ev is not None
        self.assertEqual(ev.type, EventType.CALLBACK_QUERY)
        assert ev.message is not None
        self.assertEqual(ev.message.callback_data, "btn")

    async def test_botapi_10_x_payloads(self) -> None:
        api = _RecordingBotAPI()
        await api.send_widget(100, "<div>w</div>", chat_data="c", public_data="p")
        self.assertEqual(api.calls[-1][1]["html"], "<div>w</div>")
        self.assertEqual(api.calls[-1][1]["chat_data"], "c")
        self.assertNotIn("widget_url", api.calls[-1][1])

        g = await api.answer_guest_query("gq1", text="hi")
        self.assertIn("result", api.calls[-1][1])
        self.assertEqual(g.inline_message_id, "inl_1")

        await api.answer_chat_join_request_query("jq1", result="queue")
        self.assertEqual(api.calls[-1][1], {"chat_join_request_query_id": "jq1", "result": "queue"})

        ok = await api.edit_ephemeral_message(100, 5, "txt", receiver_user_id=9)
        self.assertTrue(ok)
        self.assertEqual(api.calls[-1][1]["receiver_user_id"], 9)

    async def test_ai_uniontype_and_redis_workflow_timers(self) -> None:
        reg = ToolRegistry()

        @reg.tool()
        def fn(x: int | None = None) -> int:
            """Test."""
            return 1

        props = reg.to_openai_tools()[0]["function"]["parameters"]["properties"]
        self.assertEqual(props["x"]["type"], "integer")

        class _MockRedis:
            def __init__(self) -> None:
                self.kv: dict[str, str] = {}
                self.z: dict[str, dict[str, float]] = {}

            async def set(self, k: str, v: str) -> None:
                self.kv[k] = v

            async def get(self, k: str) -> str | None:
                return self.kv.get(k)

            async def delete(self, k: str) -> None:
                self.kv.pop(k, None)

            async def zadd(self, k: str, mapping: dict[str, float]) -> None:
                self.z.setdefault(k, {}).update(mapping)

            async def zrem(self, k: str, member: str) -> None:
                self.z.get(k, {}).pop(member, None)

            async def zrangebyscore(self, k: str, mn: Any, mx: float) -> list[str]:
                return [m for m, sc in self.z.get(k, {}).items() if sc <= mx]

        st = RedisWorkflowStore(client=_MockRedis())
        run = WorkflowRun(
            run_id="r1",
            workflow_name="wf",
            chat_id=1,
            user_id=2,
            status="waiting",
            wait_kind="sleep",
            wait_key="s1",
            wake_at=100.0,
        )
        await st.save_run(run)
        self.assertEqual(len(await st.list_due_timers(50.0)), 0)
        self.assertEqual(len(await st.list_due_timers(150.0)), 1)



    async def test_native_mtproto_download_media_to_destination(self) -> None:
        import tempfile
        from pathlib import Path
        ad = NativeMTProtoAdapter(api_id=1, api_hash="a", bot_token="1:abc")

        async def _fake_sender(dc_id: int) -> Any:
            return object()

        from unittest.mock import patch

        async def _fake_invoke_raw(payload: bytes, *, _sender: Any = None) -> bytes:
            return b"RAW"

        ad._file_sender = _fake_sender  # type: ignore[method-assign]
        ad.invoke_raw = _fake_invoke_raw  # type: ignore[method-assign]
        msg = MessageEvent(
            id=7,
            chat=ChatRef(id=10, type="private"),
            sender=None,
            raw={"media": {"_": "messageMediaDocument", "document": {"_": "document", "id": 1, "access_hash": 2, "file_reference": b"r", "dc_id": 2, "size": 10, "mime_type": "text/plain", "attributes": []}}},
        )
        with tempfile.TemporaryDirectory() as td, patch.object(
            ad.schema,
            "deserialize",
            return_value={"_": "upload.file", "type": {"_": "storage.filePartial"}, "mtime": 0, "bytes": b"HELLO_FILE"},
        ):
            dest = Path(td) / "out.txt"
            res = await ad.download_media(msg, destination=dest)
            self.assertEqual(res, dest)
            self.assertEqual(dest.read_bytes(), b"HELLO_FILE")

    async def test_studio_capture_send_media_and_antiflood_str_id(self) -> None:
        from shirdal import Dispatcher
        from shirdal.studio import ShirdalStudio, _StudioCaptureAdapter

        studio = ShirdalStudio(Dispatcher(), host="127.0.0.1", port=0)
        cap = _StudioCaptureAdapter(studio, chat_type="private")
        m1 = await cap.send_media(123, b"bytes-payload", caption="pic", media_type="photo")
        self.assertEqual(m1.chat.id, 123)
        album = await cap.send_album(123, ["a.jpg", b"raw"], caption="alb")
        self.assertEqual(len(album), 2)

        class _ExtraMock(MockAdapter):
            async def answer_callback_extra(self, cb_id: str) -> bool:
                return True

        af = AntiFloodAdapter(_ExtraMock(), AntiFloodConfig(per_chat_interval=0.0))
        ok = await af.answer_callback_extra("cb_xyz_123")
        self.assertTrue(ok)
        self.assertNotIn("cb_xyz_123", af._chat_locks)

    async def test_context_reply_widget_answer_bool_and_on_error_plugin_cleanup(self) -> None:
        api = _RecordingBotAPI()
        msg = MessageEvent(id=5, chat=ChatRef(id=10, type="private"), sender=UserRef(id=2), callback_id="cb1")
        ctx = Context(msg, api)
        await ctx.reply_widget("<div>w</div>", chat_data="c", title="ignored_legacy")
        self.assertEqual(api.calls[-1][1]["html"], "<div>w</div>")
        self.assertNotIn("title", api.calls[-1][1])

        res = await ctx.answer_callback("done")
        self.assertIs(res, True)

        bot = Shirdal(MockAdapter(), startup_banner=False)
        bot._active_plugin_scope = "my_plugin"

        @bot.on_error
        async def err_h(c: Context, exc: Exception) -> None:
            return None

        bot._active_plugin_scope = None
        self.assertEqual(len(bot.dispatcher._error_handlers), 1)
        bot.dispatcher.unregister_plugin("my_plugin")
        self.assertEqual(len(bot.dispatcher._error_handlers), 0)

    async def test_mtproto_sender_ping_loop_runs_without_seq_no_error(self) -> None:
        from shirdal.mtproto.crypto import AuthKey
        from shirdal.mtproto.sender import MTProtoSender
        from shirdal.mtproto.session import MTProtoSessionState

        sent_packets: list[bytes] = []

        class _DummyTransport:
            is_connected = True
            async def connect(self) -> None: pass
            async def close(self) -> None: pass
            async def send(self, data: bytes) -> None:
                sent_packets.append(data)
            async def recv(self) -> bytes:
                await asyncio.sleep(10)
                return b""

        st = MTProtoSessionState(auth_key=AuthKey(b"\x11" * 256), server_salt=123)
        sender = MTProtoSender(st, rsa_keys=[], ping_interval=0.02, pong_timeout=0.05, reconnect=False)
        sender.transport = _DummyTransport()  # type: ignore[assignment]
        sender._running = True
        sender._ensure_send_loop()
        task = asyncio.create_task(sender._ping_loop())
        await asyncio.sleep(0.05)
        sender._running = False
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        await sender.disconnect()
        self.assertGreaterEqual(len(sent_packets), 1)


if __name__ == "__main__":
    unittest.main()
