from __future__ import annotations

import asyncio
from collections.abc import Sequence
from pathlib import Path
from typing import Any, AsyncIterator

from shirdal.core.runtime import RuntimeProfile
from shirdal.core.adapter import FloodWaitError
from shirdal.core.events import (
    ChatAction,
    ChatRef,
    EventType,
    MediaRef,
    MessageEvent,
    UpdateEvent,
    UserRef,
)


class MockAdapter:
    """In-memory adapter for local testing without Telegram credentials."""

    def __init__(self) -> None:
        self._connected = False
        self._queue: asyncio.Queue[UpdateEvent | None] = asyncio.Queue(maxsize=RuntimeProfile.auto().webhook_queue_size)
        self._next_msg_id = 100
        self._queued_flood_waits: list[float] = []
        self.sent_messages: list[MessageEvent] = []
        self.edited_messages: list[MessageEvent] = []
        self.deleted_ids: list[tuple[int | str, list[int]]] = []
        self.sent_media: list[tuple[int | str, str | Path | bytes, str | None]] = []
        self.sent_albums: list[tuple[int | str, list[str | Path | bytes], str | None]] = []
        self.reactions: list[tuple[int | str, int, str | None]] = []
        self.chat_actions: list[tuple[int | str, str]] = []
        self.pinned_messages: list[tuple[int | str, int, bool]] = []
        self.banned_users: list[tuple[int | str, int | str, int | None]] = []
        self.unbanned_users: list[tuple[int | str, int | str]] = []
        self.muted_users: list[tuple[int | str, int | str, int | None]] = []
        self.kicked_users: list[tuple[int | str, int | str]] = []
        self.get_chat_calls: int = 0
        self.chats: dict[int | str, ChatRef] = {}
        self.invoked_methods: list[tuple[str, dict[str, Any]]] = []
        self.sent_polls: list[dict[str, Any]] = []
        self.sent_ephemeral: list[dict[str, Any]] = []
        self.sent_rich: list[dict[str, Any]] = []
        self.answered_callbacks: list[dict[str, Any]] = []
        self.answered_inline: list[dict[str, Any]] = []
        self._mock_media_bytes: bytes = b"SHIRDAL_MOCK_MEDIA"

    def queue_flood_wait(self, seconds: float) -> None:
        self._queued_flood_waits.append(seconds)

    def _maybe_raise_flood(self) -> None:
        if self._queued_flood_waits:
            raise FloodWaitError(self._queued_flood_waits.pop(0))

    @staticmethod
    def _coerce_chat_id(chat_id: int | str) -> int:
        if isinstance(chat_id, int):
            return chat_id
        try:
            return int(str(chat_id).strip())
        except ValueError:
            return 0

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

    async def push_incoming(
        self,
        text: str,
        *,
        chat_id: int = 1,
        sender_id: int = 1,
        is_outgoing: bool = True,
        media: MediaRef | None = None,
        event_type: EventType = EventType.NEW_MESSAGE,
    ) -> UpdateEvent:
        self._next_msg_id += 1
        msg = MessageEvent(
            id=self._next_msg_id,
            chat=ChatRef(id=chat_id, type="private"),
            sender=UserRef(id=sender_id, is_self=is_outgoing),
            text=text,
            media=media,
            is_outgoing=is_outgoing,
        )
        event = UpdateEvent(type=event_type, message=msg)
        await self._queue.put(event)
        return event

    async def invoke(self, method: str, **params: Any) -> Any:
        self._maybe_raise_flood()
        self.invoked_methods.append((method, params))
        return {"ok": True, "method": method, "params": params}

    async def listen(self) -> AsyncIterator[UpdateEvent]:
        while self._connected:
            event = await self._queue.get()
            if event is None:
                break
            yield event

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        reply_markup: Any = None,
        **kwargs: Any,
    ) -> MessageEvent:
        self._maybe_raise_flood()
        self._next_msg_id += 1
        raw_data = {"reply_markup": reply_markup, **kwargs} if (reply_markup is not None or kwargs) else None
        msg = MessageEvent(
            id=self._next_msg_id,
            chat=ChatRef(id=self._coerce_chat_id(chat_id)),
            sender=UserRef(id=0, is_self=True),
            text=text,
            reply_to_id=reply_to,
            is_outgoing=True,
            raw=raw_data,
        )
        self.sent_messages.append(msg)
        return msg

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        reply_markup: Any = None,
        **kwargs: Any,
    ) -> MessageEvent:
        self._maybe_raise_flood()
        raw_data = {"reply_markup": reply_markup, **kwargs} if (reply_markup is not None or kwargs) else None
        msg = MessageEvent(
            id=message_id,
            chat=ChatRef(id=self._coerce_chat_id(chat_id)),
            sender=UserRef(id=0, is_self=True),
            text=text,
            is_outgoing=True,
            raw=raw_data,
        )
        self.edited_messages.append(msg)
        return msg

    async def delete_messages(
        self,
        chat_id: int | str,
        message_ids: list[int],
        *,
        revoke: bool = True,
    ) -> int:
        self._maybe_raise_flood()
        self.deleted_ids.append((chat_id, list(message_ids)))
        return len(message_ids)

    async def send_media(
        self,
        chat_id: int | str,
        media: str | Path | bytes,
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        progress: Any = None,
        **kwargs: Any,
    ) -> MessageEvent:
        del kwargs
        self._maybe_raise_flood()
        if progress is not None:
            await progress(len(self._mock_media_bytes), len(self._mock_media_bytes))
        self._next_msg_id += 1
        self.sent_media.append((chat_id, media, caption))
        msg = MessageEvent(
            id=self._next_msg_id,
            chat=ChatRef(id=self._coerce_chat_id(chat_id)),
            sender=UserRef(id=0, is_self=True),
            text=caption or "",
            media=MediaRef(media_type="document"),
            reply_to_id=reply_to,
            is_outgoing=True,
        )
        self.sent_messages.append(msg)
        return msg

    async def send_album(
        self,
        chat_id: int | str,
        media_items: Sequence[str | Path | bytes],
        *,
        caption: str | None = None,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
    ) -> list[MessageEvent]:
        self._maybe_raise_flood()
        items = list(media_items)
        self.sent_albums.append((chat_id, items, caption))
        out: list[MessageEvent] = []
        for idx, _ in enumerate(items):
            self._next_msg_id += 1
            msg = MessageEvent(
                id=self._next_msg_id,
                chat=ChatRef(id=self._coerce_chat_id(chat_id)),
                sender=UserRef(id=0, is_self=True),
                text=(caption or "") if idx == 0 else "",
                media=MediaRef(media_type="document"),
                reply_to_id=reply_to,
                is_outgoing=True,
            )
            self.sent_messages.append(msg)
            out.append(msg)
        return out

    async def download_media(
        self,
        message: MessageEvent,
        *,
        destination: str | Path | None = None,
        progress: Any = None,
        **kwargs: Any,
    ) -> Path | bytes:
        del kwargs
        self._maybe_raise_flood()
        if progress is not None:
            await progress(len(self._mock_media_bytes), len(self._mock_media_bytes))
        if destination is not None:
            dest = Path(destination)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(self._mock_media_bytes)
            return dest
        return self._mock_media_bytes

    async def send_reaction(
        self,
        chat_id: int | str,
        message_id: int,
        emoji: str | None,
    ) -> None:
        self._maybe_raise_flood()
        self.reactions.append((chat_id, message_id, emoji))

    async def send_chat_action(
        self,
        chat_id: int | str,
        action: ChatAction | str,
    ) -> None:
        self._maybe_raise_flood()
        self.chat_actions.append((chat_id, str(action)))

    async def pin_message(
        self,
        chat_id: int | str,
        message_id: int,
        *,
        silent: bool = True,
    ) -> None:
        self._maybe_raise_flood()
        self.pinned_messages.append((chat_id, message_id, silent))

    async def ban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        self._maybe_raise_flood()
        self.banned_users.append((chat_id, user_id, until_date))

    async def unban_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        self._maybe_raise_flood()
        self.unbanned_users.append((chat_id, user_id))

    async def mute_user(
        self,
        chat_id: int | str,
        user_id: int | str,
        *,
        until_date: int | None = None,
    ) -> None:
        self._maybe_raise_flood()
        self.muted_users.append((chat_id, user_id, until_date))

    async def kick_user(
        self,
        chat_id: int | str,
        user_id: int | str,
    ) -> None:
        self._maybe_raise_flood()
        self.kicked_users.append((chat_id, user_id))

    async def get_chat(self, chat_id: int | str) -> ChatRef:
        self._maybe_raise_flood()
        self.get_chat_calls += 1
        if chat_id in self.chats:
            return self.chats[chat_id]
        cid = self._coerce_chat_id(chat_id)
        return ChatRef(id=cid, type="supergroup", title=f"Chat {chat_id}")

    async def send_poll(
        self,
        chat_id: int | str,
        question: str,
        options: Sequence[str],
        **kwargs: Any,
    ) -> MessageEvent:
        self._maybe_raise_flood()
        self._next_msg_id += 1
        self.sent_polls.append({"chat_id": chat_id, "question": question, "options": list(options), **kwargs})
        msg = MessageEvent(
            id=self._next_msg_id,
            chat=ChatRef(id=self._coerce_chat_id(chat_id)),
            sender=UserRef(id=0, is_self=True),
            text=question,
            is_outgoing=True,
        )
        self.sent_messages.append(msg)
        return msg

    async def send_ephemeral_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        ttl: float | None = None,
        **kwargs: Any,
    ) -> MessageEvent:
        self._maybe_raise_flood()
        self._next_msg_id += 1
        self.sent_ephemeral.append({"chat_id": chat_id, "text": text, "ttl": ttl, **kwargs})
        msg = MessageEvent(
            id=self._next_msg_id,
            chat=ChatRef(id=self._coerce_chat_id(chat_id)),
            sender=UserRef(id=0, is_self=True),
            text=text,
            is_outgoing=True,
        )
        self.sent_messages.append(msg)
        return msg

    async def edit_ephemeral_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        **kwargs: Any,
    ) -> MessageEvent:
        return await self.edit_message(chat_id, message_id, text, **kwargs)

    async def delete_ephemeral_message(self, chat_id: int | str, message_id: int) -> bool:
        self._maybe_raise_flood()
        self.deleted_ids.append((chat_id, [message_id]))
        return True

    async def send_rich_message(
        self,
        chat_id: int | str,
        rich_msg: Any,
        **kwargs: Any,
    ) -> MessageEvent:
        self._maybe_raise_flood()
        self._next_msg_id += 1
        text_val = getattr(rich_msg, "text", None) or str(rich_msg)
        self.sent_rich.append({"chat_id": chat_id, "rich": rich_msg, **kwargs})
        msg = MessageEvent(
            id=self._next_msg_id,
            chat=ChatRef(id=self._coerce_chat_id(chat_id)),
            sender=UserRef(id=0, is_self=True),
            text=text_val,
            is_outgoing=True,
        )
        self.sent_messages.append(msg)
        return msg

    async def send_rich_message_draft(
        self,
        chat_id: int | str,
        draft_id: int,
        rich_msg: Any = None,
        **kwargs: Any,
    ) -> bool:
        self._maybe_raise_flood()
        self.sent_rich.append({"chat_id": chat_id, "draft_id": draft_id, "rich": rich_msg, **kwargs})
        return True

    async def answer_callback(
        self,
        callback_id: str,
        text: str | None = None,
        *,
        show_alert: bool = False,
        **kwargs: Any,
    ) -> bool:
        self._maybe_raise_flood()
        self.answered_callbacks.append({"callback_id": callback_id, "text": text, "show_alert": show_alert, **kwargs})
        return True

    async def answer_inline_query(
        self,
        inline_query_id: str,
        results: Sequence[Any],
        **kwargs: Any,
    ) -> bool:
        self._maybe_raise_flood()
        self.answered_inline.append({"inline_query_id": inline_query_id, "results": list(results), **kwargs})
        return True
