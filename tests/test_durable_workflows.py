"""Tests for Durable Workflows (crash/restart replay, step memoization, sleep timers, external signals)."""

from __future__ import annotations

import asyncio
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.engine import (
    Dispatcher,
    MemoryWorkflowStore,
    SQLiteWorkflowStore,
    WorkflowContext,
    WorkflowEngine,
)


class _DummyAdapter:
    def __init__(self) -> None:
        self.messages: list[tuple[int, str]] = []

    async def send_message(self, chat_id: int | str, text: str, **_: Any) -> MessageEvent:
        self.messages.append((int(chat_id), text))
        return MessageEvent(id=len(self.messages), chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)


class DurableWorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def test_sqlite_crash_restart_replay_and_step_memoization(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "wf.sqlite"
            adapter = _DummyAdapter()
            side_effect_count = 0

            def build_engine(store: SQLiteWorkflowStore) -> tuple[WorkflowEngine, Dispatcher]:
                eng = WorkflowEngine(store)
                disp = Dispatcher()
                eng.mount(disp)

                @eng.workflow("signup")
                async def signup_flow(wf: WorkflowContext) -> dict[str, Any]:
                    nonlocal side_effect_count
                    name = await wf.ask("What is your name?")

                    def _create_account() -> str:
                        nonlocal side_effect_count
                        side_effect_count += 1
                        return f"acct:{name}"

                    acct_id = await wf.step("create_acct", _create_account)
                    city = await wf.ask("Which city?")
                    await wf.send(f"Done {acct_id} in {city}")
                    return {"acct": acct_id, "city": city}

                return eng, disp

            # Boot 1: start workflow and answer first question
            s1 = SQLiteWorkflowStore(db)
            eng1, disp1 = build_engine(s1)
            run = await eng1.start("signup", 10, 20, adapter)
            self.assertEqual(run.status, "waiting")
            self.assertEqual(adapter.messages[-1], (10, "What is your name?"))

            ev1 = UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=1, chat=ChatRef(id=10, type="private"), sender=UserRef(id=20), text="Ali"),
            )
            await disp1.dispatch(ev1, adapter)  # type: ignore[arg-type]
            await asyncio.gather(*list(disp1._task_pool))
            s1.close()

            # Side effect ran ONCE, and workflow suspended at "Which city?"
            self.assertEqual(side_effect_count, 1)
            self.assertEqual(adapter.messages[-1], (10, "Which city?"))

            # Boot 2: brand new store + engine + dispatcher (simulating process restart!)
            s2 = SQLiteWorkflowStore(db)
            eng2, disp2 = build_engine(s2)
            ev2 = UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(id=2, chat=ChatRef(id=10, type="private"), sender=UserRef(id=20), text="Tehran"),
            )
            await disp2.dispatch(ev2, adapter)  # type: ignore[arg-type]
            await asyncio.gather(*list(disp2._task_pool))

            final_run = await s2.get_run(run.run_id)
            s2.close()
            self.assertIsNotNone(final_run)
            assert final_run is not None
            self.assertEqual(final_run.status, "completed")
            self.assertEqual(final_run.result, {"acct": "acct:Ali", "city": "Tehran"})
            # Crucial: side_effect_count MUST still be 1 (memoized, never re-executed on replay!)
            self.assertEqual(side_effect_count, 1)
            self.assertEqual(adapter.messages[-1], (10, "Done acct:Ali in Tehran"))

    async def test_sleep_timer_and_external_signal(self) -> None:
        adapter = _DummyAdapter()
        eng = WorkflowEngine(MemoryWorkflowStore())

        @eng.workflow("order")
        async def order_flow(wf: WorkflowContext) -> str:
            paid = await wf.wait_signal("payment_ok")
            await wf.sleep(5.0)
            await wf.send(f"Shipped {paid}")
            return f"done:{paid}"

        run = await eng.start("order", 50, 60, adapter)
        self.assertEqual(run.status, "waiting")
        self.assertEqual(run.wait_kind, "signal")

        ok = await eng.signal(run.run_id, "payment_ok", "INV-99", adapter=adapter)
        self.assertTrue(ok)
        r_mid = await eng.store.get_run(run.run_id)
        assert r_mid is not None
        self.assertEqual(r_mid.wait_kind, "sleep")

        # Before wake_at -> 0 timers resumed
        self.assertEqual(await eng.tick_timers(adapter, now=time.time()), 0)
        # After wake_at -> timer resumes and completes workflow
        self.assertEqual(await eng.tick_timers(adapter, now=time.time() + 10.0), 1)
        r_end = await eng.store.get_run(run.run_id)
        assert r_end is not None
        self.assertEqual(r_end.status, "completed")
        self.assertEqual(r_end.result, "done:INV-99")
        self.assertEqual(adapter.messages[-1], (50, "Shipped INV-99"))


if __name__ == "__main__":
    unittest.main()
