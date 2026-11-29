"""Tests for Declarative Policies (RBAC, sliding-window rate_limit) and i18n Translator."""

from __future__ import annotations

import asyncio
import unittest
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.engine import Context, Dispatcher, Translator, policy


class _PolicyFakeAdapter:
    def __init__(self) -> None:
        self.replies: list[str] = []

    async def send_message(self, chat_id: int | str, text: str, **_: Any) -> MessageEvent:
        self.replies.append(text)
        return MessageEvent(id=len(self.replies), chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)


class PoliciesAndI18nTests(unittest.IsolatedAsyncioTestCase):
    async def test_translator_locale_detection_and_fallback(self) -> None:
        tr = Translator(
            {
                "fa": {"greet": "سلام {name}!"},
                "en": {"greet": "Hello {name}!", "bye": "Goodbye!"},
            },
            default_locale="en",
        )
        adapter = _PolicyFakeAdapter()
        ctx_fa = Context(
            MessageEvent(
                id=1,
                chat=ChatRef(id=1, type="private"),
                sender=UserRef(id=1),
                raw={"from": {"language_code": "fa-IR"}},
            ),
            adapter,  # type: ignore[arg-type]
        )
        self.assertEqual(await tr.for_ctx(ctx_fa, "greet", name="علی"), "سلام علی!")
        self.assertEqual(await tr.for_ctx(ctx_fa, "bye"), "Goodbye!")  # fallback to default_locale

    async def test_policy_rbac_and_rate_limit_on_dispatcher(self) -> None:
        adapter = _PolicyFakeAdapter()
        disp = Dispatcher()
        ran: list[int] = []

        async def get_roles(ctx: Context) -> set[str]:
            return {"admin"} if ctx.sender_id == 1 else {"guest"}

        @policy(
            roles=("admin",),
            role_resolver=get_roles,
            denied_text="Access denied",
            rate=(2, 10.0),
            limit_text="Too fast",
        )
        async def admin_cmd(ctx: Context) -> None:
            ran.append(ctx.sender_id)
            await ctx.reply("OK")

        disp.register(None, admin_cmd)

        async def send_from(uid: int) -> None:
            ev = UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=1, chat=ChatRef(id=10, type="private"), sender=UserRef(id=uid), text="/admin"),
            )
            await disp.dispatch(ev, adapter)  # type: ignore[arg-type]
            await asyncio.gather(*list(disp._task_pool))

        # Guest blocked by RBAC
        await send_from(2)
        self.assertEqual(ran, [])
        self.assertEqual(adapter.replies[-1], "Access denied")

        # Admin allowed twice, 3rd call blocked by rate_limit(2, 10.0)
        await send_from(1)
        await send_from(1)
        await send_from(1)
        self.assertEqual(ran, [1, 1])
        self.assertEqual(adapter.replies[-1], "Too fast")


if __name__ == "__main__":
    unittest.main()
