"""Distributed Redis backends and Gateway/Worker update streaming for Multi-Worker Shirdal."""

from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import asdict
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.mtproto.updates import PeerRecord, UpdateStateTracker


def _build_redis_client(url: str = "redis://localhost:6379/0", client: Any = None) -> Any:
    if client is not None:
        return client
    try:
        import redis.asyncio as aioredis  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError("Redis is not installed. Run: pip install 'shirdal[redis]'") from exc
    return aioredis.from_url(url, decode_responses=True)


class RedisPeerCache:
    """L1 in-memory + L2 Redis-backed distributed cache for MTProto Peer access_hash values."""

    def __init__(
        self,
        url: str = "redis://localhost:6379/0",
        *,
        prefix: str = "shirdal:mtproto:",
        client: Any = None,
        ttl: int | None = None,
    ) -> None:
        self.prefix = prefix
        self.ttl = ttl
        self._redis = _build_redis_client(url, client)
        self._l1_peers: dict[tuple[str, int], PeerRecord] = {}
        self._l1_usernames: dict[str, tuple[str, int]] = {}

    def _peer_key(self, peer_type: str, peer_id: int) -> str:
        return f"{self.prefix}peer:{peer_type.lower()}:{int(peer_id)}"

    def _uname_key(self, username: str) -> str:
        return f"{self.prefix}uname:{username.lstrip('@').lower()}"

    async def put(
        self,
        peer_type: str,
        peer_id: int,
        access_hash: int = 0,
        username: str | None = None,
    ) -> PeerRecord:
        norm = peer_type.lower()
        clean_u = username.lstrip("@") if username else None
        rec = PeerRecord(norm, int(peer_id), int(access_hash), clean_u)
        self._l1_peers[(norm, rec.peer_id)] = rec
        if clean_u:
            self._l1_usernames[clean_u.lower()] = (norm, rec.peer_id)

        payload = json.dumps(
            {
                "peer_type": rec.peer_type,
                "peer_id": rec.peer_id,
                "access_hash": rec.access_hash,
                "username": rec.username,
            }
        )
        await self._redis.set(self._peer_key(norm, rec.peer_id), payload, ex=self.ttl)
        if clean_u:
            await self._redis.set(
                self._uname_key(clean_u),
                json.dumps([norm, rec.peer_id]),
                ex=self.ttl,
            )
        return rec

    async def get(self, peer_type: str, peer_id: int) -> PeerRecord | None:
        key = (peer_type.lower(), int(peer_id))
        if key in self._l1_peers:
            return self._l1_peers[key]
        raw = await self._redis.get(self._peer_key(*key))
        if not raw:
            return None
        d = json.loads(raw)
        rec = PeerRecord(d["peer_type"], int(d["peer_id"]), int(d["access_hash"]), d.get("username"))
        self._l1_peers[key] = rec
        if rec.username:
            self._l1_usernames[rec.username.lower()] = key
        return rec

    async def get_by_username(self, username: str) -> PeerRecord | None:
        uname = username.lstrip("@").lower()
        if uname in self._l1_usernames:
            return await self.get(*self._l1_usernames[uname])
        raw = await self._redis.get(self._uname_key(uname))
        if not raw:
            return None
        ptype, pid = json.loads(raw)
        self._l1_usernames[uname] = (ptype, int(pid))
        return await self.get(ptype, int(pid))


class RedisUpdateStateStore:
    """Distributed persistence and gateway leader-lease for UpdateStateTracker."""

    def __init__(
        self,
        url: str = "redis://localhost:6379/0",
        *,
        prefix: str = "shirdal:mtproto:",
        client: Any = None,
    ) -> None:
        self.prefix = prefix
        self._redis = _build_redis_client(url, client)
        self.instance_id = uuid.uuid4().hex

    def _state_key(self) -> str:
        return f"{self.prefix}update_state"

    def _lock_key(self) -> str:
        return f"{self.prefix}gateway_lock"

    async def save(self, tracker: UpdateStateTracker) -> None:
        payload = json.dumps(
            {
                "pts": tracker.pts,
                "qts": tracker.qts,
                "seq": tracker.seq,
                "date": tracker.date,
                "channel_pts": {str(k): v for k, v in tracker.channel_pts.items()},
            }
        )
        await self._redis.set(self._state_key(), payload)

    async def load(self) -> UpdateStateTracker:
        raw = await self._redis.get(self._state_key())
        if not raw:
            return UpdateStateTracker()
        d = json.loads(raw)
        return UpdateStateTracker(
            pts=int(d.get("pts", 0)),
            qts=int(d.get("qts", 0)),
            seq=int(d.get("seq", 0)),
            date=int(d.get("date", 0)),
            channel_pts={int(k): int(v) for k, v in d.get("channel_pts", {}).items()},
        )

    async def acquire_gateway_lease(self, ttl: int = 15) -> bool:
        """Acquire an exclusive gateway lease (SET NX EX) to prevent split-brain polling."""
        ok = await self._redis.set(self._lock_key(), self.instance_id, ex=int(ttl), nx=True)
        return bool(ok)

    async def release_gateway_lease(self) -> None:
        cur = await self._redis.get(self._lock_key())
        if cur == self.instance_id:
            await self._redis.delete(self._lock_key())


