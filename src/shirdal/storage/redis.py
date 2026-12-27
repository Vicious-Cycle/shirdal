from __future__ import annotations

import asyncio
import inspect
import json
import time
import weakref
from typing import Any

from shirdal.engine.fsm import FSMKey
from shirdal.storage.base import CachedChat, normalize_fsm_key


class RedisStorage:
    """Distributed Redis backend for FSM states and chat caching."""

    def __init__(
        self,
        url: str = "redis://localhost:6379/0",
        *,
        prefix: str = "shirdal:",
        client: Any = None,
        fsm_ttl: int | None = None,
    ) -> None:
        self.prefix = prefix
        self.fsm_ttl = fsm_ttl
        self._key_locks: weakref.WeakValueDictionary[str, asyncio.Lock] = weakref.WeakValueDictionary()
        if client is not None:
            self._redis = client
        else:
            try:
                import redis.asyncio as aioredis  # type: ignore[import-not-found]
            except ImportError as exc:
                raise RuntimeError(
                    "Redis is not installed. Run: pip install 'shirdal[redis]'"
                ) from exc
            self._redis = aioredis.from_url(url, decode_responses=True)

    def _get_lock(self, rkey: str) -> asyncio.Lock:
        lock = self._key_locks.get(rkey)
        if lock is None:
            lock = asyncio.Lock()
            self._key_locks[rkey] = lock
        return lock

    def _fsm_key(self, key: FSMKey) -> str:
        chat_id, user_id, topic_id = normalize_fsm_key(key)
        topic = f":{topic_id}" if topic_id else ""
        return f"{self.prefix}fsm:{chat_id}:{user_id}{topic}"

    def _chat_key(self, chat_id: int) -> str:
        return f"{self.prefix}chat:{chat_id}"

    async def _load_fsm(self, key: FSMKey) -> dict[str, Any]:
        raw = await self._redis.get(self._fsm_key(key))
        if not raw:
            return {"state": None, "data": {}}
        return dict(json.loads(raw))

    async def _save_fsm(self, key: FSMKey, payload: dict[str, Any]) -> None:
        await self._redis.set(
            self._fsm_key(key), json.dumps(payload, ensure_ascii=False), ex=self.fsm_ttl
        )

    async def get_state(self, key: FSMKey) -> str | None:
        payload = await self._load_fsm(key)
        return payload.get("state")

    async def set_state(self, key: FSMKey, state: str | None) -> None:
        rkey = self._fsm_key(key)
        lock = self._get_lock(rkey)
        async with lock:
            payload = await self._load_fsm(key)
            payload["state"] = state
            await self._save_fsm(key, payload)

    async def get_data(self, key: FSMKey) -> dict[str, Any]:
        payload = await self._load_fsm(key)
        return dict(payload.get("data", {}))

    async def update_data(self, key: FSMKey, **kwargs: Any) -> dict[str, Any]:
        rkey = self._fsm_key(key)
        lock = self._get_lock(rkey)
        async with lock:
            payload = await self._load_fsm(key)
            data = dict(payload.get("data", {}))
            data.update(kwargs)
            payload["data"] = data
            await self._save_fsm(key, payload)
            return data

    async def clear(self, key: FSMKey) -> None:
        rkey = self._fsm_key(key)
        lock = self._get_lock(rkey)
        async with lock:
            await self._redis.delete(rkey)

    async def aclose(self) -> None:
        aclose_fn = getattr(self._redis, "aclose", None)
        if callable(aclose_fn):
            await aclose_fn()
            return
        close_fn = getattr(self._redis, "close", None)
        if callable(close_fn):
            res = close_fn()
            if inspect.isawaitable(res):
                await res

    async def __aenter__(self) -> RedisStorage:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()

    async def set_chat(
        self,
        chat_id: int,
        *,
        chat_type: str = "private",
        title: str | None = None,
        username: str | None = None,
        extra: dict[str, Any] | None = None,
        ttl: float | None = None,
    ) -> CachedChat:
        expires_at = (time.time() + ttl) if ttl is not None else None
        record = CachedChat(
            chat_id=chat_id,
            chat_type=chat_type,
            title=title,
            username=username,
            extra=extra,
            expires_at=expires_at,
        )
        key = self._chat_key(chat_id)
        if ttl is not None and ttl <= 0:
            await self._redis.delete(key)
            return record
        raw = json.dumps(
            {
                "chat_id": chat_id,
                "chat_type": chat_type,
                "title": title,
                "username": username,
                "extra": extra,
                "expires_at": expires_at,
            },
            ensure_ascii=False,
        )
        if ttl is None:
            await self._redis.set(key, raw, ex=None)
        elif ttl >= 1 and float(ttl).is_integer():
            await self._redis.set(key, raw, ex=int(ttl))
        else:
            try:
                await self._redis.set(key, raw, px=max(1, int(ttl * 1000)))
            except TypeError:
                await self._redis.set(key, raw, ex=ttl)
        return record

    async def get_chat(self, chat_id: int) -> CachedChat | None:
        raw = await self._redis.get(self._chat_key(chat_id))
        if not raw:
            return None
        d = json.loads(raw)
        return CachedChat(
            chat_id=d["chat_id"],
            chat_type=d["chat_type"],
            title=d.get("title"),
            username=d.get("username"),
            extra=d.get("extra"),
            expires_at=d.get("expires_at"),
        )

    async def invalidate_chat(self, chat_id: int) -> None:
        await self._redis.delete(self._chat_key(chat_id))
