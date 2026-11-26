"""Tests for the R3r6 Phase 8 evidence closure and private archive."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/week08_r3_phase8_closure.py"
SPEC = importlib.util.spec_from_file_location("week08_r3_phase8_closure_test", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
closure = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = closure
SPEC.loader.exec_module(closure)


def test_live_evidence_reconciles_exact_authorized_run() -> None:
    facts = closure.validate_run_evidence(ROOT)
    assert facts["prepared_pairs"] == 150
    assert facts["planned_attempts"] == 294
    assert facts["status_counts"] == {"check": 1, "completed": 280, "failed": 13}
    assert sum(facts["status_counts"].values()) == facts["planned_attempts"]
    assert facts["geometric_successes"] == 272
    assert facts["scientific_infrastructure_incidents"] == 0
    assert facts["policy_decisions"] == 24
    assert facts["selected_pairs"] == facts["correct_selected_pairs"] == 18
    assert facts["abstained_pairs"] == 6
    assert facts["coverage"] == 0.75
    assert facts["selective_correctness"] == 1.0
    assert facts["selective_correctness_wilson_lower_95"] == 0.824121


def test_tracked_closure_and_private_archive_verify() -> None:
    report = closure.verify_closure(ROOT)
    assert report["status"] == "PHASE8_COMPLETED_ARCHIVED"
    assert report["gate_state"] == {
        "G5": "PASS",
        "G6": "PASS",
        "G7": "PASS_CONSUMED_COMPLETED",
        "G8": "PENDING_PHASE9_AND_NAMED_HUMAN_SIGNOFF",
    }
    archive = report["private_evidence_archive"]
    assert archive["file_count"] == 322
    assert archive["total_source_bytes"] == 15_571_533
    assert archive["file_set_sha256"] == closure.EXPECTED_FILE_SET_SHA256
    assert archive["root_counts"] == closure.EXPECTED_ROOT_COUNTS
    assert archive["extension_counts"] == closure.EXPECTED_EXTENSION_COUNTS
    assert archive["archive_members_verified"] is True
    assert archive["workspace_file_set_verified_unchanged"] is True
    assert "files" not in archive


def test_repeated_archive_build_is_byte_identical() -> None:
    first = closure.build_private_archive(ROOT, closure.RUN_ID_DEFAULT)
    second = closure.build_private_archive(ROOT, closure.RUN_ID_DEFAULT)
    assert first == second
    assert first["sha256"] == "e0cf64720eb9e1a10269e552297e2d274eab5dc41dd94a4501e8f808f9477770"


def test_public_report_is_sanitized_and_discloses_reporting_correction() -> None:
    report = closure.load_json(ROOT / closure.DEFAULT_REPORT)
    text = closure.canonical_json(report)
    assert "w8-" not in text
    assert re.search(r"\bfinal-[0-9a-f]{8,}\b", text) is None
    assert "sealed_labels" not in text
    assert ".npy" not in text
    disposition = report["reporting_bundle_disposition"]
    assert disposition["preserved_unchanged"] is True
    assert disposition["known_reporting_only_defect"] == "lowercase_check_status_omitted_from_two_display_rows"
    assert disposition["sealed_outcomes_or_recommendation_affected"] is False
    assert report["outcome"]["recommendation_disposition"] == "preserve_results_keep_policy_non_deployed"
    assert report["claim_scope"]["policy_deployed"] is False


def test_report_tampering_fails_closed(tmp_path: Path) -> None:
    report = closure.load_json(ROOT / closure.DEFAULT_REPORT)
    report["outcome"]["track_a"]["geometric_successes"] += 1
    tampered = tmp_path / "tampered.json"
    tampered.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with pytest.raises(closure.ClosureError, match="self-hash mismatch"):
        closure.verify_closure(ROOT, tampered)


def test_private_manifest_tampering_fails_closed(tmp_path: Path) -> None:
    report = closure.load_json(ROOT / closure.DEFAULT_REPORT)
    archive = report["private_evidence_archive"]
    archive_path = ROOT / archive["path"]
    manifest = closure.load_json(ROOT / archive["private_manifest_path"])
    manifest["files"][0]["sha256"] = "0" * 64
    tampered = tmp_path / "manifest.json"
    tampered.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with pytest.raises(closure.ClosureError, match="self-hash mismatch"):
        closure.verify_private_archive(ROOT, archive_path, tampered)


@pytest.mark.parametrize(
    "unsafe",
    ["../escape", "/absolute", "C:/drive", "outputs\\bad", "outputs/../bad"],
)
def test_unsafe_archive_paths_are_rejected(unsafe: str) -> None:
    with pytest.raises(closure.ClosureError, match="archive path"):
        closure._safe_relative(unsafe)


def test_public_sanitizer_rejects_private_identifier() -> None:
    with pytest.raises(closure.ClosureError, match="Private identifier"):
        closure._validate_public_sanitization({"leak": "w8-000cc8af4dcd44a32dce0c5d"})
