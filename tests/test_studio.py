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
    resp = await reader.read()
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


if __name__ == "__main__":
    unittest.main()
