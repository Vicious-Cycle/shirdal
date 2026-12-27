"""MTProto encrypted sender: one TCP connection to one DC.

Handles: lazy invokeWithLayer+initConnection on the first request of every connection,
acks, msg_container, bad_server_salt / bad_msg_notification resend, new_session_created,
ping_delay_disconnect keepalive, and automatic reconnect with pending-request resend.
"""

from __future__ import annotations

import asyncio
import itertools
import re
from enum import IntEnum
import logging
import os
import struct
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from shirdal.mtproto.auth import HandshakeSession, RSAPublicKey
from shirdal.mtproto.crypto import MTProtoCryptoError, crypto_backend
from shirdal.mtproto.session import (
    BAD_MSG_NOTIFICATION_ID,
    BAD_SERVER_SALT_ID,
    MSG_CONTAINER_ID,
    MSGS_ACK_ID,
    RPC_RESULT_ID,
    MTProtoRPCError,
    MTProtoSessionState,
    MTProtoWire,
)
from shirdal.mtproto.tl_codec import TLReader, TLWriter
from shirdal.mtproto.transport import MTProtoTransportError, create_transport

_LOG = logging.getLogger("shirdal.mtproto")

PING_ID = 0x7ABE77EC
PONG_ID = 0x347773C5
NEW_SESSION_CREATED_ID = 0x9EC20908
PING_DELAY_DISCONNECT_ID = 0xF3427B8C
MSG_DETAILED_INFO_ID = 0x276D3EC6
MSG_NEW_DETAILED_INFO_ID = 0x809DB6DF
GET_FUTURE_SALTS_ID = 0xB921BD04
FUTURE_SALTS_ID = 0xAE500895
MSGS_STATE_INFO_ID = 0x04DEB57D
MSGS_ALL_INFO_ID = 0x8CC0D131
DESTROY_SESSION_OK_ID = 0xE22045FC
DESTROY_SESSION_NONE_ID = 0x62D350C9

_SERVICE_IDS = {
    MSGS_ACK_ID,
    MSGS_STATE_INFO_ID,
    MSGS_ALL_INFO_ID,
    DESTROY_SESSION_OK_ID,
    DESTROY_SESSION_NONE_ID,
}


@dataclass(slots=True)
class _Request:
    payload: bytes
    future: asyncio.Future[bytes]
    content_related: bool = True
    msg_id: int = 0
    resends: int = field(default=0)
    wrapped: bool = False


UpdateCallback = Callable[[bytes], Awaitable[None]]
WrapCallback = Callable[[bytes], bytes]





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

class Priority(IntEnum):
    """Outbound RPC priority levels for MTProtoSender."""

    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


_FLOOD_RE = re.compile(r"(?:FLOOD_WAIT|SLOWMODE_WAIT|FLOOD_PREMIUM_WAIT)_(\d+)")

@dataclass(slots=True)
class MTProtoMetrics:
    """Lightweight runtime telemetry for MTProtoSender."""

    rpc_total: int = 0
    rpc_errors: int = 0
    reconnects: int = 0
    resends: int = 0
    bytes_sent: int = 0
    bytes_received: int = 0
    last_rtt_ms: float = 0.0
    _rtt_sum_ms: float = 0.0
    _rtt_count: int = 0

    @property
    def avg_rtt_ms(self) -> float:
        return self._rtt_sum_ms / self._rtt_count if self._rtt_count else 0.0

    def record_rtt(self, rtt_ms: float) -> None:
        self.last_rtt_ms = float(rtt_ms)
        self._rtt_sum_ms += self.last_rtt_ms
        self._rtt_count += 1

    def snapshot(self) -> dict[str, int | float | str]:
        return {
            "rpc_total": self.rpc_total,
            "rpc_errors": self.rpc_errors,
            "reconnects": self.reconnects,
            "resends": self.resends,
            "bytes_sent": self.bytes_sent,
            "bytes_received": self.bytes_received,
            "last_rtt_ms": round(self.last_rtt_ms, 2),
            "avg_rtt_ms": round(self.avg_rtt_ms, 2),
            "crypto_backend": crypto_backend(),
        }

