"""Production observability: Prometheus exposition and optional OpenTelemetry bridge."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from shirdal.mtproto.sender import MTProtoMetrics


class PrometheusExporter:
    """Formats MTProtoMetrics into Prometheus text exposition format (0.0.4)."""

    def __init__(self, namespace: str = "shirdal_mtproto") -> None:
        self.namespace = namespace.strip("_")

    def render(self, metrics: MTProtoMetrics, *, labels: dict[str, str] | None = None) -> str:
        snap = metrics.snapshot()
        lbl = ""
        if labels:
            parts = [f'{k}="{v}"' for k, v in sorted(labels.items())]
            lbl = "{" + ",".join(parts) + "}"

        ns = self.namespace
        lines = [
            f"# TYPE {ns}_rpc_total counter",
            f"{ns}_rpc_total{lbl} {int(snap['rpc_total'])}",
            f"# TYPE {ns}_rpc_errors counter",
            f"{ns}_rpc_errors{lbl} {int(snap['rpc_errors'])}",
            f"# TYPE {ns}_reconnects counter",
            f"{ns}_reconnects{lbl} {int(snap['reconnects'])}",
            f"# TYPE {ns}_resends counter",
            f"{ns}_resends{lbl} {int(snap['resends'])}",
            f"# TYPE {ns}_bytes_sent counter",
            f"{ns}_bytes_sent{lbl} {int(snap['bytes_sent'])}",
            f"# TYPE {ns}_bytes_received counter",
            f"{ns}_bytes_received{lbl} {int(snap['bytes_received'])}",
            f"# TYPE {ns}_last_rtt_ms gauge",
            f"{ns}_last_rtt_ms{lbl} {float(snap['last_rtt_ms']):.2f}",
            f"# TYPE {ns}_avg_rtt_ms gauge",
            f"{ns}_avg_rtt_ms{lbl} {float(snap['avg_rtt_ms']):.2f}",
        ]
        return "\n".join(lines) + "\n"


class OpenTelemetryBridge:
    """Zero-overhead OpenTelemetry tracing & metrics bridge (graceful no-op if otel is absent)."""

    def __init__(self, service_name: str = "shirdal.mtproto", *, tracer: Any = None) -> None:
        self.service_name = service_name
        if tracer is not None:
            self._tracer = tracer
        else:
            try:
                from opentelemetry import trace  # type: ignore[import-not-found]

                self._tracer = trace.get_tracer(service_name)
            except ImportError:
                self._tracer = None

    @contextmanager
    def trace_rpc(self, method: str, **attrs: Any) -> Iterator[Any]:
        if self._tracer is None:
            yield None
            return
        with self._tracer.start_as_current_span(f"mtproto.rpc.{method}") as span:
            for k, v in attrs.items():
                if hasattr(span, "set_attribute"):
                    span.set_attribute(k, v)
            yield span
