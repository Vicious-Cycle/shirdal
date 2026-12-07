"""Tests for AI-Native Core: AdaptiveStreamRenderer, ToolRegistry (OpenAI/Gemini/MCP), Memory, AgentRunner."""

from __future__ import annotations

import asyncio
import unittest
from collections.abc import AsyncIterator
from typing import Annotated, Any, Literal

from shirdal.core.events import ChatRef, MessageEvent, UserRef
from shirdal.engine import (
    AdaptiveStreamRenderer,
    AgentResponse,
    AgentRunner,
    Context,
    ConversationMemory,
    ToolCall,
    ToolRegistry,
)


class _StreamFakeAdapter:
    def __init__(self, *, support_draft: bool = False, fail_flood_once: bool = False) -> None:
        self.sent: list[str] = []
        self.edited: list[str] = []
        self.drafts: list[str] = []
        self._msg_seq = 10
        self._fail_flood = fail_flood_once
        if support_draft:
            self.send_message_draft = self._send_draft

    async def _send_draft(self, chat_id: int | str, draft_id: int, text: str, **_: Any) -> None:
        self.drafts.append(text)

    async def send_message(self, chat_id: int | str, text: str, **_: Any) -> MessageEvent:
        self._msg_seq += 1
        self.sent.append(text)
        return MessageEvent(id=self._msg_seq, chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)

    async def edit_message(self, chat_id: int | str, message_id: int, text: str, **_: Any) -> MessageEvent:
        if self._fail_flood:
            self._fail_flood = False
            raise RuntimeError("[420] FLOOD_WAIT_1")
        self.edited.append(text)
        return MessageEvent(id=message_id, chat=ChatRef(id=int(chat_id), type="private"), sender=None, text=text)


class AINativeTests(unittest.IsolatedAsyncioTestCase):
    async def test_adaptive_stream_coalescing_pagination_and_flood_backoff(self) -> None:
        adapter = _StreamFakeAdapter(support_draft=False, fail_flood_once=True)
        ctx = Context(
            MessageEvent(id=1, chat=ChatRef(id=10, type="private"), sender=UserRef(id=20)),
            adapter,  # type: ignore[arg-type]
        )
        renderer = AdaptiveStreamRenderer(min_interval=0.05, min_chars=10, cursor="")

        async def token_gen() -> AsyncIterator[str]:
            # First batch -> send_message
            yield "Hello " * 4
            await asyncio.sleep(0.06)
            # Second batch -> hits FLOOD_WAIT_1 once, backs off gracefully without crashing
            yield "world! " * 4
            await asyncio.sleep(0.06)
            # Overflow > 4096 chars -> auto-splits across multiple messages!
            yield "A" * 4200

        full = await renderer.stream(ctx, token_gen())
        self.assertGreater(len(full), 4200)
        self.assertGreaterEqual(len(adapter.sent), 2)
        for msg in adapter.sent + adapter.edited:
            self.assertLessEqual(len(msg), 4096)

    async def test_adaptive_stream_uses_draft_when_supported(self) -> None:
        adapter = _StreamFakeAdapter(support_draft=True)
        ctx = Context(
            MessageEvent(id=1, chat=ChatRef(id=10, type="private"), sender=UserRef(id=20)),
            adapter,  # type: ignore[arg-type]
        )
        renderer = AdaptiveStreamRenderer(min_interval=0.05, min_chars=5, cursor="", use_draft=True)

        async def token_gen() -> AsyncIterator[str]:
            yield "Drafting "
            await asyncio.sleep(0.06)
            yield "complete!"

        out = await renderer.stream(ctx, token_gen())
        self.assertEqual(out, "Drafting complete!")
        self.assertGreaterEqual(len(adapter.drafts), 1)
        self.assertEqual(adapter.sent[-1], "Drafting complete!")

    async def test_tool_registry_schemas_execution_and_permissions(self) -> None:
        reg = ToolRegistry()

        @reg.tool(permission=lambda c: c.sender_id == 77)
        async def get_weather(
            ctx: Context,
            city: Annotated[str, "Target city name"],
            unit: Literal["c", "f"] = "c",
            days: list[int] | None = None,
        ) -> dict[str, Any]:
            """Fetch weather for a city."""
            return {"city": city, "unit": unit, "user": ctx.sender_id, "days": days or []}

        oa = reg.to_openai_tools()
        gm = reg.to_gemini_tools()
        mcp = reg.to_mcp_tools()
        self.assertEqual(oa[0]["function"]["name"], "get_weather")
        self.assertEqual(oa[0]["function"]["parameters"]["required"], ["city"])
        self.assertEqual(oa[0]["function"]["parameters"]["properties"]["unit"]["enum"], ["c", "f"])
        self.assertEqual(gm[0]["name"], "get_weather")
        self.assertIn("inputSchema", mcp[0])

        ctx_denied = Context(
            MessageEvent(id=1, chat=ChatRef(id=1, type="private"), sender=UserRef(id=99)),
            _StreamFakeAdapter(),  # type: ignore[arg-type]
        )
        res_denied = await reg.execute("get_weather", '{"city": "Shiraz"}', ctx=ctx_denied)
        self.assertFalse(res_denied["ok"])

        ctx_ok = Context(
            MessageEvent(id=1, chat=ChatRef(id=1, type="private"), sender=UserRef(id=77)),
            _StreamFakeAdapter(),  # type: ignore[arg-type]
        )
        res_ok = await reg.execute("get_weather", '{"city": "Shiraz", "unit": "c"}', ctx=ctx_ok)
        self.assertTrue(res_ok["ok"])
        self.assertEqual(res_ok["result"], {"city": "Shiraz", "unit": "c", "user": 77, "days": []})

    async def test_agent_runner_react_loop_with_streaming(self) -> None:
        reg = ToolRegistry()

        @reg.tool()
        def multiply(a: int, b: int) -> int:
            """Multiply two integers."""
            return a * b

        step_calls = 0

        async def fake_model(messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> AgentResponse:
            nonlocal step_calls
            step_calls += 1
            if step_calls == 1:
                return AgentResponse(
                    tool_calls=[ToolCall(id="call_1", name="multiply", arguments={"a": 6, "b": 7})]
                )
            last_tool = messages[-1]["content"]

            async def answer_stream() -> AsyncIterator[str]:
                yield f"Result from tool: {last_tool}"

            return AgentResponse(stream=answer_stream())

        adapter = _StreamFakeAdapter()
        ctx = Context(
            MessageEvent(id=1, chat=ChatRef(id=30, type="private"), sender=UserRef(id=1), text="6*7?"),
            adapter,  # type: ignore[arg-type]
        )
        runner = AgentRunner(
            fake_model,
            tools=reg,
            memory=ConversationMemory(max_turns=10),
            renderer=AdaptiveStreamRenderer(min_interval=0.05, min_chars=5, cursor=""),
            system_prompt="You are helpful.",
        )
        final = await runner.run(ctx)
        self.assertIn("42", final)
        self.assertEqual(adapter.sent[-1], final)
        self.assertEqual(len(runner.memory.get(30)), 4)  # user + assistant(tool_calls) + tool + assistant


if __name__ == "__main__":
    unittest.main()
