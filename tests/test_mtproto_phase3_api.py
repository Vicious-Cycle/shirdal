"""Unit tests for Phase 3 (.pyi stub generation, high-level MTProto methods, Hybrid download fallback)."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path
from typing import Any

from shirdal.core.events import ChatRef, MessageEvent
from shirdal.core.hybrid_adapter import HybridAdapter
from shirdal.core.native_mtproto_adapter import NativeMTProtoAdapter
from shirdal.mtproto import generate_pyi_stubs


class _PrimaryDummy:
    is_connected = True

    async def download_media(self, message: MessageEvent, *, destination: Any = None, progress: Any = None) -> bytes:
        raise RuntimeError("Bad Request: file is too big")


class _MtprotoDummy:
    is_connected = True

    async def download_media(self, message: MessageEvent, *, destination: Any = None, progress: Any = None) -> bytes:
        return b"MTPROTO_BYTES"


class Phase3ApiTests(unittest.IsolatedAsyncioTestCase):
    def test_generate_pyi_stubs_is_valid_python_syntax(self) -> None:
        sample_tl = """
---types---
inputPeerEmpty#7f3b18ea = InputPeer;
---functions---
messages.sendMessage#983f9745 flags:# peer:InputPeer message:string random_id:long = Updates;
"""
        stub = generate_pyi_stubs(sample_tl)
        ast.parse(stub)
        self.assertIn('Literal["messages.sendMessage"]', stub)
        self.assertIn("class InputPeerEmpty(TypedDict, total=False):", stub)

        generated_path = Path("src/shirdal/mtproto/tl_stubs.pyi")
        self.assertTrue(generated_path.exists())
        text = generated_path.read_text(encoding="utf-8")
        ast.parse(text)
        self.assertIn('Literal["stories.sendStory"]', text)

    async def test_high_level_forum_story_inline_schedule_methods(self) -> None:
        adapter = NativeMTProtoAdapter(12345, "hash")
        recorded: list[tuple[str, dict[str, Any]]] = []

        async def fake_input_peer(chat_id: int | str) -> dict[str, Any]:
            return {"_": "inputPeerChannel", "channel_id": 777, "access_hash": 888}

        async def fake_call(method: str, **params: Any) -> Any:
            recorded.append((method, params))
            if method in ("messages.setBotCallbackAnswer", "messages.setInlineBotResults"):
                return True
            return {"_": "updates", "updates": []}

        async def fake_absorb(res: Any) -> None:
            return None

        adapter._input_peer = fake_input_peer  # type: ignore[method-assign]
        adapter.call = fake_call  # type: ignore[method-assign]
        adapter._absorb = fake_absorb  # type: ignore[method-assign]

        await adapter.create_forum_topic(-100777, "General", icon_color=0x6FB9F0)
        await adapter.close_forum_topic(-100777, 12)
        await adapter.get_forum_topics(-100777, limit=10)
        await adapter.send_story("me", {"_": "inputMediaEmpty"}, caption="hi", pinned=True)
        await adapter.delete_stories("me", [1, 2])
        await adapter.get_peer_stories("me")
        self.assertTrue(await adapter.answer_callback_query(99, message="ok", alert=True))
        self.assertTrue(await adapter.answer_inline_query(100, [], next_offset="2"))
        ev = await adapter.schedule_message(-100777, "<b>later</b>", schedule_date=1800000000)
        self.assertEqual(ev.text, "later")
        await adapter.get_dialogs(limit=25)

        methods = [m for m, _ in recorded]
        self.assertEqual(
            methods,
            [
                "messages.createForumTopic",
                "messages.editForumTopic",
                "messages.getForumTopics",
                "stories.sendStory",
                "stories.deleteStories",
                "stories.getPeerStories",
                "messages.setBotCallbackAnswer",
                "messages.setInlineBotResults",
                "messages.sendMessage",
                "messages.getDialogs",
            ],
        )

    async def test_hybrid_download_falls_back_to_mtproto_on_too_big(self) -> None:
        hybrid = HybridAdapter(_PrimaryDummy(), _MtprotoDummy())  # type: ignore[arg-type]
        msg = MessageEvent(id=1, chat=ChatRef(id=10, type="private"), sender=None, text="")
        data = await hybrid.download_media(msg)
        self.assertEqual(data, b"MTPROTO_BYTES")


if __name__ == "__main__":
    unittest.main()
