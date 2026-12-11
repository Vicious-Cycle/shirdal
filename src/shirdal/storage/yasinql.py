from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path
from typing import Any

from shirdal.engine.fsm import FSMKey
from shirdal.storage.base import CachedChat


class YasinQLStorage:
    """Sharded, lock-free async YasinQL storage with L1 in-memory cache for FSM and chats."""

    def __init__(
        self,
        db_dir: str | Path = "shirdal_yasinql",
        *,
        shards: int = 4,
    ) -> None:
        try:
            from yasinql import YasinConfig, YasinQL  # type: ignore[import-not-found]
        except ImportError as exc:
            raise ImportError(
                "YasinQLStorage requires 'yasinql'. Install it with: pip install shirdal[yasinql]"
            ) from exc

        self.db_dir = Path(db_dir)
        self._shards = max(1, int(shards))
        self._db = YasinQL(YasinConfig(data_dir=self.db_dir, num_shards=self._shards))
        self._started = False
        self._init_lock = asyncio.Lock()

        self._fsm_cache: dict[FSMKey, tuple[str | None, dict[str, Any]]] = {}
        self._chat_cache: dict[int, CachedChat] = {}

    async def _ensure_started(self) -> None:
        if self._started:
            return
        async with self._init_lock:
            if self._started:
                return
            await self._db.startup()

            def _init_schema(tx: Any) -> None:
                tx.execute(
                    """
                    CREATE TABLE IF NOT EXISTS fsm_states (
                        chat_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        state TEXT,
                        data TEXT NOT NULL DEFAULT '{}',
                        updated_at REAL NOT NULL,
                        PRIMARY KEY (chat_id, user_id)
                    )
                    """
                )
                tx.execute(
                    """
                    CREATE TABLE IF NOT EXISTS chat_cache (
                        chat_id INTEGER PRIMARY KEY,
                        chat_type TEXT NOT NULL,
                        title TEXT,
                        username TEXT,
                        extra TEXT,
                        expires_at REAL
                    )
                    """
                )

            for shard_id in range(self._shards):
                await self._db.run_tx(shard_key=shard_id, fn=_init_schema)
            self._started = True

    async def _load_fsm(self, key: FSMKey) -> tuple[str | None, dict[str, Any]]:
        cached = self._fsm_cache.get(key)
        if cached is not None:
            return cached[0], dict(cached[1])

        await self._ensure_started()
        row = await self._db.fetch_one(
            "SELECT state, data FROM fsm_states WHERE chat_id = ? AND user_id = ?",
            (key[0], key[1]),
            shard_key=key[0],
        )
        if row is None:
            return None, {}
        state_val = row[0]
        data_val = json.loads(row[1]) if row[1] else {}
        self._fsm_cache[key] = (state_val, dict(data_val))
        return state_val, data_val

    async def _upsert_fsm(
        self, key: FSMKey, state_val: str | None, data_val: dict[str, Any]
    ) -> None:
        await self._ensure_started()
        payload = json.dumps(data_val, ensure_ascii=False)
        now = time.time()

        def _write(tx: Any) -> None:
            tx.execute(
                """
                INSERT INTO fsm_states (chat_id, user_id, state, data, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(chat_id, user_id) DO UPDATE SET
                    state = excluded.state,
                    data = excluded.data,
                    updated_at = excluded.updated_at
                """,
                (key[0], key[1], state_val, payload, now),
            )

        await self._db.run_tx(shard_key=key[0], fn=_write)
        self._fsm_cache[key] = (state_val, dict(data_val))

    async def get_state(self, key: FSMKey) -> str | None:
        state_val, _ = await self._load_fsm(key)
        return state_val

    async def set_state(self, key: FSMKey, state: str | None) -> None:
        _, data_val = await self._load_fsm(key)
        await self._upsert_fsm(key, state, data_val)

    async def get_data(self, key: FSMKey) -> dict[str, Any]:
        _, data_val = await self._load_fsm(key)
        return data_val

    async def update_data(self, key: FSMKey, **kwargs: Any) -> dict[str, Any]:
        state_val, data_val = await self._load_fsm(key)
        data_val.update(kwargs)
        await self._upsert_fsm(key, state_val, data_val)
        return dict(data_val)

    async def clear(self, key: FSMKey) -> None:
        await self._ensure_started()

        def _delete(tx: Any) -> None:
            tx.execute(
                "DELETE FROM fsm_states WHERE chat_id = ? AND user_id = ?",
                (key[0], key[1]),
            )

        await self._db.run_tx(shard_key=key[0], fn=_delete)
        self._fsm_cache.pop(key, None)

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
        await self._ensure_started()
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

        def _write(tx: Any) -> None:
            tx.execute(
                """
                INSERT INTO chat_cache (chat_id, chat_type, title, username, extra, expires_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET
                    chat_type = excluded.chat_type,
                    title = excluded.title,
                    username = excluded.username,
                    extra = excluded.extra,
                    expires_at = excluded.expires_at
                """,
                (chat_id, chat_type, title, username, extra_json, expires_at),
            )

        await self._db.run_tx(shard_key=chat_id, fn=_write)
        self._chat_cache[chat_id] = record
        return record

    async def get_chat(self, chat_id: int) -> CachedChat | None:
        now = time.time()
        cached = self._chat_cache.get(chat_id)
        if cached is not None:
            if cached.expires_at is None or cached.expires_at > now:
                return cached
            self._chat_cache.pop(chat_id, None)

        await self._ensure_started()
        row = await self._db.fetch_one(
            "SELECT chat_id, chat_type, title, username, extra, expires_at"
            " FROM chat_cache WHERE chat_id = ?",
            (chat_id,),
            shard_key=chat_id,
        )
        if row is None:
            return None
        expires_at = row[5]
        if expires_at is not None and expires_at <= now:
            await self.invalidate_chat(chat_id)
            return None
        record = CachedChat(
            chat_id=row[0],
            chat_type=row[1],
            title=row[2],
            username=row[3],
            extra=json.loads(row[4]) if row[4] else None,
            expires_at=expires_at,
        )
        self._chat_cache[chat_id] = record
        return record

    async def invalidate_chat(self, chat_id: int) -> None:
        self._chat_cache.pop(chat_id, None)
        await self._ensure_started()

        def _delete(tx: Any) -> None:
            tx.execute(
                "DELETE FROM chat_cache WHERE chat_id = ?",
                (chat_id,),
            )

        await self._db.run_tx(shard_key=chat_id, fn=_delete)

    async def aclose(self) -> None:
        if self._started:
            await self._db.shutdown()
            self._started = False

    def close(self) -> None:
        if not self._started:
            return
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            asyncio.run(self.aclose())
        else:
            loop.create_task(self.aclose())
