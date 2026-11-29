"""Tests for Modern DX: Typed MTProto RPC Errors and FastAPI-style Depends DI."""

from __future__ import annotations

import asyncio
import unittest
from typing import Annotated, Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.core.mock_adapter import MockAdapter
from shirdal.engine import Depends, Dispatcher
from shirdal.engine.context import Context
from shirdal.mtproto import (
    AuthKeyInvalidError,
    ChatAdminRequiredError,
    FloodWaitRPCError,
    MessageNotModifiedError,
    MigrateRPCError,
    MTProtoRPCError,
    MTProtoSessionState,
    MTProtoWire,
    PeerFloodError,
    RPC_ERROR_ID,
    RPC_RESULT_ID,
    SessionPasswordNeededError,
    UserPrivacyRestrictedError,
    parse_rpc_error,
)
from shirdal.mtproto.tl_codec import TLWriter


class ModernDXTests(unittest.IsolatedAsyncioTestCase):
    def test_typed_rpc_error_mapping_and_wire_unpack(self) -> None:
        self.assertIsInstance(parse_rpc_error(420, "FLOOD_WAIT_15"), FloodWaitRPCError)
        err_fw = parse_rpc_error(420, "FLOOD_WAIT_15")
        assert isinstance(err_fw, FloodWaitRPCError)
        self.assertEqual(err_fw.seconds, 15)
        self.assertIsInstance(err_fw, MTProtoRPCError)

        err_mig = parse_rpc_error(303, "PHONE_MIGRATE_4")
        assert isinstance(err_mig, MigrateRPCError)
        self.assertEqual((err_mig.dc_id, err_mig.kind), (4, "PHONE"))

        self.assertIsInstance(parse_rpc_error(401, "SESSION_PASSWORD_NEEDED"), SessionPasswordNeededError)
        self.assertIsInstance(parse_rpc_error(401, "AUTH_KEY_UNREGISTERED"), AuthKeyInvalidError)
        self.assertIsInstance(parse_rpc_error(400, "CHAT_ADMIN_REQUIRED"), ChatAdminRequiredError)
        self.assertIsInstance(parse_rpc_error(403, "USER_PRIVACY_RESTRICTED"), UserPrivacyRestrictedError)
        self.assertIsInstance(parse_rpc_error(400, "MESSAGE_NOT_MODIFIED"), MessageNotModifiedError)
        self.assertIsInstance(parse_rpc_error(400, "PEER_FLOOD"), PeerFloodError)

        wire = MTProtoWire(MTProtoSessionState())
        w = TLWriter()
        w.write_uint(RPC_RESULT_ID)
        w.write_long(1234)
        w.write_uint(RPC_ERROR_ID)
        w.write_int(420)
        w.write_string("FLOOD_WAIT_9")
        with self.assertRaises(FloodWaitRPCError) as ctx:
            wire.unpack_rpc_result(w.to_bytes())
        self.assertEqual(ctx.exception.seconds, 9)

    async def test_dispatcher_dependency_injection_and_teardown(self) -> None:
        disp = Dispatcher()
        events_log: list[str] = []

        def sync_cfg() -> str:
            return "cfg-ok"

        async def async_user_tag(ctx: Context) -> str:
            return f"user:{ctx.sender_id}"

        async def db_session() -> Any:
            events_log.append("db:open")
            try:
                yield {"conn": "active"}
            finally:
                events_log.append("db:closed")

        captured: dict[str, Any] = {}

        async def handler(
            ctx: Context,
            cfg: str = Depends(sync_cfg),
            tag: str = Depends(async_user_tag),
            db: dict[str, str] = Depends(db_session),
            state: Any = None,
            adapter: Any = None,
        ) -> None:
            captured["cfg"] = cfg
            captured["tag"] = tag
            captured["db"] = db
            captured["state"] = state
            captured["adapter"] = adapter
            events_log.append("handler:ran")

        disp.register(None, handler)
        mock = MockAdapter()
        ev = UpdateEvent(
            type=EventType.NEW_MESSAGE,
            message=MessageEvent(
                id=1,
                chat=ChatRef(id=10, type="private"),
                sender=UserRef(id=77, first_name="Sara"),
                text="hello",
            ),
        )
        await disp.dispatch(ev, mock)
        await asyncio.gather(*list(disp._task_pool))

        self.assertEqual(captured["cfg"], "cfg-ok")
        self.assertEqual(captured["tag"], "user:77")
        self.assertEqual(captured["db"], {"conn": "active"})
        self.assertIsNotNone(captured["state"])
        self.assertIs(captured["adapter"], mock)
        self.assertEqual(events_log, ["db:open", "handler:ran", "db:closed"])


if __name__ == "__main__":
    unittest.main()
