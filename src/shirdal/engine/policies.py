"""Declarative route policies (RBAC, sliding-window rate limits) and built-in i18n for Shirdal."""

from __future__ import annotations

import asyncio
import functools
import inspect
import time
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable
from typing import Any

from shirdal.engine.context import Context

RoleResolver = Callable[[Context], Awaitable[set[str] | list[str] | str | None] | set[str] | list[str] | str | None]
LocaleResolver = Callable[[Context], Awaitable[str | None] | str | None]


class Translator:
    """Lightweight multi-language translator with default-locale fallback and format interpolation."""

    def __init__(
        self,
        locales: dict[str, dict[str, str]],
        *,
        default_locale: str = "en",
        locale_resolver: LocaleResolver | None = None,
    ) -> None:
        self.locales = {k.lower(): dict(v) for k, v in locales.items()}
        self.default_locale = default_locale.lower()
        self.locale_resolver = locale_resolver

    async def resolve_locale(self, ctx: Context) -> str:
        if self.locale_resolver is not None:
            res = self.locale_resolver(ctx)
            if inspect.isawaitable(res):
                res = await res
            if res:
                return str(res).replace("_", "-").split("-")[0].lower()
        raw = getattr(ctx.message, "raw", None)
        if isinstance(raw, dict):
            from_u = raw.get("from") or raw.get("user") or {}
            if isinstance(from_u, dict) and from_u.get("language_code"):
                return str(from_u["language_code"]).replace("_", "-").split("-")[0].lower()
        return self.default_locale

    def translate(self, key: str, *, locale: str | None = None, **kwargs: Any) -> str:
        raw_loc = (locale or self.default_locale).lower()
        base_loc = raw_loc.replace("_", "-").split("-")[0]
        table = (
            self.locales.get(raw_loc)
            or self.locales.get(base_loc)
            or self.locales.get(self.default_locale, {})
        )
        template = table.get(key)
        if template is None:
            template = self.locales.get(self.default_locale, {}).get(key, key)
        return template.format(**kwargs) if kwargs else template

    async def for_ctx(self, ctx: Context, key: str, **kwargs: Any) -> str:
        loc = await self.resolve_locale(ctx)
        return self.translate(key, locale=loc, **kwargs)


def require_role(
    *allowed_roles: str,
    resolver: RoleResolver,
    denied_text: str | None = None,
) -> Callable[[Callable[..., Awaitable[Any]]], Callable[..., Awaitable[Any]]]:
    """Declarative RBAC guard checking user roles before executing a handler."""
    allowed = {r.lower() for r in allowed_roles}

    def decorator(fn: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
        @functools.wraps(fn)
        async def wrapper(ctx: Context, *args: Any, **kwargs: Any) -> Any:
            raw_roles = resolver(ctx)
            if inspect.isawaitable(raw_roles):
                raw_roles = await raw_roles
            if isinstance(raw_roles, str):
                user_roles = {raw_roles.lower()}
            elif raw_roles is None:
                user_roles = set()
            else:
                user_roles = {str(r).lower() for r in raw_roles}

            if not (user_roles & allowed):
                if denied_text:
                    await ctx.reply(denied_text)
                return None
            return await fn(ctx, *args, **kwargs)

        return wrapper

    return decorator


def rate_limit(
    max_calls: int,
    period: float,
    *,
    scope: str = "user",
    limit_text: str | None = None,
) -> Callable[[Callable[..., Awaitable[Any]]], Callable[..., Awaitable[Any]]]:
    """Declarative sliding-window rate-limit guard per user or per chat."""
    buckets: dict[int, deque[float]] = defaultdict(deque)
    limit = max(1, int(max_calls))
    window = max(0.01, float(period))
    next_sweep_at = time.monotonic() + window

    def decorator(fn: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
        @functools.wraps(fn)
        async def wrapper(ctx: Context, *args: Any, **kwargs: Any) -> Any:
            nonlocal next_sweep_at
            key = int(ctx.chat_id if scope == "chat" else (ctx.sender_id or ctx.chat_id))
            now = time.monotonic()
            q = buckets[key]
            while q and now - q[0] > window:
                q.popleft()
            if len(q) >= limit:
                if limit_text:
                    await ctx.reply(limit_text)
                return None
            q.append(now)
            # Amortized cleanup of idle buckets
            if len(buckets) > 4096 and now >= next_sweep_at:
                stale = [k for k, dq in buckets.items() if not dq or (now - dq[-1]) > window]
                for k in stale:
                    buckets.pop(k, None)
                next_sweep_at = now + window
            return await fn(ctx, *args, **kwargs)

        return wrapper

    return decorator


def policy(
    *,
    roles: tuple[str, ...] | list[str] | None = None,
    role_resolver: RoleResolver | None = None,
    denied_text: str | None = None,
    rate: tuple[int, float] | None = None,
    rate_scope: str = "user",
    limit_text: str | None = None,
) -> Callable[[Callable[..., Awaitable[Any]]], Callable[..., Awaitable[Any]]]:
    """Unified declarative policy decorator combining RBAC and rate limiting."""

    def decorator(fn: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
        wrapped = fn
        if rate is not None:
            wrapped = rate_limit(rate[0], rate[1], scope=rate_scope, limit_text=limit_text)(wrapped)
        if roles and role_resolver is not None:
            wrapped = require_role(*roles, resolver=role_resolver, denied_text=denied_text)(wrapped)
        return wrapped

    return decorator
