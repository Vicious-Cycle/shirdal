from __future__ import annotations

import asyncio
import os
import pathlib
import stat
import sys
import tempfile
import unittest

from shirdal.mtproto.updates import PeerCache
from shirdal.storage.sqlite import SQLiteStorage


def _mode(path: pathlib.Path) -> int:
    return stat.S_IMODE(os.stat(path).st_mode)


class _SpyConnection:
    def __init__(self, real_conn):
        self._real = real_conn
        self.writes = 0

    def execute(self, *args, **kwargs):
        self.writes += 1
        return self._real.execute(*args, **kwargs)

    def __getattr__(self, name: str):
        return getattr(self._real, name)


class TestPhase37Hardening(unittest.IsolatedAsyncioTestCase):
    @unittest.skipIf(sys.platform == "win32", "POSIX permissions only")
    def test_secret_dbs_are_owner_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            db = tmp / "peers.db"
            cache = PeerCache(db)
            try:
                self.assertEqual(_mode(db), 0o600)
            finally:
                if cache._conn is not None:
                    cache._conn.close()

            st = tmp / "state.db"
            storage = SQLiteStorage(st)
            try:
                self.assertEqual(_mode(st), 0o600)
            finally:
                storage.close()

    def test_peercache_skips_unchanged_writes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            db_path = tmp / "p.db"
            cache = PeerCache(db_path)
            try:
                cache.put("user", 1, 111, "bob")
                spy = _SpyConnection(cache._conn)
                cache._conn = spy  # type: ignore[assignment]

                cache.put("user", 1, 111, "bob")  # identical -> no DB write
                self.assertEqual(spy.writes, 0)

                cache.put("user", 1, 222, "bob")  # changed -> persisted
                self.assertEqual(spy.writes, 1)
            finally:
                if cache._conn is not None:
                    cache._conn.close()

            reader = PeerCache(db_path)
            try:
                rec = reader.get("user", 1)
                self.assertIsNotNone(rec)
                assert rec is not None
                self.assertEqual(rec.access_hash, 222)
            finally:
                if reader._conn is not None:
                    reader._conn.close()

    async def test_sqlite_storage_roundtrip_in_threads(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            s = SQLiteStorage(tmp / "s.db")
            key = (1, 2)
            await asyncio.gather(*(s.update_data(key, **{f"k{i}": i}) for i in range(20)))
            data = await s.get_data(key)
            self.assertEqual(data, {f"k{i}": i for i in range(20)})
            await s.set_state(key, "waiting")
            s.close()

            s2 = SQLiteStorage(tmp / "s.db")  # persisted, not just cached
            try:
                self.assertEqual(await s2.get_state(key), "waiting")
                await s2.set_chat(5, title="t", ttl=60)
                s2._chat_cache.clear()
                chat = await s2.get_chat(5)
                self.assertIsNotNone(chat)
                assert chat is not None
                self.assertEqual(chat.title, "t")
                await s2.invalidate_chat(5)
                self.assertIsNone(await s2.get_chat(5))
                await s2.clear(key)
                s2._fsm_cache.clear()
                self.assertIsNone(await s2.get_state(key))
            finally:
                s2.close()

    async def test_gap_during_running_sync_triggers_rerun(self) -> None:
        """A pts gap seen while getDifference is in flight must cause one more sync, not be lost."""
        from shirdal import NativeMTProtoAdapter

        ad = NativeMTProtoAdapter(1, "h", auth_key=os.urandom(256))
        ad.updates.pts = 10
        calls = 0
        gate = asyncio.Event()

        async def fake_once() -> None:
            nonlocal calls
            calls += 1
            if calls == 1:
                await gate.wait()

        ad._sync_updates_once = fake_once  # type: ignore[method-assign]
        first = asyncio.create_task(ad.sync_updates_state())
        await asyncio.sleep(0)
        await ad.sync_updates_state()  # requested while the first is running
        gate.set()
        await first
        self.assertEqual(calls, 2)

    def test_layer_234_difference_types_roundtrip(self) -> None:
        """Layer 234 added a leading `flags` + optional `topics` to updates.difference*."""
        from shirdal.mtproto.tl_runtime import api_layer, get_schema

        self.assertGreaterEqual(api_layer(), 234)
        s = get_schema()
        st = {"_": "updates.state", "pts": 5, "qts": 0, "date": 1, "seq": 2, "unread_count": 0}
        base = {
            "new_messages": [],
            "new_encrypted_messages": [],
            "other_updates": [],
            "chats": [],
            "users": [],
        }
        for name, extra in (
            ("updates.difference", {"state": st}),
            ("updates.differenceSlice", {"intermediate_state": st}),
        ):
            back = s.deserialize(s.serialize(name, {**base, **extra}))
            self.assertEqual(back["_"], name)
            self.assertEqual(back["new_messages"], [])
        ch = s.deserialize(
            s.serialize(
                "updates.channelDifference",
                {"final": True, "pts": 9, "new_messages": [], "other_updates": [], "chats": [], "users": []},
            )
        )
        self.assertEqual(ch["pts"], 9)
        self.assertIs(ch["final"], True)
