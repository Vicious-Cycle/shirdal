"""Durable, crash-resilient Workflows (Temporal-style checkpoint & replay) for Shirdal."""

from __future__ import annotations

import asyncio
import inspect
import json
import sqlite3
import time
import uuid
import weakref
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from shirdal.core.events import EventType
from shirdal.engine.context import Context
from shirdal.engine.filters import Filter


class _SuspendWorkflow(BaseException):
    """Internal control-flow signal raised when a workflow suspends for input, sleep, or signal."""


@dataclass(slots=True)
class WorkflowRun:
    run_id: str
    workflow_name: str
    chat_id: int
    user_id: int
    status: str = "running"  # running | waiting | completed | failed | cancelled
    wait_kind: str | None = None  # input | sleep | signal | None
    wait_key: str | None = None
    wake_at: float | None = None
    history: list[dict[str, Any]] = field(default_factory=list)
    result: Any = None
    error: str | None = None


class WorkflowStore(Protocol):
    async def save_run(self, run: WorkflowRun) -> None: ...
    async def get_run(self, run_id: str) -> WorkflowRun | None: ...
    async def find_waiting_input(self, chat_id: int, user_id: int) -> WorkflowRun | None: ...
    async def list_due_timers(self, now: float) -> list[WorkflowRun]: ...


class MemoryWorkflowStore:
    """In-memory WorkflowStore for unit tests and ephemeral flows."""

    def __init__(self) -> None:
        self._runs: dict[str, WorkflowRun] = {}

    async def save_run(self, run: WorkflowRun) -> None:
        self._runs[run.run_id] = run

    async def get_run(self, run_id: str) -> WorkflowRun | None:
        return self._runs.get(run_id)

    async def find_waiting_input(self, chat_id: int, user_id: int) -> WorkflowRun | None:
        for r in self._runs.values():
            if r.status == "waiting" and r.wait_kind == "input" and r.chat_id == chat_id and r.user_id == user_id:
                return r
        return None

    async def list_due_timers(self, now: float) -> list[WorkflowRun]:
        return [
            r
            for r in self._runs.values()
            if r.status == "waiting" and r.wait_kind == "sleep" and r.wake_at is not None and r.wake_at <= now
        ]


class SQLiteWorkflowStore:
    """Crash-safe SQLite WAL WorkflowStore."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self._lock = asyncio.Lock()
        if str(db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        if str(db_path) != ":memory:":
            from shirdal._fs import secure_file
            secure_file(self.db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS shirdal_workflows (
                run_id TEXT PRIMARY KEY,
                workflow_name TEXT NOT NULL,
                chat_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                wait_kind TEXT,
                wait_key TEXT,
                wake_at REAL,
                history_json TEXT NOT NULL,
                result_json TEXT,
                error TEXT
            )
            """
        )
        self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_wf_wait ON shirdal_workflows (status, wait_kind, chat_id, user_id)"
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    @staticmethod
    def _row_to_run(row: tuple[Any, ...]) -> WorkflowRun:
        return WorkflowRun(
            run_id=str(row[0]),
            workflow_name=str(row[1]),
            chat_id=int(row[2]),
            user_id=int(row[3]),
            status=str(row[4]),
            wait_kind=row[5],
            wait_key=row[6],
            wake_at=float(row[7]) if row[7] is not None else None,
            history=json.loads(row[8]),
            result=json.loads(row[9]) if row[9] is not None else None,
            error=row[10],
        )

    def _save_run_sync(self, run: WorkflowRun) -> None:
        self._conn.execute(
            """
            INSERT INTO shirdal_workflows (
                run_id, workflow_name, chat_id, user_id, status,
                wait_kind, wait_key, wake_at, history_json, result_json, error
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                status = excluded.status,
                wait_kind = excluded.wait_kind,
                wait_key = excluded.wait_key,
                wake_at = excluded.wake_at,
                history_json = excluded.history_json,
                result_json = excluded.result_json,
                error = excluded.error
            """,
            (
                run.run_id,
                run.workflow_name,
                run.chat_id,
                run.user_id,
                run.status,
                run.wait_kind,
                run.wait_key,
                run.wake_at,
                json.dumps(run.history, ensure_ascii=False),
                json.dumps(run.result, ensure_ascii=False) if run.result is not None else None,
                run.error,
            ),
        )
        self._conn.commit()

    async def save_run(self, run: WorkflowRun) -> None:
        async with self._lock:
            await asyncio.to_thread(self._save_run_sync, run)

    async def get_run(self, run_id: str) -> WorkflowRun | None:
        def _q() -> Any:
            return self._conn.execute(
                """
                SELECT run_id, workflow_name, chat_id, user_id, status,
                       wait_kind, wait_key, wake_at, history_json, result_json, error
                FROM shirdal_workflows WHERE run_id = ?
                """,
                (run_id,),
            ).fetchone()
        async with self._lock:
            row = await asyncio.to_thread(_q)
        return self._row_to_run(row) if row is not None else None

    async def find_waiting_input(self, chat_id: int, user_id: int) -> WorkflowRun | None:
        def _q() -> Any:
            return self._conn.execute(
                """
                SELECT run_id, workflow_name, chat_id, user_id, status,
                       wait_kind, wait_key, wake_at, history_json, result_json, error
                FROM shirdal_workflows
                WHERE status = 'waiting' AND wait_kind = 'input' AND chat_id = ? AND user_id = ?
                LIMIT 1
                """,
                (int(chat_id), int(user_id)),
            ).fetchone()
        async with self._lock:
            row = await asyncio.to_thread(_q)
        return self._row_to_run(row) if row is not None else None

    async def list_due_timers(self, now: float) -> list[WorkflowRun]:
        def _q() -> list[Any]:
            return self._conn.execute(
                """
                SELECT run_id, workflow_name, chat_id, user_id, status,
                       wait_kind, wait_key, wake_at, history_json, result_json, error
                FROM shirdal_workflows
                WHERE status = 'waiting' AND wait_kind = 'sleep' AND wake_at IS NOT NULL AND wake_at <= ?
                """,
                (float(now),),
            ).fetchall()
        async with self._lock:
            rows = await asyncio.to_thread(_q)
        return [self._row_to_run(r) for r in rows]


