from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

RuntimeTier = Literal["low", "medium", "high"]


def _detect_total_ram_mb() -> int:
    """Best-effort detection of host RAM in MiB without external dependencies."""
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        try:
            for line in meminfo.read_text(encoding="ascii", errors="ignore").splitlines():
                if line.startswith("MemTotal:"):
                    parts = line.split()
                    if len(parts) >= 2:
                        return max(128, int(parts[1]) // 1024)
        except OSError:
            pass
    if hasattr(os, "sysconf"):
        try:
            pages = os.sysconf("SC_PHYS_PAGES")
            page_size = os.sysconf("SC_PAGE_SIZE")
            if isinstance(pages, int) and isinstance(page_size, int) and pages > 0 and page_size > 0:
                return max(128, (pages * page_size) // (1024 * 1024))
        except (ValueError, OSError):
            pass
    return 2048


@dataclass(slots=True, frozen=True)
class RuntimeProfile:
    """Adaptive resource profile tuned for both low-spec VPSs and high-core servers."""

    tier: RuntimeTier
    cpu_count: int
    total_ram_mb: int
    max_concurrency: int
    http_pool_size: int
    sqlite_cache_kb: int
    sqlite_mmap_bytes: int
    webhook_workers: int
    webhook_queue_size: int

    @classmethod
    def for_tier(
        cls,
        tier: RuntimeTier,
        *,
        cpu_count: int | None = None,
        total_ram_mb: int | None = None,
    ) -> RuntimeProfile:
        cpus = max(1, int(cpu_count or os.cpu_count() or 1))
        ram_mb = max(128, int(total_ram_mb or _detect_total_ram_mb()))
        if tier == "low":
            return cls(
                tier="low",
                cpu_count=cpus,
                total_ram_mb=ram_mb,
                max_concurrency=32,
                http_pool_size=4,
                sqlite_cache_kb=-4000,
                sqlite_mmap_bytes=0,
                webhook_workers=2,
                webhook_queue_size=512,
            )
        if tier == "high":
            return cls(
                tier="high",
                cpu_count=cpus,
                total_ram_mb=ram_mb,
                max_concurrency=min(max(cpus * 128, 256), 2048),
                http_pool_size=min(max(cpus * 2, 16), 32),
                sqlite_cache_kb=-64000,
                sqlite_mmap_bytes=268_435_456,
                webhook_workers=min(max(cpus, 8), 32),
                webhook_queue_size=8192,
            )
        return cls(
            tier="medium",
            cpu_count=cpus,
            total_ram_mb=ram_mb,
            max_concurrency=128,
            http_pool_size=8,
            sqlite_cache_kb=-16000,
            sqlite_mmap_bytes=67_108_864,
            webhook_workers=4,
            webhook_queue_size=2048,
        )

    @classmethod
    @lru_cache(maxsize=1)
    def auto(cls) -> RuntimeProfile:
        cpus = max(1, int(os.cpu_count() or 1))
        ram_mb = _detect_total_ram_mb()
        if cpus <= 1 or ram_mb < 1536:
            return cls.for_tier("low", cpu_count=cpus, total_ram_mb=ram_mb)
        if cpus >= 6 and ram_mb >= 6144:
            return cls.for_tier("high", cpu_count=cpus, total_ram_mb=ram_mb)
        return cls.for_tier("medium", cpu_count=cpus, total_ram_mb=ram_mb)
