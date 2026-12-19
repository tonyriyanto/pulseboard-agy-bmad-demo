"""Tests for `pulseboard.renderer` and CLI build."""

from datetime import datetime, timezone
from pathlib import Path

from pulseboard.cli import main
from pulseboard.evaluator import build_view_model
from pulseboard.models import BmadStory, BoardData, KpiMetric
from pulseboard.renderer import render_dashboard_html

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"


def test_render_dashboard_html_contains_kpis_and_stories() -> None:
    board = BoardData(
        project_name="PulseBoard Test",
        subtitle="Sous-titre test",
        environment="CI",
        kpis=(
            KpiMetric(
                id="uptime",
                name="Disponibilité",
                value=99.99,
                unit="%",
                status="ok",
                target=">= 99.9%",
                trend="+0.01%",
                description="RAS",
            ),
        ),
    )
    stories = (
        BmadStory(
            id="STORY-001",
            title="Socle MVP",
            status="Done",
            issue="#1",
            delivered_by="Bootstrap",
            filename="story-001-mvp.md",
        ),
    )
    vm = build_view_model(
        board,
        stories,
        generated_at=datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc),
    )

    html = render_dashboard_html(vm, TEMPLATES_DIR)
    assert "PulseBoard Test" in html
    assert "Disponibilité" in html
    assert "99.99" in html
    assert "STORY-001" in html
    assert "Socle MVP" in html
    assert "Statut global : Opérationnel" in html
    assert "Score de santé : 100/100" in html
    assert "health-good" in html


def test_render_dashboard_html_health_score_levels() -> None:
    fixed_dt = datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc)

    moderate_board = BoardData(
        project_name="PulseBoard",
        subtitle="Moderate",
        environment="CI",
        kpis=(
            KpiMetric(id="k1", name="Latence", value=250, unit="ms", status="warning"),
        ),
    )
    moderate_html = render_dashboard_html(
        build_view_model(moderate_board, (), generated_at=fixed_dt), TEMPLATES_DIR
    )
    assert "Score de santé : 60/100" in moderate_html
    assert "health-moderate" in moderate_html

    poor_board = BoardData(
        project_name="PulseBoard",
        subtitle="Poor",
        environment="CI",
        kpis=(
            KpiMetric(id="k1", name="Erreurs", value=50, unit="%", status="critical"),
        ),
    )
    poor_html = render_dashboard_html(
        build_view_model(poor_board, (), generated_at=fixed_dt), TEMPLATES_DIR
    )
    assert "Score de santé : 20/100" in poor_html
    assert "health-poor" in poor_html


def test_cli_build_creates_index_html(tmp_path: Path) -> None:
    output_dir = tmp_path / "dist"
    exit_code = main(
        [
            "build",
            "--data",
            str(PROJECT_ROOT / "data" / "metrics.yaml"),
            "--stories",
            str(PROJECT_ROOT / "docs" / "stories"),
            "--templates",
            str(TEMPLATES_DIR),
            "--output",
            str(output_dir),
        ]
    )

    assert exit_code == 0
    index_file = output_dir / "index.html"
    assert index_file.is_file()
    content = index_file.read_text(encoding="utf-8")
    assert "PulseBoard" in content
    assert "Score de santé : 90/100" in content
    assert "health-good" in content
    assert "STORY-001" in content
    assert "STORY-002" in content
    assert "STORY-003" in content
    assert 'data-testid="announcement-banner"' in content
    assert "Démo live AGY Cloud × BMAD-METHOD v7.2.1" in content


def test_render_dashboard_html_announcement_banner_present() -> None:
    board = BoardData(
        project_name="PulseBoard",
        subtitle="Demo",
        environment="CI",
        kpis=(KpiMetric(id="k1", name="Uptime", value=100, unit="%", status="ok"),),
        announcement="Maintenance planifiée à 22h00 UTC",
    )
    vm = build_view_model(
        board,
        (),
        generated_at=datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc),
    )

    html = render_dashboard_html(vm, TEMPLATES_DIR)
    assert 'data-testid="announcement-banner"' in html
    assert "Maintenance planifiée à 22h00 UTC" in html


def test_render_dashboard_html_announcement_banner_absent_when_empty() -> None:
    from dataclasses import replace

    fixed_dt = datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc)
    for raw_value in ("", "   \t\n  "):
        board = BoardData(
            project_name="PulseBoard",
            subtitle="Demo",
            environment="CI",
            kpis=(KpiMetric(id="k1", name="Uptime", value=100, unit="%", status="ok"),),
            announcement=raw_value,
        )
        vm = build_view_model(board, (), generated_at=fixed_dt)
        html = render_dashboard_html(vm, TEMPLATES_DIR)
        assert 'data-testid="announcement-banner"' not in html

        # Also bypass build_view_model stripping to test template-level trim guard
        raw_vm = replace(vm, announcement=raw_value)
        raw_html = render_dashboard_html(raw_vm, TEMPLATES_DIR)
        assert 'data-testid="announcement-banner"' not in raw_html


def test_render_dashboard_html_announcement_escapes_html() -> None:
    board = BoardData(
        project_name="PulseBoard",
        subtitle="Demo",
        environment="CI",
        kpis=(KpiMetric(id="k1", name="Uptime", value=100, unit="%", status="ok"),),
        announcement='<script>alert("xss")</script> & <b>bold</b>',
    )
    vm = build_view_model(
        board,
        (),
        generated_at=datetime(2026, 12, 19, 16, 0, tzinfo=timezone.utc),
    )

    html = render_dashboard_html(vm, TEMPLATES_DIR)
    assert 'data-testid="announcement-banner"' in html
    assert "<script>alert" not in html
    assert "<b>bold</b>" not in html
    assert "&lt;script&gt;alert(&#34;xss&#34;)&lt;/script&gt;" in html
    assert "&amp; &lt;b&gt;bold&lt;/b&gt;" in html