class RedisWorkflowStore:
    """Distributed Redis-backed WorkflowStore."""

    def __init__(
        self,
        url: str = "redis://localhost:6379/0",
        *,
        prefix: str = "shirdal:wf:",
        client: Any = None,
    ) -> None:
        self.prefix = prefix
        if client is not None:
            self._redis = client
        else:
            try:
                import redis.asyncio as aioredis  # type: ignore[import-not-found]
            except ImportError as exc:
                raise RuntimeError("Redis is not installed. Run: pip install 'shirdal[redis]'") from exc
            self._redis = aioredis.from_url(url, decode_responses=True)

    def _run_key(self, run_id: str) -> str:
        return f"{self.prefix}run:{run_id}"

    def _input_key(self, chat_id: int, user_id: int) -> str:
        return f"{self.prefix}input:{chat_id}:{user_id}"

    async def save_run(self, run: WorkflowRun) -> None:
        payload = json.dumps(
            {
                "run_id": run.run_id,
                "workflow_name": run.workflow_name,
                "chat_id": run.chat_id,
                "user_id": run.user_id,
                "status": run.status,
                "wait_kind": run.wait_kind,
                "wait_key": run.wait_key,
                "wake_at": run.wake_at,
                "history": run.history,
                "result": run.result,
                "error": run.error,
            },
            ensure_ascii=False,
        )
        await self._redis.set(self._run_key(run.run_id), payload)
        if run.status == "waiting" and run.wait_kind == "input":
            await self._redis.set(self._input_key(run.chat_id, run.user_id), run.run_id)
        else:
            cur = await self._redis.get(self._input_key(run.chat_id, run.user_id))
            if cur == run.run_id:
                await self._redis.delete(self._input_key(run.chat_id, run.user_id))
        timers_key = f"{self.prefix}timers"
        if run.status == "waiting" and run.wait_kind == "sleep" and run.wake_at is not None:
            if hasattr(self._redis, "zadd"):
                await self._redis.zadd(timers_key, {run.run_id: float(run.wake_at)})
        elif hasattr(self._redis, "zrem"):
            await self._redis.zrem(timers_key, run.run_id)

    async def get_run(self, run_id: str) -> WorkflowRun | None:
        raw = await self._redis.get(self._run_key(run_id))
        if not raw:
            return None
        d = json.loads(raw)
        return WorkflowRun(**d)

    async def find_waiting_input(self, chat_id: int, user_id: int) -> WorkflowRun | None:
        rid = await self._redis.get(self._input_key(chat_id, user_id))
        if not rid:
            return None
        run = await self.get_run(rid)
        if run is not None and run.status == "waiting" and run.wait_kind == "input":
            return run
        return None

    async def list_due_timers(self, now: float) -> list[WorkflowRun]:
        if not hasattr(self._redis, "zrangebyscore"):
            return []
        timers_key = f"{self.prefix}timers"
        due_ids = await self._redis.zrangebyscore(timers_key, "-inf", float(now))
        out: list[WorkflowRun] = []
        for rid in due_ids or []:
            run = await self.get_run(str(rid))
            if run is not None and run.status == "waiting" and run.wait_kind == "sleep" and run.wake_at is not None and run.wake_at <= now:
                out.append(run)
            elif (run is None or run.status != "waiting" or run.wait_kind != "sleep") and hasattr(self._redis, "zrem"):
                await self._redis.zrem(timers_key, rid)
        return out


