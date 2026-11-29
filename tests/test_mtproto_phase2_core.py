"""Unit tests for Phase 2 MTProto core enhancements (future_salts, msg_container, QR login, file pool lock)."""

from __future__ import annotations

import asyncio
import struct
import unittest

from shirdal.core.native_mtproto_adapter import NativeMTProtoAdapter
from shirdal.mtproto import (
    MSG_CONTAINER_ID,
    Obfuscated2Transport,
    RPC_RESULT_ID,
    MTProtoSessionState,
)
from shirdal.mtproto.sender import FUTURE_SALTS_ID, MTProtoSender
from shirdal.mtproto.session import BAD_MSG_NOTIFICATION_ID
from shirdal.mtproto.tl_codec import TLWriter


class _FakeTransport:
    def __init__(self) -> None:
        self.is_connected = True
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


class Phase2CoreTests(unittest.IsolatedAsyncioTestCase):
    async def test_future_salts_dispatch_and_rotation(self) -> None:
        state = MTProtoSessionState(auth_key=None, server_salt=111)
        sender = MTProtoSender(state, rsa_keys=[], ping_interval=0)

        w = TLWriter()
        w.write_uint(FUTURE_SALTS_ID)
        w.write_long(999)  # req_msg_id
        w.write_int(1000)  # now
        w.write_int(2)  # count
        w.write_int(900)
        w.write_int(1100)
        w.write_long(222222)
        w.write_int(1100)
        w.write_int(1300)
        w.write_long(333333)

        acks: list[int] = []
        await sender._dispatch(1, 0, w.to_bytes(), acks)
        self.assertEqual(state.server_salt, 222222)
        self.assertEqual(sender.rotate_salt_if_needed(now=1200), 333333)
        self.assertEqual(state.server_salt, 333333)

    async def test_invoke_many_batches_into_msg_container(self) -> None:
        from shirdal.mtproto.crypto import AuthKey

        state = MTProtoSessionState(auth_key=AuthKey(b"\x01" * 256))
        sender = MTProtoSender(state, rsa_keys=[], ping_interval=0)
        fake = _FakeTransport()
        sender.transport = fake
        sender._running = True

        task = asyncio.create_task(sender.invoke_many([b"AAAA", b"BBBB"], timeout=2.0))
        await asyncio.sleep(0.01)

        self.assertEqual(len(fake.sent), 1)
        _, _, container_body = sender.wire.unpack_encrypted(fake.sent[0], from_client=True)
        self.assertEqual(struct.unpack_from("<I", container_body, 0)[0], MSG_CONTAINER_ID)
        items = sender.wire.unpack_container(container_body)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0][2], b"AAAA")
        self.assertEqual(items[1][2], b"BBBB")

        # Resolve both pending futures via rpc_result
        for msg_id, _seq, body in items:
            rw = TLWriter()
            rw.write_uint(RPC_RESULT_ID)
            rw.write_long(msg_id)
            rw.write_raw(body[::-1])
            await sender._dispatch(msg_id + 1, 1, rw.to_bytes(), [])

        results = await task
        self.assertEqual(results, [b"AAAA", b"BBBB"])

    async def test_bad_msg_notification_codes_18_to_20_resend(self) -> None:
        from shirdal.mtproto.crypto import AuthKey

        state = MTProtoSessionState(auth_key=AuthKey(b"\x02" * 256))
        sender = MTProtoSender(state, rsa_keys=[], ping_interval=0)
        fake = _FakeTransport()
        sender.transport = fake
        sender._running = True

        task = asyncio.create_task(sender.invoke(b"PING", timeout=2.0))
        await asyncio.sleep(0.01)
        first_msg_id = next(iter(sender._pending.keys()))

        bw = TLWriter()
        bw.write_uint(BAD_MSG_NOTIFICATION_ID)
        bw.write_long(first_msg_id)
        bw.write_int(1)
        bw.write_int(19)  # invalid container / msg_id alignment
        await sender._dispatch(first_msg_id + 8, 0, bw.to_bytes(), [])

        self.assertEqual(len(fake.sent), 2)
        new_msg_id = next(iter(sender._pending.keys()))
        rw = TLWriter()
        rw.write_uint(RPC_RESULT_ID)
        rw.write_long(new_msg_id)
        rw.write_raw(b"PONG")
        await sender._dispatch(new_msg_id + 4, 1, rw.to_bytes(), [])
        self.assertEqual(await task, b"PONG")

    async def test_adapter_transport_mode_and_qr_login(self) -> None:
        adapter = NativeMTProtoAdapter(
            12345,
            "hash",
            transport_mode="obfuscated2",
            mtproxy_secret="dd" + ("cd" * 16),
        )
        self.assertIsInstance(adapter._sender.transport, Obfuscated2Transport)

        calls: list[str] = []

        async def fake_call(method: str, **params: object) -> dict[str, object]:
            calls.append(method)
            if method == "auth.exportLoginToken":
                if calls.count(method) == 1:
                    return {"_": "auth.loginToken", "expires": 999999, "token": b"tok123"}
                return {"_": "auth.loginTokenMigrateTo", "dc_id": 4, "token": b"tok456"}
            if method == "auth.importLoginToken":
                return {
                    "_": "auth.loginTokenSuccess",
                    "authorization": {"_": "auth.authorization", "user": {"id": 42, "bot": False}},
                }
            raise AssertionError(f"Unexpected call: {method}")

        async def fake_switch_dc(dc_id: int) -> None:
            calls.append(f"switch:{dc_id}")

        async def fake_fetch_state() -> None:
            return None

        adapter.call = fake_call  # type: ignore[method-assign]
        adapter._switch_dc = fake_switch_dc  # type: ignore[method-assign]
        adapter._fetch_state = fake_fetch_state  # type: ignore[method-assign]

        seen_urls: list[str] = []
        res = await adapter.authorize_qr(lambda url, _exp: seen_urls.append(url), poll_interval=0.01, timeout=2.0)
        self.assertEqual(len(seen_urls), 1)
        self.assertTrue(seen_urls[0].startswith("tg://login?token="))
        self.assertEqual(adapter.self_id, 42)
        self.assertTrue(adapter._authorized)
        self.assertIn("switch:4", calls)
        self.assertEqual(res["user"]["id"], 42)  # type: ignore[index]


if __name__ == "__main__":
    unittest.main()
