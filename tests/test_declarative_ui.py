"""Comprehensive tests for Declarative Bot UI (LiveView, Diffing, Owner Guard, Paginator, LRU)."""

from __future__ import annotations

import asyncio
import unittest
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.engine import (
    Btn,
    Context,
    Dispatcher,
    LinkBtn,
    LiveView,
    LiveViewManager,
    Paginator,
    Row,
    Screen,
)


class _UIFakeAdapter:
    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []
        self.edited: list[dict[str, Any]] = []
        self.answered: list[dict[str, Any]] = []
        self._msg_seq = 100

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        self._msg_seq += 1
        self.sent.append({"id": self._msg_seq, "chat_id": chat_id, "text": text, "reply_markup": kwargs.get("reply_markup")})
        return MessageEvent(id=self._msg_seq, chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        self.edited.append({"id": message_id, "chat_id": chat_id, "text": text, "reply_markup": kwargs.get("reply_markup")})
        return MessageEvent(id=message_id, chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def answer_callback(
        self,
        callback_id: str,
        text: str | None = None,
        *,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int = 0,
    ) -> None:
        self.answered.append({"callback_id": callback_id, "text": text, "show_alert": show_alert})


class _CounterView(LiveView):
    def __init__(self, *, owner_id: int | None = None) -> None:
        super().__init__(owner_id=owner_id)
        self.count = 0

    def inc(self, _ctx: Context) -> None:
        self.count += 1

    def noop_state(self, _ctx: Context) -> None:
        # Does not mutate state -> rerender() must skip edit_message!
        pass

    def render(self) -> Screen:
        return Screen(
            text=f"<b>Counter:</b> {self.count}",
            rows=[
                Row(
                    Btn("➕ Add", on_click=self.inc, style="primary"),
                    Btn("🔄 Same", on_click=self.noop_state),
                ),
                Row(LinkBtn("Docs", url="https://example.com")),
            ],
        )


class _PagedView(LiveView):
    def __init__(self) -> None:
        super().__init__(owner_only=False)
        self.page = 1

    def set_page(self, p: int) -> None:
        self.page = p

    def render(self) -> Screen:
        return Screen(
            text=f"Page {self.page}",
            rows=[Paginator(total_items=12, page=self.page, per_page=5, on_page=self.set_page)],
        )


class DeclarativeUITests(unittest.IsolatedAsyncioTestCase):
    async def test_live_view_send_click_diff_and_owner_guard(self) -> None:
        adapter = _UIFakeAdapter()
        disp = Dispatcher()
        ui = LiveViewManager(secret=b"test-secret")
        ui.mount(disp)

        async def start_cmd(ctx: Context) -> None:
            await ui.send(ctx, _CounterView())

        disp.register(None, start_cmd, event_type=EventType.NEW_MESSAGE)

        # 1. Initial send
        ev_msg = UpdateEvent(
            type=EventType.NEW_MESSAGE,
            message=MessageEvent(
                id=1,
                chat=ChatRef(id=77, type="private"),
                sender=UserRef(id=500, first_name="Ali"),
                text="/menu",
            ),
        )
        await disp.dispatch(ev_msg, adapter)  # type: ignore[arg-type]
        await asyncio.gather(*list(disp._task_pool))

        self.assertEqual(len(adapter.sent), 1)
        kb = adapter.sent[0]["reply_markup"]["inline_keyboard"]
        add_token = kb[0][0]["callback_data"]
        same_token = kb[0][1]["callback_data"]
        self.assertLessEqual(len(add_token.encode("utf-8")), 64)

        # 2. Unauthorized user taps button -> blocked with alert, no edit
        ev_other = UpdateEvent(
            type=EventType.CALLBACK_QUERY,
            message=MessageEvent(
                id=adapter.sent[0]["id"],
                chat=ChatRef(id=77, type="private"),
                sender=UserRef(id=999, first_name="Intruder"),
                callback_id="cb1",
                callback_data=add_token,
            ),
        )
        await disp.dispatch(ev_other, adapter)  # type: ignore[arg-type]
        await asyncio.gather(*list(disp._task_pool))
        self.assertEqual(len(adapter.edited), 0)
        self.assertTrue(adapter.answered[-1]["show_alert"])

        # 3. Owner taps "Add" -> count becomes 1 -> message edited
        ev_add = UpdateEvent(
            type=EventType.CALLBACK_QUERY,
            message=MessageEvent(
                id=adapter.sent[0]["id"],
                chat=ChatRef(id=77, type="private"),
                sender=UserRef(id=500, first_name="Ali"),
                callback_id="cb2",
                callback_data=add_token,
            ),
        )
        await disp.dispatch(ev_add, adapter)  # type: ignore[arg-type]
        await asyncio.gather(*list(disp._task_pool))
        self.assertEqual(len(adapter.edited), 1)
        self.assertEqual(adapter.edited[0]["text"], "<b>Counter:</b> 1")

        # 4. Owner taps "Same" (no state change) -> diffing skips edit_message!
        ev_same = UpdateEvent(
            type=EventType.CALLBACK_QUERY,
            message=MessageEvent(
                id=adapter.sent[0]["id"],
                chat=ChatRef(id=77, type="private"),
                sender=UserRef(id=500, first_name="Ali"),
                callback_id="cb3",
                callback_data=same_token,
            ),
        )
        await disp.dispatch(ev_same, adapter)  # type: ignore[arg-type]
        await asyncio.gather(*list(disp._task_pool))
        self.assertEqual(len(adapter.edited), 1)

        # 5. Tampered callback token -> rejected safely
        ev_tamper = UpdateEvent(
            type=EventType.CALLBACK_QUERY,
            message=MessageEvent(
                id=adapter.sent[0]["id"],
                chat=ChatRef(id=77, type="private"),
                sender=UserRef(id=500, first_name="Ali"),
                callback_id="cb4",
                callback_data=add_token[:-2] + "ff",
            ),
        )
        await disp.dispatch(ev_tamper, adapter)  # type: ignore[arg-type]
        await asyncio.gather(*list(disp._task_pool))
        self.assertEqual(len(adapter.edited), 1)

    async def test_paginator_and_lru_eviction(self) -> None:
        adapter = _UIFakeAdapter()
        disp = Dispatcher()
        ui = LiveViewManager(max_views=2)
        ui.mount(disp)

        ctx1 = Context(
            MessageEvent(id=1, chat=ChatRef(id=10, type="private"), sender=UserRef(id=1)),
            adapter,  # type: ignore[arg-type]
        )
        v1 = await ui.send(ctx1, _PagedView())
        kb = adapter.sent[0]["reply_markup"]["inline_keyboard"]
        self.assertTrue(kb[0][0]["disabled"])  # Prev disabled on page 1
        next_tok = kb[0][2]["callback_data"]

        # Tap Next -> Page 2
        ev_next = UpdateEvent(
            type=EventType.CALLBACK_QUERY,
            message=MessageEvent(
                id=v1.message_id or 101,
                chat=ChatRef(id=10, type="private"),
                sender=UserRef(id=2),
                callback_id="cb_next",
                callback_data=next_tok,
            ),
        )
        await disp.dispatch(ev_next, adapter)  # type: ignore[arg-type]
        await asyncio.gather(*list(disp._task_pool))
        self.assertEqual(v1.page, 2)
        self.assertEqual(adapter.edited[-1]["text"], "Page 2")

        # Send 2 more views -> max_views=2 evicts v1 cleanly
        await ui.send(ctx1, _PagedView())
        await ui.send(ctx1, _PagedView())
        self.assertTrue(v1._closed)
        self.assertEqual(len(ui._views), 2)


if __name__ == "__main__":
    unittest.main()
