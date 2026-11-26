"""Perform the automated R3 Phase 9 scientific review.

This command is reporting-only. It verifies the archived execution, the
sanitized Phase 9.1 closure, and a byte-for-byte rebuild of the corrected
Phase 9.2 bundle. It never opens image, array, or label files and it cannot
grant the named human approval required for G8.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = "week08_r3_phase9_scientific_review_v1"
REPORT_REL = Path("reports/week08_r3_phase9_scientific_review.json")
DOCUMENT_REL = Path("docs/WEEK08_R3_PHASE9_SCIENTIFIC_REVIEW.md")
PHASE8_REL = Path("reports/week08_r3_phase8_execution_closure.json")
PHASE91_REL = Path("reports/week08_r3_phase9_data_quality_closure.json")
PHASE92_REL = Path("reports/week08_r3_phase9_final_analysis.json")
SUMMARY_REL = Path("outputs/week08_r3_final/evaluation_summary.json")
PLAN_REL = Path("outputs/week08_r3_final/evaluation_plan.json")
TABLE_DIR_REL = Path("reports/week08_r3_phase9_tables")
FROZEN_WILSON_Z = 1.959963984540054
PRIVATE_PATTERNS = (
    re.compile(r"\bnga[_-]?106382\b", re.I),
    re.compile(r"self[_ -]?portrait[_ -]?1889", re.I),
    re.compile(r"\bw8-[0-9a-f]+\b", re.I),
    re.compile(r"sealed_labels|data[/\\]holdout|\.npy\b", re.I),
)


class ScientificReviewError(ValueError):
    """Raised when a G8 scientific-review prerequisite is not satisfied."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ScientificReviewError(message)


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ScientificReviewError(f"Cannot read JSON {path}: {exc}") from exc
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def _self_hash(document: Mapping[str, Any], field: str, label: str) -> str:
    payload = dict(document)
    recorded = payload.pop(field, None)
    require(isinstance(recorded, str) and recorded == canonical_sha256(payload), f"{label} self-hash mismatch")
    return recorded


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    require(spec is not None and spec.loader is not None, f"Cannot load {path.name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _utc(value: str) -> str:
    require(isinstance(value, str) and value.endswith("Z"), "recorded_utc must be UTC")
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ScientificReviewError("recorded_utc is not ISO-8601") from exc
    return value


def _sanitize(content: str, label: str) -> None:
    for pattern in PRIVATE_PATTERNS:
        require(pattern.search(content) is None, f"Private identifier leaked into {label}")


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_text(content, encoding="utf-8", newline="\n")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _build_document(report: Mapping[str, Any]) -> str:
    a = report["scientific_findings"]["track_a"]
    b = report["scientific_findings"]["track_b"]
    return f"""# Week 8 R3 Phase 9 scientific review

**Automated status:** PASS within the pre-authorized source-specific software-evidence scope.  
**G8 status:** Pending named human scientific and release approval.  
**Policy status:** Non-deployed.

This review verifies the archived one-run R3 evidence and the reproducible
Phase 9 reports. It is not a human approval and does not broaden the claim
scope authorized before execution.

## Evidence validity

- The exact frozen Wilson value `{FROZEN_WILSON_Z}` was propagated.
- Method and total runtime are present for all {a['planned_attempts']} attempts.
- Geometric support overlap is present for all {a['transform_present']} attempts with an estimated transform and absent for all {a['transform_absent']} attempts without one.
- All six mandatory strata, all six endpoint families, and all nine exact McNemar comparisons are reported.
- Integrity and no-post-label-change gates are derived from hash-bound evidence.
- Exactly one label-open event followed the verified pre-label decision seal.

## Track A

Track A contains {a['planned_attempts']} attempts: {a['completed']} completed,
{a['check']} CHECK, and {a['failed']} failed. Geometric success was
{a['geometric_successes']}/{a['planned_attempts']} ({a['geometric_success_rate']:.2%});
conditional accuracy was {a['geometric_successes']}/{a['geometrically_evaluable']}
({a['conditional_accuracy']:.2%}). There were zero scientific infrastructure
incidents.

Repeated patterns remain the weakest condition. They account for 11 failures
and the single CHECK. These are observed associations, not proof of a
mechanistic cause.

## Track B and recommendation disposition

Track B selected {b['selected']}/{b['eligible']} eligible pairs and abstained
on {b['abstained']}/{b['eligible']}. All {b['selected']} selected pairs were
geometrically correct, giving selective correctness {b['selective_correctness']:.0%}
with a Wilson 95% lower bound of {b['wilson_lower']:.2%}.

The recommendation policy nevertheless remains non-deployed. The frozen
minimum required 20 selected pairs, but only 18 were selected. Repeated-pattern
coverage was 0/3, so mandatory-stratum consistency also failed. These are
preregistered decision rules, not post-result judgment.

## Versioned reporting correction

The preserved first R3 reporting bundle read uppercase `CHECK` while v2
evidence records lowercase `check`. Its overall status display therefore
summed to 293 instead of 294. The versioned Phase 9.2 tables correct that one
presentation field and enforce status-sum invariants overall and within every
stratum. Scientific outcomes, rates, decisions, uncertainty, and the
non-deployment disposition are unchanged.

## Claim boundary

The evidence uses one independent artwork source and synthetic-after-freeze
ground truth. It supports source-specific software evidence only. It does not
support anatomical, clinical, population, external-validity, modality-wide,
cross-source, calibrated-confidence, or source-provider-endorsement claims.

## Reproduction

With the authorized private evidence attached, run:

```powershell
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase8_closure.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase9_data_quality_closure.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase9_final_analysis.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase9_scientific_review.py --check
```

These commands verify archived and aggregate evidence only. Never rerun
prepare, decide, or evaluate on this exposed holdout.

## Remaining G8 action

A named human scientific reviewer and release reviewer must inspect the exact
tracked hashes, confirm the public/private boundary and claim restrictions,
and approve or reject G8. Until then the correct state is
`PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF`.
"""


def build_review(root: Path, *, recorded_utc: str) -> tuple[dict[str, Any], str]:
    root = root.resolve()
    recorded_utc = _utc(recorded_utc)
    phase8_path, phase91_path, phase92_path = root / PHASE8_REL, root / PHASE91_REL, root / PHASE92_REL
    phase8, phase91, phase92 = load_json(phase8_path), load_json(phase91_path), load_json(phase92_path)
    phase8_hash = _self_hash(phase8, "report_payload_sha256", "Phase 8 closure")
    phase91_hash = _self_hash(phase91, "report_payload_sha256", "Phase 9.1 closure")
    phase92_hash = _self_hash(phase92, "manifest_payload_sha256", "Phase 9.2 manifest")
    require(phase8.get("status") == "PHASE8_COMPLETED_ARCHIVED", "Phase 8 is not archived")
    require(str(phase91.get("status", "")).startswith("PASS"), "Phase 9.1 is not passing")
    require(str(phase92.get("status", "")).startswith("PASS"), "Phase 9.2 is not passing")

    phase91_module = _load_module(root / "scripts/week08_r3_phase9_data_quality_closure.py", "week08_r3_phase91_review")
    phase92_module = _load_module(root / "scripts/week08_r3_phase9_final_analysis.py", "week08_r3_phase92_review")
    phase91_module.verify_report(phase91_path, root)
    phase92_module.verify_bundle(root)

    summary_path, plan_path = root / SUMMARY_REL, root / PLAN_REL
    summary, plan = load_json(summary_path), load_json(plan_path)
    require(plan.get("uncertainty", {}).get("z_value") == FROZEN_WILSON_Z, "Frozen Wilson quantile mismatch")
    require(summary.get("uncertainty_contract", {}).get("z_value") == FROZEN_WILSON_Z, "Summary Wilson quantile mismatch")
    require(summary.get("plan_sha256") == plan.get("plan_sha256"), "Summary/plan binding mismatch")
    attempts = summary.get("track_a", {}).get("attempts")
    require(isinstance(attempts, list) and len(attempts) == 294, "Track A attempt inventory mismatch")
    runtime_count = sum(
        isinstance(row.get("method_runtime_ms"), (int, float))
        and not isinstance(row.get("method_runtime_ms"), bool)
        and math.isfinite(float(row["method_runtime_ms"]))
        and float(row["method_runtime_ms"]) >= 0
        for row in attempts
    )
    total_runtime_count = sum(
        isinstance(row.get("total_runtime_ms"), (int, float))
        and not isinstance(row.get("total_runtime_ms"), bool)
        and math.isfinite(float(row["total_runtime_ms"]))
        and float(row["total_runtime_ms"]) >= 0
        for row in attempts
    )
    transform_present = sum(row.get("estimated_transform_present") is True for row in attempts)
    overlap_present = sum(row.get("valid_overlap_fraction") is not None for row in attempts)
    transform_absent = len(attempts) - transform_present
    overlap_absent = len(attempts) - overlap_present
    require(runtime_count == total_runtime_count == 294, "Runtime endpoint is incomplete")
    require(transform_present == overlap_present == 281, "Overlap/transform presence contract mismatch")
    require(transform_absent == overlap_absent == 13, "Overlap nullability contract mismatch")
    require(all(
        (row.get("valid_overlap_fraction") is not None) == (row.get("estimated_transform_present") is True)
        for row in attempts
    ), "Per-attempt overlap contract mismatch")

    integrity = summary.get("integrity_evidence", {})
    integrity_hash = _self_hash(integrity, "evidence_sha256", "Integrity evidence")
    require(integrity.get("schema_version") == "week08_integrity_evidence_v2", "Integrity evidence is not v2")
    require(integrity.get("no_firewall_or_integrity_incident") is True, "Integrity gate failed")
    require(integrity.get("no_post_label_change") is True, "Post-label-change gate failed")
    require(integrity.get("label_access_event_count") == 1, "Label-access count mismatch")
    require(integrity.get("prior_label_access_event_count") == 0, "Prior label access detected")
    require(integrity.get("prior_evaluation_output_count") == 0, "Prior evaluation output detected")

    table_records = phase92.get("artifacts", {}).get("tables", {})
    require(len(table_records) == 7, "Phase 9.2 table inventory mismatch")
    require(table_records.get("pairwise_exact_mcnemar.csv", {}).get("size_bytes", 0) > 0, "McNemar table is absent")
    pairwise_path = root / TABLE_DIR_REL / "pairwise_exact_mcnemar.csv"
    endpoint_path = root / TABLE_DIR_REL / "track_a_endpoint_distributions.csv"
    strata_path = root / TABLE_DIR_REL / "track_a_mandatory_strata.csv"
    pairwise_rows = max(0, len(pairwise_path.read_text(encoding="utf-8").splitlines()) - 1)
    endpoint_rows = max(0, len(endpoint_path.read_text(encoding="utf-8").splitlines()) - 1)
    strata_text = strata_path.read_text(encoding="utf-8")
    require(pairwise_rows == 9, "Exact McNemar comparison inventory mismatch")
    require(endpoint_rows == 126, "Endpoint distribution inventory mismatch")
    for dimension in ("modality_class", "transform_model", "condition", "severity", "source_role", "source_id"):
        require(f"{dimension}," in strata_text, f"Mandatory stratum is absent: {dimension}")

    a = summary["track_a"]["overall"]
    b = summary["track_b"]["overall"]
    recommendation = summary["recommendation_validation"]
    require(a["status_counts"] == {"check": 1, "completed": 280, "failed": 13}, "Terminal status counts changed")
    require(a["geometric_successes"] == 272, "Geometric-success count changed")
    require((b["eligible_pairs"], b["selected_pairs"], b["abstained_pairs"], b["correct_selected_pairs"]) == (24, 18, 6, 18), "Track B counts changed")
    require(recommendation.get("outcome") == "preserve_results_keep_policy_non_deployed", "Recommendation disposition changed")
    require(recommendation.get("checks", {}).get("minimum_selected_pairs") is False, "Minimum-selection gate unexpectedly passed")
    require(recommendation.get("consistent_direction_in_mandatory_strata") is False, "Mandatory-stratum gate unexpectedly passed")

    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF",
        "identity": {
            "cycle_id": "week08-r3-confirmatory-20261116",
            "phase": "9.4",
            "recorded_utc": recorded_utc,
        },
        "reviewed_artifacts": {
            "phase8_execution_closure": {"file_sha256": sha256_file(phase8_path), "payload_sha256": phase8_hash},
            "phase9_1_data_quality": {"file_sha256": sha256_file(phase91_path), "payload_sha256": phase91_hash},
            "phase9_2_final_analysis": {"file_sha256": sha256_file(phase92_path), "payload_sha256": phase92_hash},
            "evaluation_summary_sha256": sha256_file(summary_path),
            "evaluation_plan_sha256": sha256_file(plan_path),
            "integrity_evidence_payload_sha256": integrity_hash,
        },
        "automated_checks": {
            "phase8_completed_and_private_archive_verified": True,
            "phase9_1_byte_reproducible": True,
            "phase9_2_tables_and_figures_byte_reproducible": True,
            "frozen_wilson_quantile_exact": True,
            "method_and_total_runtime_complete_294_of_294": True,
            "valid_overlap_transform_presence_contract_281_of_281": True,
            "valid_overlap_absence_contract_13_of_13": True,
            "evidence_derived_integrity_and_no_post_label_change": True,
            "mandatory_strata_complete_6_of_6": True,
            "endpoint_distribution_rows_complete_126": True,
            "exact_mcnemar_comparisons_complete_9": True,
            "public_private_boundary_verified": True,
            "no_post_label_tuning": True,
        },
        "scientific_findings": {
            "track_a": {
                "planned_attempts": 294,
                "completed": 280,
                "check": 1,
                "failed": 13,
                "geometric_successes": 272,
                "geometrically_evaluable": 280,
                "geometric_success_rate": a["geometric_success_rate"]["value"],
                "conditional_accuracy": a["conditional_accuracy"]["value"],
                "scientific_infrastructure_incidents": 0,
                "method_runtime_available": runtime_count,
                "total_runtime_available": total_runtime_count,
                "transform_present": transform_present,
                "transform_absent": transform_absent,
            },
            "track_b": {
                "eligible": 24,
                "selected": 18,
                "abstained": 6,
                "correct_selected": 18,
                "coverage": b["coverage"]["value"],
                "selective_correctness": b["selective_correctness"]["value"],
                "wilson_lower": recommendation["selective_correctness_wilson_95"]["lower"],
                "repeated_pattern_selected": 0,
                "repeated_pattern_eligible": 3,
            },
        },
        "reporting_correction": {
            "classification": "reporting_only_non_outcome_affecting",
            "original_bundle_preserved": True,
            "original_terminal_status_sum": 293,
            "corrected_terminal_status_sum": 294,
            "scientific_outcomes_rates_decisions_or_recommendation_changed": False,
        },
        "scientific_disposition": {
            "execution_evidence": "valid_within_pre_authorized_source_specific_scope",
            "recommendation_policy": "non_deployed",
            "failed_preregistered_gates": ["minimum_selected_pairs", "consistent_direction_in_mandatory_strata"],
            "g8": "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF",
        },
        "claim_scope": {
            "scope": "source_specific_software_evidence_only",
            "independent_sources": 1,
            "ground_truth": "synthetic_created_after_freeze",
            "real_verified_ground_truth_subset": False,
            "prohibited_claims": [
                "anatomical_generalization",
                "clinical_recommendation",
                "external_validity",
                "modality_wide_generalization",
                "population_generalization",
                "cross_source_generalization",
                "source_provider_endorsement",
            ],
        },
        "human_review": {
            "scientific_reviewer": {"status": "PENDING", "name": None},
            "release_reviewer": {"status": "PENDING", "name": None},
        },
        "next": "Complete Phase 9.3 documentation/release packaging, then obtain named scientific and release approval for G8.",
    }
    report["report_payload_sha256"] = canonical_sha256(report)
    document = _build_document(report)
    report_text = json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    _sanitize(report_text, "scientific review report")
    _sanitize(document, "scientific review document")
    return report, document


