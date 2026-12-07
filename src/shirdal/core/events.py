from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any


class EventType(StrEnum):
    NEW_MESSAGE = "new_message"
    EDIT_MESSAGE = "edit_message"
    DELETE_MESSAGE = "delete_message"
    CALLBACK_QUERY = "callback_query"
    INLINE_QUERY = "inline_query"
    PRE_CHECKOUT_QUERY = "pre_checkout_query"
    SHIPPING_QUERY = "shipping_query"
    CHAT_JOIN_REQUEST = "chat_join_request"
    MESSAGE_REACTION = "message_reaction"
    CHAT_MEMBER = "chat_member"
    RAW = "raw"


class ChatAction(StrEnum):
    TYPING = "typing"
    UPLOAD_PHOTO = "upload_photo"
    UPLOAD_VIDEO = "upload_video"
    UPLOAD_DOCUMENT = "upload_document"
    RECORD_VOICE = "record_voice"
    CANCEL = "cancel"


@dataclass(slots=True, frozen=True)
class MediaRef:
    media_type: str  # photo | video | document | voice | sticker | audio
    file_id: str | None = None
    mime_type: str | None = None
    file_name: str | None = None
    file_size: int | None = None


@dataclass(slots=True, frozen=True)
class UserRef:
    id: int
    username: str | None = None
    first_name: str | None = None
    is_self: bool = False


@dataclass(slots=True, frozen=True)
class ChatRef:
    id: int
    type: str = "private"  # private | group | supergroup | channel
    title: str | None = None


@dataclass(slots=True)
class MessageEvent:
    id: int
    chat: ChatRef
    sender: UserRef | None
    text: str = ""
    media: MediaRef | None = None
    reply_to_id: int | None = None
    reply_to_sender_id: int | None = None
    message_thread_id: int | None = None
    deleted_ids: list[int] | None = None
    is_outgoing: bool = False
    date: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    callback_id: str | None = None
    callback_data: str | None = None
    inline_query_id: str | None = None
    inline_query: str | None = None
    inline_message_id: str | None = None
    raw: Any = None


@dataclass(slots=True)
class UpdateEvent:
    type: EventType
    message: MessageEvent | None = None
    raw: Any = None
    is_historical: bool = False
