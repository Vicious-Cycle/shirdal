"""AI-Native Core for Shirdal: Adaptive LLM streaming, Tool/MCP schema generation, Memory, and AgentRunner."""

from __future__ import annotations

import asyncio
import inspect
import itertools
import json
import re
import time
import types
from collections import OrderedDict
from collections.abc import AsyncIterable, Awaitable, Callable
from dataclasses import dataclass, field
from enum import Enum
from typing import Annotated, Any, Literal, Union, get_args, get_origin, get_type_hints

from shirdal.engine.context import Context

_TELEGRAM_MAX_LEN = 4096
_FLOOD_RE = re.compile(r"(?:FLOOD_WAIT_|retry after\s+)(\d+)", re.IGNORECASE)
_DRAFT_COUNTER = itertools.count(1)


def _split_chunk(text: str, limit: int = _TELEGRAM_MAX_LEN) -> tuple[str, str]:
    """Split text cleanly at <= limit on paragraph, line, or word boundary."""
    if len(text) <= limit:
        return text, ""
    cut = text.rfind("\n\n", 0, limit)
    if cut < limit // 2:
        cut = text.rfind("\n", 0, limit)
    if cut < limit // 2:
        cut = text.rfind(" ", 0, limit)
    if cut <= 0:
        cut = limit
    return text[:cut].rstrip(), text[cut:].lstrip()


class AdaptiveStreamRenderer:
    """Streams LLM token iterators into Telegram without hitting FLOOD_WAIT or 4096-char limits."""

    def __init__(
        self,
        *,
        min_interval: float = 0.6,
        max_interval: float = 5.0,
        min_chars: int = 24,
        cursor: str = " ▍",
        parse_mode: str | None = "html",
        use_draft: bool = True,
    ) -> None:
        self.min_interval = max(0.05, float(min_interval))
        self.max_interval = max(self.min_interval, float(max_interval))
        self.min_chars = max(1, int(min_chars))
        self.cursor = cursor
        self.parse_mode = parse_mode
        self.use_draft = use_draft

    async def stream(
        self,
        ctx: Context,
        tokens: AsyncIterable[str],
        *,
        reply_to: int | None = None,
    ) -> str:
        """Consume `tokens` and render them live to `ctx.chat_id`, returning the full final text."""
        buffer = ""
        full_text = ""
        last_sent_text = ""
        last_flush = 0.0
        interval = self.min_interval
        msg_id: int | None = None
        draft_active = False
        draft_fn = getattr(ctx.adapter, "send_message_draft", None) if self.use_draft else None
        draft_id = next(_DRAFT_COUNTER)

        async def _flush(final: bool = False, _retries: int = 0) -> None:
            nonlocal buffer, last_sent_text, last_flush, interval, msg_id, draft_active
            while len(buffer) > _TELEGRAM_MAX_LEN:
                head, tail = _split_chunk(buffer, _TELEGRAM_MAX_LEN)
                if msg_id is None:
                    sent = await ctx.adapter.send_message(
                        ctx.chat_id, head, reply_to=reply_to, parse_mode=self.parse_mode
                    )
                    msg_id = sent.id
                    draft_active = False
                elif head != last_sent_text:
                    await ctx.adapter.edit_message(ctx.chat_id, msg_id, head, parse_mode=self.parse_mode)
                buffer = tail
                msg_id = None
                last_sent_text = ""

            display = buffer if (final or not self.cursor) else f"{buffer}{self.cursor}"
            if not display or (display == last_sent_text and not (final and draft_active)):
                return

            try:
                if draft_fn is not None and not final and msg_id is None:
                    await draft_fn(ctx.chat_id, draft_id, display, parse_mode=self.parse_mode)
                    draft_active = True
                elif msg_id is None:
                    sent = await ctx.adapter.send_message(
                        ctx.chat_id, display, reply_to=reply_to, parse_mode=self.parse_mode
                    )
                    msg_id = sent.id
                    draft_active = False
                else:
                    await ctx.adapter.edit_message(ctx.chat_id, msg_id, display, parse_mode=self.parse_mode)
                last_sent_text = display
                last_flush = time.monotonic()
                interval = max(self.min_interval, interval * 0.85)
            except Exception as exc:
                err = str(exc)
                if "MESSAGE_NOT_MODIFIED" in err or "message is not modified" in err.lower():
                    last_sent_text = display
                    return
                if m := _FLOOD_RE.search(err):
                    wait_s = int(m.group(1))
                    interval = min(self.max_interval, max(interval * 2.0, float(wait_s)))
                    if final:
                        if _retries < 3:
                            await asyncio.sleep(min(wait_s, self.max_interval))
                            await _flush(final=True, _retries=_retries + 1)
                            return
                        raise
                    return
                if final:
                    raise

        async for chunk in tokens:
            if not chunk:
                continue
            buffer += chunk
            full_text += chunk
            now = time.monotonic()
            new_chars = len(buffer) - len(last_sent_text.removesuffix(self.cursor))
            if (now - last_flush) >= interval and (new_chars >= self.min_chars or len(buffer) > _TELEGRAM_MAX_LEN):
                await _flush(final=False)

        await _flush(final=True)
        return full_text


