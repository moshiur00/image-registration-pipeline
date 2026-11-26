"""Tests for the automated R3 Phase 9 scientific review."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/week08_r3_phase9_scientific_review.py"


def load_module():
    spec = importlib.util.spec_from_file_location("week08_r3_phase94_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_report(module):
    return json.loads((ROOT / module.REPORT_REL).read_text(encoding="utf-8"))


def test_review_is_self_hashed_and_pending_named_human_signoff() -> None:
    module = load_module()
    report = load_report(module)
    payload = dict(report)
    recorded = payload.pop("report_payload_sha256")
    assert recorded == module.canonical_sha256(payload)
    assert report["status"] == "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF"
    assert report["scientific_disposition"]["g8"] == "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF"
    assert report["human_review"] == {
        "release_reviewer": {"name": None, "status": "PENDING"},
        "scientific_reviewer": {"name": None, "status": "PENDING"},
    }


def test_all_automated_checks_pass_with_exact_endpoint_contract() -> None:
    module = load_module()
    report = load_report(module)
    assert report["automated_checks"]
    assert all(report["automated_checks"].values())
    track_a = report["scientific_findings"]["track_a"]
    assert (track_a["planned_attempts"], track_a["completed"], track_a["check"], track_a["failed"]) == (294, 280, 1, 13)
    assert track_a["method_runtime_available"] == 294
    assert track_a["total_runtime_available"] == 294
    assert (track_a["transform_present"], track_a["transform_absent"]) == (281, 13)
    assert report["automated_checks"]["exact_mcnemar_comparisons_complete_9"] is True


def test_policy_remains_non_deployed_for_preregistered_reasons() -> None:
    module = load_module()
    report = load_report(module)
    track_b = report["scientific_findings"]["track_b"]
    assert (track_b["eligible"], track_b["selected"], track_b["abstained"], track_b["correct_selected"]) == (24, 18, 6, 18)
    assert track_b["coverage"] == 0.75
    assert track_b["selective_correctness"] == 1.0
    assert track_b["repeated_pattern_selected"] == 0
    assert report["scientific_disposition"]["recommendation_policy"] == "non_deployed"
    assert report["scientific_disposition"]["failed_preregistered_gates"] == [
        "minimum_selected_pairs",
        "consistent_direction_in_mandatory_strata",
    ]


def test_reporting_correction_is_disclosed_as_outcome_neutral() -> None:
    module = load_module()
    correction = load_report(module)["reporting_correction"]
    assert correction["original_bundle_preserved"] is True
    assert correction["original_terminal_status_sum"] == 293
    assert correction["corrected_terminal_status_sum"] == 294
    assert correction["scientific_outcomes_rates_decisions_or_recommendation_changed"] is False


def test_public_review_document_preserves_claim_boundary_and_has_no_private_ids() -> None:
    module = load_module()
    document = (ROOT / module.DOCUMENT_REL).read_text(encoding="utf-8")
    assert "source-specific software evidence" in document
    assert "Non-deployed" in document
    assert "18 were selected" in document
    assert "0/3" in document
    assert "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF" in document
    module._sanitize(document, "review document")
    module._sanitize((ROOT / module.REPORT_REL).read_text(encoding="utf-8"), "review report")


def test_self_hash_tampering_fails_closed() -> None:
    module = load_module()
    report = load_report(module)
    report["status"] = "G8_PASS"
    with pytest.raises(module.ScientificReviewError, match="self-hash mismatch"):
        module._self_hash(report, "report_payload_sha256", "tampered review")


@pytest.mark.skipif(not (ROOT / "outputs/week08_r3_final/evaluation_summary.json").is_file(), reason="restricted sealed evidence is not attached")
def test_private_scientific_review_rebuild_is_byte_identical() -> None:
    module = load_module()
    rebuilt, document = module.build_review(ROOT, recorded_utc="2026-11-26T23:10:00Z")
    assert rebuilt == load_report(module)
    assert document == (ROOT / module.DOCUMENT_REL).read_text(encoding="utf-8")
    assert module.verify_review(ROOT) == rebuilt

