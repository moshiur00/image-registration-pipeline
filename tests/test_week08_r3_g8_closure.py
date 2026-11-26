"""Tests for the named-human Week 8 R3 G8 closure."""

from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/week08_r3_g8_closure.py"


def load_module():
    spec = importlib.util.spec_from_file_location("week08_r3_g8_closure_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_report(module):
    return json.loads((ROOT / module.REPORT_REL).read_text(encoding="utf-8"))


def test_closure_is_self_hashed_and_records_final_disposition() -> None:
    module = load_module()
    report = load_report(module)
    payload = dict(report)
    recorded = payload.pop("closure_payload_sha256")
    assert recorded == module.canonical_sha256(payload)
    assert report["schema_version"] == "week08_r3_g8_closure_v1"
    assert report["status"] == "G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED"
    assert report["final_disposition"] == {
        "claim_scope": "SOURCE_SPECIFIC_SOFTWARE_EVIDENCE_ONLY",
        "g8": "PASSED",
        "policy": "NON_DEPLOYED",
        "week08": "COMPLETE",
    }


def test_both_verbatim_role_specific_approvals_are_bound() -> None:
    module = load_module()
    approvals = load_report(module)["approvals"]
    scientific = approvals["scientific_review"]
    release = approvals["release_closure"]
    assert scientific["statement"] == module.SCIENTIFIC_APPROVAL
    assert release["statement"] == module.RELEASE_APPROVAL
    assert scientific["name"] == release["name"] == "Md Moshiur Rahman"
    assert scientific["role"] == "scientific reviewer"
    assert release["role"] == "release reviewer"
    assert scientific["decision"] == release["decision"] == "APPROVED"
    for approval in approvals.values():
        assert approval["reviewed_commit"] == module.REVIEWED_COMMIT
        assert approval["statement_sha256"] == module.sha256_bytes(approval["statement"].encode("utf-8"))


def test_reviewed_commit_tree_and_artifacts_are_exact() -> None:
    module = load_module()
    report = load_report(module)
    assert report["identity"]["review_package_commit"] == module.REVIEWED_COMMIT
    assert report["identity"]["review_package_tree"] == module.REVIEWED_TREE
    tree = subprocess.check_output(
        ["git", "-c", f"safe.directory={ROOT.as_posix()}", "rev-parse", f"{module.REVIEWED_COMMIT}^{{tree}}"],
        cwd=ROOT,
        text=True,
    ).strip()
    assert tree == module.REVIEWED_TREE
    assert set(report["artifact_bindings"]) == set(module.ARTIFACTS)
    for name, record in report["artifact_bindings"].items():
        assert record == module.ARTIFACTS[name]
        assert module.sha256_file(ROOT / record["path"]) == record["workspace_file_sha256"]


def test_archives_tests_and_scientific_outcomes_are_frozen() -> None:
    module = load_module()
    report = load_report(module)
    private = report["archive_bindings"]["restricted_private_evidence"]
    public = report["archive_bindings"]["sanitized_public_evidence"]
    assert (private["file_count"], private["archive_sha256"]) == (
        322,
        "e0cf64720eb9e1a10269e552297e2d274eab5dc41dd94a4501e8f808f9477770",
    )
    assert (public["file_count"], public["archive_sha256"]) == (
        22,
        "dce21cb183a03494f5be97e5e69c76e2cf88f562f1a212e3c03c7851902aa29d",
    )
    assert report["validation"]["review_package_suite"] == {
        "tests_collected": 834,
        "tests_failed": 0,
        "tests_passed": 831,
        "tests_skipped_expected": 3,
    }
    assert report["validation"]["g8_closure_suite"] == {
        "tests_collected": 842,
        "tests_failed": 0,
        "tests_passed": 839,
        "tests_skipped_expected": 3,
    }
    assert report["outcome"]["track_a"] == {
        "attempts": 294,
        "check": 1,
        "completed": 280,
        "failed": 13,
        "geometric_successes": 272,
    }
    assert report["outcome"]["recommendation_policy"] == "NON_DEPLOYED"


def test_claim_restrictions_and_no_rerun_authority_are_explicit() -> None:
    module = load_module()
    report = load_report(module)
    prohibited = set(report["claim_scope"]["prohibited_claims"])
    assert {"clinical_recommendation", "external_validity", "cross_source_generalization"} <= prohibited
    not_authorized = set(report["explicitly_not_authorized"])
    assert {
        "source_publication_or_redistribution",
        "NGA_endorsement",
        "policy_deployment",
        "another_evaluation_run",
        "post_label_tuning",
    } <= not_authorized
    assert report["release"]["authorized_tag_name"] == "week08-r3-g8-20261127"
    assert report["release"]["tag_target"] == "closure_commit_containing_this_record"


def test_reporting_correction_remains_outcome_neutral() -> None:
    module = load_module()
    correction = load_report(module)["reporting_correction"]
    assert correction["accepted"] is True
    assert correction["original_terminal_status_sum"] == 293
    assert correction["corrected_terminal_status_sum"] == 294
    assert correction["scientific_outcomes_rates_decisions_or_recommendation_changed"] is False


def test_closure_document_is_reproducible_and_states_final_boundary() -> None:
    module = load_module()
    document = (ROOT / module.DOCUMENT_REL).read_text(encoding="utf-8")
    assert "G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED" in document
    assert "week08-r3-g8-20261127" in document
    assert "18 selections did not meet" in document
    assert "0/3" in document
    assert "does not authorize source publication or redistribution" in document
    assert module.verify_closure(ROOT) == load_report(module)


def test_self_hash_tampering_fails_closed() -> None:
    module = load_module()
    report = load_report(module)
    report["final_disposition"]["policy"] = "DEPLOYED"
    payload = dict(report)
    recorded = payload.pop("closure_payload_sha256")
    assert recorded != module.canonical_sha256(payload)
