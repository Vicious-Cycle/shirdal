"""Unit and fuzzing tests for Phase 4 (session migration, CLI, telemetry, binary fuzzing)."""

from __future__ import annotations

import asyncio
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path

from shirdal import cli
from shirdal.mtproto import (
    AuthKey,
    MTProtoCryptoError,
    MTProtoSessionState,
    RPC_ERROR_ID,
    RPC_RESULT_ID,
    TLDecodeError,
    TLReader,
    detect_and_migrate_session,
    parse_tl_schema,
)
from shirdal.mtproto.sender import MTProtoSender
from shirdal.mtproto.tl_codec import TLWriter


class _DummyTransport:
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


class Phase4ScaleTests(unittest.IsolatedAsyncioTestCase):
    def test_migrate_pyrogram_and_cli(self) -> None:
        key = bytes(range(256))
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "kurigram.session"
            dst = Path(tmp) / "shirdal.sqlite"
            with sqlite3.connect(src) as conn:
                conn.execute(
                    "CREATE TABLE sessions (dc_id INTEGER, test_mode INTEGER, auth_key BLOB, date INTEGER, user_id INTEGER, is_bot INTEGER)"
                )
                conn.execute("INSERT INTO sessions VALUES (4, 0, ?, 0, 987654, 0)", (key,))
                conn.commit()

            rc = cli.main(["migrate-session", str(src), str(dst), "--from", "auto"])
            self.assertEqual(rc, 0)
            loaded = MTProtoSessionState.load_sqlite(dst)
            self.assertIsNotNone(loaded)
            assert loaded is not None
            self.assertEqual(loaded.dc_id, 4)
            self.assertEqual(loaded.layer, 234)
            assert loaded.auth_key is not None
            self.assertEqual(loaded.auth_key.key, key)

            with sqlite3.connect(dst) as conn:
                row = conn.execute("SELECT self_id, is_bot FROM mtproto_auth WHERE id = 1").fetchone()
            self.assertEqual(row, (987654, 0))

    def test_migrate_telethon_session(self) -> None:
        key = b"\x55" * 256
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "telethon.session"
            dst = Path(tmp) / "shirdal_t.sqlite"
            with sqlite3.connect(src) as conn:
                conn.execute(
                    "CREATE TABLE sessions (dc_id INTEGER, server_address TEXT, port INTEGER, auth_key BLOB)"
                )
                conn.execute("INSERT INTO sessions VALUES (2, '149.154.167.51', 443, ?)", (key,))
                conn.commit()

            state = detect_and_migrate_session(src, dst, source_type="auto")
            self.assertEqual(state.dc_id, 2)
            self.assertEqual(state.host, "149.154.167.51")
            loaded = MTProtoSessionState.load_sqlite(dst)
            self.assertIsNotNone(loaded)
            assert loaded is not None and loaded.auth_key is not None
            self.assertEqual(loaded.auth_key.key, key)

    async def test_sender_metrics_telemetry(self) -> None:
        state = MTProtoSessionState(auth_key=AuthKey(b"\x07" * 256))
        sender = MTProtoSender(state, rsa_keys=[], ping_interval=0)
        fake = _DummyTransport()
        sender.transport = fake
        sender._running = True

        task = asyncio.create_task(sender.invoke(b"TEST", timeout=2.0))
        await asyncio.sleep(0.01)
        msg_id = next(iter(sender._pending.keys()))

        err_w = TLWriter()
        err_w.write_uint(RPC_RESULT_ID)
        err_w.write_long(msg_id)
        err_w.write_uint(RPC_ERROR_ID)
        err_w.write_int(420)
        err_w.write_string("FLOOD_WAIT_5")
        await sender._dispatch(msg_id + 4, 1, err_w.to_bytes(), [])

        with self.assertRaises(Exception):
            await task

        snap = sender.metrics.snapshot()
        self.assertEqual(snap["rpc_total"], 1)
        self.assertEqual(snap["rpc_errors"], 1)
        self.assertGreater(int(snap["bytes_sent"]), 0)
        self.assertIn("crypto_backend", snap)

    def test_fuzz_tl_reader_decrypt_and_schema_parser(self) -> None:
        rng = random.Random(2026)
        key = AuthKey(b"\x19" * 256)

        for _ in range(150):
            blob = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 128)))
            r = TLReader(blob)
            try:
                _ = r.read_bytes()
            except (TLDecodeError, EOFError, ValueError):
                pass

            try:
                key.decrypt_packet(blob, from_client=False)
            except MTProtoCryptoError:
                pass

            txt = "".join(rng.choice("abcde#1234:;=<>{} \n-") for _ in range(rng.randint(10, 80)))
            defs = parse_tl_schema(txt)
            self.assertIsInstance(defs, list)


if __name__ == "__main__":
    unittest.main()
