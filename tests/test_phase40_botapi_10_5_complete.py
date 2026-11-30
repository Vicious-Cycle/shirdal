import asyncio
import unittest
from typing import Any

from shirdal.core.botapi_adapter import BotAPIAdapter
from shirdal.core.events import EventType


class _RecordingBotAPIAdapter(BotAPIAdapter):
    def __init__(self) -> None:
        super().__init__(bot_token="123456:TEST", fetch_me=False)
        self.calls: list[tuple[str, dict[str, Any]]] = []

    async def _call(self, method: str, payload: dict[str, Any] | None = None) -> Any:
        data = dict(payload or {})
        self.calls.append((method, data))
        if method == "getMe":
            return {
                "id": 999,
                "is_bot": True,
                "first_name": "Shirdal",
                "username": "shirdal_bot",
                "has_topic_sidebar": True,
                "active_usernames": ["shirdal_bot"],
            }
        if method in {
            "approveSuggestedPost",
            "declineSuggestedPost",
            "deleteMessageReaction",
            "deleteAllMessageReactions",
            "answerChatJoinRequestQuery",
            "sendChatJoinRequestWebApp",
            "answerWidgetQuery",
            "editSharedWidgetData",
            "deleteBusinessAccountGift",
        }:
            return True
        if method in {"getManagedBotToken", "replaceManagedBotToken"}:
            return "999:NEW_TOKEN"
        if method in {
            "getMyStarBalance",
            "savePreparedKeyboardButton",
            "getUniqueGift",
        }:
            return {"ok": True}
        return {
            "message_id": 42,
            "chat": {"id": 100, "type": "private"},
            "from": {"id": 999, "is_bot": True, "username": "shirdal_bot"},
            "text": "ok",
        }


class TestBotAPI105Complete(unittest.TestCase):
    def test_get_me_caches_bot_full_info(self) -> None:
        async def run() -> None:
            api = _RecordingBotAPIAdapter()
            info = await api.get_me()
            self.assertEqual(info["id"], 999)
            self.assertTrue(info["has_topic_sidebar"])
            self.assertEqual(api.bot_id, 999)
            self.assertEqual(api.bot_username, "shirdal_bot")
            self.assertEqual(api.bot_full_info, info)

        asyncio.run(run())

    def test_guest_message_normalization(self) -> None:
        api = _RecordingBotAPIAdapter()
        ev = api._normalize_update(
            {
                "update_id": 1,
                "guest_message": {
                    "message_id": 7,
                    "chat": {"id": -100123, "type": "supergroup", "title": "Room"},
                    "from": {"id": 55, "first_name": "Ali"},
                    "text": "hello guest",
                },
            }
        )
        self.assertIsNotNone(ev)
        assert ev is not None
        self.assertEqual(ev.type, EventType.NEW_MESSAGE)
        assert ev.message is not None
        self.assertEqual(ev.message.text, "hello guest")

    def test_all_new_botapi_methods(self) -> None:
        async def run() -> None:
            api = _RecordingBotAPIAdapter()

            await api.get_my_star_balance()
            await api.send_checklist("bc1", 100, {"title": "Todo", "tasks": []})
            await api.edit_message_checklist("bc1", 100, 42, {"title": "Done", "tasks": []})
            self.assertTrue(await api.approve_suggested_post(100, 42, send_date=1800000000))
            self.assertTrue(await api.decline_suggested_post(100, 42, comment="no"))

            self.assertEqual(await api.get_managed_bot_token(55), "999:NEW_TOKEN")
            self.assertEqual(await api.replace_managed_bot_token(55), "999:NEW_TOKEN")
            await api.save_prepared_keyboard_button(55, {"text": "Open"})
            await api.send_poll(
                100,
                "Best?",
                ["A", "B"],
                poll_type="quiz",
                correct_option_ids=[0, 1],
                allows_revoting=True,
                shuffle_options=True,
                allow_adding_options=False,
                hide_results_until_closes=True,
                description="Pick",
                members_only=True,
                country_codes=["IR"],
            )

            await api.answer_guest_query("gq1", text="Hi!")
            await api.send_live_photo(100, "p1", "v1", caption="Live")
            self.assertTrue(await api.delete_message_reaction(100, 42, user_id=55))
            self.assertTrue(await api.delete_all_message_reactions(100, 42))

            self.assertTrue(await api.answer_chat_join_request_query("jq1", approve=True))
            self.assertTrue(await api.send_chat_join_request_web_app("jq1", "https://example.com"))

            await api.send_widget(100, "https://example.com/w", data='{"a":1}', title="W")
            await api.send_shared_widget(100, "wid_1", data='{"b":2}')
            self.assertTrue(await api.answer_widget_query("wq1", data="ok"))
            await api.edit_message_widget_data(100, 42, '{"a":2}')
            self.assertTrue(await api.edit_shared_widget_data("wid_1", '{"b":3}'))
            await api.get_unique_gift("pepe-1")
            self.assertTrue(await api.delete_business_account_gift("bc1", "og1"))

            called = [m for m, _ in api.calls]
            self.assertEqual(
                called,
                [
                    "getMyStarBalance",
                    "sendChecklist",
                    "editMessageChecklist",
                    "approveSuggestedPost",
                    "declineSuggestedPost",
                    "getManagedBotToken",
                    "replaceManagedBotToken",
                    "savePreparedKeyboardButton",
                    "sendPoll",
                    "answerGuestQuery",
                    "sendLivePhoto",
                    "deleteMessageReaction",
                    "deleteAllMessageReactions",
                    "answerChatJoinRequestQuery",
                    "sendChatJoinRequestWebApp",
                    "sendWidget",
                    "sendSharedWidget",
                    "answerWidgetQuery",
                    "editMessageWidgetData",
                    "editSharedWidgetData",
                    "getUniqueGift",
                    "deleteBusinessAccountGift",
                ],
            )

        asyncio.run(run())



