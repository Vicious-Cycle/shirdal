"""Tests for AdaptiveRateLimiter and PriorityQueue outbound scheduling in MTProtoSender."""

from __future__ import annotations

import asyncio
import unittest

from shirdal.guard import AdaptiveRateLimiter
from shirdal.mtproto import AuthKey, MTProtoSessionState, Priority, RPC_ERROR_ID, RPC_RESULT_ID
from shirdal.mtproto.sender import MTProtoSender
from shirdal.mtproto.tl_codec import TLWriter


class _RecordingTransport:
    is_connected = True

    def __init__(self) -> None:
        self.sent: list[bytes] = []

    async def connect(self) -> None:
        self.is_connected = True

    async def close(self) -> None:
        self.is_connected = False

    async def send(self, payload: bytes) -> None:
        self.sent.append(payload)

    async def recv(self) -> bytes:
        await asyncio.sleep(10)
        return b""


class AdaptivePriorityTests(unittest.IsolatedAsyncioTestCase):
    def test_adaptive_rate_limiter_backoff_and_recovery(self) -> None:
        lim = AdaptiveRateLimiter(
            base_interval=0.0,
            min_interval=0.0,
            max_interval=2.0,
            backoff_factor=2.0,
            recovery_factor=0.5,
            success_threshold=3,
        )
        self.assertEqual(lim.current_interval, 0.0)
        iv1 = lim.record_flood_wait(4.0)
        self.assertGreater(iv1, 0.0)
        iv2 = lim.record_flood_wait(4.0)
        self.assertEqual(iv2, iv1 * 2.0)

        for _ in range(3):
            lim.record_success()
        self.assertAlmostEqual(lim.current_interval, iv2 * 0.5)

    async def test_priority_queue_orders_high_before_low(self) -> None:
        state = MTProtoSessionState(auth_key=AuthKey(b"\x09" * 256))
        sender = MTProtoSender(state, rsa_keys=[], ping_interval=0)
        tr = _RecordingTransport()
        sender.transport = tr
        sender._running = True

        # Enqueue LOW first, then HIGH and CRITICAL before yielding to event loop
        t_low = asyncio.create_task(sender.invoke(b"LOW_JOB!", timeout=2.0, priority=Priority.LOW))
        t_high = asyncio.create_task(sender.invoke(b"HIGH_MSG", timeout=2.0, priority=Priority.HIGH))
        t_crit = asyncio.create_task(sender.invoke(b"CRIT_ACK", timeout=2.0, priority=Priority.CRITICAL))

        await asyncio.sleep(0.03)
        self.assertEqual(len(tr.sent), 3)

        unpacked_bodies = []
        for pkt in tr.sent:
            msg_id, _seq, body = sender.wire.unpack_encrypted(pkt, from_client=True)
            unpacked_bodies.append((msg_id, body))

        self.assertEqual([b for _, b in unpacked_bodies], [b"CRIT_ACK", b"HIGH_MSG", b"LOW_JOB!"])

        # Resolve all pending futures cleanly
        for msg_id, body in unpacked_bodies:
            rw = TLWriter()
            rw.write_uint(RPC_RESULT_ID)
            rw.write_long(msg_id)
            rw.write_raw(body)
            await sender._dispatch(msg_id + 4, 1, rw.to_bytes(), [])

        self.assertEqual(await t_crit, b"CRIT_ACK")
        self.assertEqual(await t_high, b"HIGH_MSG")
        self.assertEqual(await t_low, b"LOW_JOB!")
        await sender.disconnect()

    async def test_flood_wait_triggers_sender_rate_limiter(self) -> None:
        state = MTProtoSessionState(auth_key=AuthKey(b"\x0A" * 256))
        lim = AdaptiveRateLimiter(base_interval=0.0, max_interval=5.0)
        sender = MTProtoSender(state, rsa_keys=[], ping_interval=0, rate_limiter=lim)
        tr = _RecordingTransport()
        sender.transport = tr
        sender._running = True

        t = asyncio.create_task(sender.invoke(b"SEND", timeout=2.0))
        await asyncio.sleep(0.02)
        msg_id = next(iter(sender._pending.keys()))

        ew = TLWriter()
        ew.write_uint(RPC_RESULT_ID)
        ew.write_long(msg_id)
        ew.write_uint(RPC_ERROR_ID)
        ew.write_int(420)
        ew.write_string("FLOOD_WAIT_10")
        await sender._dispatch(msg_id + 4, 1, ew.to_bytes(), [])

        with self.assertRaises(Exception):
            await t
        self.assertGreater(lim.current_interval, 0.0)
        await sender.disconnect()


if __name__ == "__main__":
    unittest.main()
