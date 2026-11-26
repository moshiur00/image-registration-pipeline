"""Build or verify the sanitized R3 Phase 9.1 data-quality closure.

The report is derived from the sealed R3 evidence.  It never opens source
images, prepared arrays, or label payloads, and it emits no pair, attempt, or
source identifiers.  The frozen pre-execution release manifest remains
immutable; Phase 8 execution is linked through its separate closure record.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
from typing import Any, Iterable, Mapping, Sequence


SCHEMA_VERSION = "week08_r3_phase9_data_quality_closure_v1"
REPORT_STATUS = "PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW"
DEFAULT_REPORT = Path("reports/week08_r3_phase9_data_quality_closure.json")
RELEASE_MANIFEST = Path("reports/pre_week08_r3_release_manifest.json")
AUTHORIZATION = Path("reports/pre_week08_r3_phase7_authorization.json")
PHASE8_CLOSURE = Path("reports/week08_r3_phase8_execution_closure.json")
FINAL_ROOT = Path("outputs/week08_r3_final")
FINAL_FILES = {
    "final_readiness_receipt": "final_readiness_receipt.json",
    "evaluation_plan": "evaluation_plan.json",
    "attempt_events": "attempt_events.jsonl",
    "scientific_records": "scientific_records.jsonl",
    "policy_decisions": "policy_decisions.json",
    "decision_seal": "decision_seal.json",
    "label_access_audit": "label_access_audit.jsonl",
    "evaluation_summary": "evaluation_summary.json",
    "track_a_table": "track_a_attempts.csv",
    "track_b_table": "track_b_pairs.csv",
}
PROHIBITED_CLAIMS = (
    "anatomical_generalization",
    "clinical_recommendation",
    "external_validity",
    "modality_wide_generalization",
    "population_generalization",
)
PRIVATE_TEXT_PATTERNS = (
    re.compile(r"\bw8-[0-9a-f]+\b", re.IGNORECASE),
    re.compile(r"\bfinal-[0-9a-f]+\b", re.IGNORECASE),
    re.compile(r"nga_106382_self_portrait_1889", re.IGNORECASE),
    re.compile(r"canonical_(?:source|case|subject|acquisition)_id", re.IGNORECASE),
    re.compile(r"sealed_labels", re.IGNORECASE),
    re.compile(r"data[\\/]holdout", re.IGNORECASE),
    re.compile(r"\.npy\b", re.IGNORECASE),
)


class ClosureError(ValueError):
    """Raised when sealed evidence fails Phase 9.1 reconciliation."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ClosureError(message)