from shirdal.core.hybrid_adapter import HybridAdapter
from shirdal.core.mock_adapter import MockAdapter
from shirdal.core.native_mtproto_adapter import NativeMTProtoAdapter


class TestAdapterConsistencyFixes(unittest.TestCase):
    def test_callback_aliases_and_context_manager(self) -> None:
        self.assertTrue(hasattr(BotAPIAdapter, "__aenter__"))
        self.assertTrue(hasattr(BotAPIAdapter, "__aexit__"))
        self.assertTrue(hasattr(BotAPIAdapter, "answer_callback_query"))
        self.assertTrue(hasattr(NativeMTProtoAdapter, "answer_callback"))

        async def run() -> None:
            api = _RecordingBotAPIAdapter()
            async with api:
                self.assertTrue(api.is_connected)
                await api.answer_callback_query("cb1", text="done", show_alert=True)
            self.assertFalse(api.is_connected)
            self.assertEqual(api.calls[-1][0], "answerCallbackQuery")

        asyncio.run(run())

    def test_hybrid_send_album_routes_large_item_to_mtproto(self) -> None:
        async def run() -> None:
            primary = MockAdapter()
            mtproto = MockAdapter()
            hybrid = HybridAdapter(primary, mtproto, large_file_threshold=10)
            await hybrid.connect()
            await hybrid.send_album(100, [b"12345", b"12345678901"])
            self.assertEqual(len(primary.sent_messages), 0)
            self.assertEqual(len(mtproto.sent_messages), 2)
            await hybrid.disconnect()

        asyncio.run(run())

    def test_hybrid_download_does_not_fallback_on_unrelated_20_error(self) -> None:
        class _FailPrimary(MockAdapter):
            def __init__(self, msg: str) -> None:
                super().__init__()
                self._msg = msg

            async def download_media(self, message, *, destination=None, progress=None):
                raise RuntimeError(self._msg)

        class _OkMTProto(MockAdapter):
            async def download_media(self, message, *, destination=None, progress=None):
                return b"from-mtproto"

        async def run() -> None:
            from shirdal.core.events import ChatRef, MessageEvent

            msg = MessageEvent(id=1, chat=ChatRef(id=1, type="private"), sender=None)

            # Should NOT fallback on "timeout after 20s"
            h1 = HybridAdapter(_FailPrimary("timeout after 20s"), _OkMTProto())
            with self.assertRaises(RuntimeError):
                await h1.download_media(msg)

            # SHOULD fallback on "Bad Request: file is too big"
            h2 = HybridAdapter(_FailPrimary("Bad Request: file is too big"), _OkMTProto())
            res = await h2.download_media(msg)
            self.assertEqual(res, b"from-mtproto")

        asyncio.run(run())



