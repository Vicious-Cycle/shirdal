import asyncio
import tempfile
import unittest
from pathlib import Path

from shirdal.core.botapi_adapter import BotAPIAdapter
from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.core.mock_adapter import MockAdapter
from shirdal.core.runtime import RuntimeProfile
from shirdal.engine.dispatcher import Dispatcher
from shirdal.storage.sqlite import SQLiteStorage


class TestAdaptiveRuntime(unittest.TestCase):
    def test_runtime_profile_tiers_scale_from_low_to_high(self) -> None:
        low = RuntimeProfile.for_tier("low", cpu_count=1, total_ram_mb=512)
        med = RuntimeProfile.for_tier("medium", cpu_count=4, total_ram_mb=4096)
        high = RuntimeProfile.for_tier("high", cpu_count=16, total_ram_mb=32768)

        self.assertEqual(low.max_concurrency, 32)
        self.assertEqual(low.sqlite_mmap_bytes, 0)
        self.assertEqual(low.sqlite_cache_kb, -4000)

        self.assertLess(low.max_concurrency, med.max_concurrency)
        self.assertLess(med.max_concurrency, high.max_concurrency)
        self.assertLess(low.http_pool_size, high.http_pool_size)

        auto = RuntimeProfile.auto()
        self.assertIn(auto.tier, ("low", "medium", "high"))
        self.assertGreaterEqual(auto.max_concurrency, 32)

    def test_dispatcher_respects_max_concurrency_semaphore(self) -> None:
        async def run() -> None:
            active = 0
            peak = 0
            disp = Dispatcher(max_concurrency=2)
            adapter = MockAdapter()

            async def slow_handler(ctx) -> None:
                nonlocal active, peak
                active += 1
                peak = max(peak, active)
                await asyncio.sleep(0.02)
                active -= 1

            disp.register(None, slow_handler, event_type=EventType.NEW_MESSAGE)
            for i in range(6):
                upd = UpdateEvent(
                    type=EventType.NEW_MESSAGE,
                    message=MessageEvent(
                        id=i + 1,
                        chat=ChatRef(id=1, type="private"),
                        sender=UserRef(id=1),
                        text="hi",
                    ),
                )
                await disp.dispatch(upd, adapter)

            await asyncio.gather(*list(disp._task_pool))
            self.assertLessEqual(peak, 2)
            self.assertEqual(peak, 2)

        asyncio.run(run())

    def test_sqlite_low_memory_profile(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "low.db"
            st = SQLiteStorage(db, low_memory=True)
            try:
                cache = st._conn.execute("PRAGMA cache_size;").fetchone()[0]
                mmap = st._conn.execute("PRAGMA mmap_size;").fetchone()[0]
                self.assertEqual(cache, -4000)
                self.assertEqual(mmap, 0)
            finally:
                st.close()

    def test_botapi_adapter_auto_pool_size(self) -> None:
        api = BotAPIAdapter(bot_token="123456:TEST", fetch_me=False)
        self.assertEqual(api._pool_size, RuntimeProfile.auto().http_pool_size)



from shirdal.engine.context import Context
from shirdal.mtproto.tl_codec import native_tl_reader, native_tl_writer
try:
    from tests.test_phase40_botapi_10_5_complete import _RecordingBotAPIAdapter
except ModuleNotFoundError:
    from test_phase40_botapi_10_5_complete import _RecordingBotAPIAdapter


class TestRemainingShortcutsAndCodec(unittest.TestCase):
    def test_context_shortcuts_for_new_botapi(self) -> None:
        async def run() -> None:
            api = _RecordingBotAPIAdapter()
            msg = MessageEvent(
                id=10,
                chat=ChatRef(id=100, type="private"),
                sender=UserRef(id=55),
                text="hi",
                raw={"guest_query_id": "gq_99"},
            )
            ctx = Context(msg, api)
            await ctx.reply_widget("https://example.com/w", title="W")
            await ctx.reply_poll("Q?", ["A", "B"])
            await ctx.reply_live_photo("p1", "v1")
            await ctx.reply_checklist("bc1", {"title": "T", "tasks": []})
            await ctx.answer_guest(text="welcome guest")
            called = [m for m, _ in api.calls]
            self.assertEqual(
                called,
                ["sendWidget", "sendPoll", "sendLivePhoto", "sendChecklist", "answerGuestQuery"],
            )

        asyncio.run(run())

    def test_native_tl_factories(self) -> None:
        w = native_tl_writer()
        w.write_int(42)  # type: ignore[attr-defined]
        raw = w.to_bytes() if hasattr(w, "to_bytes") else bytes(w)  # type: ignore[arg-type]
        r = native_tl_reader(raw)
        self.assertEqual(r.read_int(), 42)  # type: ignore[attr-defined]


if __name__ == "__main__":
    unittest.main()
