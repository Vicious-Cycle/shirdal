from __future__ import annotations

import asyncio
import time
from collections import defaultdict
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, AsyncIterator, TypeVar

from shirdal.core.adapter import FloodWaitError, TransportAdapter
from shirdal.core.events import ChatAction, ChatRef, MessageEvent, UpdateEvent

T = TypeVar("T")


@dataclass(slots=True)
class AntiFloodConfig:
    """Configuration for per-chat pacing and automatic FloodWait recovery."""

    per_chat_interval: float = 0.25
    max_wait_seconds: float = 60.0
    max_retries: int = 3
    safety_buffer: float = 0.05
    max_concurrent: int = 16


@dataclass(slots=True)
class FloodStats:
    total_requests: int = 0
    flood_waits_handled: int = 0
    retries: int = 0
    total_slept_seconds: float = 0.0


class AntiFloodAdapter:
    """Transparent TransportAdapter wrapper providing rate pacing and FloodWait recovery."""

    def __init__(
        self,
        inner: TransportAdapter,
        config: AntiFloodConfig | None = None,
    ) -> None:
        self.inner = inner
        self.config = config or AntiFloodConfig()
        self.stats = FloodStats()
        self._semaphore = asyncio.Semaphore(self.config.max_concurrent)
        self._chat_locks: dict[int | str, asyncio.Lock] = defaultdict(asyncio.Lock)

        self._last_chat_call: dict[int | str, float] = {}
        self._global_cooldown_until: float = 0.0

    @property
    def raw(self) -> TransportAdapter:
        return self.inner

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self.inner, name)
        if not callable(attr):
            return attr
        import inspect
        if not inspect.iscoroutinefunction(attr):
            return attr

        async def _guarded(*args: Any, **kwargs: Any) -> Any:
            chat_id = kwargs.get("chat_id")
            if chat_id is None and args and isinstance(args[0], int):
                chat_id = args[0]
            return await self._execute(chat_id, lambda: attr(*args, **kwargs))

        return _guarded

    @property
    def is_connected(self) -> bool:
        return self.inner.is_connected

    async def connect(self) -> None:
        await self.inner.connect()

    async def disconnect(self) -> None:
        await self.inner.disconnect()

    def listen(self) -> AsyncIterator[UpdateEvent]:
        return self.inner.listen()

    async def _wait_global_cooldown(self) -> None:
        now = time.monotonic()
        if self._global_cooldown_until > now:
            delay = self._global_cooldown_until - now
            self.stats.total_slept_seconds += delay
            await asyncio.sleep(delay)

    async def _pace_chat(self, chat_id: int | str | None) -> None:
        if chat_id is None or self.config.per_chat_interval <= 0:
            return
        now = time.monotonic()
        last = self._last_chat_call.get(chat_id)
        if last is not None:
            elapsed = now - last
            if elapsed < self.config.per_chat_interval:
                delay = self.config.per_chat_interval - elapsed
                self.stats.total_slept_seconds += delay
                await asyncio.sleep(delay)
        now_ts = time.monotonic()
        self._last_chat_call[chat_id] = now_ts
        if len(self._last_chat_call) > 2000:
            cutoff = now_ts - max(60.0, self.config.per_chat_interval * 20)
            stale = [k for k, ts in self._last_chat_call.items() if ts < cutoff and k != chat_id]
            for k in stale[:500]:
                self._last_chat_call.pop(k, None)
                lk = self._chat_locks.get(k)
                if lk is not None and not lk.locked():
                    self._chat_locks.pop(k, None)

    async def _execute(
        self,
        chat_id: int | str | None,
        call: Callable[[], Awaitable[T]],
    ) -> T:
        lock = self._chat_locks[chat_id] if chat_id is not None else None

        for attempt in range(self.config.max_retries + 1):
            wait_after = 0.0
            async with self._semaphore:
                if lock is not None:
                    async with lock:
                        await self._wait_global_cooldown()
                        await self._pace_chat(chat_id)
                        try:
                            self.stats.total_requests += 1
                            return await call()
                        except FloodWaitError as exc:
                            if (
                                exc.seconds > self.config.max_wait_seconds
                                or attempt >= self.config.max_retries
                            ):
                                raise
                            wait_after = exc.seconds + self.config.safety_buffer
                            self._global_cooldown_until = max(
                                self._global_cooldown_until,
                                time.monotonic() + wait_after,
                            )
                            self.stats.flood_waits_handled += 1
                            self.stats.retries += 1
                            self.stats.total_slept_seconds += wait_after
                else:
                    await self._wait_global_cooldown()
                    try:
                        self.stats.total_requests += 1
                        return await call()
                    except FloodWaitError as exc:
                        if (
                            exc.seconds > self.config.max_wait_seconds
                            or attempt >= self.config.max_retries
                        ):
                            raise
                        wait_after = exc.seconds + self.config.safety_buffer
                        self._global_cooldown_until = max(
                            self._global_cooldown_until,
                            time.monotonic() + wait_after,
                        )
                        self.stats.flood_waits_handled += 1
                        self.stats.retries += 1
                        self.stats.total_slept_seconds += wait_after
            if wait_after > 0:
                await asyncio.sleep(wait_after)

        raise RuntimeError("Unreachable retry loop exit")

    async def invoke(self, method: str, **params: Any) -> Any:
        chat_id = params.get("chat_id")
        return await self._execute(chat_id, lambda: self.inner.invoke(method, **params))

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        return await self._execute(
            chat_id,
            lambda: self.inner.send_message(
                chat_id, text, reply_to=reply_to, parse_mode=parse_mode, **kwargs
            ),
        )

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        return await self._execute(
            chat_id,
            lambda: self.inner.edit_message(
                chat_id, message_id, text, parse_mode=parse_mode, **kwargs
            ),
        )

    async def delete_messages(
        self,
        chat_id: int | str,
        message_ids: list[int],
        *,
        revoke: bool = True,
    ) -> int:
        return await self._execute(
            chat_id,
            lambda: self.inner.delete_messages(chat_id, message_ids, revoke=revoke),
        )

    async def send_media(
        self,
        chat_id: int | str,
        media: str | Path | bytes,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        progress: Any = None,
        **kwargs: Any,
    ) -> MessageEvent:
        return await self._execute(
            chat_id,
            lambda: self.inner.send_media(
                chat_id,
                media,
                caption=caption,
                reply_to=reply_to,
                parse_mode=parse_mode,
                progress=progress,
                **kwargs,
            ),
        )

    async def send_album(
        self,
        chat_id: int | str,
        media_items: Sequence[str | Path | bytes],
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> list[MessageEvent]:
        return await self._execute(
            chat_id,
            lambda: self.inner.send_album(
                chat_id,
                media_items,
                caption=caption,
                reply_to=reply_to,
                parse_mode=parse_mode,
            ),
        )

    async def download_media(
        self,
        message: MessageEvent,
        *,
        destination: str | Path | None = None,
        progress: Any = None,
        **kwargs: Any,
    ) -> Path | bytes:
        return await self._execute(
            message.chat.id,
            lambda: self.inner.download_media(
                message, destination=destination, progress=progress, **kwargs
            ),
        )

    async def send_reaction(
        self,
        chat_id: int | str,
        message_id: int,
        emoji: str | None,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.send_reaction(chat_id, message_id, emoji),
        )

    async def send_chat_action(
        self,
        chat_id: int | str,
        action: ChatAction | str,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.send_chat_action(chat_id, action),
        )

    async def pin_message(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        silent: bool = True,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.pin_message(chat_id, message_id, silent=silent),
        )

    async def ban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.ban_user(chat_id, user_id, until_date=until_date),
        )

    async def unban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.unban_user(chat_id, user_id),
        )

    async def mute_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.mute_user(chat_id, user_id, until_date=until_date),
        )

    async def kick_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        await self._execute(
            chat_id,
            lambda: self.inner.kick_user(chat_id, user_id),
        )

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        return await self._execute(
            chat_id,
            lambda: self.inner.get_chat(chat_id),
        )


