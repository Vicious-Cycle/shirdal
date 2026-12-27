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


class HydrogramAdapter:
    """MTProto adapter backed by Hydrogram / Pyrogram-compatible client (lazy-imported)."""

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
            from hydrogram import Client  # type: ignore[import-not-found]
        except ImportError:
            try:
                from pyrogram import Client  # type: ignore[import-not-found]
            except ImportError as exc:
                raise AdapterError(
                    "Hydrogram/Pyrogram is not installed. Run: pip install 'shirdal[hydrogram]'"
                ) from exc

        profile = device or DeviceProfile.desktop()
        kwargs: dict[str, Any] = {
            "api_id": api_id,
            "api_hash": api_hash,
            "device_model": profile.device_model,
            "system_version": profile.system_version,
            "app_version": profile.app_version,
            "lang_code": profile.lang_code,
        }
        if session_string is not None:
            kwargs["session_string"] = session_string
        if bot_token is not None:
            kwargs["bot_token"] = bot_token

        self._client = Client(session_name, **kwargs)
        self._queue: asyncio.Queue[UpdateEvent | None] = asyncio.Queue(maxsize=RuntimeProfile.auto().webhook_queue_size)
        self._connected = False

        @self._client.on_message()
        async def _on_message(_: Any, msg: Any) -> None:
            await self._queue.put(
                UpdateEvent(
                    type=EventType.NEW_MESSAGE,
                    message=self._normalize_message(msg),
                    raw=msg,
                )
            )

        @self._client.on_edited_message()
        async def _on_edited_message(_: Any, msg: Any) -> None:
            await self._queue.put(
                UpdateEvent(
                    type=EventType.EDIT_MESSAGE,
                    message=self._normalize_message(msg),
                    raw=msg,
                )
            )

        if hasattr(self._client, "on_callback_query"):
            @self._client.on_callback_query()
            async def _on_callback_query(_: Any, cb: Any) -> None:
                msg_raw = getattr(cb, "message", None)
                from_user = getattr(cb, "from_user", None)
                uid = int(getattr(from_user, "id", 0) or 0)
                cid = int(getattr(getattr(msg_raw, "chat", None), "id", 0) or uid)
                mid = int(getattr(msg_raw, "id", 0) or 0)
                msg = MessageEvent(
                    id=mid,
                    chat=ChatRef(id=cid),
                    sender=UserRef(id=uid, username=getattr(from_user, "username", None), first_name=getattr(from_user, "first_name", None)) if uid else None,
                    callback_id=str(getattr(cb, "id", "")),
                    callback_data=getattr(cb, "data", None),
                    raw=cb,
                )
                await self._queue.put(UpdateEvent(type=EventType.CALLBACK_QUERY, message=msg, raw=cb))

        if hasattr(self._client, "on_inline_query"):
            @self._client.on_inline_query()
            async def _on_inline_query(_: Any, iq: Any) -> None:
                from_user = getattr(iq, "from_user", None)
                uid = int(getattr(from_user, "id", 0) or 0)
                msg = MessageEvent(
                    id=0,
                    chat=ChatRef(id=uid, type="private"),
                    sender=UserRef(id=uid, username=getattr(from_user, "username", None), first_name=getattr(from_user, "first_name", None)) if uid else None,
                    inline_query_id=str(getattr(iq, "id", "")),
                    inline_query=str(getattr(iq, "query", "") or ""),
                    raw=iq,
                )
                await self._queue.put(UpdateEvent(type=EventType.INLINE_QUERY, message=msg, raw=iq))

    @property
    def is_connected(self) -> bool:
        return self._connected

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
        await self._client.stop()

    def _map_error(self, exc: Exception) -> AdapterError:
        if "FloodWait" in exc.__class__.__name__:
            return FloodWaitError(getattr(exc, "value", getattr(exc, "seconds", 1)))
        return AdapterError(str(exc))

    async def invoke(self, method: str, **params: Any) -> Any:
        raise AdapterError(f"Direct raw invoke '{method}' requires TL raw object.")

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
            from hydrogram.types import (  # type: ignore[import-not-found]
                ForceReply,
                InlineKeyboardButton,
                InlineKeyboardMarkup,
                KeyboardButton,
                ReplyKeyboardMarkup,
                ReplyKeyboardRemove,
            )
        except ImportError:
            try:
                from pyrogram.types import (  # type: ignore[import-not-found]
                    ForceReply,
                    InlineKeyboardButton,
                    InlineKeyboardMarkup,
                    KeyboardButton,
                    ReplyKeyboardMarkup,
                    ReplyKeyboardRemove,
                )
            except ImportError:
                return reply_markup
        if reply_markup.get("remove_keyboard"):
            return ReplyKeyboardRemove(selective=bool(reply_markup.get("selective")))
        if reply_markup.get("force_reply"):
            return ForceReply(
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
                    kw_b: dict[str, Any] = {}
                    for k in ("url", "callback_data", "switch_inline_query", "switch_inline_query_current_chat"):
                        if k in btn and btn[k] is not None:
                            kw_b[k] = btn[k]
                    btns.append(InlineKeyboardButton(str(btn.get("text", "")), **kw_b))
                if btns:
                    rows.append(btns)
            return InlineKeyboardMarkup(rows) if rows else None
        if "keyboard" in reply_markup:
            rows = []
            for row in reply_markup.get("keyboard") or []:
                btns = []
                for btn in row:
                    if isinstance(btn, str):
                        btns.append(KeyboardButton(btn))
                    elif isinstance(btn, dict):
                        btns.append(
                            KeyboardButton(
                                str(btn.get("text", "")),
                                request_contact=bool(btn.get("request_contact")),
                                request_location=bool(btn.get("request_location")),
                            )
                        )
                if btns:
                    rows.append(btns)
            return ReplyKeyboardMarkup(
                rows,
                resize_keyboard=bool(reply_markup.get("resize_keyboard")),
                one_time_keyboard=bool(reply_markup.get("one_time_keyboard")),
                selective=bool(reply_markup.get("selective")),
                placeholder=reply_markup.get("input_field_placeholder"),
            ) if rows else None
        return reply_markup

    @staticmethod
    def _map_parse_mode(parse_mode: str | None) -> Any:
        if not parse_mode:
            return None
        pm = parse_mode.lower()
        try:
            from hydrogram.enums import ParseMode  # type: ignore[import-not-found]
        except ImportError:
            try:
                from pyrogram.enums import ParseMode  # type: ignore[import-not-found]
            except ImportError:
                return parse_mode
        if pm == "html":
            return ParseMode.HTML
        if pm in ("markdown", "markdownv2", "md"):
            return ParseMode.MARKDOWN
        return ParseMode.DISABLED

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
                "reply_to_message_id": reply_to,
                "disable_web_page_preview": disable_preview,
                "disable_notification": silent,
                **kwargs,
            }
            pm = self._map_parse_mode(parse_mode)
            if pm is not None:
                kw["parse_mode"] = pm
            if reply_markup is not None:
                kw["reply_markup"] = self._convert_reply_markup(reply_markup)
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
                "disable_web_page_preview": disable_preview,
                **kwargs,
            }
            pm = self._map_parse_mode(parse_mode)
            if pm is not None:
                kw["parse_mode"] = pm
            if reply_markup is not None:
                kw["reply_markup"] = self._convert_reply_markup(reply_markup)
            edited = await self._client.edit_message_text(chat_id, message_id, text, **kw)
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
            kw: dict[str, Any] = {"show_alert": show_alert}
            if text is not None:
                kw["text"] = text
            if url is not None:
                kw["url"] = url
            if cache_time is not None:
                kw["cache_time"] = int(cache_time)
            return bool(await self._client.answer_callback_query(callback_id, **kw))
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
            kw: dict[str, Any] = {
                "cache_time": int(cache_time),
                "is_personal": bool(is_personal),
            }
            if next_offset is not None:
                kw["next_offset"] = next_offset
            return bool(await self._client.answer_inline_query(inline_query_id, results, **kw))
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
            return int(res) if isinstance(res, int) else len(message_ids)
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
            kw: dict[str, Any] = {
                "caption": caption,
                "reply_to_message_id": reply_to,
                "progress": progress,
                **kwargs,
            }
            pm = self._map_parse_mode(parse_mode)
            if pm is not None:
                kw["parse_mode"] = pm
            mtype = (media_type or "").lower()
            if not mtype and isinstance(media, (str, Path)):
                ext = Path(str(media)).suffix.lower()
                if ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
                    mtype = "photo"
                elif ext in (".mp4", ".mov", ".mkv", ".webm"):
                    mtype = "video"
                elif ext in (".mp3", ".flac", ".wav", ".m4a"):
                    mtype = "audio"
                elif ext in (".ogg", ".oga", ".opus"):
                    mtype = "voice"
            if mtype == "photo":
                sent = await self._client.send_photo(chat_id, media, **kw)
            elif mtype == "video":
                if duration is not None:
                    kw["duration"] = duration
                if width is not None:
                    kw["width"] = width
                if height is not None:
                    kw["height"] = height
                if supports_streaming is not None:
                    kw["supports_streaming"] = supports_streaming
                if thumbnail is not None:
                    kw["thumb"] = thumbnail
                sent = await self._client.send_video(chat_id, media, **kw)
            elif mtype == "audio":
                if duration is not None:
                    kw["duration"] = duration
                if title is not None:
                    kw["title"] = title
                if performer is not None:
                    kw["performer"] = performer
                if thumbnail is not None:
                    kw["thumb"] = thumbnail
                sent = await self._client.send_audio(chat_id, media, **kw)
            elif mtype == "voice":
                if duration is not None:
                    kw["duration"] = duration
                sent = await self._client.send_voice(chat_id, media, **kw)
            else:
                if thumbnail is not None:
                    kw["thumb"] = thumbnail
                sent = await self._client.send_document(chat_id, media, **kw)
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
            try:
                from hydrogram.types import (  # type: ignore[import-not-found]
                    InputMediaDocument,
                    InputMediaPhoto,
                    InputMediaVideo,
                )
            except ImportError:
                from pyrogram.types import (  # type: ignore[import-not-found]
                    InputMediaDocument,
                    InputMediaPhoto,
                    InputMediaVideo,
                )

            pm = self._map_parse_mode(parse_mode)
            group = []
            for idx, item in enumerate(media_items):
                item_kw: dict[str, Any] = {
                    "caption": caption if idx == 0 else "",
                    **({"parse_mode": pm} if pm is not None and idx == 0 else {}),
                }
                media_cls = InputMediaDocument
                if isinstance(item, (str, Path)):
                    ext = Path(str(item)).suffix.lower()
                    if ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
                        media_cls = InputMediaPhoto
                    elif ext in (".mp4", ".mov", ".mkv", ".webm"):
                        media_cls = InputMediaVideo
                group.append(media_cls(item, **item_kw))
            sent_list = await self._client.send_media_group(
                chat_id, group, reply_to_message_id=reply_to
            )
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
        del kwargs
        if thumbnail:
            raise AdapterError("Thumbnail download is not supported by HydrogramAdapter")
        try:
            target = message.raw if message.raw is not None else message.id
            if destination is not None:
                out = await self._client.download_media(
                    target, file_name=str(destination), progress=progress
                )
                if out is None:
                    raise AdapterError("Message has no downloadable media")
                return Path(out)
            buf = await self._client.download_media(
                target, in_memory=True, progress=progress
            )
            if buf is None:
                raise AdapterError("Message has no downloadable media")
            return buf.getvalue() if hasattr(buf, "getvalue") else bytes(buf)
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
            await self._client.send_reaction(chat_id, message_id, emoji=emoji or "")
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def send_chat_action(
        self,
        chat_id: int | str,
        action: ChatAction | str,
    ) -> None:
        try:
            await self._client.send_chat_action(chat_id, str(action))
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
            await self._client.pin_chat_message(
                chat_id, message_id, disable_notification=silent
            )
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
            kwargs: dict[str, Any] = {}
            if until_date is not None:
                from datetime import datetime, timezone

                kwargs["until_date"] = datetime.fromtimestamp(until_date, tz=timezone.utc)
            await self._client.ban_chat_member(chat_id, user_id, **kwargs)
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def unban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        try:
            await self._client.unban_chat_member(chat_id, user_id)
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
            try:
                from hydrogram.types import ChatPermissions  # type: ignore[import-not-found]
            except ImportError:
                from pyrogram.types import ChatPermissions  # type: ignore[import-not-found,no-redef]

            kwargs: dict[str, Any] = {}
            if until_date is not None:
                from datetime import datetime, timezone

                kwargs["until_date"] = datetime.fromtimestamp(until_date, tz=timezone.utc)
            await self._client.restrict_chat_member(
                chat_id, user_id, ChatPermissions(), **kwargs
            )
        except Exception as exc:
            raise self._map_error(exc) from exc

    async def kick_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        await self.ban_user(chat_id, user_id)
        await self.unban_user(chat_id, user_id)

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        try:
            chat = await self._client.get_chat(chat_id)
            return ChatRef(
                id=chat.id,
                type=str(getattr(chat, "type", "private")),
                title=getattr(chat, "title", None) or getattr(chat, "first_name", None),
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

        chat_id = msg.chat.id if getattr(msg, "chat", None) else 0
        from_user = getattr(msg, "from_user", None)
        sender_id = from_user.id if from_user else 0
        return MessageEvent(
            id=msg.id,
            chat=ChatRef(id=chat_id),
            sender=UserRef(id=sender_id, is_self=bool(getattr(msg, "outgoing", False))),
            text=msg.text or msg.caption or "",
            media=media_ref,
            reply_to_id=getattr(msg, "reply_to_message_id", None),
            is_outgoing=bool(getattr(msg, "outgoing", False)),
            raw=msg,
        )