class WorkflowContext:
    """Deterministic execution context passed to durable workflow functions."""

    def __init__(self, run: WorkflowRun, adapter: Any, store: WorkflowStore) -> None:
        self.run = run
        self.adapter = adapter
        self._store = store
        self._cursor = 0

    @property
    def chat_id(self) -> int:
        return self.run.chat_id

    @property
    def user_id(self) -> int:
        return self.run.user_id

    @property
    def run_id(self) -> str:
        return self.run.run_id

    async def send(self, text: str, *, parse_mode: str | None = "html") -> Any:
        if self.adapter is None:
            raise RuntimeError("WorkflowContext.send() requires an adapter; pass adapter=... to signal().")
        return await self.adapter.send_message(self.chat_id, text, parse_mode=parse_mode)

    async def step(self, key: str, fn: Callable[[], Any]) -> Any:
        """Execute `fn` exactly once; on replay return the memoized result."""
        idx = self._cursor
        if idx < len(self.run.history):
            entry = self.run.history[idx]
            if entry["key"] != key:
                raise RuntimeError(f"Non-deterministic workflow replay at step {idx}: expected {entry['key']!r}, got {key!r}")
            self._cursor += 1
            return entry["value"]

        res = fn()
        if inspect.isawaitable(res):
            res = await res
        self.run.history.append({"key": key, "value": res})
        self._cursor += 1
        await self._store.save_run(self.run)
        return res

    async def ask(self, prompt: str, *, key: str | None = None, parse_mode: str | None = "html") -> str:
        """Send prompt and durably suspend until the user replies."""
        step_key = key or f"ask:{self._cursor}"
        idx = self._cursor
        if idx < len(self.run.history):
            entry = self.run.history[idx]
            if entry["key"] != step_key:
                raise RuntimeError(f"Non-deterministic workflow replay at ask {idx}: {entry['key']!r} != {step_key!r}")
            self._cursor += 1
            return str(entry["value"])

        if self.adapter is None:
            raise RuntimeError("WorkflowContext.ask() requires an adapter; pass adapter=... to signal().")
        await self.adapter.send_message(self.chat_id, prompt, parse_mode=parse_mode)
        self.run.status = "waiting"
        self.run.wait_kind = "input"
        self.run.wait_key = step_key
        await self._store.save_run(self.run)
        raise _SuspendWorkflow()

    async def sleep(self, seconds: float, *, key: str | None = None) -> None:
        """Durably suspend workflow execution for `seconds`."""
        step_key = key or f"sleep:{self._cursor}"
        idx = self._cursor
        if idx < len(self.run.history):
            entry = self.run.history[idx]
            if entry["key"] != step_key:
                raise RuntimeError(f"Non-deterministic workflow replay at sleep {idx}")
            self._cursor += 1
            return

        self.run.status = "waiting"
        self.run.wait_kind = "sleep"
        self.run.wait_key = step_key
        self.run.wake_at = time.time() + max(0.0, float(seconds))
        await self._store.save_run(self.run)
        raise _SuspendWorkflow()

    async def wait_signal(self, signal_name: str, *, key: str | None = None) -> Any:
        """Durably suspend workflow execution until an external signal arrives."""
        step_key = key or f"signal:{signal_name}:{self._cursor}"
        idx = self._cursor
        if idx < len(self.run.history):
            entry = self.run.history[idx]
            if entry["key"] != step_key:
                raise RuntimeError(f"Non-deterministic workflow replay at signal {idx}")
            self._cursor += 1
            return entry["value"]

        self.run.status = "waiting"
        self.run.wait_kind = "signal"
        self.run.wait_key = f"{signal_name}:{step_key}"
        await self._store.save_run(self.run)
        raise _SuspendWorkflow()


class _WaitingWorkflowFilter(Filter):
    def __init__(self, engine: WorkflowEngine) -> None:
        self._engine = engine

    async def check(self, ctx: Context) -> bool:
        if not ctx.sender_id:
            return False
        run = await self._engine.store.find_waiting_input(ctx.chat_id, ctx.sender_id)
        return run is not None


