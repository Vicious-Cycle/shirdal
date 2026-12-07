"""End-to-end HTTP tests for Shirdal Studio (routes, metrics, Prometheus, and LiveView simulation)."""

from __future__ import annotations

import asyncio
import json
import unittest
from typing import Any

from shirdal.engine import Btn, Context, Dispatcher, LiveView, LiveViewManager, Row, Screen, command
from shirdal.mtproto import MTProtoMetrics
from shirdal.studio import ShirdalStudio


class _DemoMenu(LiveView):
    def __init__(self) -> None:
        super().__init__(owner_only=False)
        self.clicks = 0

    def bump(self, _ctx: Context) -> None:
        self.clicks += 1

    def render(self) -> Screen:
        return Screen(
            text=f"Clicks: {self.clicks}",
            rows=[Row(Btn("Click me", on_click=self.bump))],
        )


async def _http_req(port: int, method: str, path: str, body: dict[str, Any] | None = None) -> tuple[int, str]:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    raw_body = json.dumps(body).encode("utf-8") if body is not None else b""
    req = (
        f"{method} {path} HTTP/1.1\r\n"
        f"Host: 127.0.0.1:{port}\r\n"
        f"Content-Length: {len(raw_body)}\r\n"
        f"Connection: close\r\n\r\n"
    ).encode("ascii") + raw_body
    writer.write(req)
    await writer.drain()
    resp = await asyncio.wait_for(reader.read(), timeout=5.0)
    writer.close()
    head, _, payload = resp.partition(b"\r\n\r\n")
    status = int(head.split(b" ")[1])
    return status, payload.decode("utf-8")