def serialize_update_event(event: UpdateEvent) -> str:
    """Serialize an UpdateEvent into a JSON string for Redis Streams / message brokers."""
    msg_dict: dict[str, Any] | None = None
    if event.message is not None:
        m = event.message
        msg_dict = {
            "id": m.id,
            "chat": asdict(m.chat),
            "sender": asdict(m.sender) if m.sender is not None else None,
            "text": m.text,
            "media": asdict(m.media) if m.media is not None else None,
            "reply_to_id": m.reply_to_id,
            "reply_to_sender_id": m.reply_to_sender_id,
            "deleted_ids": list(m.deleted_ids) if m.deleted_ids is not None else None,
            "is_outgoing": m.is_outgoing,
            "date": m.date.isoformat() if m.date is not None else None,
            "callback_id": m.callback_id,
            "callback_data": m.callback_data,
            "inline_query_id": m.inline_query_id,
            "inline_query": m.inline_query,
            "inline_message_id": m.inline_message_id,
        }
    return json.dumps(
        {
            "type": event.type.value,
            "message": msg_dict,
            "is_historical": event.is_historical,
        },
        ensure_ascii=False,
    )


def deserialize_update_event(raw_json: str) -> UpdateEvent:
    """Reconstruct an UpdateEvent from JSON produced by serialize_update_event."""
    from datetime import datetime, timezone
    from shirdal.core.events import MediaRef

    d = json.loads(raw_json)
    msg: MessageEvent | None = None
    if d.get("message") is not None:
        md = d["message"]
        cd = md["chat"]
        sd = md.get("sender")
        med = md.get("media")
        dt = datetime.fromisoformat(md["date"]) if md.get("date") else datetime.now(timezone.utc)
        msg = MessageEvent(
            id=int(md["id"]),
            chat=ChatRef(id=int(cd["id"]), type=cd["type"], title=cd.get("title")),
            sender=(
                UserRef(
                    id=int(sd["id"]),
                    username=sd.get("username"),
                    first_name=sd.get("first_name"),
                    is_self=bool(sd.get("is_self", False)),
                )
                if sd is not None
                else None
            ),
            text=md.get("text", ""),
            media=(
                MediaRef(
                    media_type=med["media_type"],
                    file_id=med.get("file_id"),
                    mime_type=med.get("mime_type"),
                    file_name=med.get("file_name"),
                    file_size=med.get("file_size"),
                )
                if med is not None
                else None
            ),
            reply_to_id=md.get("reply_to_id"),
            reply_to_sender_id=md.get("reply_to_sender_id"),
            deleted_ids=list(md["deleted_ids"]) if md.get("deleted_ids") is not None else None,
            is_outgoing=bool(md.get("is_outgoing", False)),
            date=dt,
            callback_id=md.get("callback_id"),
            callback_data=md.get("callback_data"),
            inline_query_id=md.get("inline_query_id"),
            inline_query=md.get("inline_query"),
            inline_message_id=md.get("inline_message_id"),
        )
    return UpdateEvent(
        type=EventType(d["type"]),
        message=msg,
        is_historical=bool(d.get("is_historical", False)),
    )


class UpdateStreamGateway:
    """Reads updates from an adapter and publishes them to a Redis Stream for Multi-Worker processing."""

    def __init__(
        self,
        adapter: Any,
        *,
        stream_key: str = "shirdal:stream:updates",
        url: str = "redis://localhost:6379/0",
        client: Any = None,
        maxlen: int | None = 10000,
    ) -> None:
        self.adapter = adapter
        self.stream_key = stream_key
        self._redis = _build_redis_client(url, client)
        self.maxlen = maxlen
        self.published_count = 0

    async def run(self, *, max_events: int | None = None) -> int:
        async for event in self.adapter.listen():
            payload = serialize_update_event(event)
            await self._redis.xadd(self.stream_key, {"payload": payload}, maxlen=self.maxlen)
            self.published_count += 1
            if max_events is not None and self.published_count >= max_events:
                break
        return self.published_count


class UpdateStreamWorker:
    """Consumes UpdateEvents from a Redis Stream Consumer Group and dispatches them."""

    def __init__(
        self,
        *,
        stream_key: str = "shirdal:stream:updates",
        group: str = "shirdal-workers",
        consumer: str | None = None,
        url: str = "redis://localhost:6379/0",
        client: Any = None,
        batch_size: int = 16,
        block_ms: int = 1000,
    ) -> None:
        self.stream_key = stream_key
        self.group = group
        self.consumer = consumer or f"worker-{uuid.uuid4().hex[:8]}"
        self._redis = _build_redis_client(url, client)
        self.batch_size = int(batch_size)
        self.block_ms = int(block_ms)
        self._running = False

    async def ensure_group(self) -> None:
        try:
            await self._redis.xgroup_create(self.stream_key, self.group, id="0", mkstream=True)
        except Exception as exc:
            if "BUSYGROUP" not in str(exc):
                raise

    async def run(
        self,
        handler: Callable[[UpdateEvent], Awaitable[None]],
        *,
        max_events: int | None = None,
    ) -> int:
        await self.ensure_group()
        self._running = True
        processed = 0
        while self._running:
            entries = await self._redis.xreadgroup(
                self.group,
                self.consumer,
                {self.stream_key: ">"},
                count=self.batch_size,
                block=self.block_ms,
            )
            if not entries:
                await asyncio.sleep(0)
                continue
            for _stream, messages in entries:
                for msg_id, fields in messages:
                    raw = fields["payload"] if isinstance(fields, dict) else fields[b"payload"].decode("utf-8")
                    event = deserialize_update_event(raw)
                    await handler(event)
                    await self._redis.xack(self.stream_key, self.group, msg_id)
                    processed += 1
                    if max_events is not None and processed >= max_events:
                        self._running = False
                        return processed
        return processed

    def stop(self) -> None:
        self._running = False
