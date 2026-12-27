from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any, AsyncIterator

from shirdal.core.runtime import RuntimeProfile
from shirdal.core.adapter import AdapterError, DeviceProfile, FloodWaitError
from shirdal.core.events import (
    ChatAction,
    ChatRef,
    EventType,
    MediaRef,
    MessageEvent,
    UpdateEvent,
    UserRef,
)


class TelethonAdapter:
    """MTProto adapter backed by Telethon (lazy-imported) with clean DeviceProfile."""

    def __init__(
        self,
        session_name: str,
        api_id: int,
        api_hash: str,
        *,
        device: DeviceProfile | None = None,
        session_string: str | None = None,
        bot_token: str | None = None,
    ) -> None:
        try:
            from telethon import TelegramClient, events  # type: ignore[import-not-found]
            from telethon.sessions import StringSession  # type: ignore[import-not-found]
        except ImportError as exc:
            raise AdapterError(
                "Telethon is not installed. Run: pip install 'shirdal[telethon]'"
            ) from exc

        profile = device or DeviceProfile.desktop()
        session: Any = (
            StringSession(session_string) if session_string is not None else session_name
        )

        self._events = events
        self._bot_token = bot_token
        self._client = TelegramClient(
            session,
            api_id,
            api_hash,
            device_model=profile.device_model,
            system_version=profile.system_version,
            app_version=profile.app_version,
            lang_code=profile.lang_code,
            system_lang_code=profile.system_lang_code,
        )
        self._queue: asyncio.Queue[UpdateEvent | None] = asyncio.Queue(maxsize=RuntimeProfile.auto().webhook_queue_size)
        self._connected = False

        @self._client.on(events.NewMessage())
        async def _on_new_message(event: Any) -> None:
            await self._queue.put(
                UpdateEvent(
                    type=EventType.NEW_MESSAGE,
                    message=self._normalize_message(event.message),
                    raw=event,
                )
            )

        @self._client.on(events.MessageEdited())
        async def _on_edit_message(event: Any) -> None:
            await self._queue.put(
                UpdateEvent(
                    type=EventType.EDIT_MESSAGE,
                    message=self._normalize_message(event.message),
                    raw=event,
                )
            )

        @self._client.on(events.MessageDeleted())
        async def _on_delete_message(event: Any) -> None:
            await self._queue.put(
                UpdateEvent(
                    type=EventType.DELETE_MESSAGE,
                    message=None,
                    raw=event,
                )
            )

        if hasattr(events, "CallbackQuery"):
            @self._client.on(events.CallbackQuery())
            async def _on_callback_query(event: Any) -> None:
                raw_data = getattr(event, "data", None)
                cb_data = raw_data.decode("utf-8", errors="replace") if isinstance(raw_data, (bytes, bytearray)) else (str(raw_data) if raw_data is not None else None)
                cid = int(getattr(event, "chat_id", 0) or 0)
                uid = int(getattr(event, "sender_id", 0) or 0)
                mid = int(getattr(event, "message_id", 0) or 0)
                msg = MessageEvent(
                    id=mid,
                    chat=ChatRef(id=cid or uid),
                    sender=UserRef(id=uid) if uid else None,
                    callback_id=str(getattr(event, "id", "")),
                    callback_data=cb_data,
                    raw=event,
                )
                await self._queue.put(UpdateEvent(type=EventType.CALLBACK_QUERY, message=msg, raw=event))

        if hasattr(events, "InlineQuery"):
            @self._client.on(events.InlineQuery())
            async def _on_inline_query(event: Any) -> None:
                uid = int(getattr(event, "sender_id", 0) or 0)
                msg = MessageEvent(
                    id=0,
                    chat=ChatRef(id=uid, type="private"),
                    sender=UserRef(id=uid) if uid else None,
                    inline_query_id=str(getattr(event, "id", "")),
                    inline_query=str(getattr(event, "text", "") or ""),
                    raw=event,
                )
                await self._queue.put(UpdateEvent(type=EventType.INLINE_QUERY, message=msg, raw=event))

    @property
    def is_connected(self) -> bool:
        return self._connected and self._client.is_connected()

    async def connect(self) -> None:
        pending: list[UpdateEvent] = []
        while True:
            try:
                item = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            if item is not None:
                pending.append(item)
        for item in pending:
            try:
                self._queue.put_nowait(item)
            except asyncio.QueueFull:
                break
        if self._bot_token is not None:
            await self._client.start(bot_token=self._bot_token)
        else:
            await self._client.start()
        self._connected = True

    async def disconnect(self) -> None:
        self._connected = False
        try:
            self._queue.put_nowait(None)
        except asyncio.QueueFull:
            try:
                self._queue.get_nowait()
            except asyncio.QueueEmpty:
                pass
            try:
                self._queue.put_nowait(None)
            except asyncio.QueueFull:
                pass
        await self._client.disconnect()

    def _map_error(self, exc: Exception) -> AdapterError:
        if exc.__class__.__name__ == "FloodWaitError":
            return FloodWaitError(getattr(exc, "seconds", 1))
        return AdapterError(str(exc))

    async def invoke(self, method: str, **params: Any) -> Any:
        try:
            from telethon.tl import functions  # type: ignore[import-not-found]

            obj: Any = functions
            for part in method.split("."):
                obj = getattr(obj, part, None)
                if obj is None:
                    raise AdapterError(f"Unknown Telethon TL function: {method}")
            return await self._client(obj(**params))
        except AdapterError:
            raise
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def listen(self) -> AsyncIterator[UpdateEvent]:
        while self._connected:
            event = await self._queue.get()
            if event is None:
                break
            yield event

    @staticmethod
    def _convert_reply_markup(reply_markup: Any) -> Any:
        if not isinstance(reply_markup, dict):
            return reply_markup
        try:
            from telethon import Button  # type: ignore[import-not-found]
        except ImportError:
            return reply_markup
        if reply_markup.get("remove_keyboard"):
            return Button.clear()
        if reply_markup.get("force_reply"):
            return Button.force_reply(
                single_use=bool(reply_markup.get("one_time_keyboard")),
                selective=bool(reply_markup.get("selective")),
                placeholder=reply_markup.get("input_field_placeholder"),
            )
        if "inline_keyboard" in reply_markup:
            rows = []
            for row in reply_markup.get("inline_keyboard") or []:
                btns = []
                for btn in row:
                    if not isinstance(btn, dict):
                        continue
                    text = str(btn.get("text", ""))
                    if btn.get("url"):
                        btns.append(Button.url(text, str(btn["url"])))
                    elif "callback_data" in btn and btn["callback_data"] is not None:
                        cb = btn["callback_data"]
                        btns.append(Button.inline(text, cb if isinstance(cb, bytes) else str(cb).encode("utf-8")))
                    elif "switch_inline_query_current_chat" in btn:
                        btns.append(Button.switch_inline(text, str(btn["switch_inline_query_current_chat"] or ""), same_peer=True))
                    elif "switch_inline_query" in btn:
                        btns.append(Button.switch_inline(text, str(btn["switch_inline_query"] or ""), same_peer=False))
                    else:
                        btns.append(Button.inline(text, b""))
                if btns:
                    rows.append(btns)
            return rows or None
        if "keyboard" in reply_markup:
            rows = []
            for row in reply_markup.get("keyboard") or []:
                btns = []
                for btn in row:
                    if isinstance(btn, str):
                        btns.append(Button.text(btn, resize=bool(reply_markup.get("resize_keyboard")), single_use=bool(reply_markup.get("one_time_keyboard")), selective=bool(reply_markup.get("selective"))))
                    elif isinstance(btn, dict):
                        text = str(btn.get("text", ""))
                        if btn.get("request_contact"):
                            btns.append(Button.request_phone(text))
                        elif btn.get("request_location"):
                            btns.append(Button.request_location(text))
                        else:
                            btns.append(Button.text(text, resize=bool(reply_markup.get("resize_keyboard")), single_use=bool(reply_markup.get("one_time_keyboard")), selective=bool(reply_markup.get("selective"))))
                if btns:
                    rows.append(btns)
            return rows or None
        return reply_markup

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        disable_preview: bool = False,
        silent: bool = False,
        reply_markup: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        try:
            kw: dict[str, Any] = {
                "reply_to": reply_to,
                "parse_mode": parse_mode,
                "link_preview": not disable_preview,
                "silent": silent,
                **kwargs,
            }
            if reply_markup is not None:
                kw["buttons"] = self._convert_reply_markup(reply_markup)
            sent = await self._client.send_message(chat_id, text, **kw)
            return self._normalize_message(sent)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        disable_preview: bool = False,
        reply_markup: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        try:
            kw: dict[str, Any] = {
                "parse_mode": parse_mode,
                "link_preview": not disable_preview,
                **kwargs,
            }
            if reply_markup is not None:
                kw["buttons"] = self._convert_reply_markup(reply_markup)
            edited = await self._client.edit_message(chat_id, message_id, text, **kw)
            return self._normalize_message(edited)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def answer_callback(
        self,
        callback_id: str,
        text: str | None = None,
        *,
        show_alert: bool = False,
        url: str | None = None,
        cache_time: int | None = None,
    ) -> bool:
        try:
            from telethon.tl import functions  # type: ignore[import-not-found]
            params: dict[str, Any] = {"query_id": int(callback_id), "alert": bool(show_alert)}
            if text is not None:
                params["message"] = text
            if url is not None:
                params["url"] = url
            if cache_time is not None:
                params["cache_time"] = int(cache_time)
            return bool(await self._client(functions.messages.SetBotCallbackAnswerRequest(**params)))
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def answer_inline_query(
        self,
        inline_query_id: str,
        results: list[dict[str, Any]],
        *,
        cache_time: int = 300,
        is_personal: bool = False,
        next_offset: str | None = None,
    ) -> bool:
        try:
            from telethon.tl import functions  # type: ignore[import-not-found]
            params: dict[str, Any] = {
                "query_id": int(inline_query_id),
                "results": results,
                "cache_time": int(cache_time),
                "private": bool(is_personal),
            }
            if next_offset is not None:
                params["next_offset"] = next_offset
            return bool(await self._client(functions.messages.SetInlineBotResultsRequest(**params)))
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def delete_messages(
        self,
        chat_id: int | str,
        message_ids: list[int],
        *,
        revoke: bool = True,
    ) -> int:
        try:
            res = await self._client.delete_messages(chat_id, message_ids, revoke=revoke)
            return len(res) if isinstance(res, list) else len(message_ids)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def send_media(
        self,
        chat_id: int | str,
        media: str | Path | bytes,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        progress: Any = None,
        media_type: str | None = None,
        thumbnail: str | Path | bytes | None = None,
        duration: int | None = None,
        width: int | None = None,
        height: int | None = None,
        supports_streaming: bool | None = None,
        title: str | None = None,
        performer: str | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        try:
            send_kw: dict[str, Any] = {
                "caption": caption,
                "reply_to": reply_to,
                "parse_mode": parse_mode,
                "progress_callback": progress,
                **kwargs,
            }
            if thumbnail is not None:
                send_kw["thumb"] = thumbnail
            if supports_streaming is not None:
                send_kw["supports_streaming"] = supports_streaming

            mtype = (media_type or "").lower()
            if mtype == "document":
                send_kw.setdefault("force_document", True)

            attrs: list[Any] = list(send_kw.pop("attributes", None) or [])
            if mtype == "video" or (not mtype and any(v is not None for v in (width, height))):
                if any(v is not None for v in (duration, width, height, supports_streaming)):
                    try:
                        from telethon.tl import types  # type: ignore[import-not-found]
                        attrs.append(
                            types.DocumentAttributeVideo(
                                duration=duration or 0,
                                w=width or 0,
                                h=height or 0,
                                supports_streaming=bool(supports_streaming),
                            )
                        )
                    except (ImportError, AttributeError):
                        pass
            elif mtype in ("audio", "voice") or (not mtype and any(v is not None for v in (title, performer))):
                if any(v is not None for v in (duration, title, performer)) or mtype == "voice":
                    try:
                        from telethon.tl import types  # type: ignore[import-not-found]
                        attrs.append(
                            types.DocumentAttributeAudio(
                                duration=duration or 0,
                                voice=(mtype == "voice"),
                                title=title,
                                performer=performer,
                            )
                        )
                    except (ImportError, AttributeError):
                        pass
            if attrs:
                send_kw["attributes"] = attrs

            sent = await self._client.send_file(
                chat_id,
                media,
                **send_kw,
            )
            return self._normalize_message(sent)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def send_album(
        self,
        chat_id: int | str,
        media_items: Any,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> list[MessageEvent]:
        try:
            sent_list = await self._client.send_file(
                chat_id,
                list(media_items),
                caption=caption,
                reply_to=reply_to,
                parse_mode=parse_mode,
            )
            if not isinstance(sent_list, list):
                sent_list = [sent_list]
            return [self._normalize_message(m) for m in sent_list]
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def download_media(
        self,
        message: MessageEvent,
        *,
        destination: str | Path | None = None,
        progress: Any = None,
        thumbnail: bool = False,
        **kwargs: Any,
    ) -> Path | bytes:
        try:
            target = message.raw if message.raw is not None else message.id
            dl_kw: dict[str, Any] = {"progress_callback": progress, **kwargs}
            if thumbnail:
                dl_kw["thumb"] = -1
            if destination is not None:
                out = await self._client.download_media(
                    target, file=str(destination), **dl_kw
                )
                if out is None:
                    raise AdapterError("Message has no downloadable media")
                return Path(out)
            buf = await self._client.download_media(
                target, file=bytes, **dl_kw
            )
            if buf is None:
                raise AdapterError("Message has no downloadable media")
            return buf if isinstance(buf, (bytes, bytearray)) else bytes(buf)
        except AdapterError:
            raise
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def send_reaction(
        self,
        chat_id: int | str,
        message_id: int,
        emoji: str | None,
    ) -> None:
        try:
            from telethon.tl import functions, types  # type: ignore[import-not-found]

            reaction = [types.ReactionEmoji(emoticon=emoji)] if emoji else []
            await self._client(
                functions.messages.SendReactionRequest(
                    peer=chat_id, msg_id=message_id, reaction=reaction
                )
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def send_chat_action(
        self,
        chat_id: int | str,
        action: ChatAction | str,
    ) -> None:
        try:
            from telethon.tl import functions, types  # type: ignore[import-not-found]

            action_map: dict[str, Any] = {
                ChatAction.TYPING: types.SendMessageTypingAction(),
                ChatAction.UPLOAD_PHOTO: types.SendMessageUploadPhotoAction(progress=0),
                ChatAction.UPLOAD_VIDEO: types.SendMessageUploadVideoAction(progress=0),
                ChatAction.UPLOAD_DOCUMENT: types.SendMessageUploadDocumentAction(progress=0),
                ChatAction.RECORD_VOICE: types.SendMessageRecordAudioAction(),
                ChatAction.CANCEL: types.SendMessageCancelAction(),
            }
            tl_action = action_map.get(str(action), types.SendMessageTypingAction())
            await self._client(
                functions.messages.SetTypingRequest(peer=chat_id, action=tl_action)
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def pin_message(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        silent: bool = True,
    ) -> None:
        try:
            await self._client.pin_message(chat_id, message_id, notify=not silent)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def ban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        try:
            await self._client.edit_permissions(
                chat_id, user_id, view_messages=False, until_date=until_date
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def unban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        try:
            await self._client.edit_permissions(chat_id, user_id, view_messages=True)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def mute_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        try:
            await self._client.edit_permissions(
                chat_id, user_id, send_messages=False, until_date=until_date
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def kick_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        try:
            await self._client.kick_participant(chat_id, user_id)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        try:
            entity = await self._client.get_entity(chat_id)
            ctype = "channel" if getattr(entity, "broadcast", False) else (
                "supergroup" if getattr(entity, "megagroup", False) else "private"
            )
            return ChatRef(
                id=getattr(entity, "id", 0),
                type=ctype,
                title=getattr(entity, "title", None) or getattr(entity, "first_name", None),
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    @staticmethod
    def _normalize_message(msg: Any) -> MessageEvent:
        media_ref = None
        if getattr(msg, "photo", None) is not None:
            media_ref = MediaRef(media_type="photo")
        elif getattr(msg, "video", None) is not None:
            media_ref = MediaRef(media_type="video")
        elif getattr(msg, "voice", None) is not None:
            media_ref = MediaRef(media_type="voice")
        elif getattr(msg, "sticker", None) is not None:
            media_ref = MediaRef(media_type="sticker")
        elif getattr(msg, "document", None) is not None:
            media_ref = MediaRef(media_type="document")

        return MessageEvent(
            id=msg.id,
            chat=ChatRef(id=msg.chat_id or 0),
            sender=UserRef(id=msg.sender_id or 0, is_self=bool(msg.out)),
            text=msg.raw_text or "",
            media=media_ref,
            reply_to_id=getattr(msg, "reply_to_msg_id", None),
            is_outgoing=bool(msg.out),
            raw=msg,
        )
