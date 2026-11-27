"""Consistency checks for the R3 Phase 9 documentation and status records."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_readme_reports_current_r3_outcome_without_deployment_claim() -> None:
    text = read("README.md")
    compact = " ".join(text.split())
    assert "280 completed, 1 CHECK, and 13 failed" in compact
    assert "272/294" in text
    assert "18/24" in text
    assert "G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED" in text
    assert "recommendation policy remains" in compact
    assert "one independently enrolled artwork source" in compact
    assert "does not support anatomical, clinical" in compact
    assert "source-specific software evidence only" in compact
    assert "Project development history" in text
    assert not any(line.startswith("## Week ") for line in text.splitlines())


def test_progress_registry_records_current_r3_gate_state() -> None:
    registry = json.loads(read("reports/progress_registry.json"))
    week = registry["weeks"]["week_08"]
    assert week["status"] == "complete"
    assert week["g8_status"] == "passed"
    assert week["track_a"] == {
        "attempted": 294,
        "completed": 280,
        "check": 1,
        "failed": 13,
        "geometric_successes": 272,
    }
    assert week["track_b"]["selected_pairs"] == 18
    assert week["track_b"]["abstained_pairs"] == 6
    assert week["policy_status"] == "non_deployed"
    assert week["r3_cycle"]["evaluation_runs"] == 1
    assert week["g8_closure"] == "reports/week08_r3_g8_closure.json"
    assert week["final_release_tag"] == "week08-r3-g8-20261127"
    assert registry["pre_week08_integration"]["gate_summary"]["G8"] == "passed"


def test_final_analysis_and_scientific_review_state_exact_limitations() -> None:
    analysis = read("docs/WEEK08_R3_FINAL_ANALYSIS.md")
    review = read("docs/WEEK08_R3_PHASE9_SCIENTIFIC_REVIEW.md")
    for text in (analysis, review):
        assert "source-specific software evidence" in text
        assert "non-deployed" in text.lower()
        assert "0/3" in text
        assert "named human" in text.lower()
        assert "rerun" in text.lower()
    assert "NOT_EVALUABLE_NO_COMMON_THRESHOLD" in analysis
    assert "lowercase `check`" in analysis


def test_reproduction_guide_uses_read_only_r3_commands() -> None:
    guide = read("docs/REPRODUCTION_GUIDE.md")
    section = guide.split("## Historical R2", 1)[0]
    assert "week08_r3_phase8_closure.py --check" in section
    assert "week08_r3_phase9_data_quality_closure.py --check" in section
    assert "week08_r3_phase9_final_analysis.py --check" in section
    assert "week08_r3_phase9_scientific_review.py --check" in section
    assert "week08_r3_g8_closure.py --check" in section
    assert "week08_r3_public_release.py check" in section
    assert "prepare, decide, or evaluate again" in section


def test_presentation_and_demo_preserve_safety_boundary() -> None:
    presentation = read("docs/WEEK08_R3_PRESENTATION.md")
    demo = read("docs/WEEK08_R3_DEMO_REHEARSAL.md")
    assert "18/24" in presentation and "0/3" in presentation
    assert "Policy remains non-deployed" in presentation
    assert "Never run prepare, decide,\nor evaluate" in demo
    assert "phase9_final_analysis.py --check" in demo
    assert "phase9_scientific_review.py --check" in demo
    assert "6 minutes 30 seconds" in demo


def test_every_r3_public_artifact_linked_by_manifests_exists() -> None:
    phase92 = json.loads(read("reports/week08_r3_phase9_final_analysis.json"))
    for section in ("tables", "figures"):
        for record in phase92["artifacts"][section].values():
            assert (ROOT / record["path"]).is_file()
    public = json.loads(read("reports/week08_r3_public_release_manifest.json"))
    assert public["archive"]["file_count"] == len(public["files"]) == 22
    assert all((ROOT / record["path"]).is_file() for record in public["files"])