class MTProtoSender:
    def __init__(
        self,
        state: MTProtoSessionState,
        *,
        rsa_keys: list[RSAPublicKey],
        wrap_first: WrapCallback | None = None,
        on_update: UpdateCallback | None = None,
        on_new_session: Callable[[], None] | None = None,
        on_auth_key: Callable[[], None] | None = None,
        ping_interval: float = 30.0,
        pong_timeout: float = 15.0,
        recv_timeout: float | None = None,
        reconnect: bool = True,
        transport_timeout: float = 15.0,
        proxy: Any = None,
        transport_mode: str = "abridged",
        fallback_modes: tuple[str, ...] | list[str] = (),
        mtproxy_secret: bytes | str | None = None,
        faketls_domain: str | None = None,
        rate_limiter: AdaptiveRateLimiter | None = None,
    ) -> None:
        self.state = state
        self.wire = MTProtoWire(state)
        self.rsa_keys = rsa_keys
        self.wrap_first = wrap_first
        self.on_update = on_update
        self.on_new_session = on_new_session
        self.on_auth_key = on_auth_key
        self.ping_interval = ping_interval
        self.pong_timeout = pong_timeout
        self.recv_timeout = recv_timeout if recv_timeout is not None else max(ping_interval * 2.5 + 10.0, 45.0)
        self.reconnect_enabled = reconnect
        self.transport_timeout = transport_timeout
        self.proxy = proxy
        self.transport_mode = transport_mode
        self.fallback_modes = tuple(fallback_modes)
        self.mtproxy_secret = mtproxy_secret
        self.faketls_domain = faketls_domain
        self.transport: Any = self._build_transport(self.transport_mode)

        self._pending: dict[int, _Request] = {}
        self._inited = False
        self._running = False
        self._recv_task: asyncio.Task[None] | None = None
        self._ping_task: asyncio.Task[None] | None = None
        self._reconnect_lock = asyncio.Lock()
        self._reconnect_tasks: set[asyncio.Task[None]] = set()
        self._time_synced = False
        self._future_salts: list[tuple[int, int, int]] = []
        self.metrics = MTProtoMetrics()
        self.rate_limiter = rate_limiter or AdaptiveRateLimiter(base_interval=0.0)
        self._send_queue: asyncio.PriorityQueue[tuple[int, int, _Request]] = asyncio.PriorityQueue()
        self._queue_seq = itertools.count()
        self._send_task: asyncio.Task[None] | None = None

    # ---------------------------------------------------------------- lifecycle
    @property
    def is_connected(self) -> bool:
        return self._running and self.transport.is_connected

    async def connect(self) -> None:
        if self._running:
            return
        await self._open()
        self._running = True
        self._send_task = asyncio.create_task(self._send_loop())
        self._recv_task = asyncio.create_task(self._recv_loop())
        if self.ping_interval > 0:
            self._ping_task = asyncio.create_task(self._ping_loop())

    def _build_transport(self, mode: str) -> Any:
        return create_transport(
            self.state.host,
            self.state.port,
            mode=mode,
            timeout=self.transport_timeout,
            proxy=self.proxy,
            dc_id=self.state.dc_id,
            secret=self.mtproxy_secret,
            domain=self.faketls_domain,
        )

    async def _open(self) -> None:
        modes = [self.transport_mode] + [m for m in self.fallback_modes if m != self.transport_mode]
        last_exc: Exception | None = None
        for mode in modes:
            candidate = self._build_transport(mode)
            try:
                await candidate.connect()
                self.transport = candidate
                break
            except (MTProtoTransportError, OSError, asyncio.TimeoutError) as exc:
                last_exc = exc
                await candidate.close()
        else:
            assert last_exc is not None
            raise last_exc
        if self.state.auth_key is None:
            await self._handshake()
        self._inited = False

    async def _handshake(self) -> None:
        if not self.rsa_keys:
            raise MTProtoCryptoError("No RSA keys available for the MTProto handshake.")
        hs = HandshakeSession(self.rsa_keys)
        await self.transport.send(self.wire.pack_unencrypted(hs.step1_req_pq_multi()))
        _, res_pq = self.wire.unpack_unencrypted(await self.transport.recv())
        await self.transport.send(self.wire.pack_unencrypted(hs.step2_handle_res_pq(res_pq)))
        _, srv_dh = self.wire.unpack_unencrypted(await self.transport.recv())
        await self.transport.send(
            self.wire.pack_unencrypted(hs.step3_handle_server_dh_params(srv_dh))
        )
        _, dh_gen = self.wire.unpack_unencrypted(await self.transport.recv())
        auth_key, salt = hs.step4_handle_dh_gen(dh_gen)
        self.state.auth_key = auth_key
        self.state.server_salt = salt
        self.state.reset_runtime_counters()
        if self.on_auth_key is not None:
            self.on_auth_key()

    async def disconnect(self) -> None:
        self._running = False
        current = asyncio.current_task()
        for task in (self._ping_task, self._send_task, self._recv_task):
            if task is not None and task is not current:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
        self._ping_task = None
        self._send_task = None
        self._recv_task = None
        for rtask in list(self._reconnect_tasks):
            if rtask is not current:
                rtask.cancel()
                await asyncio.gather(rtask, return_exceptions=True)
        self._reconnect_tasks.clear()
        while True:
            try:
                _prio, _seq, queued_req = self._send_queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            if not queued_req.future.done():
                queued_req.future.set_exception(ConnectionError("Disconnected before RPC completed."))
        for req in self._pending.values():
            if not req.future.done():
                req.future.set_exception(ConnectionError("Disconnected before RPC completed."))
        self._pending.clear()
        await self.transport.close()

    # ------------------------------------------------------------------ sending
    async def ping(self, *, timeout: float = 10.0) -> float:
        if not self._running:
            raise ConnectionError("MTProto sender is not connected.")
        w = TLWriter()
        w.write_uint(PING_ID)
        w.write_long(struct.unpack("<q", os.urandom(8))[0])
        loop = asyncio.get_running_loop()
        req = _Request(payload=w.to_bytes(), future=loop.create_future(), content_related=True)
        t0 = time.perf_counter()
        await self._send_request(req)
        try:
            await asyncio.wait_for(asyncio.shield(req.future), timeout=timeout)
            rtt = (time.perf_counter() - t0) * 1000.0
            self.metrics.record_rtt(rtt)
            return rtt
        finally:
            self._pending.pop(req.msg_id, None)

    def _ensure_send_loop(self) -> None:
        if self._send_task is None or self._send_task.done():
            self._send_task = asyncio.create_task(self._send_loop())

    async def _send_loop(self) -> None:
        while self._running:
            _prio, _seq, req = await self._send_queue.get()
            try:
                if req.future.done():
                    continue
                await self.rate_limiter.acquire()
                await self._send_request(req)
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001
                _LOG.warning("MTProto priority send failed: %s", exc)
                if not req.future.done():
                    req.future.set_exception(exc)
            finally:
                self._send_queue.task_done()

    async def invoke(
        self,
        payload: bytes,
        *,
        timeout: float = 20.0,
        priority: Priority | int = Priority.NORMAL,
    ) -> bytes:
        if not self._running:
            raise ConnectionError("MTProto sender is not connected.")
        loop = asyncio.get_running_loop()
        self.metrics.rpc_total += 1
        req = _Request(payload=payload, future=loop.create_future())
        self._ensure_send_loop()
        await self._send_queue.put((int(priority), next(self._queue_seq), req))
        try:
            return await asyncio.wait_for(asyncio.shield(req.future), timeout=timeout)
        except (TimeoutError, asyncio.CancelledError):
            if not req.future.done():
                req.future.cancel()
            raise
        finally:
            self._pending.pop(req.msg_id, None)

    async def invoke_many(self, payloads: list[bytes] | tuple[bytes, ...], *, timeout: float = 20.0) -> list[bytes]:
        """Batch multiple RPC payloads into a single msg_container#73f1f8dc packet."""
        if not self._running:
            raise ConnectionError("MTProto sender is not connected.")
        if not payloads:
            return []
        if len(payloads) == 1:
            return [await self.invoke(payloads[0], timeout=timeout)]
        if self.rate_limiter is not None:
            await self.rate_limiter.acquire()
        self.metrics.rpc_total += len(payloads)
        loop = asyncio.get_running_loop()
        items: list[tuple[int, int, bytes]] = []
        reqs: list[_Request] = []
        for idx, raw_payload in enumerate(payloads):
            body = raw_payload
            was_wrapped = False
            if idx == 0 and not self._inited and self.wrap_first is not None:
                body = self.wrap_first(body)
                self._inited = True
                was_wrapped = True
            msg_id = self.state.next_msg_id()
            seq_no = self.state.next_seq_no(content_related=True)
            req = _Request(
                payload=body,
                future=loop.create_future(),
                content_related=True,
                msg_id=msg_id,
                wrapped=was_wrapped,
            )
            self._pending[msg_id] = req
            items.append((msg_id, seq_no, body))
            reqs.append(req)
        container_body = self.wire.pack_container(items)
        _, pkt = self.wire.pack_encrypted(container_body, content_related=False)
        try:
            await self.transport.send(pkt)
            self.metrics.bytes_sent += len(pkt)
        except (MTProtoTransportError, OSError) as exc:
            _LOG.warning("MTProto container send failed (%s); will resend after reconnect.", exc)
            if self.reconnect_enabled and self._running:
                self._spawn_reconnect()
        try:
            return list(await asyncio.wait_for(asyncio.gather(*(asyncio.shield(r.future) for r in reqs)), timeout=timeout))
        finally:
            for r in reqs:
                self._pending.pop(r.msg_id, None)

    def rotate_salt_if_needed(self, now: int | None = None) -> int:
        """Switch to a valid cached future salt if one covers the current timestamp."""
        ts = int(time.time()) + self.state.time_offset if now is None else int(now)
        self._future_salts = [item for item in self._future_salts if item[1] > ts]
        for valid_since, valid_until, salt in self._future_salts:
            if valid_since <= ts < valid_until:
                self.state.server_salt = salt
                return salt
        return self.state.server_salt

    async def request_future_salts(self, num: int = 8) -> None:
        """Ask Telegram for future server salts to avoid bad_server_salt roundtrips."""
        if not self._running:
            return
        w = TLWriter()
        w.write_uint(GET_FUTURE_SALTS_ID)
        w.write_int(max(1, min(64, int(num))))
        await self._send_service(w.to_bytes())

    async def _send_request(self, req: _Request) -> None:
        if req.content_related and not req.wrapped and not self._inited and self.wrap_first is not None:
            req.payload = self.wrap_first(req.payload)
            req.wrapped = True
            self._inited = True
        body = req.payload
        self._pending.pop(req.msg_id, None)
        msg_id, pkt = self.wire.pack_encrypted(body, content_related=req.content_related)
        req.msg_id = msg_id
        self._pending[msg_id] = req
        try:
            await self.transport.send(pkt)
            self.metrics.bytes_sent += len(pkt)
        except (MTProtoTransportError, OSError) as exc:
            _LOG.warning("MTProto send failed (%s); will resend after reconnect.", exc)
            if self.reconnect_enabled and self._running:
                self._spawn_reconnect()

    def _spawn_reconnect(self) -> None:
        """Start a reconnect, keeping a strong ref so the task can't be GC'd mid-flight."""
        task = asyncio.create_task(self._reconnect())
        self._reconnect_tasks.add(task)

        def _done(t: asyncio.Task[None]) -> None:
            self._reconnect_tasks.discard(t)
            if not t.cancelled() and (exc := t.exception()) is not None:
                _LOG.error("MTProto reconnect task crashed: %r", exc)

        task.add_done_callback(_done)

    async def _resend(self, bad_msg_id: int) -> None:
        req = self._pending.pop(bad_msg_id, None)
        if req is None or req.future.done():
            return
        req.resends += 1
        self.metrics.resends += 1
        if req.resends > 5:
            req.future.set_exception(ConnectionError("Too many MTProto resends."))
            return
        await self._send_request(req)

    async def _resend_all(self) -> None:
        for req_id, req in list(self._pending.items()):
            if req.future.done():
                continue
            req.resends += 1
            self.metrics.resends += 1
            if req.resends > 5:
                self._pending.pop(req_id, None)
                if not req.future.done():
                    req.future.set_exception(ConnectionError("Too many MTProto resends."))
                continue
            await self._send_request(req)

    async def _send_service(self, body: bytes) -> None:
        _, pkt = self.wire.pack_encrypted(body, content_related=False)
        try:
            await self.transport.send(pkt)
            self.metrics.bytes_sent += len(pkt)
        except (MTProtoTransportError, OSError) as exc:
            _LOG.debug("Service message send failed: %s", exc)

    # ---------------------------------------------------------------- keepalive
    async def _ping_loop(self) -> None:
        while self._running:
            await asyncio.sleep(self.ping_interval)
            if not self._running or not self.transport.is_connected:
                continue
            w = TLWriter()
            w.write_uint(PING_DELAY_DISCONNECT_ID)
            w.write_long(struct.unpack("<q", os.urandom(8))[0])
            w.write_int(int(self.ping_interval * 2.5))
            loop = asyncio.get_running_loop()
            fut: asyncio.Future[bytes] = loop.create_future()
            req = _Request(payload=w.to_bytes(), future=fut, content_related=True, wrapped=True)
            try:
                await self._send_request(req)
                await asyncio.wait_for(asyncio.shield(fut), timeout=self.pong_timeout)
            except asyncio.CancelledError:
                if req.msg_id:
                    self._pending.pop(req.msg_id, None)
                raise
            except Exception as exc:  # noqa: BLE001
                if req.msg_id:
                    self._pending.pop(req.msg_id, None)
                _LOG.warning("MTProto keepalive ping/pong failed: %s", exc)
                if self._running and self.reconnect_enabled:
                    try:
                        await self.transport.close()
                    except Exception:  # noqa: BLE001
                        pass
                    self._spawn_reconnect()

    # ---------------------------------------------------------------- reconnect
    async def _reconnect(self) -> None:
        if self._reconnect_lock.locked():
            return
        async with self._reconnect_lock:
            delay = 1.0
            while self._running:
                try:
                    await self.transport.close()
                    await self._open()
                    self.metrics.reconnects += 1
                    _LOG.info("MTProto reconnected to DC %s.", self.state.dc_id)
                    old_recv = self._recv_task
                    if old_recv is not None and not old_recv.done() and old_recv is not asyncio.current_task():
                        old_recv.cancel()
                        await asyncio.gather(old_recv, return_exceptions=True)
                    self._recv_task = asyncio.create_task(self._recv_loop())
                    await self._resend_all()
                    if self.on_new_session is not None:
                        self.on_new_session()
                    return
                except Exception as exc:  # noqa: BLE001
                    _LOG.warning("MTProto reconnect failed: %s (retry in %.0fs)", exc, delay)
                    await asyncio.sleep(delay)
                    delay = min(delay * 2, 30.0)

    # ---------------------------------------------------------------- receiving
    async def _recv_loop(self) -> None:
        while self._running:
            try:
                raw_pkt = await asyncio.wait_for(self.transport.recv(), timeout=self.recv_timeout)
                self.metrics.bytes_received += len(raw_pkt)
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001
                if not self._running:
                    return
                _LOG.warning("MTProto connection lost: %s", exc)
                if self.reconnect_enabled:
                    self._spawn_reconnect()
                else:
                    for req in self._pending.values():
                        if not req.future.done():
                            req.future.set_exception(ConnectionError(str(exc)))
                return

            try:
                msg_id, seq_no, body = self.wire.unpack_encrypted(raw_pkt, from_client=False)
            except Exception as exc:  # noqa: BLE001
                _LOG.warning("Dropping undecryptable MTProto packet: %s", exc)
                continue
            if not self._time_synced:
                self.state.sync_time_offset(msg_id)
                self._time_synced = True
            acks: list[int] = []
            try:
                await self._dispatch(msg_id, seq_no, body, acks)
            except Exception:  # noqa: BLE001
                _LOG.exception("Failed to process MTProto message 0x%08x", _cid(body))
            if acks:
                await self._send_service(self.wire.pack_acks(acks))

    async def _dispatch(self, msg_id: int, seq_no: int, body: bytes, acks: list[int]) -> None:
        if len(body) < 4:
            return
        if seq_no & 1:
            acks.append(msg_id)
        cid = _cid(body)

        if cid == MSG_CONTAINER_ID:
            for item_id, item_seq, item_body in self.wire.unpack_container(body):
                if getattr(self.wire, "anti_replay", False) and hasattr(self.wire, "record_seen_msg_id"):
                    if not self.wire.record_seen_msg_id(item_id):
                        _LOG.warning("Replay detected in msg_container: duplicate server msg_id %s", item_id)
                        continue
                await self._dispatch(item_id, item_seq, item_body, acks)
            return

        if cid == RPC_RESULT_ID:
            if len(body) < 12:
                _LOG.warning("Dropping truncated rpc_result (%d bytes).", len(body))
                return
            req_id = struct.unpack_from("<q", body, 4)[0]
            req = self._pending.pop(req_id, None)
            try:
                _, res = self.wire.unpack_rpc_result(body)
            except MTProtoRPCError as exc:
                self.metrics.rpc_errors += 1
                if (m := _FLOOD_RE.search(exc.message)) is not None:
                    self.rate_limiter.record_flood_wait(int(m.group(1)))
                if req is not None and not req.future.done():
                    req.future.set_exception(exc)
                return
            if req is not None:
                self.rate_limiter.record_success()
                if not req.future.done():
                    req.future.set_result(res)
            return

        if cid == BAD_SERVER_SALT_ID:
            bad_msg_id, _code, _salt = self.wire.handle_bad_server_salt(body)
            await self._resend(bad_msg_id)
            return

        if cid == BAD_MSG_NOTIFICATION_ID:
            bad_id, _bad_seq, code = self.wire.handle_bad_msg_notification(body)
            if code in (16, 17, 18, 19, 20):
                self.state.sync_time_offset(msg_id)
                self.state._last_msg_id = 0
                await self._resend(bad_id)
            elif code in (32, 33, 34, 35):
                req = self._pending.get(bad_id)
                if req is not None and req.resends >= 3:
                    self._pending.pop(bad_id, None)
                    if not req.future.done():
                        req.future.set_exception(
                            MTProtoRPCError(400, f"BAD_MSG_NOTIFICATION_{code}")
                        )
                    return
                self.state.reset_runtime_counters()
                self._inited = False
                await self._resend_all()
            elif code == 48:
                await self._resend(bad_id)
            else:
                req = self._pending.pop(bad_id, None)
                if req is not None and not req.future.done():
                    req.future.set_exception(
                        MTProtoRPCError(400, f"BAD_MSG_NOTIFICATION_{code}")
                    )
            return

        if cid == FUTURE_SALTS_ID:
            r = TLReader(body)
            r.read_uint()  # future_salts#ae500895
            _req_msg_id = r.read_long()
            now_ts = r.read_int()
            count = r.read_int()
            if count < 0 or count > 1024 or count * 16 > r.remaining():
                _LOG.warning(
                    "Dropping malformed future_salts (count=%d, remaining=%d).",
                    count,
                    r.remaining(),
                )
                return
            salts: list[tuple[int, int, int]] = []
            for _ in range(count):
                valid_since = r.read_int()
                valid_until = r.read_int()
                salt = r.read_long()
                salts.append((valid_since, valid_until, salt))
            self._future_salts = salts
            self.rotate_salt_if_needed(now_ts)
            return

        if cid == NEW_SESSION_CREATED_ID:
            self.wire.handle_new_session_created(body)
            if self.on_new_session is not None:
                self.on_new_session()
            return

        if cid == PONG_ID:
            r = TLReader(body)
            r.read_uint()
            ping_msg_id = r.read_long()
            req = self._pending.pop(ping_msg_id, None)
            if req is not None and not req.future.done():
                req.future.set_result(body)
            return

        if cid in (MSG_DETAILED_INFO_ID, MSG_NEW_DETAILED_INFO_ID):
            r = TLReader(body)
            r.read_uint()
            if cid == MSG_DETAILED_INFO_ID:
                r.read_long()
            acks.append(r.read_long())
            return

        if cid in _SERVICE_IDS:
            return

        if self.on_update is not None:
            await self.on_update(body)


def _cid(body: bytes) -> int:
    return struct.unpack_from("<I", body, 0)[0] if len(body) >= 4 else 0
