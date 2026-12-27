"""Shirdal Studio: lightweight zero-dependency local dev dashboard and interactive bot simulator."""

from __future__ import annotations

import asyncio
import hmac
import json
from urllib.parse import parse_qs
from collections import deque
from pathlib import Path
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.mtproto.observability import PrometheusExporter
from shirdal.mtproto.sender import MTProtoMetrics

_UI_DIR = Path(__file__).resolve().parent / "studio_ui"
_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}
_TG_MAX_TEXT = 4096


class _StudioCaptureAdapter:
    """In-memory adapter capturing outbound bot responses with Telegram-faithful validation."""

    def __init__(
        self,
        studio: ShirdalStudio,
        *,
        chat_type: str = "private",
    ) -> None:
        self._studio = studio
        self._chat_type = chat_type
        self.outputs: list[dict[str, Any]] = []
        self._sealed = False

    def _emit(self, item: dict[str, Any]) -> None:
        if self._sealed:
            self._studio._async_outputs.append(item)
        else:
            self.outputs.append(item)

    @staticmethod
    def _chat_id_int(chat_id: int | str) -> int:
        if isinstance(chat_id, int):
            return chat_id
        try:
            return int(str(chat_id).strip())
        except ValueError:
            return 0

    def _next_id(self) -> int:
        self._studio._msg_seq += 1
        return self._studio._msg_seq

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        cid = self._chat_id_int(chat_id)
        if len(text) > _TG_MAX_TEXT:
            self._studio.metrics.rpc_errors += 1
            self._emit(
                {
                    "action": "telegram_warning",
                    "code": "MESSAGE_TOO_LONG",
                    "text": f"Telegram API: MESSAGE_TOO_LONG ({len(text)} > {_TG_MAX_TEXT} chars)",
                }
            )
            text = text[:_TG_MAX_TEXT]

        mid = self._next_id()
        markup = kwargs.get("reply_markup")
        self._studio._message_state[(cid, mid)] = (text, json.dumps(markup, sort_keys=True, default=str))
        self._studio.metrics.rpc_total += 1
        self._emit(
            {
                "action": "send_message",
                "message_id": mid,
                "chat_id": cid,
                "reply_to": reply_to,
                "text": text,
                "reply_markup": markup,
            }
        )
        return MessageEvent(id=mid, chat=ChatRef(id=cid, type=self._chat_type), sender=None, text=text)

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        cid = self._chat_id_int(chat_id)
        mid = int(message_id)
        if len(text) > _TG_MAX_TEXT:
            self._studio.metrics.rpc_errors += 1
            self._emit(
                {
                    "action": "telegram_warning",
                    "code": "MESSAGE_TOO_LONG",
                    "text": f"Telegram API: MESSAGE_TOO_LONG ({len(text)} > {_TG_MAX_TEXT} chars)",
                }
            )
            text = text[:_TG_MAX_TEXT]

        markup = kwargs.get("reply_markup")
        new_state = (text, json.dumps(markup, sort_keys=True, default=str))
        if self._studio._message_state.get((cid, mid)) == new_state:
            self._studio.metrics.rpc_errors += 1
            self._emit(
                {
                    "action": "telegram_warning",
                    "code": "MESSAGE_NOT_MODIFIED",
                    "text": f"Telegram API: MESSAGE_NOT_MODIFIED on #{mid}",
                }
            )
        else:
            self._studio._message_state[(cid, mid)] = new_state

        self._studio.metrics.rpc_total += 1
        self._emit(
            {
                "action": "edit_message",
                "message_id": mid,
                "chat_id": cid,
                "text": text,
                "reply_markup": markup,
            }
        )
        return MessageEvent(id=mid, chat=ChatRef(id=cid, type=self._chat_type), sender=None, text=text)

    async def delete_messages(self, chat_id: int | str, message_ids: list[int], *, revoke: bool = True) -> int:
        cid = self._chat_id_int(chat_id)
        for mid in message_ids:
            self._studio._message_state.pop((cid, int(mid)), None)
        self._studio.metrics.rpc_total += 1
        self._emit({"action": "delete_messages", "chat_id": cid, "message_ids": list(message_ids)})
        return len(message_ids)

    async def answer_callback(
        self,
        callback_id: str,
        text: str | None = None,
        *,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int | None = None,
    ) -> bool:
        self._studio.metrics.rpc_total += 1
        self._emit(
            {"action": "answer_callback", "callback_id": callback_id, "text": text, "show_alert": show_alert}
        )
        return True

    async def send_photo(self, chat_id: int | str, photo: Any, *, caption: str = "", **kwargs: Any) -> MessageEvent:
        return await self._capture_media(chat_id, "photo", str(photo), caption, **kwargs)

    async def send_document(self, chat_id: int | str, document: Any, *, caption: str = "", **kwargs: Any) -> MessageEvent:
        return await self._capture_media(chat_id, "document", str(document), caption, **kwargs)

    async def send_video(self, chat_id: int | str, video: Any, *, caption: str = "", **kwargs: Any) -> MessageEvent:
        return await self._capture_media(chat_id, "video", str(video), caption, **kwargs)

    async def send_voice(self, chat_id: int | str, voice: Any, *, caption: str = "", **kwargs: Any) -> MessageEvent:
        return await self._capture_media(chat_id, "voice", str(voice), caption, **kwargs)

    @staticmethod
    def _media_label(media: Any) -> str:
        if isinstance(media, (bytes, bytearray)):
            return "bytes"
        if hasattr(media, "name"):
            return str(media.name)
        return str(media)

    async def send_media(
        self,
        chat_id: int | str,
        media: Any,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        media_type: str | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        del parse_mode
        return await self._capture_media(
            chat_id,
            media_type or "document",
            self._media_label(media),
            caption or "",
            reply_to=reply_to,
            **kwargs,
        )

    async def send_album(
        self,
        chat_id: int | str,
        media_items: Any,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> list[MessageEvent]:
        del parse_mode
        out: list[MessageEvent] = []
        for idx, item in enumerate(media_items):
            out.append(
                await self._capture_media(
                    chat_id,
                    "document",
                    self._media_label(item),
                    caption if idx == 0 and caption else "",
                    reply_to=reply_to,
                )
            )
        return out

    async def send_rich_message(self, chat_id: int | str, rich_message: dict[str, Any], **kwargs: Any) -> MessageEvent:
        return await self.send_message(chat_id, json.dumps(rich_message, ensure_ascii=False), **kwargs)

    async def send_ephemeral_message(self, chat_id: int | str | None, text: str, **kwargs: Any) -> MessageEvent:
        return await self.send_message(chat_id or 0, text, **kwargs)

    async def send_message_draft(self, chat_id: int | str, draft_id: int, text: str, **kwargs: Any) -> bool:
        del kwargs
        self._emit({"action": "draft", "chat_id": self._chat_id_int(chat_id), "draft_id": draft_id, "text": text})
        return True

    async def send_poll(self, chat_id: int | str, question: str, options: list[Any], **kwargs: Any) -> MessageEvent:
        del kwargs
        return await self.send_message(chat_id, f"[Poll] {question}: {', '.join(str(o) for o in options)}")

    async def send_reaction(self, chat_id: int | str, message_id: int, emoji: str | None = None) -> None:
        self._emit({"action": "reaction", "chat_id": self._chat_id_int(chat_id), "message_id": int(message_id), "emoji": emoji})

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        return ChatRef(id=self._chat_id_int(chat_id), type=self._chat_type)

    async def send_chat_action(self, chat_id: int | str, action: str) -> bool:
        self._emit({"action": "chat_action", "chat_id": self._chat_id_int(chat_id), "chat_action": action})
        return True

    async def _capture_media(
        self,
        chat_id: int | str,
        media_type: str,
        media_name: str,
        caption: str,
        **kwargs: Any,
    ) -> MessageEvent:
        cid = self._chat_id_int(chat_id)
        mid = self._next_id()
        self._studio.metrics.rpc_total += 1
        self._emit(
            {
                "action": "send_media",
                "message_id": mid,
                "chat_id": cid,
                "media_type": media_type,
                "media_name": Path(media_name).name if media_name else media_type,
                "text": caption,
                "reply_markup": kwargs.get("reply_markup"),
            }
        )
        return MessageEvent(id=mid, chat=ChatRef(id=cid, type=self._chat_type), sender=None, text=caption)


class ShirdalStudio:
    """Zero-dependency asyncio HTTP server providing live inspection and chat simulation."""

    def __init__(
        self,
        dispatcher: Any,
        *,
        metrics: MTProtoMetrics | None = None,
        host: str = "127.0.0.1",
        port: int = 8765,
        token: str | None = None,
    ) -> None:
        self.dispatcher = dispatcher
        self.metrics = metrics or MTProtoMetrics()
        self.host = host
        self.port = int(port)
        self.token = token
        self.history: deque[dict[str, Any]] = deque(maxlen=200)
        self._prom = PrometheusExporter()
        self._server: asyncio.AbstractServer | None = None
        self._msg_seq = 1000
        self._message_state: dict[tuple[int, int], tuple[str, str]] = {}
        self._async_outputs: deque[dict[str, Any]] = deque(maxlen=200)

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

    def pop_async_outputs(self) -> list[dict[str, Any]]:
        items = list(self._async_outputs)
        self._async_outputs.clear()
        return items

    async def simulate(
        self,
        *,
        chat_id: int = 1001,
        user_id: int = 1001,
        chat_type: str = "private",
        is_outgoing: bool = False,
        text: str = "",
        callback_data: str | None = None,
        message_id: int = 1,
        reply_to_id: int | None = None,
    ) -> list[dict[str, Any]]:
        adapter = _StudioCaptureAdapter(self, chat_type=chat_type)
        if callback_data is not None:
            ev = UpdateEvent(
                type=EventType.CALLBACK_QUERY,
                message=MessageEvent(
                    id=int(message_id),
                    chat=ChatRef(id=int(chat_id), type=chat_type),
                    sender=UserRef(id=int(user_id), first_name="StudioUser"),
                    is_outgoing=bool(is_outgoing),
                    callback_id="studio_cb",
                    callback_data=callback_data,
                ),
            )
        else:
            ev = UpdateEvent(
                type=EventType.NEW_MESSAGE,
                message=MessageEvent(
                    id=int(message_id),
                    chat=ChatRef(id=int(chat_id), type=chat_type),
                    sender=UserRef(id=int(user_id), first_name="StudioUser"),
                    is_outgoing=bool(is_outgoing),
                    reply_to_id=int(reply_to_id) if reply_to_id is not None else None,
                    text=text,
                ),
            )
        await self.dispatcher.dispatch(ev, adapter)
        # Allow immediate background coroutines to run, then seal so delayed tasks (like auto_delete)
        # stream asynchronously via /api/poll without blocking /api/simulate.
        await asyncio.sleep(0)
        adapter._sealed = True
        self.history.append(
            {
                "input": {
                    "chat_id": chat_id,
                    "user_id": user_id,
                    "chat_type": chat_type,
                    "is_outgoing": is_outgoing,
                    "text": text,
                    "callback_data": callback_data,
                    "reply_to_id": reply_to_id,
                },
                "outputs": adapter.outputs,
            }
        )
        return adapter.outputs

    async def start(self) -> int:
        self._server = await asyncio.start_server(self._handle_conn, self.host, self.port)
        sock = self._server.sockets[0]
        self.port = int(sock.getsockname()[1])
        return self.port

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            try:
                await asyncio.wait_for(self._server.wait_closed(), timeout=2.0)
            except Exception:
                pass
            self._server = None

    def _read_static(self, rel_path: str) -> tuple[str, bytes] | None:
        target = (_UI_DIR / rel_path).resolve()
        if not target.is_file() or _UI_DIR.resolve() not in target.parents:
            return None
        ctype = _CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
        return ctype, target.read_bytes()

    async def _handle_conn(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        max_body_bytes = 1_048_576
        try:
            try:
                raw_hdr = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), timeout=10.0)
            except Exception:
                return

            head_text = raw_hdr.decode("latin-1", errors="replace")
            lines = head_text.split("\r\n")
            if not lines or " " not in lines[0]:
                return
            method, raw_path, *_ = lines[0].split(" ")
            path = raw_path.split("?", 1)[0]

            status = "200 OK"
            ctype = "application/json; charset=utf-8"
            resp_body: bytes

            headers: dict[str, str] = {}
            content_len = 0
            bad_content_length = False
            for line in lines[1:]:
                if ":" in line:
                    hk, hv = line.split(":", 1)
                    headers[hk.strip().lower()] = hv.strip()
                if line.lower().startswith("content-length:"):
                    try:
                        content_len = int(line.split(":", 1)[1].strip())
                        if content_len < 0:
                            bad_content_length = True
                    except ValueError:
                        bad_content_length = True

            if bad_content_length:
                status = "400 Bad Request"
                resp_body = json.dumps({"error": "Invalid Content-Length"}).encode("utf-8")
            elif content_len > max_body_bytes:
                status = "413 Payload Too Large"
                resp_body = json.dumps({"error": "Request body too large"}).encode("utf-8")
            else:
                try:
                    body = (
                        await asyncio.wait_for(reader.readexactly(content_len), timeout=10.0)
                        if content_len > 0
                        else b""
                    )
                except (asyncio.IncompleteReadError, TimeoutError):
                    status = "400 Bad Request"
                    resp_body = json.dumps({"error": "Incomplete request body"}).encode("utf-8")
                else:
                    authorized = True
                    if self.token and (path.startswith("/api/") or path == "/metrics"):
                        auth_hdr = headers.get("authorization", "")
                        bearer = auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else ""
                        q_tok = ""
                        if "?" in raw_path:
                            q_tok = (parse_qs(raw_path.split("?", 1)[1]).get("token") or [""])[0]
                        supplied = headers.get("x-studio-token") or bearer or q_tok
                        authorized = bool(supplied) and hmac.compare_digest(
                            supplied.encode("utf-8"), self.token.encode("utf-8")
                        )
                    if not authorized:
                        status = "401 Unauthorized"
                        resp_body = json.dumps({"error": "Unauthorized"}).encode("utf-8")
                    elif method == "GET" and path == "/":
                        asset = self._read_static("index.html")
                        if asset is not None:
                            ctype, resp_body = asset
                        else:
                            status = "404 Not Found"
                            resp_body = b"Studio UI not found"
                    elif method == "GET" and path.startswith("/studio_ui/"):
                        asset = self._read_static(path.removeprefix("/studio_ui/"))
                        if asset is not None:
                            ctype, resp_body = asset
                        else:
                            status = "404 Not Found"
                            resp_body = b"Asset not found"
                    elif method == "GET" and path == "/api/routes":
                        resp_body = json.dumps({"routes": self.get_routes()}, ensure_ascii=False).encode("utf-8")
                    elif method == "GET" and path == "/api/metrics":
                        resp_body = json.dumps(self.metrics.snapshot(), ensure_ascii=False).encode("utf-8")
                    elif method == "GET" and path == "/api/poll":
                        resp_body = json.dumps({"outputs": self.pop_async_outputs()}, ensure_ascii=False).encode("utf-8")
                    elif method == "GET" and path == "/metrics":
                        ctype = "text/plain; version=0.0.4; charset=utf-8"
                        resp_body = self._prom.render(self.metrics).encode("utf-8")
                    elif method == "POST" and path == "/api/simulate":
                        try:
                            req = json.loads(body.decode("utf-8") or "{}")
                            if not isinstance(req, dict):
                                raise ValueError("JSON body must be an object")
                            reply_to_raw = req.get("reply_to_id")
                            sim_kwargs: dict[str, Any] = {
                                "chat_id": int(req.get("chat_id", 1001)),
                                "user_id": int(req.get("user_id", 1001)),
                                "chat_type": str(req.get("chat_type", "private")),
                                "is_outgoing": bool(req.get("is_outgoing", False)),
                                "text": str(req.get("text", "")),
                                "callback_data": req.get("callback_data"),
                                "message_id": int(req.get("message_id", 1)),
                                "reply_to_id": int(reply_to_raw) if reply_to_raw is not None else None,
                            }
                        except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
                            status = "400 Bad Request"
                            resp_body = json.dumps({"error": f"Invalid simulation payload: {exc}"}).encode("utf-8")
                        else:
                            outputs = await self.simulate(**sim_kwargs)
                            resp_body = json.dumps({"outputs": outputs}, ensure_ascii=False, default=str).encode("utf-8")
                    else:
                        status = "404 Not Found"
                        resp_body = json.dumps({"error": "Not found"}).encode("utf-8")

            hdr = (
                f"HTTP/1.1 {status}\r\n"
                f"Content-Type: {ctype}\r\n"
                f"Content-Length: {len(resp_body)}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode("ascii")
            try:
                writer.write(hdr + resp_body)
                await writer.drain()
            except (ConnectionResetError, BrokenPipeError, OSError):
                pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
