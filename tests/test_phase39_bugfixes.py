from __future__ import annotations

import asyncio
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from shirdal.core.adapter import AdapterError, FloodWaitError
from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent
from shirdal.core.native_mtproto_adapter import NativeMTProtoAdapter, RPCError
from shirdal.mtproto.files import FileTransferManager
from shirdal.mtproto.transport import ProxyConfig, TCPAbridgedTransport


def _make_adapter() -> NativeMTProtoAdapter:
    return NativeMTProtoAdapter(api_id=12345, api_hash="0123456789abcdef0123456789abcdef")


class TestPhase39Bugfixes(unittest.IsolatedAsyncioTestCase):
    async def test_download_media_retries_on_floodwait_without_resetting_offset(self) -> None:
        ad = _make_adapter()
        ad._connected = True
        media = {
            "_": "messageMediaDocument",
            "document": {
                "_": "document",
                "id": 99,
                "access_hash": 123,
                "file_reference": b"ref",
                "dc_id": ad.state.dc_id,
                "size": 10,
                "attributes": [],
            },
        }
        ev = MessageEvent(id=1, chat=ChatRef(id=42), sender=None, raw={"media": media})
        calls: list[int] = []

        async def fake_invoke(payload: bytes, *, _sender: object = None) -> bytes:
            calls.append(len(calls))
            if len(calls) == 1:
                raise FloodWaitError(0.01, "FLOOD_WAIT_1")
            return b"raw-file"

        ad.invoke_raw = fake_invoke  # type: ignore[method-assign]
        ad.schema.deserialize = lambda raw, t: {"_": "upload.file", "bytes": b"hello-data"}  # type: ignore[method-assign]

        with patch("asyncio.sleep", new=AsyncMock()) as sleep_mock:
            data = await ad.download_media(ev)

        self.assertEqual(data, b"hello-data")
        self.assertEqual(len(calls), 2)
        sleep_mock.assert_awaited()

    async def test_file_sender_reconnects_when_cached_sender_disconnected(self) -> None:
        ad = _make_adapter()
        dead = AsyncMock()
        dead.is_connected = False
        ad._file_senders[4] = dead

        fresh = AsyncMock()
        fresh.is_connected = True
        ad._make_sender = lambda state, main: fresh  # type: ignore[method-assign]
        ad.call = AsyncMock(return_value={"id": 1, "bytes": b"auth"})  # type: ignore[method-assign]
        ad.invoke_raw = AsyncMock(return_value=b"ok")  # type: ignore[method-assign]

        got = await ad._file_sender(4)
        self.assertIs(got, fresh)
        dead.disconnect.assert_awaited_once()
        fresh.connect.assert_awaited_once()

    def test_file_location_guards_none_and_picks_highest_resolution(self) -> None:
        with self.assertRaises(AdapterError):
            NativeMTProtoAdapter._file_location({"_": "messageMediaPhoto", "photo": None})
        with self.assertRaises(AdapterError):
            NativeMTProtoAdapter._file_location({"_": "messageMediaDocument", "document": None})
        self.assertIsNone(NativeMTProtoAdapter._media_ref({"_": "messageMediaPhoto", "photo": None}))

        media = {
            "_": "messageMediaPhoto",
            "photo": {
                "_": "photo",
                "id": 1,
                "access_hash": 2,
                "file_reference": b"x",
                "dc_id": 2,
                "sizes": [
                    {"_": "photoSize", "type": "m", "w": 320, "h": 240, "size": 50000},
                    {"_": "photoSize", "type": "y", "w": 1280, "h": 960, "size": 45000},
                ],
            },
        }
        loc, dc_id, _ = NativeMTProtoAdapter._file_location(media)
        self.assertEqual(dc_id, 2)
        self.assertEqual(loc["thumb_size"], "y")

    async def test_save_part_retries_floodwait_and_upload_stream_without_total_size(self) -> None:
        ad = _make_adapter()
        attempts = 0

        async def fake_call(method: str, **params: object) -> bool:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise FloodWaitError(0.01, "FLOOD_WAIT_1")
            return True

        ad.call = fake_call  # type: ignore[method-assign]
        save_part = ad._make_save_part()
        with patch("asyncio.sleep", new=AsyncMock()):
            ok = await save_part(1, 0, 1, b"abc", False)
        self.assertTrue(ok)
        self.assertEqual(attempts, 2)

        mgr = FileTransferManager(chunk_size=1024, workers=2)
        uploaded_parts: list[bytes] = []

        async def _stream():
            yield b"hello "
            yield b"world"

        async def _save(fid: int, part: int, total: int, chunk: bytes, is_big: bool) -> bool:
            uploaded_parts.append(chunk)
            return True

        up = await mgr.upload_stream(_stream(), None, "test.txt", _save)
        self.assertEqual(b"".join(uploaded_parts), b"hello world")
        self.assertFalse(up.is_big)

    async def test_send_media_falls_back_to_document_on_invalid_photo_dimensions(self) -> None:
        ad = _make_adapter()
        ad._input_peer = AsyncMock(return_value={"_": "inputPeerSelf"})  # type: ignore[method-assign]
        ad._upload = AsyncMock(return_value=({"_": "inputFile", "id": 1, "parts": 1, "name": "a.png", "md5_checksum": ""}, "a.png", "image/png"))  # type: ignore[method-assign]
        ad._absorb = AsyncMock()  # type: ignore[method-assign]
        ad._sent_message_id = lambda res, rid: 101  # type: ignore[method-assign]

        sent_medias: list[str] = []

        async def fake_call(method: str, **params: object) -> dict[str, object]:
            m = params["media"]
            assert isinstance(m, dict)
            sent_medias.append(str(m["_"]))
            if len(sent_medias) == 1:
                raise RPCError(400, "PHOTO_INVALID_DIMENSIONS")
            return {"_": "updates"}

        ad.call = fake_call  # type: ignore[method-assign]
        ev = await ad.send_media(42, b"png-bytes")
        self.assertEqual(ev.id, 101)
        self.assertEqual(sent_medias, ["inputMediaUploadedPhoto", "inputMediaUploadedDocument"])

    async def test_send_and_edit_message_accept_standard_kwargs(self) -> None:
        ad = _make_adapter()
        ad._input_peer = AsyncMock(return_value={"_": "inputPeerSelf"})  # type: ignore[method-assign]
        ad._absorb = AsyncMock()  # type: ignore[method-assign]
        ad._sent_message_id = lambda res, rid: 55  # type: ignore[method-assign]
        captured: list[dict[str, object]] = []

        async def fake_call(method: str, **params: object) -> dict[str, object]:
            captured.append(params)
            return {"_": "updates"}

        ad.call = fake_call  # type: ignore[method-assign]
        await ad.send_message(
            42, "hi", disable_preview=True, silent=True, reply_markup={"inline_keyboard": []}
        )
        await ad.edit_message(
            42, 55, "edited", disable_preview=True, reply_markup={"inline_keyboard": []}
        )
        self.assertTrue(captured[0]["no_webpage"])
        self.assertTrue(captured[0]["silent"])
        self.assertTrue(captured[1]["no_webpage"])

    async def test_emit_delete_populates_deleted_ids_and_raw(self) -> None:
        ad = _make_adapter()
        upd = {"_": "updateDeleteMessages", "messages": [10, 11], "pts": 5, "pts_count": 2}
        await ad._handle_update(upd, check_pts=False, is_historical=True)
        ev1 = await ad._queue.get()
        ev2 = await ad._queue.get()
        assert isinstance(ev1, UpdateEvent) and ev1.message is not None
        assert isinstance(ev2, UpdateEvent) and ev2.message is not None
        self.assertEqual(ev1.type, EventType.DELETE_MESSAGE)
        self.assertTrue(ev1.is_historical)
        self.assertEqual(ev1.raw, upd)
        self.assertEqual(ev1.message.deleted_ids, [10, 11])
        self.assertEqual(ev2.message.id, 11)

    async def test_transport_uvloop_happy_eyeballs_fallback_and_proxy_parse(self) -> None:
        cfg = ProxyConfig.parse("socks5://user:pass@127.0.0.1:1080")
        assert cfg is not None
        self.assertEqual((cfg.scheme, cfg.host, cfg.port, cfg.username, cfg.password), ("socks5", "127.0.0.1", 1080, "user", "pass"))

        tr = TCPAbridgedTransport("149.154.167.50", 443)
        calls: list[dict[str, object]] = []
        fake_writer = AsyncMock()
        fake_writer.is_closing = lambda: False
        fake_writer.get_extra_info = lambda k: None

        async def fake_open(host: str, port: int, **kw: object) -> tuple[object, object]:
            calls.append(kw)
            if "happy_eyeballs_delay" in kw:
                raise TypeError("unexpected keyword argument 'happy_eyeballs_delay'")
            return AsyncMock(), fake_writer

        with patch("asyncio.open_connection", side_effect=fake_open):
            await tr.connect()

        self.assertTrue(tr.is_connected)
        self.assertEqual(len(calls), 2)
        self.assertIn("happy_eyeballs_delay", calls[0])
        self.assertNotIn("happy_eyeballs_delay", calls[1])

    async def test_input_peer_avoids_repeated_full_dialog_scans(self) -> None:
        ad = _make_adapter()
        ad._dialogs_loaded = True
        scan_count = 0

        async def fake_find(ptype: str, pid: int, *, max_pages: int = 60) -> bool:
            nonlocal scan_count
            scan_count += 1
            return False

        ad._find_peer_in_dialogs = fake_find  # type: ignore[method-assign]
        await ad._input_peer(111111)
        await ad._input_peer(222222)
        self.assertEqual(scan_count, 1)

    def test_skip_missed_updates_calls_fetch_state(self) -> None:
        ad = NativeMTProtoAdapter(api_id=12345, api_hash="0123456789abcdef0123456789abcdef", skip_missed_updates=True)
        ad._authorized = True
        ad.updates.pts = 100
        spawned: list[object] = []
        ad._spawn = lambda coro: spawned.append(coro)  # type: ignore[method-assign]
        ad._fetch_state = lambda: "FETCH_STATE_CORO"  # type: ignore[method-assign]
        ad._on_new_session()
        self.assertEqual(spawned, ["FETCH_STATE_CORO"])


if __name__ == "__main__":
    unittest.main()