class StudioTests(unittest.IsolatedAsyncioTestCase):
    async def test_studio_http_endpoints_and_live_simulation(self) -> None:
        disp = Dispatcher()
        ui = LiveViewManager()
        ui.mount(disp)

        async def menu_cmd(ctx: Context) -> None:
            await ui.send(ctx, _DemoMenu())

        disp.register(command("menu", prefix="/"), menu_cmd)
        metrics = MTProtoMetrics(rpc_total=7, rpc_errors=0)
        studio = ShirdalStudio(disp, metrics=metrics, host="127.0.0.1", port=0)
        port = await studio.start()

        try:
            st_html, html = await _http_req(port, "GET", "/")
            self.assertEqual(st_html, 200)
            self.assertIn("<title>Shirdal Studio</title>", html)

            st_routes, routes_json = await _http_req(port, "GET", "/api/routes")
            self.assertEqual(st_routes, 200)
            routes = json.loads(routes_json)["routes"]
            self.assertEqual(len(routes), 2)

            st_prom, prom_text = await _http_req(port, "GET", "/metrics")
            self.assertEqual(st_prom, 200)
            self.assertIn("shirdal_mtproto_rpc_total 7", prom_text)

            # Simulate /menu command -> returns LiveView message + inline button
            st_sim, sim_json = await _http_req(
                port, "POST", "/api/simulate", {"chat_id": 10, "user_id": 20, "text": "/menu"}
            )
            self.assertEqual(st_sim, 200)
            outs = json.loads(sim_json)["outputs"]
            self.assertEqual(outs[0]["text"], "Clicks: 0")
            cb_token = outs[0]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]
            msg_id = outs[0]["message_id"]

            # Simulate clicking the inline button returned by Studio!
            st_cb, cb_json = await _http_req(
                port,
                "POST",
                "/api/simulate",
                {"chat_id": 10, "user_id": 20, "callback_data": cb_token, "message_id": msg_id},
            )
            self.assertEqual(st_cb, 200)
            cb_outs = json.loads(cb_json)["outputs"]
            self.assertEqual(cb_outs[0]["action"], "edit_message")
            self.assertEqual(cb_outs[0]["text"], "Clicks: 1")
        finally:
            await studio.stop()

    async def test_studio_rejects_malformed_requests_cleanly(self) -> None:
        disp = Dispatcher()
        studio = ShirdalStudio(disp, host="127.0.0.1", port=0)
        port = await studio.start()
        try:
            # 1. Invalid JSON body
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            bad_body = b"{invalid-json"
            writer.write(
                (
                    f"POST /api/simulate HTTP/1.1\r\n"
                    f"Host: 127.0.0.1:{port}\r\n"
                    f"Content-Length: {len(bad_body)}\r\n"
                    f"Connection: close\r\n\r\n"
                ).encode("ascii")
                + bad_body
            )
            await writer.drain()
            resp = await asyncio.wait_for(reader.read(), timeout=2.0)
            writer.close()
            head, _, payload = resp.partition(b"\r\n\r\n")
            self.assertEqual(int(head.split(b" ")[1]), 400)
            self.assertIn("error", json.loads(payload.decode("utf-8")))

            # 2. Invalid Content-Length
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.write(
                (
                    f"POST /api/simulate HTTP/1.1\r\n"
                    f"Host: 127.0.0.1:{port}\r\n"
                    f"Content-Length: not-a-number\r\n"
                    f"Connection: close\r\n\r\n"
                ).encode("ascii")
            )
            await writer.drain()
            resp2 = await asyncio.wait_for(reader.read(), timeout=2.0)
            writer.close()
            head2, _, _ = resp2.partition(b"\r\n\r\n")
            self.assertEqual(int(head2.split(b" ")[1]), 400)
        finally:
            await studio.stop()

    async def test_crypto_wire_message_and_factorize_edge_cases(self) -> None:
        import struct
        from shirdal.mtproto.crypto import AuthKey, MTProtoCryptoError, factorize_pq

        ak = AuthKey(b"\x22" * 256)
        bad_inner = struct.pack("<qQqII", 1, 2, 3, 4, 0xFFFFFFFF) + b"ABCD"
        pkt = ak.encrypt_packet(bad_inner, from_client=True)
        with self.assertRaises(MTProtoCryptoError):
            ak.decrypt_wire_message(pkt, from_client=True)
        with self.assertRaises(MTProtoCryptoError):
            factorize_pq(17)



    async def test_studio_serves_app_js_and_enforces_token(self) -> None:
        from shirdal import Dispatcher
        from shirdal.studio import ShirdalStudio

        studio = ShirdalStudio(Dispatcher(), host="127.0.0.1", port=0, token="sec123")
        port = await studio.start()
        try:
            # GET /studio_ui/app.js
            r, w = await asyncio.open_connection("127.0.0.1", port)
            w.write(f"GET /studio_ui/app.js HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n".encode("ascii"))
            await w.drain()
            resp = await asyncio.wait_for(r.read(), timeout=2.0)
            w.close()
            head, _, body = resp.partition(b"\r\n\r\n")
            self.assertEqual(int(head.split(b" ")[1]), 200)
            self.assertGreater(len(body), 100)

            # GET /api/routes without token -> 401
            r2, w2 = await asyncio.open_connection("127.0.0.1", port)
            w2.write(f"GET /api/routes HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n".encode("ascii"))
            await w2.drain()
            resp2 = await asyncio.wait_for(r2.read(), timeout=2.0)
            w2.close()
            self.assertEqual(int(resp2.partition(b"\r\n\r\n")[0].split(b" ")[1]), 401)

            # GET /api/routes with X-Studio-Token -> 200
            r3, w3 = await asyncio.open_connection("127.0.0.1", port)
            w3.write(f"GET /api/routes HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nX-Studio-Token: sec123\r\nConnection: close\r\n\r\n".encode("ascii"))
            await w3.drain()
            resp3 = await asyncio.wait_for(r3.read(), timeout=2.0)
            w3.close()
            self.assertEqual(int(resp3.partition(b"\r\n\r\n")[0].split(b" ")[1]), 200)
        finally:
            await studio.stop()


if __name__ == "__main__":
    unittest.main()
