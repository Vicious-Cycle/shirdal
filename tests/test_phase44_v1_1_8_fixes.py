from __future__ import annotations

import asyncio
import unittest

from shirdal import (
    AntiFloodConfig,
    Context,
    EventType,
    F,
    MockAdapter,
    Shirdal,
    button,
    inline_keyboard,
    rich_heading,
    rich_message,
)


class TestPhase44V118Fixes(unittest.IsolatedAsyncioTestCase):
    async def test_shirdal_accepts_per_chat_lock_and_stop_on_match(self) -> None:
        adapter = MockAdapter()
        bot = Shirdal(adapter, per_chat_lock=True, stop_on_match=True, startup_banner=False)
        hits: list[str] = []

        @bot.on(F.text == "dup")
        async def h1(ctx: Context) -> None:
            hits.append("h1")

        @bot.on(F.text == "dup")
        async def h2(ctx: Context) -> None:
            hits.append("h2")

        self.assertTrue(bot.dispatcher._per_chat_lock)
        self.assertTrue(bot.dispatcher.stop_on_match)

        ev = await adapter.push_incoming("dup", chat_id=1, sender_id=1, is_outgoing=False)
        await bot.dispatcher.dispatch(ev, adapter)
        await asyncio.sleep(0.03)
        self.assertEqual(hits, ["h1"])

    async def test_antiflood_delegates_optional_methods_and_answer_callback(self) -> None:
        raw = MockAdapter()
        bot = Shirdal(
            raw,
            anti_flood=True,
            flood_config=AntiFloodConfig(per_chat_interval=0.0),
            startup_banner=False,
        )

        @bot.on_command("poll")
        async def on_poll(ctx: Context) -> None:
            await ctx.reply_poll("Best?", ["A", "B"])

        @bot.on_callback(F.callback_data == "go")
        async def on_cb(ctx: Context) -> None:
            await ctx.answer_callback("Done!", show_alert=True)

        ev1 = await raw.push_incoming("/poll", chat_id=10, sender_id=20, is_outgoing=False)
        await bot.dispatcher.dispatch(ev1, bot.adapter)
        await asyncio.sleep(0.03)
        self.assertEqual(len(raw.sent_polls), 1)
        self.assertEqual(raw.sent_polls[0]["question"], "Best?")

        ev2 = await raw.push_incoming(
            "go", chat_id=10, sender_id=20, is_outgoing=False, event_type=EventType.CALLBACK_QUERY
        )
        assert ev2.message is not None
        ev2.message.callback_data = "go"
        ev2.message.callback_id = "cb_99"
        await bot.dispatcher.dispatch(ev2, bot.adapter)
        await asyncio.sleep(0.03)
        self.assertEqual(len(raw.answered_callbacks), 1)
        self.assertEqual(raw.answered_callbacks[0]["callback_id"], "cb_99")

    async def test_mock_adapter_stores_reply_markup_and_stream_rich(self) -> None:
        adapter = MockAdapter()
        bot = Shirdal(adapter, anti_flood=False, startup_banner=False)

        @bot.on_command("kb")
        async def on_kb(ctx: Context) -> None:
            kb = inline_keyboard([[button("Pay", callback_data="pay")]])
            await ctx.reply("Choose:", reply_markup=kb)

        @bot.on_command("srich")
        async def on_srich(ctx: Context) -> None:
            async with ctx.stream_rich(draft_id=7) as s:
                await s.write("<h1>Hi</h1>")

        ev1 = await adapter.push_incoming("/kb", chat_id=1, sender_id=1, is_outgoing=False)
        await bot.dispatcher.dispatch(ev1, adapter)
        await asyncio.sleep(0.03)
        self.assertIsNotNone(adapter.sent_messages[-1].raw)
        self.assertIn("reply_markup", adapter.sent_messages[-1].raw)

        ev2 = await adapter.push_incoming("/srich", chat_id=1, sender_id=1, is_outgoing=False)
        await bot.dispatcher.dispatch(ev2, adapter)
        await asyncio.sleep(0.03)
        self.assertTrue(len(adapter.sent_rich) >= 1)