def canonical_json(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _no_duplicate_object(pairs: Sequence[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ClosureError(f"Duplicate JSON key: {key}")
        value[key] = item
    return value


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_no_duplicate_object)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ClosureError(f"Cannot read JSON {path}: {exc}") from exc
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, 1):
            require(bool(line.strip()), f"Blank JSONL row in {path} at line {number}")
            value = json.loads(line, object_pairs_hook=_no_duplicate_object)
            require(isinstance(value, dict), f"Non-object JSONL row in {path} at line {number}")
            rows.append(value)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ClosureError(f"Cannot read JSONL {path}: {exc}") from exc
    return rows


def _verify_self_hash(value: Mapping[str, Any], field: str, label: str) -> str:
    payload = dict(value)
    recorded = payload.pop(field, None)
    require(isinstance(recorded, str) and len(recorded) == 64, f"{label} lacks {field}")
    require(canonical_sha256(payload) == recorded, f"{label} self-hash mismatch")
    return recorded


def _rate(numerator: int, denominator: int) -> dict[str, Any]:
    require(0 <= numerator <= denominator, f"Invalid rate {numerator}/{denominator}")
    return {
        "numerator": numerator,
        "denominator": denominator,
        "value": None if denominator == 0 else numerator / denominator,
    }


def _count_nonfinite(value: Any) -> int:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return 0
    if isinstance(value, (int, float)):
        return int(not math.isfinite(float(value)))
    if isinstance(value, Mapping):
        return sum(_count_nonfinite(item) for item in value.values())
    if isinstance(value, list):
        return sum(_count_nonfinite(item) for item in value)
    return 0


def _id_integrity(expected: Sequence[str], observed: Sequence[str]) -> dict[str, Any]:
    expected_counts = Counter(expected)
    observed_counts = Counter(observed)
    return {
        "expected": len(expected),
        "observed": len(observed),
        "duplicate_expected": sum(count - 1 for count in expected_counts.values() if count > 1),
        "duplicate_observed": sum(count - 1 for count in observed_counts.values() if count > 1),
        "missing": len(set(expected_counts) - set(observed_counts)),
        "unexpected": len(set(observed_counts) - set(expected_counts)),
        "exact_set_match": set(expected_counts) == set(observed_counts),
    }


def _validated_utc(value: str) -> str:
    require(isinstance(value, str) and value.endswith("Z"), "generated_utc must be UTC")
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ClosureError("generated_utc is invalid") from exc
    return value


def _validate_public_report(report: Mapping[str, Any]) -> None:
    text = canonical_json(report)
    for pattern in PRIVATE_TEXT_PATTERNS:
        require(pattern.search(text) is None, f"Private evidence leaked: {pattern.pattern}")


def _file_hashes(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for semantic, filename in FINAL_FILES.items():
        path = root / FINAL_ROOT / filename
        require(path.is_file(), f"Missing sealed final evidence: {filename}")
        result[semantic] = sha256_file(path)
    return result


def _impossible_metrics(attempts: Sequence[Mapping[str, Any]]) -> int:
    invalid = 0
    for row in attempts:
        for key in ("method_runtime_ms", "total_runtime_ms", "tre_mean_px", "tre_median_px", "tre_p95_px"):
            value = row.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0):
                invalid += 1
        for key in ("valid_overlap_fraction", "dice"):
            value = row.get(key)
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1
            ):
                invalid += 1
        if row.get("estimated_transform_present") is False and row.get("valid_overlap_fraction") is not None:
            invalid += 1
    return invalid


