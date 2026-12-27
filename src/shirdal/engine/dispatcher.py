from __future__ import annotations

import asyncio
import contextlib
import contextvars
import logging
import weakref
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from shirdal.core.adapter import TransportAdapter
from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent
from shirdal.core.runtime import RuntimeProfile
from shirdal.engine.context import Context
from shirdal.engine.di import wrap_di_handler
from shirdal.engine.filters import Filter
from shirdal.engine.fsm import FSMStorage, FSMStrategy, MemoryStorage
from shirdal.guard.middleware import Middleware, NextHandler

logger = logging.getLogger("shirdal.dispatcher")

ContextHandler = Callable[[Context], Awaitable[Any]]
ErrorHandler = Callable[[Context, Exception], Awaitable[Any]]
WaiterKey = tuple[int, int]  # (chat_id, user_id)

_active_semaphore: contextvars.ContextVar[asyncio.Semaphore | None] = contextvars.ContextVar(
    "shirdal_active_semaphore", default=None
)
_active_chat_lock: contextvars.ContextVar[asyncio.Lock | None] = contextvars.ContextVar(
    "shirdal_active_chat_lock", default=None
)


@dataclass(slots=True)
class _Route:
    filter_obj: Filter | None
    handler: ContextHandler
    event_type: EventType = EventType.NEW_MESSAGE
    plugin_name: str | None = None
    chain: NextHandler | None = field(default=None, repr=False)


