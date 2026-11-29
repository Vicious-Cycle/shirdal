"""Loopback tests for Phase 1 MTProto transports and session layer alignment."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import struct
import unittest

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
except Exception:
    Cipher = algorithms = modes = None  # type: ignore[assignment]

try:
    import shircrypt as _shircrypt
except ImportError:
    _shircrypt = None


def _make_ctr(key: bytes, iv: bytes):
    if Cipher is not None:
        return Cipher(algorithms.AES(key), modes.CTR(iv))
    if _shircrypt is not None and hasattr(_shircrypt, "Ctr256Stream"):
        class _StreamWrap:
            def __init__(self, k: bytes, v: bytes):
                self._k, self._v = k, v
            def encryptor(self):
                return _shircrypt.Ctr256Stream(self._k, self._v)
            def decryptor(self):
                return _shircrypt.Ctr256Stream(self._k, self._v)
        return _StreamWrap(key, iv)
    raise unittest.SkipTest("Neither cryptography nor shircrypt is installed")

from shirdal.mtproto import (
    FakeTLSTransport,
    MTProtoSessionState,
    MTProtoTransportError,
    Obfuscated2Transport,
    TCPAbridgedTransport,
    TCPIntermediatePaddedTransport,
    TCPIntermediateTransport,
    create_transport,
    parse_mtproxy_secret,
)
from shirdal.mtproto.sender import MTProtoSender


class Phase1TransportTests(unittest.IsolatedAsyncioTestCase):
    def test_session_default_layer_is_234(self) -> None:
        state = MTProtoSessionState()
        self.assertEqual(state.layer, 234)

    def test_parse_mtproxy_secret_variants(self) -> None:
        raw_hex = "0123456789abcdef0123456789abcdef"
        kind, key, dom = parse_mtproxy_secret(raw_hex)
        self.assertEqual((kind, len(key), dom), ("plain", 16, None))

        kind, key, dom = parse_mtproxy_secret("dd" + raw_hex)
        self.assertEqual((kind, len(key), dom), ("dd", 16, None))

        ee_hex = "ee" + raw_hex + b"example.com".hex()
        kind, key, dom = parse_mtproxy_secret(ee_hex)
        self.assertEqual((kind, len(key), dom), ("faketls", 16, "example.com"))

    async def test_abridged_roundtrip(self) -> None:
        async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            hdr = await reader.readexactly(1)
            self.assertEqual(hdr, b"\xef")
            ln = (await reader.readexactly(1))[0]
            payload = await reader.readexactly(ln * 4)
            writer.write(bytes([ln]) + payload[::-1])
            await writer.drain()
            writer.close()

        srv = await asyncio.start_server(handle, "127.0.0.1", 0)
        port = srv.sockets[0].getsockname()[1]
        try:
            t = TCPAbridgedTransport("127.0.0.1", port)
            await t.connect()
            await t.send(b"ABCD1234")
            resp = await t.recv()
            self.assertEqual(resp, b"4321DCBA")
            await t.close()
        finally:
            srv.close()
            await srv.wait_closed()

    async def test_intermediate_and_padded_roundtrip(self) -> None:
        async def handle_inter(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            hdr = await reader.readexactly(4)
            self.assertEqual(hdr, b"\xee\xee\xee\xee")
            ln = struct.unpack("<I", await reader.readexactly(4))[0]
            payload = await reader.readexactly(ln)
            writer.write(struct.pack("<I", len(payload)) + payload)
            await writer.drain()
            writer.close()

        srv = await asyncio.start_server(handle_inter, "127.0.0.1", 0)
        port = srv.sockets[0].getsockname()[1]
        try:
            t = TCPIntermediateTransport("127.0.0.1", port)
            await t.connect()
            await t.send(b"TESTDATA")
            self.assertEqual(await t.recv(), b"TESTDATA")
            await t.close()
        finally:
            srv.close()
            await srv.wait_closed()

        async def handle_padded(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            hdr = await reader.readexactly(4)
            self.assertEqual(hdr, b"\xdd\xdd\xdd\xdd")
            ln = struct.unpack("<I", await reader.readexactly(4))[0]
            raw = await reader.readexactly(ln)
            trim = len(raw) % 4
            clean = raw[:-trim] if trim else raw
            out = clean + b"\x00\x01\x02"
            writer.write(struct.pack("<I", len(out)) + out)
            await writer.drain()
            writer.close()

        srv2 = await asyncio.start_server(handle_padded, "127.0.0.1", 0)
        port2 = srv2.sockets[0].getsockname()[1]
        try:
            t2 = TCPIntermediatePaddedTransport("127.0.0.1", port2)
            await t2.connect()
            await t2.send(b"PADDED12")
            self.assertEqual(await t2.recv(), b"PADDED12")
            await t2.close()
        finally:
            srv2.close()
            await srv2.wait_closed()

    async def test_obfuscated2_with_secret_roundtrip(self) -> None:
        secret_hex = "dd" + ("ab" * 16)
        _, secret_bytes, _ = parse_mtproxy_secret(secret_hex)

        async def handle_obf(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            init = await reader.readexactly(64)
            init_rev = init[::-1]
            dec_key = hashlib.sha256(init[8:40] + secret_bytes).digest()
            enc_key = hashlib.sha256(init_rev[8:40] + secret_bytes).digest()
            srv_dec = _make_ctr(dec_key, init[40:56]).decryptor()
            srv_enc = _make_ctr(enc_key, init_rev[40:56]).encryptor()

            dec_init = srv_dec.update(init)
            self.assertEqual(dec_init[56:60], b"\xee\xee\xee\xee")
            self.assertEqual(struct.unpack("<h", dec_init[60:62])[0], 2)

            hdr = srv_dec.update(await reader.readexactly(4))
            ln = struct.unpack("<I", hdr)[0]
            body = srv_dec.update(await reader.readexactly(ln))
            writer.write(srv_enc.update(struct.pack("<I", len(body)) + body))
            await writer.drain()
            writer.close()

        srv = await asyncio.start_server(handle_obf, "127.0.0.1", 0)
        port = srv.sockets[0].getsockname()[1]
        try:
            t = Obfuscated2Transport("127.0.0.1", port, inner="intermediate", dc_id=2, secret=secret_hex)
            await t.connect()
            await t.send(b"OBF2TEST")
            self.assertEqual(await t.recv(), b"OBF2TEST")
            await t.close()
        finally:
            srv.close()
            await srv.wait_closed()

    async def test_faketls_handshake_and_data_roundtrip(self) -> None:
        key16 = bytes.fromhex("00112233445566778899aabbccddeeff")
        ee_secret = "ee" + key16.hex() + b"cloudflare.com".hex()

        async def handle_tls(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            rec_hdr = await reader.readexactly(5)
            self.assertEqual(rec_hdr[:3], b"\x16\x03\x01")
            rec_len = struct.unpack(">H", rec_hdr[3:5])[0]
            body = await reader.readexactly(rec_len)
            hello = rec_hdr + body
            client_random = hello[11:43]

            # Build ServerHello with HMAC-SHA256(secret, client_random + zeroed_server_hello)
            srv_body = b"\x02\x00\x00\x26\x03\x03" + (b"\x00" * 32) + b"\x00\x13\x01\x00"
            srv_rec = bytearray(b"\x16\x03\x03" + struct.pack(">H", len(srv_body)) + srv_body)
            srv_random = hmac.new(key16, client_random + bytes(srv_rec), hashlib.sha256).digest()
            srv_rec[11:43] = srv_random
            writer.write(bytes(srv_rec))
            # Also send ChangeCipherSpec
            writer.write(b"\x14\x03\x03\x00\x01\x01")
            await writer.drain()

            # Read AppData carrying Obfuscated2 init + 1 intermediate frame
            app_hdr = await reader.readexactly(5)
            self.assertEqual(app_hdr[:3], b"\x17\x03\x03")
            app_len = struct.unpack(">H", app_hdr[3:5])[0]
            app_data = await reader.readexactly(app_len)
            init = app_data[:64]
            init_rev = init[::-1]
            dec_key = hashlib.sha256(init[8:40] + key16).digest()
            enc_key = hashlib.sha256(init_rev[8:40] + key16).digest()
            srv_dec = _make_ctr(dec_key, init[40:56]).decryptor()
            srv_enc = _make_ctr(enc_key, init_rev[40:56]).encryptor()
            srv_dec.update(init)

            # Read next AppData record with frame
            app2_hdr = await reader.readexactly(5)
            app2_len = struct.unpack(">H", app2_hdr[3:5])[0]
            frame_enc = await reader.readexactly(app2_len)
            frame = srv_dec.update(frame_enc)
            ln = struct.unpack("<I", frame[:4])[0]
            payload = frame[4 : 4 + ln]

            resp_enc = srv_enc.update(struct.pack("<I", len(payload)) + payload)
            writer.write(b"\x17\x03\x03" + struct.pack(">H", len(resp_enc)) + resp_enc)
            await writer.drain()
            writer.close()

        srv = await asyncio.start_server(handle_tls, "127.0.0.1", 0)
        port = srv.sockets[0].getsockname()[1]
        try:
            t = create_transport("127.0.0.1", port, mode="faketls", secret=ee_secret, dc_id=2)
            self.assertIsInstance(t, FakeTLSTransport)
            await t.connect()
            await t.send(b"TLS_OK!!")
            self.assertEqual(await t.recv(), b"TLS_OK!!")
            await t.close()
        finally:
            srv.close()
            await srv.wait_closed()

    async def test_sender_transport_fallback_order(self) -> None:
        state = MTProtoSessionState(host="127.0.0.1", port=1)
        sender = MTProtoSender(
            state,
            rsa_keys=[],
            transport_mode="faketls",
            fallback_modes=["abridged"],
            mtproxy_secret="ee" + ("11" * 16) + b"example.com".hex(),
        )
        self.assertIsInstance(sender.transport, FakeTLSTransport)
        with self.assertRaises((MTProtoTransportError, OSError)):
            await sender._open()


if __name__ == "__main__":
    unittest.main()
