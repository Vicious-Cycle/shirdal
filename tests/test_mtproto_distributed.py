"""Tests for distributed RedisPeerCache, RedisUpdateStateStore, and Gateway/Worker streaming."""

from __future__ import annotations

import asyncio
import unittest
from collections.abc import AsyncIterator
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.mtproto import (
    RedisPeerCache,
    RedisUpdateStateStore,
    UpdateStateTracker,
    UpdateStreamGateway,
    UpdateStreamWorker,
    deserialize_update_event,
    serialize_update_event,
)


class _FakeAsyncRedis:
    def __init__(self) -> None:
        self.kv: dict[str, str] = {}
        self.streams: dict[str, list[tuple[str, dict[str, str]]]] = {}
        self.groups: dict[tuple[str, str], int] = {}
        self.acked: list[tuple[str, str, str]] = []
        self._seq = 0

    async def get(self, key: str) -> str | None:
        return self.kv.get(key)

    async def set(self, key: str, value: str, *, ex: int | None = None, nx: bool = False) -> bool:
        if nx and key in self.kv:
            return False
        self.kv[key] = value
        return True

    async def delete(self, key: str) -> int:
        return 1 if self.kv.pop(key, None) is not None else 0

    async def xadd(self, stream: str, fields: dict[str, str], *, maxlen: int | None = None) -> str:
        self._seq += 1
        mid = f"{self._seq}-0"
        self.streams.setdefault(stream, []).append((mid, fields))
        return mid

    async def xgroup_create(self, stream: str, group: str, *, id: str = "0", mkstream: bool = True) -> None:
        self.groups.setdefault((stream, group), 0)

    async def xreadgroup(
        self,
        group: str,
        consumer: str,
        streams: dict[str, str],
        *,
        count: int = 16,
        block: int = 1000,
    ) -> list[tuple[str, list[tuple[str, dict[str, str]]]]]:
        out = []
        for sname in streams:
            items = self.streams.get(sname, [])
            idx = self.groups.get((sname, group), 0)
            if idx < len(items):
                batch = items[idx : idx + count]
                self.groups[(sname, group)] = idx + len(batch)
                out.append((sname, batch))
        return out

    async def xack(self, stream: str, group: str, msg_id: str) -> int:
        self.acked.append((stream, group, msg_id))
        return 1


class _FakeAdapter:
    def __init__(self, events: list[UpdateEvent]) -> None:
        self._events = events

    async def listen(self) -> AsyncIterator[UpdateEvent]:
        for ev in self._events:
            yield ev


class DistributedTests(unittest.IsolatedAsyncioTestCase):
    async def test_redis_peer_cache_and_username_lookup(self) -> None:
        r = _FakeAsyncRedis()
        c1 = RedisPeerCache(client=r)
        c2 = RedisPeerCache(client=r)

        await c1.put("channel", 1001, access_hash=99999, username="@shirdal_news")
        rec = await c2.get_by_username("shirdal_news")
        self.assertIsNotNone(rec)
        assert rec is not None
        self.assertEqual((rec.peer_type, rec.peer_id, rec.access_hash), ("channel", 1001, 99999))

    async def test_redis_update_state_and_gateway_lease(self) -> None:
        r = _FakeAsyncRedis()
        s1 = RedisUpdateStateStore(client=r)
        s2 = RedisUpdateStateStore(client=r)

        self.assertTrue(await s1.acquire_gateway_lease(ttl=15))
        self.assertFalse(await s2.acquire_gateway_lease(ttl=15))

        tracker = UpdateStateTracker(pts=10, qts=2, seq=5, date=1700000, channel_pts={100: 55})
        await s1.save(tracker)
        loaded = await s2.load()
        self.assertEqual((loaded.pts, loaded.qts, loaded.seq, loaded.channel_pts), (10, 2, 5, {100: 55}))

        await s1.release_gateway_lease()
        self.assertTrue(await s2.acquire_gateway_lease(ttl=15))

    async def test_gateway_to_multi_worker_stream_roundtrip(self) -> None:
        r = _FakeAsyncRedis()
        events = [
            UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(
                    id=i,
                    chat=ChatRef(id=42, type="private", title="Ali"),
                    sender=UserRef(id=42, first_name="Ali"),
                    text=f"msg-{i}",
                ),
            )
            for i in range(1, 5)
        ]
        # Verify serialization fidelity
        roundtrip = deserialize_update_event(serialize_update_event(events[0]))
        assert roundtrip.message is not None
        self.assertEqual(roundtrip.message.text, "msg-1")

        gw = UpdateStreamGateway(_FakeAdapter(events), client=r)
        self.assertEqual(await gw.run(), 4)

        seen_w1: list[str] = []
        seen_w2: list[str] = []
        w1 = UpdateStreamWorker(client=r, consumer="w1", batch_size=2, block_ms=10)
        w2 = UpdateStreamWorker(client=r, consumer="w2", batch_size=2, block_ms=10)

        async def h1(ev: UpdateEvent) -> None:
            assert ev.message is not None
            seen_w1.append(ev.message.text)

        async def h2(ev: UpdateEvent) -> None:
            assert ev.message is not None
            seen_w2.append(ev.message.text)

        await asyncio.gather(w1.run(h1, max_events=2), w2.run(h2, max_events=2))
        self.assertEqual(sorted(seen_w1 + seen_w2), ["msg-1", "msg-2", "msg-3", "msg-4"])
        self.assertEqual(len(r.acked), 4)


if __name__ == "__main__":
    unittest.main()
