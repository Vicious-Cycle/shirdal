"""FastAPI-style Dependency Injection (Depends) for Shirdal route handlers."""

from __future__ import annotations

import inspect
from collections.abc import AsyncGenerator, Awaitable, Callable
from contextlib import AsyncExitStack
from dataclasses import dataclass
from typing import Annotated, Any, get_args, get_origin

from shirdal.engine.context import Context


@dataclass(slots=True, frozen=True)
class _Depends:
    dependency: Callable[..., Any]


def Depends(dependency: Callable[..., Any]) -> Any:
    """Declare a handler parameter dependency (sync, async, or async generator)."""
    return _Depends(dependency=dependency)


def _extract_depends(param: inspect.Parameter) -> _Depends | None:
    if isinstance(param.default, _Depends):
        return param.default
    ann = param.annotation
    if get_origin(ann) is Annotated:
        for meta in get_args(ann)[1:]:
            if isinstance(meta, _Depends):
                return meta
    return None


def wrap_di_handler(handler: Callable[..., Awaitable[Any]]) -> Callable[[Context], Awaitable[Any]]:
    """Wrap a handler with signature-based DI only when extra parameters are declared."""
    try:
        sig = inspect.signature(handler)
    except (TypeError, ValueError):
        return handler  # type: ignore[return-value]

    params = list(sig.parameters.values())
    if len(params) <= 1 and (not params or _extract_depends(params[0]) is None):
        return handler  # type: ignore[return-value]

    # Inspect non-context parameters once at registration time
    injectors: list[tuple[str, str, _Depends | None]] = []
    for idx, p in enumerate(params):
        if idx == 0 and p.name in ("ctx", "context", "event"):
            continue
        dep = _extract_depends(p)
        if dep is not None:
            injectors.append((p.name, "depends", dep))
        elif p.name in ("state", "fsm"):
            injectors.append((p.name, "state", None))
        elif p.name == "adapter":
            injectors.append((p.name, "adapter", None))
        elif p.name == "bot":
            injectors.append((p.name, "bot", None))

    if not injectors:
        return handler  # type: ignore[return-value]

    async def _di_wrapper(ctx: Context) -> Any:
        async with AsyncExitStack() as stack:
            kwargs: dict[str, Any] = {}
            for name, kind, dep in injectors:
                if kind == "state":
                    kwargs[name] = getattr(ctx, "state", None)
                elif kind == "adapter":
                    kwargs[name] = getattr(ctx, "adapter", None)
                elif kind == "bot":
                    kwargs[name] = getattr(ctx, "bot", None)
                elif kind == "depends" and dep is not None:
                    fn = dep.dependency
                    fn_sig = inspect.signature(fn)
                    call_args = (ctx,) if len(fn_sig.parameters) >= 1 else ()
                    if inspect.isasyncgenfunction(fn):
                        agen: AsyncGenerator[Any, None] = fn(*call_args)

                        async def _cleanup(g: AsyncGenerator[Any, None] = agen) -> None:
                            await g.aclose()

                        val = await agen.__anext__()
                        stack.push_async_callback(_cleanup)
                        kwargs[name] = val
                    elif inspect.iscoroutinefunction(fn):
                        kwargs[name] = await fn(*call_args)
                    else:
                        val = fn(*call_args)
                        kwargs[name] = await val if inspect.isawaitable(val) else val
            return await handler(ctx, **kwargs)

    return _di_wrapper
