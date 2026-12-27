"""Declarative, state-driven reactive Bot UI components for Shirdal."""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import inspect
import json
import os
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

from shirdal.core.botapi_adapter import button, inline_keyboard
from shirdal.core.events import EventType
from shirdal.engine.context import Context
from shirdal.engine.filters import Filter

ActionFn = Callable[..., Any]


@dataclass(slots=True)
class Btn:
    """Declarative reactive button bound to a Python callback."""

    text: str
    on_click: ActionFn | None = None
    style: str | None = None
    icon: str | None = None
    disabled: bool = False


@dataclass(slots=True)
class LinkBtn:
    """Declarative URL button."""

    text: str
    url: str
    style: str | None = None
    icon: str | None = None


@dataclass(slots=True)
class Row:
    """A horizontal row of Btn / LinkBtn items."""

    items: tuple[Btn | LinkBtn, ...]

    def __init__(self, *items: Btn | LinkBtn) -> None:
        self.items = items


@dataclass(slots=True)
class Screen:
    """Rendered output of a LiveView."""

    text: str
    rows: list[Row] = field(default_factory=list)
    parse_mode: str | None = "html"


def Paginator(
    total_items: int,
    page: int,
    *,
    per_page: int = 5,
    on_page: Callable[[int], Any],
    prev_label: str = "◀️ قبلی",
    next_label: str = "بعدی ▶️",
) -> Row:
    """Build a declarative pagination Row with automatic boundary disabling."""
    total_pages = max(1, (int(total_items) + max(1, int(per_page)) - 1) // max(1, int(per_page)))
    cur = max(1, min(int(page), total_pages))
    return Row(
        Btn(prev_label, on_click=lambda _ctx, p=cur - 1: on_page(p), disabled=cur <= 1),
        Btn(f"{cur} / {total_pages}", disabled=True),
        Btn(next_label, on_click=lambda _ctx, p=cur + 1: on_page(p), disabled=cur >= total_pages),
    )


class _UIPrefixFilter(Filter):
    async def check(self, ctx: Context) -> bool:
        data = ctx.callback_data or ""
        return data.startswith("_ui:")


class LiveView:
    """Base class for reactive, state-driven Telegram message views."""

    owner_only: bool = True

    def __init__(self, *, owner_id: int | None = None, owner_only: bool | None = None) -> None:
        self.owner_id = owner_id
        if owner_only is not None:
            self.owner_only = owner_only
        self.view_id: str = ""
        self.chat_id: int | None = None
        self.message_id: int | None = None
        self._manager: LiveViewManager | None = None
        self._actions: dict[str, ActionFn] = {}
        self._last_digest: str | None = None
        self._lock = asyncio.Lock()
        self._closed = False
        self.created_at = time.monotonic()

    def render(self) -> Screen:
        """Return the current Screen representation based on self state."""
        raise NotImplementedError("LiveView subclasses must implement render().")

    def close(self) -> None:
        """Stop routing callbacks for this view and remove it from its manager."""
        self._closed = True
        self._actions.clear()
        if self._manager is not None and self.view_id:
            self._manager._views.pop(self.view_id, None)

    def _compile(self, manager: LiveViewManager) -> tuple[str, dict[str, Any] | None, str | None, str]:
        screen = self.render()
        actions: dict[str, ActionFn] = {}
        kb_rows: list[list[dict[str, Any]]] = []

        for r_idx, row in enumerate(screen.rows):
            btn_dicts: list[dict[str, Any]] = []
            for b_idx, item in enumerate(row.items):
                if isinstance(item, LinkBtn):
                    btn_dicts.append(button(item.text, url=item.url, style=item.style, icon=item.icon))
                else:
                    if item.disabled or item.on_click is None:
                        cb_token = f"_ui:{self.view_id}:noop:{r_idx}_{b_idx}"
                        btn_dicts.append(
                            button(
                                item.text,
                                cb_token,
                                style=item.style,
                                icon=item.icon,
                                disabled=True,
                            )
                        )
                    else:
                        act_id = f"a{len(actions)}"
                        actions[act_id] = item.on_click
                        cb_token = manager._sign_token(self.view_id, act_id)
                        btn_dicts.append(
                            button(item.text, cb_token, style=item.style, icon=item.icon)
                        )
            if btn_dicts:
                kb_rows.append(btn_dicts)

        self._actions = actions
        markup = inline_keyboard(kb_rows) if kb_rows else None
        raw_state = json.dumps(
            {"text": screen.text, "markup": markup, "parse_mode": screen.parse_mode},
            sort_keys=True,
            ensure_ascii=False,
        )
        digest = hashlib.sha256(raw_state.encode("utf-8")).hexdigest()
        return screen.text, markup, screen.parse_mode, digest

    async def rerender(self, ctx: Context) -> bool:
        """Re-render and edit the Telegram message only if the output actually changed."""
        if self._closed or self._manager is None or self.chat_id is None or self.message_id is None:
            return False
        text, markup, parse_mode, digest = self._compile(self._manager)
        if digest == self._last_digest:
            return False
        try:
            await ctx.adapter.edit_message(
                self.chat_id,
                self.message_id,
                text,
                parse_mode=parse_mode,
                reply_markup=markup,
            )
            self._last_digest = digest
            return True
        except Exception as exc:
            if "MESSAGE_NOT_MODIFIED" in str(exc) or "message is not modified" in str(exc).lower():
                self._last_digest = digest
                return False
            raise


class LiveViewManager:
    """Manages active LiveViews with bounded LRU cache, TTL eviction, and HMAC-signed callbacks."""

    def __init__(
        self,
        *,
        max_views: int = 10_000,
        ttl_seconds: float = 3600.0,
        secret: bytes | None = None,
        unauthorized_text: str = "این منو متعلق به شما نیست.",
    ) -> None:
        self.max_views = max(1, int(max_views))
        self.ttl_seconds = float(ttl_seconds)
        self._secret = secret or os.urandom(16)
        self.unauthorized_text = unauthorized_text
        self._views: OrderedDict[str, LiveView] = OrderedDict()
        self._seq = 0

    def _next_id(self) -> str:
        self._seq += 1
        return format(self._seq, "x")

    def _sign_token(self, view_id: str, action_id: str) -> str:
        base = f"{view_id}:{action_id}"
        sig = hmac.new(self._secret, base.encode("ascii"), hashlib.sha256).hexdigest()[:8]
        # Format: _ui:<view_id>:<action_id>:<8-hex-sig> (typically ~20 bytes, always < 64B)
        return f"_ui:{base}:{sig}"

    def _verify_token(self, data: str) -> tuple[str, str] | None:
        parts = data.split(":")
        if len(parts) != 4 or parts[0] != "_ui":
            return None
        _, view_id, action_id, sig = parts
        if action_id == "noop":
            return view_id, "noop"
        expected = hmac.new(self._secret, f"{view_id}:{action_id}".encode("ascii"), hashlib.sha256).hexdigest()[:8]
        if not hmac.compare_digest(sig, expected):
            return None
        return view_id, action_id

    def _evict_if_needed(self) -> None:
        now = time.monotonic()
        expired = [
            vid
            for vid, v in self._views.items()
            if v._closed or (self.ttl_seconds > 0 and now - v.created_at > self.ttl_seconds)
        ]
        for vid in expired:
            v = self._views.pop(vid, None)
            if v is not None:
                v.close()
        while len(self._views) >= self.max_views:
            _, oldest = self._views.popitem(last=False)
            oldest._closed = True

    def mount(self, dispatcher: Any) -> None:
        """Register the reactive UI callback router on a Shirdal Dispatcher."""
        dispatcher.register(_UIPrefixFilter(), self._handle_callback, event_type=EventType.CALLBACK_QUERY)

    async def send(self, ctx: Context, view: LiveView, *, reply_to: int | None = None) -> LiveView:
        """Render and send a LiveView into the current chat, binding it for live updates."""
        self._evict_if_needed()
        view.view_id = self._next_id()
        view._manager = self
        if view.owner_id is None and ctx.sender_id:
            view.owner_id = ctx.sender_id

        text, markup, parse_mode, digest = view._compile(self)
        sent = await ctx.adapter.send_message(
            ctx.chat_id,
            text,
            reply_to=reply_to,
            parse_mode=parse_mode,
            reply_markup=markup,
        )
        view.chat_id = ctx.chat_id
        view.message_id = sent.id
        view._last_digest = digest
        self._views[view.view_id] = view
        return view

    async def _handle_callback(self, ctx: Context) -> None:
        raw = ctx.callback_data or ""
        parsed = self._verify_token(raw)
        if parsed is None:
            await ctx.answer("دکمه نامعتبر است.")
            return
        view_id, action_id = parsed
        if action_id == "noop":
            await ctx.answer()
            return

        view = self._views.get(view_id)
        if view is None or view._closed:
            await ctx.answer("این منو منقضی شده است.", show_alert=True)
            return

        if view.owner_only and view.owner_id is not None and ctx.sender_id != view.owner_id:
            await ctx.answer(self.unauthorized_text, show_alert=True)
            return

        self._views.move_to_end(view_id)
        async with view._lock:
            fn = view._actions.get(action_id)
            if fn is None:
                await ctx.answer()
                return
            answered = False
            try:
                res = fn(ctx)
                if inspect.isawaitable(res):
                    await res
                if not view._closed:
                    await view.rerender(ctx)
                await ctx.answer()
                answered = True
            finally:
                if not answered:
                    try:
                        await ctx.answer()
                    except Exception:
                        pass