class Dispatcher:
    """Routes UpdateEvents through waiters, middlewares, filters, and global error handlers."""

    def __init__(
        self,
        task_pool: set[asyncio.Task[Any]] | None = None,
        storage: FSMStorage | None = None,
        fsm_strategy: FSMStrategy = FSMStrategy.USER_IN_CHAT,
        max_concurrency: int | None = None,
        *,
        per_chat_lock: bool = False,
        stop_on_match: bool = False,
    ) -> None:
        self._routes: list[_Route] = []
        self._routes_by_type: dict[EventType, list[_Route]] = {}
        self._middlewares: list[Middleware] = []
        self._middleware_plugins: dict[int, str] = {}
        self._error_handlers: list[ErrorHandler] = []
        self._error_handler_plugins: dict[int, str] = {}
        self._task_pool = task_pool if task_pool is not None else set()
        self.storage: FSMStorage = storage if storage is not None else MemoryStorage()
        self.fsm_strategy = fsm_strategy
        limit = RuntimeProfile.auto().max_concurrency if max_concurrency is None else int(max_concurrency)
        self._semaphore: asyncio.Semaphore | None = asyncio.Semaphore(limit) if limit > 0 else None
        self._per_chat_lock = per_chat_lock
        self._chat_locks: weakref.WeakValueDictionary[int, asyncio.Lock] = weakref.WeakValueDictionary()
        self.stop_on_match = stop_on_match
        self._waiters: dict[WaiterKey, list[tuple[Filter | None, asyncio.Future[Context]]]] = {}
        self._bot: Any = None

    def _get_chat_lock(self, chat_id: int) -> asyncio.Lock | None:
        if not self._per_chat_lock or chat_id == 0:
            return None
        lock = self._chat_locks.get(chat_id)
        if lock is None:
            lock = asyncio.Lock()
            self._chat_locks[chat_id] = lock
        return lock

    @contextlib.asynccontextmanager
    async def suspend_execution_locks(self) -> AsyncIterator[None]:
        """Temporarily release semaphore and per-chat lock while awaiting user input in ctx.ask()."""
        chat_lock = _active_chat_lock.get()
        sem = _active_semaphore.get()
        if chat_lock is not None and chat_lock.locked():
            chat_lock.release()
        else:
            chat_lock = None
        if sem is not None:
            sem.release()
        lock_tok = _active_chat_lock.set(None)
        sem_tok = _active_semaphore.set(None)
        try:
            yield
        finally:
            cancelled: asyncio.CancelledError | None = None
            if sem is not None:
                while True:
                    try:
                        await sem.acquire()
                        break
                    except asyncio.CancelledError as exc:
                        cancelled = exc
            if chat_lock is not None:
                while True:
                    try:
                        await chat_lock.acquire()
                        break
                    except asyncio.CancelledError as exc:
                        cancelled = exc
            _active_chat_lock.reset(lock_tok)
            _active_semaphore.reset(sem_tok)
            if cancelled is not None:
                raise cancelled

    def register_waiter(
        self,
        chat_id: int,
        user_id: int,
        future: asyncio.Future[Context],
        filter_obj: Filter | None = None,
    ) -> None:
        self._waiters.setdefault((chat_id, user_id), []).append((filter_obj, future))

    def cancel_waiter(
        self,
        chat_id: int,
        user_id: int,
        future: asyncio.Future[Context],
    ) -> None:
        key = (chat_id, user_id)
        entries = self._waiters.get(key)
        if not entries:
            return
        remaining = [(f, fut) for f, fut in entries if fut is not future]
        if remaining:
            self._waiters[key] = remaining
        else:
            self._waiters.pop(key, None)

    def add_middleware(self, middleware: Middleware, *, plugin_name: str | None = None) -> Middleware:
        self._middlewares.append(middleware)
        if plugin_name is not None:
            self._middleware_plugins[id(middleware)] = plugin_name
        for route in self._routes:
            route.chain = self._build_chain(route.handler)
        return middleware

    def register_error_handler(self, handler: ErrorHandler, *, plugin_name: str | None = None) -> ErrorHandler:
        self._error_handlers.append(handler)
        if plugin_name is not None:
            self._error_handler_plugins[id(handler)] = plugin_name
        return handler

    def register(
        self,
        filter_obj: Filter | None,
        handler: ContextHandler,
        *,
        event_type: EventType = EventType.NEW_MESSAGE,
        plugin_name: str | None = None,
    ) -> ContextHandler:
        route = _Route(
            filter_obj=filter_obj,
            handler=handler,
            event_type=event_type,
            plugin_name=plugin_name,
            chain=self._build_chain(handler),
        )
        self._routes.append(route)
        self._routes_by_type.setdefault(event_type, []).append(route)
        return handler

    def unregister_plugin(self, plugin_name: str) -> int:
        before = len(self._routes)
        self._routes = [r for r in self._routes if r.plugin_name != plugin_name]
        for ev_type, bucket in list(self._routes_by_type.items()):
            filtered = [r for r in bucket if r.plugin_name != plugin_name]
            if filtered:
                self._routes_by_type[ev_type] = filtered
            else:
                self._routes_by_type.pop(ev_type, None)
        removed_mw = [mw for mw in self._middlewares if self._middleware_plugins.get(id(mw)) == plugin_name]
        if removed_mw:
            self._middlewares = [mw for mw in self._middlewares if self._middleware_plugins.get(id(mw)) != plugin_name]
            for mw in removed_mw:
                self._middleware_plugins.pop(id(mw), None)
            for route in self._routes:
                route.chain = self._build_chain(route.handler)
        removed_eh = [eh for eh in self._error_handlers if self._error_handler_plugins.get(id(eh)) == plugin_name]
        if removed_eh:
            self._error_handlers = [eh for eh in self._error_handlers if self._error_handler_plugins.get(id(eh)) != plugin_name]
            for eh in removed_eh:
                self._error_handler_plugins.pop(id(eh), None)
        return before - len(self._routes)

    def _wrap_middlewares(self, leaf: NextHandler) -> NextHandler:
        call_next: NextHandler = leaf
        for mw in reversed(self._middlewares):
            prev = call_next

            async def _wrapped(c: Context, _mw: Middleware = mw, _next: NextHandler = prev) -> Any:
                return await _mw(c, _next)

            call_next = _wrapped
        return call_next

    def _build_chain(self, handler: ContextHandler) -> NextHandler:
        return self._wrap_middlewares(wrap_di_handler(handler))

    async def _handle_error(self, ctx: Context, exc: Exception, where: str) -> None:
        logger.exception("Unhandled exception in %s for message %s", where, ctx.id)
        for err_handler in list(self._error_handlers):
            try:
                await err_handler(ctx, exc)
            except Exception:
                logger.exception("Error inside on_error handler")

    async def _run_safe(self, chain: NextHandler, ctx: Context) -> None:
        chat_lock = self._get_chat_lock(ctx.chat_id)
        try:
            if self._semaphore is not None:
                async with self._semaphore:
                    sem_tok = _active_semaphore.set(self._semaphore)
                    try:
                        if chat_lock is not None:
                            async with chat_lock:
                                lock_tok = _active_chat_lock.set(chat_lock)
                                try:
                                    await chain(ctx)
                                finally:
                                    _active_chat_lock.reset(lock_tok)
                        else:
                            await chain(ctx)
                    finally:
                        _active_semaphore.reset(sem_tok)
            elif chat_lock is not None:
                async with chat_lock:
                    lock_tok = _active_chat_lock.set(chat_lock)
                    try:
                        await chain(ctx)
                    finally:
                        _active_chat_lock.reset(lock_tok)
            else:
                await chain(ctx)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            await self._handle_error(ctx, exc, "handler")

    async def _try_resolve_waiter(
        self, update: UpdateEvent, adapter: TransportAdapter
    ) -> bool:
        if update.type != EventType.NEW_MESSAGE or update.message is None:
            return False
        msg = update.message
        sender_id = msg.sender.id if msg.sender else 0
        key = (msg.chat.id, sender_id)
        entries = self._waiters.get(key)
        if not entries:
            return False

        ctx = Context(
            msg,
            adapter,
            task_pool=self._task_pool,
            storage=self.storage,
            fsm_strategy=self.fsm_strategy,
            dispatcher=self,
            bot=self._bot,
        )
        middleware_passed = False
        resolved = False

        async def _resolve_leaf(c: Context) -> None:
            nonlocal middleware_passed, resolved
            middleware_passed = True
            for entry in list(entries):
                flt, fut = entry
                if fut.done():
                    continue
                if flt is not None and not await flt.check(c):
                    c.command = None
                    c.args = []
                    c.arg_str = ""
                    c.match = None
                    continue
                if fut.done():
                    continue
                try:
                    entries.remove(entry)
                except ValueError:
                    continue
                if not entries:
                    self._waiters.pop(key, None)
                fut.set_result(c)
                resolved = True
                return

        chain = self._wrap_middlewares(_resolve_leaf)
        try:
            await chain(ctx)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            await self._handle_error(ctx, exc, "waiter")
            return True
        if not middleware_passed:
            # Blocked by middleware (e.g., antiflood or blacklist): consume update so it doesn't hit routes.
            return True
        return resolved

    async def dispatch(self, update: UpdateEvent, adapter: TransportAdapter) -> None:
        routes = list(self._routes_by_type.get(update.type, ()))
        if not routes and update.type != EventType.NEW_MESSAGE:
            return
        msg = update.message
        if msg is None:
            if not routes:
                return
            msg = MessageEvent(id=0, chat=ChatRef(id=0, type="private"), sender=None, raw=update.raw)

        if await self._try_resolve_waiter(update, adapter):
            return

        ctx: Context | None = None
        for route in routes:
            if ctx is None:
                ctx = Context(
                    msg,
                    adapter,
                    task_pool=self._task_pool,
                    storage=self.storage,
                    fsm_strategy=self.fsm_strategy,
                    dispatcher=self,
                    bot=self._bot,
                )
            else:
                ctx.command = None
                ctx.args = []
                ctx.arg_str = ""
                ctx.match = None

            if route.filter_obj is not None:
                try:
                    matched = await route.filter_obj.check(ctx)
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    await self._handle_error(ctx, exc, "filter")
                    continue
                if not matched:
                    continue

            chain = route.chain if route.chain is not None else self._build_chain(route.handler)
            dispatched_ctx = ctx
            ctx = None
            task = asyncio.create_task(self._run_safe(chain, dispatched_ctx))
            self._task_pool.add(task)
            task.add_done_callback(self._task_pool.discard)
            if self.stop_on_match:
                break
