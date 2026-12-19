"""Business rules for evaluating dashboard health and building the view model."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone

from pulseboard.models import (
    BmadStory,
    BoardData,
    DashboardViewModel,
    HealthScoreLevel,
    KpiMetric,
    KpiStatus,
    OverallStatus,
    StatusSummary,
)

OVERALL_STATUS_LABELS: dict[OverallStatus, str] = {
    "operational": "Opérationnel",
    "degraded": "Dégradé",
    "outage": "Incident critique",
}

KPI_SCORE_WEIGHTS: dict[KpiStatus, int] = {
    "ok": 100,
    "warning": 60,
    "critical": 20,
}


def compute_overall_status(kpis: tuple[KpiMetric, ...]) -> OverallStatus:
    """Compute overall board status from individual KPI statuses."""
    statuses = {kpi.status for kpi in kpis}
    if "critical" in statuses:
        return "outage"
    if "warning" in statuses:
        return "degraded"
    return "operational"


def compute_health_score(kpis: Sequence[KpiMetric]) -> int:
    """Compute a 0-100 health score from KPI statuses (rounded average)."""
    if not kpis:
        return 0
    total_score = sum(KPI_SCORE_WEIGHTS[kpi.status] for kpi in kpis)
    return round(total_score / len(kpis))


def compute_health_score_level(score: int) -> HealthScoreLevel:
    """Classify a 0-100 health score into 'good', 'moderate', or 'poor'."""
    if score >= 80:
        return "good"
    if score >= 50:
        return "moderate"
    return "poor"


def summarize_kpis(kpis: tuple[KpiMetric, ...]) -> StatusSummary:
    """Count KPIs per status bucket."""
    ok_count = sum(1 for k in kpis if k.status == "ok")
    warning_count = sum(1 for k in kpis if k.status == "warning")
    critical_count = sum(1 for k in kpis if k.status == "critical")
    return StatusSummary(
        total=len(kpis),
        ok=ok_count,
        warning=warning_count,
        critical=critical_count,
    )


def build_view_model(
    board: BoardData,
    delivered_stories: tuple[BmadStory, ...],
    generated_at: datetime | None = None,
) -> DashboardViewModel:
    """Assemble the complete view model consumed by the HTML renderer."""
    timestamp = generated_at or datetime.now(timezone.utc)
    overall = compute_overall_status(board.kpis)
    health_score = compute_health_score(board.kpis)
    health_score_level = compute_health_score_level(health_score)
    return DashboardViewModel(
        project_name=board.project_name,
        subtitle=board.subtitle,
        environment=board.environment,
        overall_status=overall,
        overall_label=OVERALL_STATUS_LABELS[overall],
        health_score=health_score,
        health_score_level=health_score_level,
        kpis=board.kpis,
        summary=summarize_kpis(board.kpis),
        delivered_stories=delivered_stories,
        generated_at_utc=timestamp.strftime("%Y-%m-%d %H:%M UTC"),
        announcement=board.announcement.strip(),
    )
