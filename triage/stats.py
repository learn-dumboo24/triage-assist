"""Throughput and acuity-mix statistics for ED leadership dashboards."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable

from triage import esi
from triage.models import TriageResult


@dataclass
class TriageStats:
    total_triaged: int
    esi_mix: dict[int, int]
    immediate_interventions: int
    window_start: datetime
    window_end: datetime

    @property
    def under_triage_risk_pct(self) -> float:
        """Rough proxy: percentage classified ESI 4 or 5 that arrived with
        any sign of acuity. Real audits use chart review; this is a smoke
        signal, not a clinical metric.
        """
        low_acuity = self.esi_mix.get(esi.ESI_LESS_URGENT, 0) + self.esi_mix.get(
            esi.ESI_NON_URGENT, 0
        )
        if self.total_triaged == 0:
            return 0.0
        return round(100 * low_acuity / self.total_triaged, 1)


def summarise(
    results: Iterable[TriageResult],
    window_start: datetime,
    window_end: datetime,
) -> TriageStats:
    rs = [r for r in results if window_start <= r.decided_at <= window_end]
    mix = Counter(r.esi_level for r in rs)
    return TriageStats(
        total_triaged=len(rs),
        esi_mix=dict(mix),
        immediate_interventions=sum(1 for r in rs if r.requires_immediate_intervention),
        window_start=window_start,
        window_end=window_end,
    )


def format_stats(stats: TriageStats) -> str:
    lines = [
        f"Triage window: {stats.window_start:%Y-%m-%d %H:%M} -> {stats.window_end:%Y-%m-%d %H:%M}",
        f"Total triaged          : {stats.total_triaged}",
        f"Immediate interventions: {stats.immediate_interventions}",
        "Acuity mix:",
    ]
    for level in esi.ESI_LEVELS:
        count = stats.esi_mix.get(level, 0)
        bar = "#" * count
        lines.append(f"  ESI-{level}: {count:4d} {bar}")
    lines.append(f"Low-acuity share: {stats.under_triage_risk_pct}%")
    return "\n".join(lines)