class AdaptiveRateLimiter:
    """Adaptive token-pacing limiter that backs off on FLOOD_WAIT and recovers on successes."""

    def __init__(
        self,
        *,
        base_interval: float = 0.0,
        min_interval: float = 0.0,
        max_interval: float = 5.0,
        backoff_factor: float = 2.0,
        recovery_factor: float = 0.9,
        success_threshold: int = 10,
    ) -> None:
        self.base_interval = max(0.0, float(base_interval))
        self.min_interval = max(0.0, float(min_interval))
        self.max_interval = max(self.min_interval, float(max_interval))
        self.backoff_factor = max(1.1, float(backoff_factor))
        self.recovery_factor = min(0.99, max(0.1, float(recovery_factor)))
        self.success_threshold = max(1, int(success_threshold))

        self.current_interval = self.base_interval
        self._success_streak = 0
        self._last_sent_at = 0.0
        self._blocked_until = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        async with self._lock:
            now = time.monotonic()
            wait_for = max(0.0, self._blocked_until - now)
            if self.current_interval > 0.0 and self._last_sent_at > 0.0:
                since_last = now - self._last_sent_at
                wait_for = max(wait_for, self.current_interval - since_last)
            if wait_for > 0.0:
                await asyncio.sleep(wait_for)
            self._last_sent_at = time.monotonic()

    def record_flood_wait(self, wait_seconds: float) -> float:
        self._success_streak = 0
        now = time.monotonic()
        self._blocked_until = max(self._blocked_until, now + max(0.0, float(wait_seconds)))
        if self.current_interval <= 0.0:
            self.current_interval = min(self.max_interval, max(0.05, float(wait_seconds) * 0.05))
        else:
            self.current_interval = min(self.max_interval, self.current_interval * self.backoff_factor)
        return self.current_interval

    def record_success(self) -> None:
        self._success_streak += 1
        if self._success_streak >= self.success_threshold:
            self._success_streak = 0
            if self.current_interval > self.min_interval:
                nxt = self.current_interval * self.recovery_factor
                self.current_interval = self.min_interval if nxt < max(self.min_interval, 1e-4) else nxt
