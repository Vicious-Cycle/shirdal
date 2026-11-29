"""Tests for production observability (Prometheus, OpenTelemetry) and Record/Replay CI harness."""

from __future__ import annotations

import asyncio
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from shirdal.core.events import ChatRef, EventType, MessageEvent, UpdateEvent, UserRef
from shirdal.engine import Dispatcher
from shirdal.engine.context import Context
from shirdal.mtproto import (
    MTProtoMetrics,
    OpenTelemetryBridge,
    PrometheusExporter,
    ReplayAdapter,
    SessionRecorder,
)


class _FakeSpan:
    def __init__(self, name: str) -> None:
        self.name = name
        self.attrs: dict[str, Any] = {}

    def set_attribute(self, key: str, value: Any) -> None:
        self.attrs[key] = value


class _FakeTracer:
    def __init__(self) -> None:
        self.spans: list[_FakeSpan] = []

    @contextmanager
    def start_as_current_span(self, name: str) -> Any:
        sp = _FakeSpan(name)
        self.spans.append(sp)
        yield sp


class ObservabilityReplayTests(unittest.IsolatedAsyncioTestCase):
    def test_prometheus_exporter_and_otel_bridge(self) -> None:
        metrics = MTProtoMetrics(rpc_total=42, rpc_errors=1, reconnects=2, bytes_sent=2048, bytes_received=4096)
        metrics.record_rtt(12.5)
        prom = PrometheusExporter().render(metrics, labels={"dc": "2"})
        self.assertIn('shirdal_mtproto_rpc_total{dc="2"} 42', prom)
        self.assertIn('shirdal_mtproto_last_rtt_ms{dc="2"} 12.50', prom)

        tracer = _FakeTracer()
        otel = OpenTelemetryBridge(tracer=tracer)
        with otel.trace_rpc("messages.sendMessage", dc_id=2):
            pass
        self.assertEqual(len(tracer.spans), 1)
        self.assertEqual(tracer.spans[0].name, "mtproto.rpc.messages.sendMessage")
        self.assertEqual(tracer.spans[0].attrs["dc_id"], 2)

    async def test_session_recorder_and_replay_adapter_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tape = Path(tmp) / "bot_session.jsonl"
            rec = SessionRecorder(tape)
            rec.record_update(
                UpdateEvent(
                    type=EventType.NEW_MESSAGE,
                    message=MessageEvent(
                        id=101,
                        chat=ChatRef(id=555, type="private"),
                        sender=UserRef(id=555, first_name="Reza"),
                        text="/ping",
                    ),
                )
            )
            rec.record_call("send_message", chat_id=555, text="pong")
            rec.save()

            replay = ReplayAdapter(tape)
            disp = Dispatcher()

            async def ping_handler(ctx: Context) -> None:
                if ctx.text == "/ping":
                    await ctx.adapter.send_message(ctx.chat_id, "pong")

            disp.register(None, ping_handler)
            await replay.connect()
            async for ev in replay.listen():
                await disp.dispatch(ev, replay)  # type: ignore[arg-type]
            await asyncio.gather(*list(disp._task_pool))
            await replay.disconnect()

            replay.assert_calls_match()


if __name__ == "__main__":
    unittest.main()
