"""Shirdal Studio: lightweight zero-dependency local dev dashboard and interactive bot simulator."""

from __future__ import annotations

import asyncio
import json
from collections import deque
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.mtproto.observability import PrometheusExporter
from shirdal.mtproto.sender import MTProtoMetrics


class _StudioCaptureAdapter:
    """In-memory adapter capturing outbound bot responses for Shirdal Studio simulation."""

    def __init__(self) -> None:
        self.outputs: list[dict[str, Any]] = []
        self._msg_seq = 1000

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        self._msg_seq += 1
        self.outputs.append(
            {
                "action": "send_message",
                "message_id": self._msg_seq,
                "chat_id": int(chat_id),
                "text": text,
                "reply_markup": kwargs.get("reply_markup"),
            }
        )
        return MessageEvent(id=self._msg_seq, chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        self.outputs.append(
            {
                "action": "edit_message",
                "message_id": int(message_id),
                "chat_id": int(chat_id),
                "text": text,
                "reply_markup": kwargs.get("reply_markup"),
            }
        )
        return MessageEvent(id=int(message_id), chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def delete_messages(self, chat_id: int | str, message_ids: list[int], *, revoke: bool = True) -> int:
        self.outputs.append({"action": "delete_messages", "chat_id": int(chat_id), "message_ids": list(message_ids)})
        return len(message_ids)

    async def answer_callback(
        self,
        callback_id: str,
        text: str | None = None,
        *,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int | None = None,
    ) -> None:
        self.outputs.append(
            {"action": "answer_callback", "callback_id": callback_id, "text": text, "show_alert": show_alert}
        )


_STUDIO_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Shirdal Studio</title>
<style>
  :root { --bg:#0b1020; --panel:#121931; --ink:#e2e8f0; --mute:#94a3b8; --acc:#14b8a6; --line:#1e293b; }
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, -apple-system, sans-serif; background:var(--bg); color:var(--ink); }
  header { padding:16px 24px; border-bottom:1px solid var(--line); display:flex; justify-content:space-between; align-items:center; }
  header h1 { margin:0; font-size:18px; letter-spacing:-0.01em; }
  .badge { font-family:monospace; font-size:12px; color:var(--acc); border:1px solid var(--acc); padding:3px 8px; border-radius:999px; }
  main { display:grid; grid-template-columns: 1.2fr 1fr; gap:16px; padding:20px 24px; max-width:1300px; margin:0 auto; }
  @media (max-width:900px){ main { grid-template-columns:1fr; } }
  section { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:16px; }
  h2 { margin:0 0 12px; font-size:15px; color:var(--mute); text-transform:uppercase; letter-spacing:0.05em; }
  .chat-log { height:340px; overflow-y:auto; border:1px solid var(--line); border-radius:8px; padding:12px; background:#090d1a; margin-bottom:12px; }
  .msg { margin-bottom:10px; padding:8px 12px; border-radius:8px; max-width:85%; font-size:14px; line-height:1.5; }
  .msg.user { background:#1e293b; margin-left:auto; }
  .msg.bot { background:#0f2e2e; border:1px solid #134e4a; }
  .kb { display:flex; flex-wrap:wrap; gap:6px; margin-top:8px; }
  .kb button { background:#134e4a; color:#ecfeff; border:1px solid #0d9488; padding:5px 10px; border-radius:6px; cursor:pointer; font-size:12px; }
  .form-row { display:flex; gap:8px; }
  input { background:#090d1a; color:var(--ink); border:1px solid var(--line); border-radius:6px; padding:8px 10px; font-size:14px; }
  input.grow { flex:1; }
  button.send { background:var(--acc); color:#042f2e; font-weight:700; border:none; border-radius:6px; padding:8px 16px; cursor:pointer; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:8px 6px; border-bottom:1px solid var(--line); }
  th { color:var(--mute); font-weight:600; }
  code { font-family:monospace; color:#38bdf8; }
</style>
</head>
<body>
<header>
  <h1>Shirdal Studio</h1>
  <span class="badge" id="status">LIVE</span>
</header>
<main>
  <section>
    <h2>Interactive Chat Simulator</h2>
    <div class="chat-log" id="log"></div>
    <div class="form-row">
      <input id="chatId" type="number" value="1001" style="width:90px" title="Chat ID" />
      <input id="userId" type="number" value="1001" style="width:90px" title="User ID" />
      <input id="text" class="grow" placeholder="Type /start or message..." />
      <button class="send" onclick="sendMsg()">Send</button>
    </div>
  </section>
  <section>
    <h2>Registered Routes & Metrics</h2>
    <div id="metrics" style="font-family:monospace;font-size:13px;margin-bottom:12px;color:#5eead4;"></div>
    <table>
      <thead><tr><th>Event</th><th>Filter</th><th>Handler</th></tr></thead>
      <tbody id="routes"></tbody>
    </table>
  </section>
</main>
<script>
const log = document.getElementById('log');
function addBubble(cls, text, markup) {
  const d = document.createElement('div');
  d.className = 'msg ' + cls;
  d.textContent = text || '';
  if (markup && markup.inline_keyboard) {
    markup.inline_keyboard.forEach(row => {
      const r = document.createElement('div');
      r.className = 'kb';
      row.forEach(b => {
        const btn = document.createElement('button');
        btn.textContent = b.text;
        if (b.callback_data) btn.onclick = () => sendCallback(b.callback_data, b.text);
        r.appendChild(btn);
      });
      d.appendChild(r);
    });
  }
  log.appendChild(d);
  log.scrollTop = log.scrollHeight;
}
async function simulate(payload) {
  const res = await fetch('/api/simulate', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  const data = await res.json();
  (data.outputs || []).forEach(o => {
    if (o.action === 'send_message' || o.action === 'edit_message') addBubble('bot', '['+o.action+'] ' + o.text, o.reply_markup);
    else if (o.action === 'answer_callback' && o.text) addBubble('bot', '(toast) ' + o.text);
  });
  refreshMeta();
}
function sendMsg() {
  const t = document.getElementById('text').value;
  if (!t) return;
  addBubble('user', t);
  document.getElementById('text').value = '';
  simulate({chat_id:+chatId.value, user_id:+userId.value, text:t});
}
function sendCallback(cb, label) {
  addBubble('user', '[click] ' + label);
  simulate({chat_id:+chatId.value, user_id:+userId.value, callback_data:cb});
}
async function refreshMeta() {
  const r = await (await fetch('/api/routes')).json();
  document.getElementById('routes').innerHTML = r.routes.map(x => `<tr><td><code>${x.event_type}</code></td><td><code>${x.filter}</code></td><td><code>${x.handler}</code></td></tr>`).join('');
  const m = await (await fetch('/api/metrics')).json();
  document.getElementById('metrics').textContent = `RPC: ${m.rpc_total} | Errors: ${m.rpc_errors} | Backend: ${m.crypto_backend}`;
}
refreshMeta();
</script>
</body>
</html>
"""


class ShirdalStudio:
    """Zero-dependency asyncio HTTP server providing live inspection and chat simulation."""

    def __init__(
        self,
        dispatcher: Any,
        *,
        metrics: MTProtoMetrics | None = None,
        host: str = "127.0.0.1",
        port: int = 8765,
    ) -> None:
        self.dispatcher = dispatcher
        self.metrics = metrics or MTProtoMetrics()
        self.host = host
        self.port = int(port)
        self.history: deque[dict[str, Any]] = deque(maxlen=200)
        self._prom = PrometheusExporter()
        self._server: asyncio.AbstractServer | None = None

    def get_routes(self) -> list[dict[str, str]]:
        routes = []
        for r in getattr(self.dispatcher, "_routes", []):
            flt = type(r.filter_obj).__name__ if r.filter_obj is not None else "*"
            h_name = getattr(r.handler, "__qualname__", getattr(r.handler, "__name__", str(r.handler)))
            routes.append(
                {
                    "event_type": str(r.event_type.value if hasattr(r.event_type, "value") else r.event_type),
                    "filter": flt,
                    "handler": h_name,
                    "plugin": r.plugin_name or "",
                }
            )
        return routes

    async def simulate(
        self,
        *,
        chat_id: int = 1001,
        user_id: int = 1001,
        text: str = "",
        callback_data: str | None = None,
        message_id: int = 1,
    ) -> list[dict[str, Any]]:
        adapter = _StudioCaptureAdapter()
        if callback_data is not None:
            ev = UpdateEvent(
                type=EventType.CALLBACK_QUERY,
                message=MessageEvent(
                    id=int(message_id),
                    chat=ChatRef(id=int(chat_id), type="private"),
                    sender=UserRef(id=int(user_id), first_name="StudioUser"),
                    callback_id="studio_cb",
                    callback_data=callback_data,
                ),
            )
        else:
            ev = UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(
                    id=int(message_id),
                    chat=ChatRef(id=int(chat_id), type="private"),
                    sender=UserRef(id=int(user_id), first_name="StudioUser"),
                    text=text,
                ),
            )
        await self.dispatcher.dispatch(ev, adapter)
        if getattr(self.dispatcher, "_task_pool", None):
            await asyncio.gather(*list(self.dispatcher._task_pool), return_exceptions=True)
        self.history.append({"input": {"chat_id": chat_id, "text": text, "callback_data": callback_data}, "outputs": adapter.outputs})
        return adapter.outputs

    async def start(self) -> int:
        self._server = await asyncio.start_server(self._handle_conn, self.host, self.port)
        sock = self._server.sockets[0]
        self.port = int(sock.getsockname()[1])
        return self.port

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()
            self._server = None

    async def _handle_conn(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            raw_hdr = await reader.readuntil(b"\r\n\r\n")
        except Exception:
            writer.close()
            return

        head_text = raw_hdr.decode("latin-1", errors="replace")
        lines = head_text.split("\r\n")
        if not lines or " " not in lines[0]:
            writer.close()
            return
        method, path, *_ = lines[0].split(" ")
        content_len = 0
        for line in lines[1:]:
            if line.lower().startswith("content-length:"):
                content_len = int(line.split(":", 1)[1].strip())
        body = await reader.readexactly(content_len) if content_len > 0 else b""

        status = "200 OK"
        ctype = "application/json; charset=utf-8"
        resp_body: bytes

        if method == "GET" and path == "/":
            ctype = "text/html; charset=utf-8"
            resp_body = _STUDIO_HTML.encode("utf-8")
        elif method == "GET" and path == "/api/routes":
            resp_body = json.dumps({"routes": self.get_routes()}, ensure_ascii=False).encode("utf-8")
        elif method == "GET" and path == "/api/metrics":
            resp_body = json.dumps(self.metrics.snapshot(), ensure_ascii=False).encode("utf-8")
        elif method == "GET" and path == "/metrics":
            ctype = "text/plain; version=0.0.4; charset=utf-8"
            resp_body = self._prom.render(self.metrics).encode("utf-8")
        elif method == "POST" and path == "/api/simulate":
            req = json.loads(body.decode("utf-8") or "{}")
            outputs = await self.simulate(
                chat_id=int(req.get("chat_id", 1001)),
                user_id=int(req.get("user_id", 1001)),
                text=str(req.get("text", "")),
                callback_data=req.get("callback_data"),
                message_id=int(req.get("message_id", 1)),
            )
            resp_body = json.dumps({"outputs": outputs}, ensure_ascii=False).encode("utf-8")
        else:
            status = "404 Not Found"
            resp_body = json.dumps({"error": "Not found"}).encode("utf-8")

        hdr = (
            f"HTTP/1.1 {status}\r\n"
            f"Content-Type: {ctype}\r\n"
            f"Content-Length: {len(resp_body)}\r\n"
            f"Connection: close\r\n\r\n"
        ).encode("ascii")
        writer.write(hdr + resp_body)
        await writer.drain()
        writer.close()