from shirdal.core.botapi_adapter import WebhookServer


class TestHighLoadHTTPOptimizations(unittest.TestCase):
    def test_streaming_multipart_matches_encode_multipart_byte_for_byte(self) -> None:
        sent_chunks: list[bytes] = []
        headers_sent: list[tuple[str, str]] = []

        class _FakeConn:
            def putrequest(self, method: str, path: str) -> None:
                self.req = (method, path)

            def putheader(self, k: str, v: str) -> None:
                headers_sent.append((k, v))

            def endheaders(self) -> None:
                pass

            def send(self, data: bytes | memoryview) -> None:
                sent_chunks.append(bytes(data))

        boundary = "----TestBoundary123"
        fields = {"chat_id": 123, "caption": "hello", "reply_markup": {"inline_keyboard": []}}
        big_bytes = b"A" * 150_000  # > 2 chunks of 64 KiB
        files = {"document": ("big.bin", big_bytes, "application/octet-stream")}

        expected = BotAPIAdapter._encode_multipart(boundary, fields, files)
        conn = _FakeConn()
        BotAPIAdapter._send_multipart_streaming(
            conn,  # type: ignore[arg-type]
            "/bot123/sendDocument",
            boundary,
            fields,
            files,
            {"Content-Type": f"multipart/form-data; boundary={boundary}"},
            chunk_size=65536,
        )
        streamed = b"".join(sent_chunks)
        self.assertEqual(streamed, expected)
        self.assertIn(("Content-Length", str(len(expected))), headers_sent)
        # Ensure big file was actually sent in multiple chunks
        self.assertGreaterEqual(len(sent_chunks), 5)

    def test_dedicated_executor_and_http_backend_option(self) -> None:
        api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False, pool_size=6, http_backend="stdlib")
        self.assertFalse(api._use_aiohttp)
        self.assertIsNotNone(api._executor)
        with self.assertRaises(ValueError):
            BotAPIAdapter(bot_token="123456:TEST", fetch_me=False, http_backend="invalid")

    def test_webhook_server_worker_queue_and_backpressure(self) -> None:
        async def run() -> None:
            api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
            wh = WebhookServer(api, host="127.0.0.1", port=0, max_queue_size=1, workers=1)
            await wh.start()
            try:
                assert wh._work_queue is not None
                for t in wh._worker_tasks:
                    t.cancel()
                await asyncio.gather(*wh._worker_tasks, return_exceptions=True)
                wh._worker_tasks.clear()
                # Fill the 1-slot queue directly to test 503 backpressure
                wh._work_queue.put_nowait({"update_id": 1, "message": {"message_id": 1, "chat": {"id": 1, "type": "private"}, "text": "a"}})

                reader, writer = await asyncio.open_connection("127.0.0.1", wh.bound_port)
                body = b'{"update_id":2,"message":{"message_id":2,"chat":{"id":1,"type":"private"},"text":"b"}}'
                req = (
                    f"POST /webhook HTTP/1.1\r\nHost: localhost\r\nContent-Length: {len(body)}\r\n\r\n"
                ).encode("ascii") + body
                writer.write(req)
                await writer.drain()
                resp = await reader.read()
                writer.close()
                self.assertIn(b"503 Service Unavailable", resp)
            finally:
                await wh.stop()

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