class WorkflowEngine:
    """Orchestrates durable checkpointed conversations, timers, and signals."""

    def __init__(self, store: WorkflowStore | None = None) -> None:
        self.store: WorkflowStore = store or MemoryWorkflowStore()
        self._workflows: dict[str, Callable[[WorkflowContext], Awaitable[Any]]] = {}
        self._locks: weakref.WeakValueDictionary[str, asyncio.Lock] = weakref.WeakValueDictionary()
        self._default_adapter: Any = None

    def _get_lock(self, run_id: str) -> asyncio.Lock:
        lock = self._locks.get(run_id)
        if lock is None:
            lock = asyncio.Lock()
            self._locks[run_id] = lock
        return lock

    def workflow(self, name: str) -> Callable[[Callable[[WorkflowContext], Awaitable[Any]]], Callable[[WorkflowContext], Awaitable[Any]]]:
        def decorator(fn: Callable[[WorkflowContext], Awaitable[Any]]) -> Callable[[WorkflowContext], Awaitable[Any]]:
            self._workflows[name] = fn
            return fn
        return decorator

    def register(self, name: str, fn: Callable[[WorkflowContext], Awaitable[Any]]) -> None:
        self._workflows[name] = fn

    def mount(self, dispatcher: Any) -> None:
        """Attach durable workflow resume handler to a Shirdal Dispatcher."""
        dispatcher.register(_WaitingWorkflowFilter(self), self._on_message, event_type=EventType.NEW_MESSAGE)

    async def start(
        self,
        name: str,
        chat_id: int,
        user_id: int,
        adapter: Any,
        *,
        run_id: str | None = None,
    ) -> WorkflowRun:
        if name not in self._workflows:
            raise KeyError(f"Workflow {name!r} is not registered.")
        rid = run_id or uuid.uuid4().hex
        run = WorkflowRun(run_id=rid, workflow_name=name, chat_id=int(chat_id), user_id=int(user_id))
        await self.store.save_run(run)
        return await self._drive(run, adapter)

    async def signal(self, run_id: str, signal_name: str, payload: Any = None, *, adapter: Any = None) -> bool:
        lock = self._get_lock(run_id)
        async with lock:
            run = await self.store.get_run(run_id)
            if run is None or run.status != "waiting" or run.wait_kind != "signal" or not run.wait_key:
                return False
            expected_prefix = f"{signal_name}:"
            if not run.wait_key.startswith(expected_prefix):
                return False
            step_key = run.wait_key[len(expected_prefix) :]
            run.history.append({"key": step_key, "value": payload})
            run.status = "running"
            run.wait_kind = None
            run.wait_key = None
            await self.store.save_run(run)
            await self._drive_unlocked(run, adapter if adapter is not None else self._default_adapter)
        return True

    async def tick_timers(self, adapter: Any, *, now: float | None = None) -> int:
        ts = time.time() if now is None else float(now)
        due = await self.store.list_due_timers(ts)
        resumed = 0
        for candidate in due:
            lock = self._get_lock(candidate.run_id)
            async with lock:
                run = await self.store.get_run(candidate.run_id)
                if run is None or run.status != "waiting" or run.wait_kind != "sleep":
                    continue
                if run.wake_at is not None and run.wake_at > ts:
                    continue
                step_key = run.wait_key or f"sleep:{len(run.history)}"
                run.history.append({"key": step_key, "value": True})
                run.status = "running"
                run.wait_kind = None
                run.wait_key = None
                run.wake_at = None
                await self.store.save_run(run)
                await self._drive_unlocked(run, adapter)
                resumed += 1
        return resumed

    async def _on_message(self, ctx: Context) -> None:
        if not ctx.sender_id:
            return
        candidate = await self.store.find_waiting_input(ctx.chat_id, ctx.sender_id)
        if candidate is None:
            return
        lock = self._get_lock(candidate.run_id)
        async with lock:
            run = await self.store.get_run(candidate.run_id)
            if run is None or run.status != "waiting" or run.wait_kind != "input":
                return
            step_key = run.wait_key or f"ask:{len(run.history)}"
            run.history.append({"key": step_key, "value": ctx.text})
            run.status = "running"
            run.wait_kind = None
            run.wait_key = None
            await self.store.save_run(run)
            await self._drive_unlocked(run, ctx.adapter)

    async def _drive(self, run: WorkflowRun, adapter: Any) -> WorkflowRun:
        lock = self._get_lock(run.run_id)
        async with lock:
            return await self._drive_unlocked(run, adapter)

    async def _drive_unlocked(self, run: WorkflowRun, adapter: Any) -> WorkflowRun:
        if adapter is not None:
            self._default_adapter = adapter
        fn = self._workflows.get(run.workflow_name)
        if fn is None:
            run.status = "failed"
            run.error = f"Workflow {run.workflow_name!r} is not registered."
            await self.store.save_run(run)
            return run
        wf_ctx = WorkflowContext(run, adapter, self.store)
        try:
            res = await fn(wf_ctx)
            run.status = "completed"
            run.result = res
            run.wait_kind = None
            run.wait_key = None
            await self.store.save_run(run)
        except _SuspendWorkflow:
            pass
        except asyncio.CancelledError:
            run.status = "cancelled"
            run.wait_kind = None
            run.wait_key = None
            await self.store.save_run(run)
            raise
        except Exception as exc:
            run.status = "failed"
            run.error = str(exc)
            await self.store.save_run(run)
        return run