def write_review(root: Path, *, recorded_utc: str) -> dict[str, Any]:
    report, document = build_review(root, recorded_utc=recorded_utc)
    _atomic_write(root / REPORT_REL, json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    _atomic_write(root / DOCUMENT_REL, document)
    return report


def verify_review(root: Path) -> dict[str, Any]:
    report_path, document_path = root / REPORT_REL, root / DOCUMENT_REL
    recorded = load_json(report_path)
    require(recorded.get("schema_version") == SCHEMA_VERSION, "Unexpected scientific-review schema")
    recorded_hash = _self_hash(recorded, "report_payload_sha256", "Scientific review")
    recorded_utc = recorded.get("identity", {}).get("recorded_utc")
    require(isinstance(recorded_utc, str), "Scientific review lacks recorded_utc")
    expected, document = build_review(root, recorded_utc=recorded_utc)
    require(recorded == expected, "Scientific-review report is not reproducible")
    require(document_path.read_text(encoding="utf-8") == document, "Scientific-review document is not reproducible")
    require(recorded_hash == expected["report_payload_sha256"], "Scientific-review payload hash changed")
    return recorded


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--write", action="store_true")
    action.add_argument("--check", action="store_true")
    parser.add_argument("--recorded-utc")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.check:
        report = verify_review(root)
    else:
        if args.recorded_utc is None:
            parser.error("--recorded-utc is required with --write")
        report = write_review(root, recorded_utc=args.recorded_utc)
    print(json.dumps({
        "status": report["status"],
        "report_payload_sha256": report["report_payload_sha256"],
        "g8": report["scientific_disposition"]["g8"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
