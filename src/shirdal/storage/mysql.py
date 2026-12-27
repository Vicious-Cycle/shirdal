from __future__ import annotations

import asyncio
import copy
import json
from collections import OrderedDict
import time
import weakref
from typing import Any

from shirdal.engine.fsm import FSMKey
from shirdal.storage.base import CachedChat, _BoundedDict, normalize_fsm_key


class MySQLStorage:
    """Async MySQL storage backend (aiomysql pool) with L1 cache for FSM and chats."""

    def __init__(
        self,
        *,
        host: str = "127.0.0.1",
        port: int = 3306,
        user: str = "root",
        password: str = "",
        db: str = "shirdal",
        minsize: int = 1,
        maxsize: int = 10,
        pool: Any = None,
    ) -> None:
        self._dsn = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "db": db,
            "minsize": minsize,
            "maxsize": maxsize,
            "autocommit": True,
        }
        self._pool = pool
        self._init_lock = asyncio.Lock()
        self._schema_ready = False
        self._max_cache_size = 10_000
        self._fsm_cache: OrderedDict[FSMKey, tuple[str | None, dict[str, Any]]] = _BoundedDict(self._max_cache_size)
        self._chat_cache: OrderedDict[int, CachedChat] = _BoundedDict(self._max_cache_size)
        self._key_locks: weakref.WeakValueDictionary[tuple[int, int, int], asyncio.Lock] = weakref.WeakValueDictionary()
        self._chat_locks: weakref.WeakValueDictionary[int, asyncio.Lock] = weakref.WeakValueDictionary()

    def _get_lock(self, key: tuple[int, int, int]) -> asyncio.Lock:
        lock = self._key_locks.get(key)
        if lock is None:
            lock = asyncio.Lock()
            self._key_locks[key] = lock
        return lock

    def _get_chat_lock(self, chat_id: int) -> asyncio.Lock:
        lock = self._chat_locks.get(chat_id)
        if lock is None:
            lock = asyncio.Lock()
            self._chat_locks[chat_id] = lock
        return lock

    async def connect(self) -> None:
        if self._pool is not None and self._schema_ready:
            return
        async with self._init_lock:
            if self._pool is None:
                try:
                    import aiomysql  # type: ignore[import-not-found]
                except ImportError as exc:
                    raise RuntimeError(
                        "aiomysql is not installed. Run: pip install 'shirdal[mysql]'"
                    ) from exc
                self._pool = await aiomysql.create_pool(**self._dsn)
            if not self._schema_ready:
                await self._init_schema()
                self._schema_ready = True

    async def _execute(
        self, query: str, params: tuple[Any, ...] = (), *, fetchone: bool = False
    ) -> Any:
        if self._pool is None:
            await self.connect()
        async with self._pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params)
                if fetchone:
                    return await cur.fetchone()
                return None

    async def _init_schema(self) -> None:
        await self._execute(
            """
            CREATE TABLE IF NOT EXISTS shirdal_fsm (
                chat_id BIGINT NOT NULL,
                user_id BIGINT NOT NULL,
                topic_id BIGINT NOT NULL DEFAULT 0,
                state VARCHAR(1024),
                data MEDIUMTEXT NOT NULL,
                updated_at DOUBLE NOT NULL,
                PRIMARY KEY (chat_id, user_id, topic_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        await self._execute(
            """
            CREATE TABLE IF NOT EXISTS shirdal_chat_cache (
                chat_id BIGINT PRIMARY KEY,
                chat_type VARCHAR(32) NOT NULL,
                title VARCHAR(255),
                username VARCHAR(255),
                extra MEDIUMTEXT,
                expires_at DOUBLE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )

    async def _load_fsm(self, key: FSMKey) -> tuple[str | None, dict[str, Any]]:
        nkey = normalize_fsm_key(key)
        cached = self._fsm_cache.get(nkey)
        if cached is not None:
            return cached[0], copy.deepcopy(cached[1])
        row = await self._execute(
            "SELECT state, data FROM shirdal_fsm WHERE chat_id = %s AND user_id = %s AND topic_id = %s",
            nkey,
            fetchone=True,
        )
        if row is None:
            return None, {}
        state_val = row[0]
        data_val = json.loads(row[1]) if row[1] else {}
        self._fsm_cache[nkey] = (state_val, copy.deepcopy(data_val))
        return state_val, data_val

    async def _upsert_fsm(
        self, key: FSMKey, state_val: str | None, data_val: dict[str, Any]
    ) -> None:
        nkey = normalize_fsm_key(key)
        payload = json.dumps(data_val, ensure_ascii=False)
        await self._execute(
            """
            INSERT INTO shirdal_fsm (chat_id, user_id, topic_id, state, data, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                state = VALUES(state),
                data = VALUES(data),
                updated_at = VALUES(updated_at)
            """,
            (nkey[0], nkey[1], nkey[2], state_val, payload, time.time()),
        )
        self._fsm_cache[nkey] = (state_val, copy.deepcopy(data_val))

    async def get_state(self, key: FSMKey) -> str | None:
        nkey = normalize_fsm_key(key)
        lock = self._get_lock(nkey)
        async with lock:
            state_val, _ = await self._load_fsm(nkey)
            return state_val

    async def set_state(self, key: FSMKey, state: str | None) -> None:
        nkey = normalize_fsm_key(key)
        lock = self._get_lock(nkey)
        async with lock:
            _, data_val = await self._load_fsm(nkey)
            await self._upsert_fsm(nkey, state, data_val)

    async def get_data(self, key: FSMKey) -> dict[str, Any]:
        nkey = normalize_fsm_key(key)
        lock = self._get_lock(nkey)
        async with lock:
            _, data_val = await self._load_fsm(nkey)
            return data_val

    async def update_data(self, key: FSMKey, **kwargs: Any) -> dict[str, Any]:
        nkey = normalize_fsm_key(key)
        lock = self._get_lock(nkey)
        async with lock:
            state_val, data_val = await self._load_fsm(nkey)
            data_val.update(kwargs)
            await self._upsert_fsm(nkey, state_val, data_val)
            return copy.deepcopy(data_val)

    async def clear(self, key: FSMKey) -> None:
        nkey = normalize_fsm_key(key)
        lock = self._get_lock(nkey)
        async with lock:
            await self._execute(
                "DELETE FROM shirdal_fsm WHERE chat_id = %s AND user_id = %s AND topic_id = %s",
                nkey,
            )
            self._fsm_cache.pop(nkey, None)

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
        extra_json = json.dumps(extra, ensure_ascii=False) if extra is not None else None
        lock = self._get_chat_lock(chat_id)
        async with lock:
            await self._execute(
                """
                INSERT INTO shirdal_chat_cache (chat_id, chat_type, title, username, extra, expires_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    chat_type = VALUES(chat_type),
                    title = VALUES(title),
                    username = VALUES(username),
                    extra = VALUES(extra),
                    expires_at = VALUES(expires_at)
                """,
                (chat_id, chat_type, title, username, extra_json, expires_at),
            )
            self._chat_cache[chat_id] = copy.deepcopy(record)
        return record

    async def get_chat(self, chat_id: int) -> CachedChat | None:
        now = time.time()
        lock = self._get_chat_lock(chat_id)
        async with lock:
            cached = self._chat_cache.get(chat_id)
            if cached is not None:
                if cached.expires_at is None or cached.expires_at > now:
                    return copy.deepcopy(cached)
                self._chat_cache.pop(chat_id, None)

            row = await self._execute(
                "SELECT chat_id, chat_type, title, username, extra, expires_at FROM shirdal_chat_cache WHERE chat_id = %s",
                (chat_id,),
                fetchone=True,
            )
            if row is None:
                return None
            expires_at = row[5]
            if expires_at is not None and expires_at <= now:
                await self._execute("DELETE FROM shirdal_chat_cache WHERE chat_id = %s", (chat_id,))
                return None
            record = CachedChat(
                chat_id=row[0],
                chat_type=row[1],
                title=row[2],
                username=row[3],
                extra=json.loads(row[4]) if row[4] else None,
                expires_at=expires_at,
            )
            self._chat_cache[chat_id] = copy.deepcopy(record)
            return record

    async def invalidate_chat(self, chat_id: int) -> None:
        lock = self._get_chat_lock(chat_id)
        async with lock:
            self._chat_cache.pop(chat_id, None)
            await self._execute("DELETE FROM shirdal_chat_cache WHERE chat_id = %s", (chat_id,))

    async def aclose(self) -> None:
        async with self._init_lock:
            self._fsm_cache.clear()
            self._chat_cache.clear()
            if self._pool is not None:
                self._pool.close()
                await self._pool.wait_closed()
                self._pool = None
            self._schema_ready = False

    async def __aenter__(self) -> MySQLStorage:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()