def _type_to_json_schema(ann: Any) -> dict[str, Any]:
    """Convert a Python type annotation into a JSON Schema dict."""
    if ann is inspect.Parameter.empty or ann is Any:
        return {"type": "string"}

    desc: str | None = None
    if get_origin(ann) is Annotated:
        args = get_args(ann)
        ann = args[0]
        for meta in args[1:]:
            if isinstance(meta, str):
                desc = meta
                break

    origin = get_origin(ann)
    if origin in (Union, types.UnionType):
        non_none = [a for a in get_args(ann) if a is not type(None)]
        if len(non_none) == 1:
            schema = _type_to_json_schema(non_none[0])
            if desc:
                schema["description"] = desc
            return schema

    if origin is Literal:
        vals = list(get_args(ann))
        schema = {"type": "string" if all(isinstance(v, str) for v in vals) else "integer", "enum": vals}
    elif origin in (list, tuple, set):
        inner = get_args(ann)[0] if get_args(ann) else Any
        schema = {"type": "array", "items": _type_to_json_schema(inner)}
    elif origin is dict:
        schema = {"type": "object"}
    elif isinstance(ann, type) and issubclass(ann, Enum):
        schema = {"type": "string", "enum": [e.value for e in ann]}
    elif ann is str:
        schema = {"type": "string"}
    elif ann is int:
        schema = {"type": "integer"}
    elif ann is float:
        schema = {"type": "number"}
    elif ann is bool:
        schema = {"type": "boolean"}
    else:
        schema = {"type": "string"}

    if desc:
        schema["description"] = desc
    return schema


@dataclass(slots=True)
class ToolDef:
    name: str
    description: str
    fn: Callable[..., Any]
    parameters_schema: dict[str, Any]
    inject_ctx: bool = False
    permission: Callable[[Context], Awaitable[bool] | bool] | None = None
    ctx_param_name: str | None = None

    def to_openai(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters_schema,
            },
        }

    def to_gemini(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters_schema,
        }

    def to_mcp(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.parameters_schema,
        }


