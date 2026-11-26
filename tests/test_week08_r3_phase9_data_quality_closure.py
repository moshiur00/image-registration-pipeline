from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import shutil

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/week08_r3_phase9_data_quality_closure.py"


def load_module():
    spec = importlib.util.spec_from_file_location("week08_r3_phase9_data_quality_closure_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def module():
    return load_module()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def make_project(tmp_path: Path, module) -> Path:
    project = tmp_path / "project"
    final = project / module.FINAL_ROOT
    final.mkdir(parents=True)
    for filename in module.FINAL_FILES.values():
        shutil.copy2(ROOT / module.FINAL_ROOT / filename, final / filename)
    for relative in (module.RELEASE_MANIFEST, module.AUTHORIZATION):
        destination = project / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)
    write_json(
        project / module.PHASE8_CLOSURE,
        {
            "schema_version": "week08_r3_phase8_execution_closure_v1",
            "status": "PHASE8_COMPLETED_ARCHIVED",
            "archive": {"verified": True},
        },
    )
    return project


def test_exact_r3_denominators_events_hashes_and_disposition(tmp_path: Path, module) -> None:
    project = make_project(tmp_path, module)
    report = module.build_report(project, generated_utc="2026-11-26T20:00:00Z")

    assert report["schema_version"] == "week08_r3_phase9_data_quality_closure_v1"
    assert report["status"] == "PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW"
    assert report["scope_reconciliation"] == {
        "sources": 1,
        "prepared_pairs": 150,
        "planned_attempts": 294,
        "policy_eligible_pairs": 24,
    }
    attempts = report["attempt_reconciliation"]
    assert attempts["status_counts"] == {"check": 1, "completed": 280, "failed": 13}
    assert sum(attempts["status_counts"].values()) == attempts["planned_attempts"] == 294
    assert attempts["geometric_successes"] == 272
    assert attempts["scientific_infrastructure_incident_rate"] == {
        "numerator": 0,
        "denominator": 294,
        "value": 0.0,
    }
    policy = report["policy_reconciliation"]
    assert policy["decision_records"] == policy["eligible_pairs"] == 24
    assert policy["decision_counts"] == {"selected": 18, "abstained": 6, "invalid": 0, "missing": 0}
    assert policy["selective_correctness"] == {"numerator": 18, "denominator": 18, "value": 1.0}
    checks = report["data_quality_checks"]
    assert checks["event_journal"] == {
        "rows": 588,
        "attempt_started": 294,
        "scientific_outcome": 294,
        "duplicate_rows": 0,
        "missing_rows": 0,
    }
    assert checks["label_access_events"] == 1
    assert checks["non_finite_numeric_values"] == 0
    assert checks["impossible_metric_values"] == 0
    assert len(report["hash_bindings"]) >= 17
    payload = dict(report)
    recorded = payload.pop("report_payload_sha256")
    assert module.canonical_sha256(payload) == recorded


def test_preserves_and_discloses_lowercase_check_reporting_correction(tmp_path: Path, module) -> None:
    report = module.build_report(make_project(tmp_path, module), generated_utc="2026-11-26T20:00:00Z")
    correction = report["reporting_correction"]
    assert correction["classification"] == "versioned_reporting_only_correction"
    assert correction["preserved_original_bundle"] is True
    assert correction["original_overall_status_sum"] == 293
    assert correction["sealed_overall_status_sum"] == 294
    assert correction["corrected_status_counts"] == {"completed": 280, "check": 1, "failed": 13}
    assert correction["scientific_outcomes_or_recommendation_changed"] is False


def test_write_and_check_are_byte_stable(tmp_path: Path, module) -> None:
    project = make_project(tmp_path, module)
    output = project / module.DEFAULT_REPORT
    assert module.main([
        "--root", str(project), "--write", "--generated-utc", "2026-11-26T20:00:00Z"
    ]) == 0
    original = output.read_bytes()
    assert module.main(["--root", str(project), "--check"]) == 0
    assert output.read_bytes() == original
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["privacy"]["contains_pair_attempt_or_source_identifiers"] is False


@pytest.mark.parametrize("change", ["missing_record", "duplicate_event", "nonfinite", "phase8_open"])
def test_tampering_and_incomplete_evidence_fail_closed(tmp_path: Path, module, change: str) -> None:
    project = make_project(tmp_path, module)
    final = project / module.FINAL_ROOT
    if change == "missing_record":
        path = final / module.FINAL_FILES["scientific_records"]
        rows = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(rows[:-1]) + "\n", encoding="utf-8")
    elif change == "duplicate_event":
        path = final / module.FINAL_FILES["attempt_events"]
        rows = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join([*rows, rows[0]]) + "\n", encoding="utf-8")
    elif change == "nonfinite":
        path = final / module.FINAL_FILES["evaluation_summary"]
        value = json.loads(path.read_text(encoding="utf-8"))
        value["track_a"]["attempts"][0]["method_runtime_ms"] = float("nan")
        path.write_text(json.dumps(value, allow_nan=True), encoding="utf-8")
    else:
        path = project / module.PHASE8_CLOSURE
        value = json.loads(path.read_text(encoding="utf-8"))
        value["status"] = "IN_PROGRESS"
        write_json(path, value)
    with pytest.raises(module.ClosureError):
        module.build_report(project, generated_utc="2026-11-26T20:00:00Z")


@pytest.mark.parametrize(
    "private_text",
    [
        "w8-1874e9a75a8db77483ac2068",
        "final-50aa979287d56b3e661a508f",
        "nga_106382_self_portrait_1889",
        "data/holdout/week08_r3/private.jpg",
        "sealed_labels/labels.json",
        "prepared_case.npy",
    ],
)
def test_public_report_sanitizer_rejects_private_content(module, private_text: str) -> None:
    with pytest.raises(module.ClosureError, match="Private evidence leaked"):
        module._validate_public_report({"leak": private_text})


def test_check_detects_tracked_report_tampering(tmp_path: Path, module) -> None:
    project = make_project(tmp_path, module)
    report = module.build_report(project, generated_utc="2026-11-26T20:00:00Z")
    path = project / module.DEFAULT_REPORT
    module.write_report(path, report)
    value = json.loads(path.read_text(encoding="utf-8"))
    value["attempt_reconciliation"]["geometric_successes"] = 271
    write_json(path, value)
    with pytest.raises(module.ClosureError, match="self-hash mismatch"):
        module.verify_report(path, project)