def build_report(root: Path, *, generated_utc: str) -> dict[str, Any]:
    root = root.resolve()
    release_path = root / RELEASE_MANIFEST
    authorization_path = root / AUTHORIZATION
    phase8_path = root / PHASE8_CLOSURE
    release = load_json(release_path)
    authorization = load_json(authorization_path)
    phase8 = load_json(phase8_path)
    require(release.get("status") == "G5_PASS", "Frozen R3 release manifest is not G5_PASS")
    require(authorization.get("decision") == "APPROVED", "R3 G7 authorization is not approved")
    require(phase8.get("status") == "PHASE8_COMPLETED_ARCHIVED", "R3 Phase 8 is not closed and archived")

    hashes = _file_hashes(root)
    final = root / FINAL_ROOT
    plan = load_json(final / FINAL_FILES["evaluation_plan"])
    events = load_jsonl(final / FINAL_FILES["attempt_events"])
    records = load_jsonl(final / FINAL_FILES["scientific_records"])
    policy = load_json(final / FINAL_FILES["policy_decisions"])
    seal = load_json(final / FINAL_FILES["decision_seal"])
    audit = load_jsonl(final / FINAL_FILES["label_access_audit"])
    summary = load_json(final / FINAL_FILES["evaluation_summary"])

    plan_sha = _verify_self_hash(plan, "plan_sha256", "evaluation plan")
    seal_sha = _verify_self_hash(seal, "seal_sha256", "decision seal")
    require(plan.get("schema_version") == "week08_evaluation_plan_v2", "Unexpected R3 plan schema")
    require(summary.get("schema_version") == "week08_evaluation_summary_v2", "Unexpected R3 summary schema")
    require(summary.get("final_evidence") is True, "Evaluation summary is not final evidence")
    require(summary.get("plan_sha256") == plan_sha, "Summary/plan linkage mismatch")
    require(summary.get("decision_seal_sha256") == seal_sha, "Summary/seal linkage mismatch")
    require(seal.get("plan_sha256") == plan_sha, "Seal/plan linkage mismatch")
    require(seal.get("attempt_events_sha256") == hashes["attempt_events"], "Attempt journal hash mismatch")
    require(seal.get("scientific_records_sha256") == hashes["scientific_records"], "Scientific-record hash mismatch")
    require(seal.get("policy_decisions_sha256") == hashes["policy_decisions"], "Policy-decision hash mismatch")
    require(plan.get("final_readiness_receipt_sha256") == hashes["final_readiness_receipt"], "Plan/readiness linkage mismatch")
    require(seal.get("final_readiness_receipt_sha256") == hashes["final_readiness_receipt"], "Seal/readiness linkage mismatch")

    tasks = plan.get("tasks")
    expected_counts = plan.get("expected_counts")
    require(isinstance(tasks, list) and isinstance(expected_counts, Mapping), "Plan tasks/counts are missing")
    planned_ids = [str(task.get("experiment_id")) for task in tasks if isinstance(task, Mapping)]
    require(len(planned_ids) == len(tasks), "Malformed planned task")
    task_integrity = _id_integrity(planned_ids, planned_ids)
    require(task_integrity["duplicate_expected"] == 0, "Duplicate planned attempt IDs")
    require(expected_counts.get("attempts") == len(tasks) == 294, "Planned attempt denominator mismatch")
    planned_pairs = {str(task["pair_id"]) for task in tasks}
    planned_sources = {str(task["source_id"]) for task in tasks}
    eligible_pairs = {str(task["pair_id"]) for task in tasks if task.get("policy_eligible") is True}
    require(expected_counts.get("pairs") == len(planned_pairs) == 150, "Planned pair denominator mismatch")
    require(expected_counts.get("sources") == len(planned_sources) == 1, "Planned source denominator mismatch")
    require(expected_counts.get("policy_eligible_pairs") == len(eligible_pairs) == 24, "Policy eligibility mismatch")

    task_by_id = {str(task["experiment_id"]): task for task in tasks}
    record_ids: list[str] = []
    record_status = Counter()
    unrecorded_failures = 0
    inconsistent_metadata = 0
    record_hashes: dict[str, str] = {}
    for index, envelope in enumerate(records):
        require(envelope.get("schema_version") == "week08_evaluator_v2", f"Unexpected record schema at {index}")
        identifier = str(envelope.get("experiment_id"))
        record_ids.append(identifier)
        task = envelope.get("task")
        record = envelope.get("record")
        require(isinstance(task, Mapping) and isinstance(record, Mapping), f"Malformed scientific record at {index}")
        if task_by_id.get(identifier) != task:
            inconsistent_metadata += 1
        status = str(record.get("execution_status"))
        require(status in {"completed", "check", "failed"}, f"Nonterminal status at {index}: {status}")
        record_status[status] += 1
        if status == "failed" and not str(record.get("failure_reason") or "").strip():
            unrecorded_failures += 1
        record_hashes[identifier] = canonical_sha256(envelope)
    record_integrity = _id_integrity(planned_ids, record_ids)
    require(record_integrity["exact_set_match"] and record_integrity["duplicate_observed"] == 0, "Scientific records do not match plan")
    require(inconsistent_metadata == 0, "Scientific record task metadata changed")
    require(unrecorded_failures == 0, "Failed attempts lack failure reasons")
    require(record_status == Counter({"completed": 280, "failed": 13, "check": 1}), "Terminal status counts changed")

    event_counts = Counter()
    event_keys = Counter()
    event_ids: set[str] = set()
    for index, event in enumerate(events):
        require(event.get("schema_version") == "week08_evaluator_v2", f"Unexpected event schema at {index}")
        identifier = str(event.get("experiment_id"))
        kind = str(event.get("event"))
        require(kind in {"attempt_started", "scientific_outcome"}, f"Unexpected event type: {kind}")
        event_counts[kind] += 1
        event_keys[(identifier, kind)] += 1
        event_ids.add(identifier)
        if kind == "scientific_outcome":
            require(event.get("record_sha256") == record_hashes.get(identifier), "Outcome event/record hash mismatch")
    require(event_ids == set(planned_ids), "Event IDs do not match plan")
    require(event_counts == Counter({"attempt_started": 294, "scientific_outcome": 294}), "Event counts changed")
    require(all(count == 1 for count in event_keys.values()), "Duplicate attempt event")
    require(len(event_keys) == 588, "Attempt event journal is incomplete")

    decisions = policy.get("decisions")
    require(isinstance(decisions, list), "Policy decisions are missing")
    decision_ids = [str(row.get("pair_id")) for row in decisions if isinstance(row, Mapping)]
    decision_integrity = _id_integrity(sorted(eligible_pairs), decision_ids)
    require(decision_integrity["exact_set_match"] and decision_integrity["duplicate_observed"] == 0, "Policy decisions do not match eligible pairs")
    decision_counts = Counter(str(row.get("decision")) for row in decisions)
    require(decision_counts == Counter({"selected": 18, "abstained": 6}), "Policy decision counts changed")

    track_a = summary.get("track_a")
    track_b = summary.get("track_b")
    require(isinstance(track_a, Mapping) and isinstance(track_b, Mapping), "Summary tracks are missing")
    attempts = track_a.get("attempts")
    pairs = track_b.get("pairs")
    require(isinstance(attempts, list) and isinstance(pairs, list), "Summary rows are missing")
    attempt_integrity = _id_integrity(planned_ids, [str(row.get("experiment_id")) for row in attempts])
    pair_integrity = _id_integrity(decision_ids, [str(row.get("pair_id")) for row in pairs])
    require(attempt_integrity["exact_set_match"] and attempt_integrity["duplicate_observed"] == 0, "Summary attempts do not match plan")
    require(pair_integrity["exact_set_match"] and pair_integrity["duplicate_observed"] == 0, "Summary pairs do not match decisions")
    summary_status = Counter(str(row.get("execution_status")) for row in attempts)
    require(summary_status == record_status, "Summary terminal statuses do not match records")
    overall_a = track_a.get("overall")
    overall_b = track_b.get("overall")
    require(isinstance(overall_a, Mapping) and isinstance(overall_b, Mapping), "Summary aggregate sections are missing")
    require(overall_a.get("status_counts") == dict(sorted(summary_status.items())), "Track A status aggregate mismatch")
    geometric_successes = sum(row.get("geometric_within_tolerance") is True for row in attempts)
    evaluable = sum(row.get("geometric_within_tolerance") is not None for row in attempts)
    infrastructure = sum(row.get("infrastructure_incident") is True for row in attempts)
    require(geometric_successes == overall_a.get("geometric_successes") == 272, "Geometric-success count changed")
    require(evaluable == overall_a.get("geometrically_evaluable_completed_attempts") == 280, "Geometrically evaluable count changed")
    require(infrastructure == 0, "Scientific infrastructure incident recorded")
    require(overall_b.get("eligible_pairs") == 24, "Track B denominator changed")
    require(overall_b.get("selected_pairs") == 18 and overall_b.get("correct_selected_pairs") == 18, "Track B selected/correct count changed")
    require(overall_b.get("abstained_pairs") == 6, "Track B abstention count changed")
    require(overall_b.get("invalid_pairs") == 0 and overall_b.get("missing_decision_pairs") == 0, "Track B invalid/missing count changed")

    require(len(audit) == 1, "Exactly one label-access event is required")
    label_event = audit[0]
    label_sha = _verify_self_hash(label_event, "event_sha256", "label-access event")
    require(label_event.get("event") == "label_open_after_verified_decision_seal", "Invalid label-access ordering")
    require(label_event.get("plan_sha256") == plan_sha and label_event.get("decision_seal_sha256") == seal_sha, "Label-access linkage mismatch")
    require(label_event.get("prior_label_access_event_count") == 0 and label_event.get("prior_evaluation_output_count") == 0, "Prior label/evaluation activity detected")
    integrity = summary.get("integrity_evidence")
    require(isinstance(integrity, Mapping), "Integrity evidence is missing")
    integrity_sha = _verify_self_hash(integrity, "evidence_sha256", "integrity evidence")
    require(integrity.get("label_access_event_sha256") == label_sha, "Integrity/label-event linkage mismatch")
    require(integrity.get("label_access_event_count") == 1, "Integrity label count changed")
    require(integrity.get("no_firewall_or_integrity_incident") is True, "Firewall/integrity incident reported")
    require(integrity.get("no_post_label_change") is True, "Post-label change reported")

    nonfinite = sum(_count_nonfinite(value) for value in (plan, events, records, policy, seal, summary))
    impossible = _impossible_metrics(attempts)
    require(nonfinite == 0, "Non-finite numeric evidence found")
    require(impossible == 0, "Impossible metric value found")

    release_id = str(release.get("release_id"))
    authorization_id = str(authorization.get("authorization_id"))
    require(authorization.get("release", {}).get("release_id") == release_id, "Authorization/release ID mismatch")
    require(authorization.get("release", {}).get("release_commit") == release.get("release_commit"), "Authorization/release commit mismatch")
    require(authorization.get("enrollment", {}).get("reviewed_commit") == release.get("g6_enrollment", {}).get("reviewed_commit"), "Authorization/G6 commit mismatch")
    recommendation = summary.get("recommendation_validation")
    require(isinstance(recommendation, Mapping), "Recommendation validation is missing")
    require(recommendation.get("outcome") == "preserve_results_keep_policy_non_deployed", "Unexpected recommendation disposition")

    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": REPORT_STATUS,
        "identity": {
            "phase": "9.1",
            "work_package": "r3_data_quality_closure",
            "generated_utc": _validated_utc(generated_utc),
            "cycle_id": release.get("cycle_id"),
            "release_id": release_id,
            "release_commit": release.get("release_commit"),
            "release_tag": release.get("release_tag"),
            "reviewed_g6_enrollment_commit": release.get("g6_enrollment", {}).get("reviewed_commit"),
            "authorization_id": authorization_id,
        },
        "privacy": {
            "classification": "tracked_sanitized_aggregate",
            "contains_raw_pixels_or_arrays": False,
            "contains_label_payload_or_ground_truth_values": False,
            "contains_pair_attempt_or_source_identifiers": False,
            "contains_transforms_or_method_diagnostics": False,
            "contains_private_archive_member_inventory": False,
        },
        "claim_scope": {
            "scope": "source_specific_software_evidence_only",
            "prohibited_claims": list(PROHIBITED_CLAIMS),
            "recommendation_disposition": recommendation.get("outcome"),
        },
        "data_quality_checks": {
            "planned_attempt_id_integrity": task_integrity,
            "scientific_record_id_integrity": record_integrity,
            "summary_attempt_id_integrity": attempt_integrity,
            "policy_decision_id_integrity": decision_integrity,
            "summary_policy_id_integrity": pair_integrity,
            "event_journal": {
                "rows": len(events),
                "attempt_started": event_counts["attempt_started"],
                "scientific_outcome": event_counts["scientific_outcome"],
                "duplicate_rows": sum(count - 1 for count in event_keys.values()),
                "missing_rows": 588 - len(event_keys),
            },
            "non_finite_numeric_values": nonfinite,
            "impossible_metric_values": impossible,
            "inconsistent_task_metadata": inconsistent_metadata,
            "unrecorded_failures": unrecorded_failures,
            "label_access_events": len(audit),
            "label_access_after_verified_decision_seal": True,
            "no_post_label_change": True,
        },
        "scope_reconciliation": {
            "sources": len(planned_sources),
            "prepared_pairs": len(planned_pairs),
            "planned_attempts": len(tasks),
            "policy_eligible_pairs": len(eligible_pairs),
        },
        "attempt_reconciliation": {
            "planned_attempts": len(tasks),
            "attempted": len(records),
            "terminal_records": len(records),
            "status_counts": dict(sorted(record_status.items())),
            "valid_ground_truth_attempts": int(overall_a.get("valid_gt_attempts")),
            "geometrically_evaluable_completed_attempts": evaluable,
            "geometric_successes": geometric_successes,
            "execution_completion_rate": _rate(record_status["completed"], len(tasks)),
            "geometric_success_rate": _rate(geometric_successes, int(overall_a.get("valid_gt_attempts"))),
            "conditional_accuracy": _rate(geometric_successes, evaluable),
            "scientific_infrastructure_incident_rate": _rate(infrastructure, len(tasks)),
        },
        "policy_reconciliation": {
            "eligible_pairs": 24,
            "decision_records": len(decisions),
            "decision_counts": {
                "selected": decision_counts["selected"],
                "abstained": decision_counts["abstained"],
                "invalid": 0,
                "missing": 0,
            },
            "correct_selected_pairs": 18,
            "coverage": _rate(18, 24),
            "abstention_rate": _rate(6, 24),
            "selective_correctness": _rate(18, 18),
        },
        "infrastructure": {
            "prepare_invocations": 1,
            "authorized_scientific_sequences": 1,
            "resumes": 0,
            "scientific_infrastructure_incidents": 0,
        },
        "hash_bindings": {
            "frozen_release_manifest_file_sha256": sha256_file(release_path),
            "g7_authorization_file_sha256": sha256_file(authorization_path),
            "phase8_execution_closure_file_sha256": sha256_file(phase8_path),
            "plan_sha256": plan_sha,
            "decision_seal_sha256": seal_sha,
            "integrity_evidence_sha256": integrity_sha,
            "label_access_event_sha256": label_sha,
            **{f"{name}_file_sha256": value for name, value in sorted(hashes.items())},
        },
        "reporting_correction": {
            "classification": "versioned_reporting_only_correction",
            "preserved_original_bundle": True,
            "observed_defect": "The frozen R3 reporting bundle looked up uppercase CHECK while v2 evidence records lowercase check.",
            "original_overall_status_sum": 293,
            "sealed_overall_status_sum": 294,
            "corrected_status_counts": {"completed": 280, "check": 1, "failed": 13},
            "scientific_outcomes_or_recommendation_changed": False,
        },
        "integrity": {
            "all_planned_attempts_accounted_for": True,
            "all_policy_decisions_accounted_for": True,
            "decision_and_label_linkage_verified": True,
            "hash_bindings_verified": True,
            "privacy_boundary_verified": True,
            "no_scientific_infrastructure_incident": True,
            "no_post_label_tuning": True,
            "technical_data_quality_status": "PASS",
            "g8_status": "IN_PROGRESS",
        },
        "review": {
            "developer_analyst": {"status": "COMPLETE", "basis": "deterministic aggregate reconciliation"},
            "scientific_reviewer": {"status": "PENDING"},
            "release_reviewer": {"status": "PENDING"},
        },
        "limitations": [
            "The evaluation contains one independent source and synthetic-after-freeze ground truth; external validity is not established.",
            "There is no independent real verified-ground-truth subset.",
            "Only 18 policy pairs were selected, below the preregistered minimum of 20, and repeated-pattern coverage was zero; the policy remains non-deployed.",
            "The preserved reporting status-count defect is corrected only in versioned Phase 9 outputs and does not change sealed scientific outcomes.",
        ],
        "next": "Phase 9.2 reproducible tables and figures, followed by named G8 scientific and release review.",
    }
    _validate_public_report(report)
    report["report_payload_sha256"] = canonical_sha256(report)
    return report


def write_report(path: Path, report: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)


def verify_report(path: Path, root: Path) -> dict[str, Any]:
    recorded = load_json(path)
    require(recorded.get("schema_version") == SCHEMA_VERSION, "Unexpected Phase 9.1 schema")
    generated = recorded.get("identity", {}).get("generated_utc")
    require(isinstance(generated, str), "Tracked Phase 9.1 report lacks generated_utc")
    payload = dict(recorded)
    reported_hash = payload.pop("report_payload_sha256", None)
    require(reported_hash == canonical_sha256(payload), "Phase 9.1 report self-hash mismatch")
    expected = build_report(root, generated_utc=generated)
    require(recorded == expected, "Tracked Phase 9.1 report differs from sealed evidence")
    return recorded


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--write", action="store_true")
    action.add_argument("--check", action="store_true")
    parser.add_argument("--generated-utc")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.root.resolve()
    output = args.output if args.output.is_absolute() else root / args.output
    if args.check:
        report = verify_report(output, root)
    else:
        generated = args.generated_utc
        require(bool(generated), "--generated-utc is required with --write")
        report = build_report(root, generated_utc=generated)
        write_report(output, report)
    print(json.dumps({"status": "PASS", "report_payload_sha256": report["report_payload_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
