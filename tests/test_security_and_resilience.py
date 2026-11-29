"""Security, anti-replay, encrypted session storage, and dynamic TL schema tests."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from shirdal.mtproto import AuthKey, MTProtoCryptoError, MTProtoSessionState, MTProtoWire
from shirdal.mtproto.tl_runtime import load_schema


class SecurityAndResilienceTests(unittest.TestCase):
    def test_encrypted_session_at_rest(self) -> None:
        key = b"\x7A" * 256
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "sec.sqlite"
            st = MTProtoSessionState(dc_id=2, auth_key=AuthKey(key), server_salt=555)
            st.save_sqlite(db, secret="my-strong-secret")

            with sqlite3.connect(db) as conn:
                blob = conn.execute("SELECT auth_key FROM mtproto_session WHERE id = 1").fetchone()[0]
            self.assertTrue(bytes(blob).startswith(b"SK1"))
            self.assertNotIn(key, bytes(blob))

            with self.assertRaises(MTProtoCryptoError):
                MTProtoSessionState.load_sqlite(db)
            with self.assertRaises(MTProtoCryptoError):
                MTProtoSessionState.load_sqlite(db, secret="wrong-secret")

            loaded = MTProtoSessionState.load_sqlite(db, secret="my-strong-secret")
            self.assertIsNotNone(loaded)
            assert loaded is not None and loaded.auth_key is not None
            self.assertEqual(loaded.auth_key.key, key)

    def test_anti_replay_and_server_msg_id_parity(self) -> None:
        ak = AuthKey(b"\x8B" * 256)
        st = MTProtoSessionState(auth_key=ak, server_salt=123, session_id=9999)
        wire = MTProtoWire(st, strict_parity=True)

        # Valid server msg_id (odd: ...1)
        pkt_ok = ak.encrypt_wire_message(123, 9999, 1000001, 1, b"OKAY", from_client=False)
        mid, _seq, body = wire.unpack_encrypted(pkt_ok, from_client=False)
        self.assertEqual((mid, body), (1000001, b"OKAY"))

        # Replay exact same packet -> rejected
        with self.assertRaises(MTProtoCryptoError):
            wire.unpack_encrypted(pkt_ok, from_client=False)

        # Even msg_id from server -> invalid parity -> rejected
        pkt_bad_parity = ak.encrypt_wire_message(123, 9999, 1000004, 1, b"EVIL", from_client=False)
        with self.assertRaises(MTProtoCryptoError):
            wire.unpack_encrypted(pkt_bad_parity, from_client=False)

    def test_dynamic_tl_schema_override_without_package_update(self) -> None:
        tl = """
// LAYER 250
---types---
futureThing#12345678 id:int = FutureThing;
---functions---
future.ping#87654321 n:int = FutureThing;
"""
        schema = load_schema(tl_text=tl)
        self.assertEqual(schema.layer, 250)
        raw = schema.serialize("future.ping", {"n": 7})
        self.assertEqual(len(raw), 8)


if __name__ == "__main__":
    unittest.main()
