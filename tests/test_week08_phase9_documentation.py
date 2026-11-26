from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def read_json(relative: str) -> dict:
    return json.loads(read_text(relative))


def test_readme_reports_current_r3_outcome_and_historical_r2_boundary():
    readme = read_text("README.md")
    assert "## Week 8 final evaluation and analysis" in readme
    current = " ".join(readme.split("## Week 7:", 1)[0].split())
    assert "280 completed, 1 CHECK, and 13 failed" in current
    assert "Geometric success was 272/294 (92.52%)" in current
    assert "Track B selected 18/24 eligible pairs and abstained on 6/24" in current
    assert "NOT_EVALUABLE_NO_COMMON_THRESHOLD" in current
    assert "recommendation policy remains non-deployed" in current
    assert "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF" in current
    assert "The earlier R2 run" in current
    assert "immutable historical evidence" in current
    assert "week08_r3_phase9_scientific_review.json" in current
    assert "Phase 6 independent-source enrollment is next; Week 8 not run" not in readme
    assert "Planned; blocked pending pre-Week 8 gates" not in readme


def test_reproduction_guide_separates_public_and_authorized_scientific_checks():
    guide = read_text("docs/REPRODUCTION_GUIDE.md")
    assert "## Week 8 R3 archived-run and scientific-review verification" in guide
    assert "## Historical R2 archived-run and scientific-review verification" in guide
    assert "week08_r3_phase8_closure.py --check" in guide
    assert "week08_r3_phase9_data_quality_closure.py --check" in guide
    assert "week08_r3_phase9_final_analysis.py --check" in guide
    assert "week08_r3_phase9_scientific_review.py --check" in guide
    assert "week08_r3_public_release.py check" in guide
    assert "### Public or lightweight checkout" in guide
    assert "### Authorized attached sealed evidence" in guide
    assert "tests\\test_week08_phase9_final_analysis.py" in guide
    assert "tests\\test_week08_phase9_scientific_review_audit.py" in guide
    assert "week08_phase9_data_quality_closure.py --check" in guide
    assert "week08_phase9_final_analysis.py --check" in guide
    assert "week08_phase9_scientific_review_audit.py --check" in guide
    assert "do not execute registration or evaluation" in guide
    assert "Never use `week08_prepare_holdout.py`" in guide


def test_maintained_gate_register_is_current_and_g8_awaits_human_signoff():
    plan = read_text("docs/PRE_WEEK08_INTEGRATION_PLAN.md")
    assert "R3 PHASE 9 AUTOMATED REVIEW PASSED; NAMED HUMAN G8 SIGNOFF PENDING" in plan
    assert "**Revision date:** 2026-11-27" in plan
    for gate in range(8):
        assert f"| G{gate} " in plan
        gate_row = next(line for line in plan.splitlines() if line.startswith(f"| G{gate} "))
        assert "| PASSED |" in gate_row
    g8_row = next(line for line in plan.splitlines() if line.startswith("| G8 "))
    assert "| IN PROGRESS |" in g8_row
    assert "policy remains non-deployed" in plan
    assert "week08_r3_phase9_scientific_review.json" in plan
    assert "No rerun, post-label tuning, or broader claim" in plan
    assert "Complete and verify the Phase 9.3" not in plan


def test_progress_registry_tracks_r3_phase9_and_pending_human_g8():
    registry = read_json("reports/progress_registry.json")
    week8 = registry["weeks"]["week_08"]
    assert week8["status"] == "g8_human_signoff_pending"
    assert week8["latest_completed_phase"] == "r3_phase_9_4_automated_scientific_review"
    assert week8["final_run_status"] == "r3r6_completed_archived"
    assert week8["confirmatory_status"] == "valid_within_pre_authorized_source_specific_scope"
    assert week8["g8_status"] == "pass_pending_named_human_signoff"
    assert week8["policy_status"] == "non_deployed"
    assert week8["automated_scientific_review"] == "passed_within_claim_scope"
    assert week8["human_scientific_attestation"] == "pending"
    assert week8["release_review"] == "pending_named_human_signoff"
    assert week8["fresh_holdout_required_for_any_future_evaluation"] is True

    integration = registry["pre_week08_integration"]
    assert integration["phase_9_3_documentation"]["status"] == "complete"
    assert integration["phase_9_3_documentation"]["frozen_methods_changed"] is False
    assert integration["phase_9_3_documentation"]["frozen_policy_changed"] is False
    phase94 = integration["phase_9_4_scientific_review_finding"]
    assert phase94["status"] == "complete_blocking_finding"
    assert phase94["supplement_tables"] == 5
    assert phase94["historical_phase8_phase9_artifacts_modified"] is False
    assert phase94["fresh_holdout_required"] is True
    r3 = integration["r3_final_cycle"]
    assert r3["status"] == "automated_scientific_review_passed_human_g8_pending"
    assert r3["track_a_attempts"] == 294
    assert r3["track_a_check"] == 1
    assert r3["track_b_selected_pairs"] == 18
    assert r3["policy_status"] == "non_deployed"
    assert integration["gate_summary"] == {
        **{f"G{gate}": "passed" for gate in range(8)},
        "G8": "pass_pending_named_human_signoff",
    }


def test_phase9_documentation_links_resolve_and_historical_manifests_remain_immutable():
    registry = read_json("reports/progress_registry.json")
    week8 = registry["weeks"]["week_08"]
    for field in (
        "release_manifest",
        "phase8_closure",
        "data_quality_closure",
        "analysis_manifest",
        "final_analysis",
        "scientific_review",
        "scientific_review_document",
    ):
        assert (ROOT / week8[field]).is_file(), field

    phase93 = registry["pre_week08_integration"]["phase_9_3_documentation"]
    for field in (
        "readme",
        "reproduction_guide",
        "maintained_plan",
        "report_index",
        "progress_registry",
    ):
        assert (ROOT / phase93[field]).is_file(), field

    for relative in (
        "reports/week08_phase9_data_quality_closure.json",
        "reports/week08_phase9_final_analysis.json",
    ):
        report = read_json(relative)
        assert report["status"] == "PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW"
        assert report["review"]["scientific_reviewer"]["status"] == "PENDING"
        assert report["review"]["release_reviewer"]["status"] == "PENDING"

    finding = read_json("reports/week08_phase9_scientific_review_finding.json")
    assert finding["status"] == "CONFIRMATORY_RUN_INVALID_IMPLEMENTATION_NONCONFORMANCE"
    assert finding["disposition"]["g8_status"] == "BLOCKED"
    assert finding["review"]["automated_scientific_audit"] == "FAIL"
    assert finding["review"]["named_human_scientific_attestation"] == "NOT_RECORDED"
    assert len(finding["supplement"]["artifacts"]) == 5
    for artifact in finding["supplement"]["artifacts"]:
        assert (ROOT / artifact["path"]).is_file(), artifact["path"]

    current = read_json("reports/week08_r3_phase9_scientific_review.json")
    assert current["status"] == "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF"
    assert current["scientific_disposition"]["recommendation_policy"] == "non_deployed"
    assert current["human_review"]["scientific_reviewer"]["status"] == "PENDING"
    assert current["human_review"]["release_reviewer"]["status"] == "PENDING"
