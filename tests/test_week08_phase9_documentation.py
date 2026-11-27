from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def read_json(relative: str) -> dict:
    return json.loads(read_text(relative))


def test_readme_is_research_focused_and_preserves_final_r3_evidence():
    readme = read_text("README.md")
    current = " ".join(readme.split())
    assert "## Final controlled evaluation" in readme
    assert "## Research contributions" in readme
    assert "## Selected benchmark results" in readme
    assert "## Key findings" in readme
    assert "## Research workbench" in readme
    assert "280 completed, 1 CHECK, and 13 failed" in current
    assert "272/294 (92.52%)" in current
    assert "18/24 (75.00%)" in current
    assert "6/24 (25.00%)" in current
    assert "It reconciles 150 prepared pairs" in current
    assert "source-specific software evidence only" in current
    assert "221/240 geometric successes" in current
    assert "simulated multimodal stratum produced 51/54" in current
    assert "31/36 for occlusion" in current
    assert "22/36 for repeated patterns" in current
    assert "NOT_EVALUABLE_NO_COMMON_THRESHOLD" in current
    assert "The selection policy is **non-deployed**" in readme
    assert "Scientific and release review: complete" in current
    assert "week08_r3_g8_closure.json" in current
    assert "week08-r3-g8-20261127" in current
    assert "docs/PROJECT_HISTORY.md" in readme
    assert not any(line.startswith("## Week ") for line in readme.splitlines())
    assert "| Week | Focus | Status |" not in readme


def test_readme_keeps_key_results_and_moves_chronology_to_project_history():
    readme = read_text("README.md")
    history = read_text("docs/PROJECT_HISTORY.md")
    for expected in (
        "mean translation error 0.0544 px",
        "Multiresolution ECC passed 9/9 cases versus 7/9",
        "ORB passed 10/12 and SIFT 11/12",
        "Mutual Information passed 11/13 cases versus ECC 7/13",
        "2/2 rigid MI variants passed technical validation",
        "61/88 geometric successes",
    ):
        assert expected in readme
    assert "## Eight-week plan" in history
    assert "### R2 finding" in history
    assert "### Corrected R3 cycle" in history
    assert "Day 32 executed 963 compatible attempts" in history
    assert "Day 35 retained all 88 attempts" in history


def test_reproduction_guide_separates_public_and_authorized_scientific_checks():
    guide = read_text("docs/REPRODUCTION_GUIDE.md")
    assert "## Week 8 R3 archived-run and scientific-review verification" in guide
    assert "## Historical R2 archived-run and scientific-review verification" in guide
    assert "week08_r3_phase8_closure.py --check" in guide
    assert "week08_r3_phase9_data_quality_closure.py --check" in guide
    assert "week08_r3_phase9_final_analysis.py --check" in guide
    assert "week08_r3_phase9_scientific_review.py --check" in guide
    assert "week08_r3_g8_closure.py --check" in guide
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


def test_maintained_gate_register_records_completed_g8_closure():
    plan = read_text("docs/PRE_WEEK08_INTEGRATION_PLAN.md")
    assert "WEEK 8 R3 COMPLETE; G8 PASSED; POLICY NON-DEPLOYED" in plan
    assert "**Revision date:** 2026-11-27" in plan
    for gate in range(8):
        assert f"| G{gate} " in plan
        gate_row = next(line for line in plan.splitlines() if line.startswith(f"| G{gate} "))
        assert "| PASSED |" in gate_row
    g8_row = next(line for line in plan.splitlines() if line.startswith("| G8 "))
    assert "| PASSED |" in g8_row
    assert "policy remains non-deployed" in plan
    assert "week08_r3_g8_closure.json" in plan
    assert "week08-r3-g8-20261127" in plan
    assert "No rerun, post-label tuning" in plan
    assert "broader claim is authorized" in plan
    assert "Complete and verify the Phase 9.3" not in plan


def test_progress_registry_tracks_completed_r3_g8_closure():
    registry = read_json("reports/progress_registry.json")
    week8 = registry["weeks"]["week_08"]
    assert week8["status"] == "complete"
    assert week8["latest_completed_phase"] == "r3_g8_release_closure"
    assert week8["final_run_status"] == "r3r6_completed_archived"
    assert week8["confirmatory_status"] == "valid_within_pre_authorized_source_specific_scope"
    assert week8["g8_status"] == "passed"
    assert week8["policy_status"] == "non_deployed"
    assert week8["automated_scientific_review"] == "passed_within_claim_scope"
    assert week8["human_scientific_attestation"] == "approved_by_md_moshiur_rahman"
    assert week8["release_review"] == "approved_by_md_moshiur_rahman"
    assert week8["g8_closure"] == "reports/week08_r3_g8_closure.json"
    assert week8["final_release_tag"] == "week08-r3-g8-20261127"
    assert week8["next_work_package"] is None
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
    assert r3["status"] == "complete"
    assert r3["track_a_attempts"] == 294
    assert r3["track_a_check"] == 1
    assert r3["track_b_selected_pairs"] == 18
    assert r3["policy_status"] == "non_deployed"
    assert r3["next"] is None
    assert integration["gate_summary"] == {
        **{f"G{gate}": "passed" for gate in range(9)},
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
        "g8_closure",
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

    closure = read_json("reports/week08_r3_g8_closure.json")
    assert closure["status"] == "G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED"
    assert closure["identity"]["review_package_commit"] == (
        "1ac6cd314723c0f2605ff346b2a27c9496b86c1f"
    )
    assert closure["approvals"]["scientific_review"]["decision"] == "APPROVED"
    assert closure["approvals"]["release_closure"]["decision"] == "APPROVED"
    assert closure["final_disposition"] == {
        "claim_scope": "SOURCE_SPECIFIC_SOFTWARE_EVIDENCE_ONLY",
        "g8": "PASSED",
        "policy": "NON_DEPLOYED",
        "week08": "COMPLETE",
    }