class ToolRegistry:
    """Registers Python functions as typed AI/MCP tools with automatic Context injection & permissions."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDef] = {}

    def tool(
        self,
        *,
        name: str | None = None,
        description: str | None = None,
        permission: Callable[[Context], Awaitable[bool] | bool] | None = None,
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.register(fn, name=name, description=description, permission=permission)
            return fn

        return decorator

    def register(
        self,
        fn: Callable[..., Any],
        *,
        name: str | None = None,
        description: str | None = None,
        permission: Callable[[Context], Awaitable[bool] | bool] | None = None,
    ) -> ToolDef:
        t_name = name or fn.__name__
        t_desc = (description or inspect.getdoc(fn) or t_name).strip()
        sig = inspect.signature(fn)
        try:
            hints = get_type_hints(fn, include_extras=True)
        except Exception:
            hints = {}

        properties: dict[str, Any] = {}
        required: list[str] = []
        inject_ctx = False
        ctx_param_name: str | None = None

        for pname, param in sig.parameters.items():
            ann = hints.get(pname, param.annotation)
            if pname in ("ctx", "context") or ann is Context:
                inject_ctx = True
                ctx_param_name = pname
                continue
            properties[pname] = _type_to_json_schema(ann)
            if param.default is inspect.Parameter.empty:
                required.append(pname)

        schema: dict[str, Any] = {
            "type": "object",
            "properties": properties,
            "required": required,
        }
        td = ToolDef(
            name=t_name,
            description=t_desc,
            fn=fn,
            parameters_schema=schema,
            inject_ctx=inject_ctx,
            permission=permission,
            ctx_param_name=ctx_param_name,
        )
        self._tools[t_name] = td
        return td

    def to_openai_tools(self) -> list[dict[str, Any]]:
        return [t.to_openai() for t in self._tools.values()]

    def to_gemini_tools(self) -> list[dict[str, Any]]:
        return [t.to_gemini() for t in self._tools.values()]

    def to_mcp_tools(self) -> list[dict[str, Any]]:
        return [t.to_mcp() for t in self._tools.values()]

    async def execute(
        self,
        name: str,
        arguments: dict[str, Any] | str | None = None,
        *,
        ctx: Context | None = None,
    ) -> dict[str, Any]:
        td = self._tools.get(name)
        if td is None:
            return {"ok": False, "error": f"Unknown tool: {name}"}

        if td.permission is not None:
            if ctx is None:
                return {"ok": False, "error": "Permission check requires Context."}
            allowed = td.permission(ctx)
            if inspect.isawaitable(allowed):
                allowed = await allowed
            if not allowed:
                return {"ok": False, "error": f"Permission denied for tool: {name}"}

        try:
            args = json.loads(arguments) if isinstance(arguments, str) else dict(arguments or {})
        except json.JSONDecodeError as exc:
            return {"ok": False, "error": f"Invalid JSON arguments: {exc}"}
        if not isinstance(args, dict):
            return {"ok": False, "error": "Tool arguments must be a JSON object"}

        if td.inject_ctx:
            if ctx is None:
                return {"ok": False, "error": f"Tool {name} requires Context."}
            args[td.ctx_param_name or "ctx"] = ctx

        try:
            res = td.fn(**args)
            if inspect.isawaitable(res):
                res = await res
            return {"ok": True, "result": res}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}


class ConversationMemory:
    """Bounded LRU + sliding-window conversation memory for AI bots."""

    def __init__(self, *, max_turns: int = 20, max_chats: int = 5000) -> None:
        self.max_turns = max(1, int(max_turns))
        self.max_chats = max(1, int(max_chats))
        self._chats: OrderedDict[int, list[dict[str, Any]]] = OrderedDict()

    def append(self, chat_id: int, role: str, content: str, **extra: Any) -> None:
        cid = int(chat_id)
        if cid in self._chats:
            self._chats.move_to_end(cid)
        else:
            while len(self._chats) >= self.max_chats:
                self._chats.popitem(last=False)
            self._chats[cid] = []
        entry: dict[str, Any] = {"role": role, "content": content, **extra}
        history = self._chats[cid]
        history.append(entry)
        if len(history) > self.max_turns:
            del history[: len(history) - self.max_turns]

    def get(self, chat_id: int, *, system_prompt: str | None = None) -> list[dict[str, Any]]:
        msgs = list(self._chats.get(int(chat_id), []))
        if system_prompt:
            return [{"role": "system", "content": system_prompt}, *msgs]
        return msgs

    def clear(self, chat_id: int) -> None:
        self._chats.pop(int(chat_id), None)


@dataclass(slots=True)
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any] | str


@dataclass(slots=True)
class AgentResponse:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    stream: AsyncIterable[str] | None = None


ModelFn = Callable[[list[dict[str, Any]], list[dict[str, Any]]], Awaitable[AgentResponse]]


class AgentRunner:
    """Model-agnostic ReAct tool-calling & streaming agent loop for Shirdal."""

    def __init__(
        self,
        model: ModelFn,
        *,
        tools: ToolRegistry | None = None,
        memory: ConversationMemory | None = None,
        renderer: AdaptiveStreamRenderer | None = None,
        system_prompt: str | None = None,
        max_steps: int = 8,
    ) -> None:
        self.model = model
        self.tools = tools or ToolRegistry()
        self.memory = memory or ConversationMemory()
        self.renderer = renderer or AdaptiveStreamRenderer()
        self.system_prompt = system_prompt
        self.max_steps = max(1, int(max_steps))

    async def run(self, ctx: Context, user_text: str | None = None) -> str:
        prompt = ctx.text if user_text is None else user_text
        self.memory.append(ctx.chat_id, "user", prompt)
        tool_schemas = self.tools.to_openai_tools()

        for _ in range(self.max_steps):
            messages = self.memory.get(ctx.chat_id, system_prompt=self.system_prompt)
            resp = await self.model(messages, tool_schemas)
            if resp.tool_calls:
                self.memory.append(
                    ctx.chat_id,
                    "assistant",
                    resp.text or "",
                    tool_calls=[
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.name,
                                "arguments": tc.arguments if isinstance(tc.arguments, str) else json.dumps(tc.arguments, ensure_ascii=False),
                            },
                        }
                        for tc in resp.tool_calls
                    ],
                )
                for tc in resp.tool_calls:
                    out = await self.tools.execute(tc.name, tc.arguments, ctx=ctx)
                    self.memory.append(
                        ctx.chat_id,
                        "tool",
                        json.dumps(out, ensure_ascii=False),
                        tool_call_id=tc.id,
                        name=tc.name,
                    )
                continue

            if resp.stream is not None:
                final_text = await self.renderer.stream(ctx, resp.stream)
            else:
                final_text = resp.text
                if final_text:
                    await ctx.adapter.send_message(ctx.chat_id, final_text, parse_mode=self.renderer.parse_mode)
            self.memory.append(ctx.chat_id, "assistant", final_text)
            return final_text

        self.memory.append(
            ctx.chat_id,
            "assistant",
            f"[Agent stopped after exceeding max_steps={self.max_steps} without final response.]",
        )
        raise RuntimeError(f"AgentRunner exceeded max_steps={self.max_steps} without final response.")
