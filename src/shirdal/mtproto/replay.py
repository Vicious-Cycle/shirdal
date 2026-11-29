"""Deterministic Record & Replay harness for offline MTProto/Dispatcher CI testing."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from shirdal.core.events import ChatAction, ChatRef, MessageEvent, UpdateEvent
from shirdal.mtproto.distributed import deserialize_update_event, serialize_update_event


class SessionRecorder:
    """Records UpdateEvents and expected outbound actions into a JSONL tape file."""

    def __init__(self, tape_path: str | Path) -> None:
        self.tape_path = Path(tape_path)
        self._records: list[dict[str, Any]] = []

    def record_update(self, event: UpdateEvent) -> None:
        self._records.append({"kind": "update", "payload": json.loads(serialize_update_event(event))})

    def record_call(self, method: str, **params: Any) -> None:
        self._records.append({"kind": "call", "method": method, "params": params})

    def save(self) -> Path:
        self.tape_path.parent.mkdir(parents=True, exist_ok=True)
        with self.tape_path.open("w", encoding="utf-8") as fh:
            for rec in self._records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return self.tape_path


class ReplayAdapter:
    """Replays recorded UpdateEvents and verifies outbound adapter calls offline."""

    def __init__(self, tape_path: str | Path) -> None:
        self.tape_path = Path(tape_path)
        self.is_connected = False
        self._updates: list[UpdateEvent] = []
        self._expected_calls: list[dict[str, Any]] = []
        self.actual_calls: list[dict[str, Any]] = []

        for line in self.tape_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec["kind"] == "update":
                self._updates.append(deserialize_update_event(json.dumps(rec["payload"])))
            elif rec["kind"] == "call":
                self._expected_calls.append({"method": rec["method"], "params": rec.get("params", {})})

    async def connect(self) -> None:
        self.is_connected = True

    async def disconnect(self) -> None:
        self.is_connected = False

    async def listen(self) -> AsyncIterator[UpdateEvent]:
        for ev in self._updates:
            yield ev

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        reply_to: int | None = None,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        self.actual_calls.append({"method": "send_message", "params": {"chat_id": chat_id, "text": text}})
        return MessageEvent(id=len(self.actual_calls), chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def edit_message(
        self,
        chat_id: int | str,
        message_id: int,
        text: str,
        *,
        parse_mode: str | None = "html",
        **kwargs: Any,
    ) -> MessageEvent:
        self.actual_calls.append(
            {"method": "edit_message", "params": {"chat_id": chat_id, "message_id": message_id, "text": text}}
        )
        return MessageEvent(id=message_id, chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def delete_messages(self, chat_id: int | str, message_ids: list[int], *, revoke: bool = True) -> int:
        self.actual_calls.append({"method": "delete_messages", "params": {"chat_id": chat_id, "message_ids": message_ids}})
        return len(message_ids)

    async def send_chat_action(self, chat_id: int | str, action: ChatAction | str) -> None:
        self.actual_calls.append({"method": "send_chat_action", "params": {"chat_id": chat_id, "action": str(action)}})

    def assert_calls_match(self) -> None:
        if self.actual_calls != self._expected_calls:
            raise AssertionError(
                f"Replay call mismatch.\nExpected: {self._expected_calls}\nActual:   {self.actual_calls}"
            )
