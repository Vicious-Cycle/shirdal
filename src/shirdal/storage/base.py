from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from typing import Any

from shirdal.engine.fsm import FSMKey


class _BoundedDict(OrderedDict[Any, Any]):
    """LRU-ordered bounded dictionary for L1 storage caches."""

    def __init__(self, max_size: int = 10_000) -> None:
        super().__init__()
        self._max_size = max(1, int(max_size))

    def __getitem__(self, key: Any) -> Any:
        value = super().__getitem__(key)
        self.move_to_end(key)
        return value

    def get(self, key: Any, default: Any = None) -> Any:
        if key in self:
            self.move_to_end(key)
            return super().__getitem__(key)
        return default

    def __setitem__(self, key: Any, value: Any) -> None:
        if key in self:
            self.move_to_end(key)
        super().__setitem__(key, value)
        while len(self) > self._max_size:
            self.popitem(last=False)


def normalize_fsm_key(key: FSMKey) -> tuple[int, int, int]:
    """Normalize `(chat_id, user_id)` and `(chat_id, user_id, topic_id)` to a 3-tuple."""
    return (int(key[0]), int(key[1]), int(key[2]) if len(key) > 2 else 0)


@dataclass(slots=True)
class CachedChat:
    chat_id: int
    chat_type: str = "private"
    title: str | None = None
    username: str | None = None
    extra: dict[str, Any] | None = None
    expires_at: float | None = None

    @property
    def id(self) -> int:
        return self.chat_id
