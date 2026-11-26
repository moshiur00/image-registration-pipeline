"""Build and verify the sanitized R3 Phase 9.2 analysis bundle.

This reporting-only layer preserves and verifies the frozen R3 reporting
bundle, discloses its lowercase ``check`` presentation defect, and emits
versioned corrected aggregates. It never opens pixels, arrays, or labels.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import importlib.util
import io
import json
import math
import os
import re
import shutil
import tempfile
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = "week08_r3_phase9_final_analysis_v1"
SUMMARY_REL = Path("outputs/week08_r3_final/evaluation_summary.json")
PLAN_REL = Path("outputs/week08_r3_final/evaluation_plan.json")
ORIGINAL_TABLE_DIR_REL = Path("outputs/week08_r3_final/reporting_tables")
ORIGINAL_MANIFEST_REL = Path("outputs/week08_r3_final/reporting_manifest.json")
PHASE91_REL = Path("reports/week08_r3_phase9_data_quality_closure.json")
TABLE_DIR_REL = Path("reports/week08_r3_phase9_tables")
FIGURE_DIR_REL = Path("docs/figures/week08_r3_phase9")
MANIFEST_REL = Path("reports/week08_r3_phase9_final_analysis.json")
TABLE_FILES = (
    "track_a_overall.csv", "track_a_mandatory_strata.csv",
    "track_a_endpoint_distributions.csv", "pairwise_exact_mcnemar.csv",
    "track_b_overall.csv", "track_b_mandatory_strata.csv",
    "runtime_failure_similarity.csv",
)
FIGURE_FILES = (
    "track_a_overall_rates.svg", "track_a_modality_rates.svg",
    "track_a_condition_rates.svg", "track_a_method_runtime.svg",
    "repeated_pattern_outcomes.svg", "similarity_geometry_availability.svg",
    "track_b_policy.svg",
)
FROZEN_WILSON_Z = 1.959963984540054
PRIVATE_PATTERNS = (
    re.compile(r"\bw8-[0-9a-f]+\b", re.I),
    re.compile(r"\bfinal-[0-9a-f]+\b", re.I),
    re.compile(r"\bnga[_-]?106382\b", re.I),
    re.compile(r"self[_ -]?portrait[_ -]?1889", re.I),
    re.compile(r"sealed_labels|data[/\\]holdout|\.npy\b", re.I),
)


class AnalysisError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AnalysisError(message)


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode()).hexdigest()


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
        raise AnalysisError(f"Cannot read JSON {path}: {exc}") from exc
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _load_reporting_module(root: Path):
    spec = importlib.util.spec_from_file_location("week08_r3_reporting_phase92", root / "scripts/week08_r3_reporting.py")
    require(spec is not None and spec.loader is not None, "Cannot load frozen R3 reporting module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _validate_utc(value: str) -> str:
    require(isinstance(value, str) and value.endswith("Z"), "generated_utc must be UTC")
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise AnalysisError("generated_utc is not ISO-8601") from exc
    return value


def _verify_self_hash(document: Mapping[str, Any], fields: Sequence[str], label: str) -> str:
    for field in fields:
        if isinstance(document.get(field), str):
            payload = dict(document)
            recorded = payload.pop(field)
            require(recorded == canonical_sha256(payload), f"{label} self-hash mismatch")
            return recorded
    raise AnalysisError(f"{label} lacks a supported self-hash")


def _validate_sanitized(content: bytes, label: str) -> None:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnalysisError(f"Public artifact is not UTF-8: {label}") from exc
    for pattern in PRIVATE_PATTERNS:
        require(pattern.search(text) is None, f"Private identifier leaked into {label}")


def _format_csv(value: Any) -> str:
    if value is None:
        return "NA"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        require(math.isfinite(value), "CSV contains a non-finite number")
        return f"{value:.6f}"
    return str(value)


def _csv_bytes(rows: Sequence[Mapping[str, Any]]) -> bytes:
    require(bool(rows), "Refusing to emit empty CSV")
    columns = tuple(rows[0])
    require(all(tuple(row) == columns for row in rows), "CSV columns are inconsistent")
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({column: _format_csv(row[column]) for column in columns})
    return stream.getvalue().encode()


def _status_counts(rows: Sequence[Mapping[str, Any]]) -> dict[str, int]:
    counts = Counter(str(row.get("execution_status", "")).lower() for row in rows)
    require(not (set(counts) - {"completed", "check", "failed"}), "Unexpected terminal status")
    result = {name: int(counts.get(name, 0)) for name in ("completed", "check", "failed")}
    require(sum(result.values()) == len(rows), "Terminal statuses do not reconcile")
    return result


def correct_status_counts(tables: Mapping[str, Sequence[Mapping[str, Any]]], summary: Mapping[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Correct only the frozen reporting layer's lowercase-check defect."""
    corrected = {name: [dict(row) for row in rows] for name, rows in tables.items()}
    require(set(corrected) == set(TABLE_FILES), "Corrected table inventory mismatch")
    attempts = summary.get("track_a", {}).get("attempts")
    require(isinstance(attempts, list) and attempts, "Summary lacks Track A attempts")
    require(len(corrected["track_a_overall.csv"]) == 1, "Overall table must contain one row")
    corrected["track_a_overall.csv"][0].update(_status_counts(attempts))
    overall = corrected["track_a_overall.csv"][0]
    require(overall["completed"] + overall["check"] + overall["failed"] == overall["attempts"], "Overall statuses do not equal attempts")

    sources = sorted({str(row["source_id"]) for row in attempts})
    reverse_aliases = {f"enrolled_source_{index:03d}": source for index, source in enumerate(sources, 1)}
    for row in corrected["track_a_mandatory_strata.csv"]:
        dimension, display = str(row["dimension"]), str(row["stratum"])
        value = reverse_aliases.get(display, display) if dimension == "source_id" else display
        group = [item for item in attempts if str(item.get(dimension)) == value]
        require(group, f"Missing sealed stratum: {dimension}={display}")
        row.update(_status_counts(group))
        require(row["completed"] + row["check"] + row["failed"] == row["attempts"] == len(group), f"Stratum statuses do not reconcile: {dimension}={display}")
    for row in corrected["runtime_failure_similarity.csv"]:
        require(int(row["completed"]) + int(row["check"]) + int(row["failed"]) == int(row["attempts"]), f"Method statuses do not reconcile: {row['method_id']}")
    return corrected


def _validate_real_outcome(summary: Mapping[str, Any], tables: Mapping[str, Sequence[Mapping[str, Any]]]) -> None:
    a = summary.get("track_a", {}).get("overall", {})
    b = summary.get("track_b", {}).get("overall", {})
    require(a.get("planned_attempts") == 294, "R3 attempt denominator changed")
    require(a.get("status_counts") == {"check": 1, "completed": 280, "failed": 13}, "R3 statuses changed")
    require(a.get("geometric_successes") == 272, "R3 success count changed")
    require((b.get("eligible_pairs"), b.get("selected_pairs"), b.get("abstained_pairs"), b.get("correct_selected_pairs")) == (24, 18, 6, 18), "R3 policy counts changed")
    recommendation = summary.get("recommendation_validation", {})
    require(recommendation.get("outcome") == "preserve_results_keep_policy_non_deployed", "Recommendation disposition changed")
    require(recommendation.get("checks", {}).get("minimum_selected_pairs") is False, "Selected-pair gate unexpectedly passed")
    require(recommendation.get("consistent_direction_in_mandatory_strata") is False, "Stratum-consistency gate unexpectedly passed")
    require(summary.get("uncertainty_contract", {}).get("z_value") == FROZEN_WILSON_Z, "Frozen Wilson quantile changed")
    require(len(tables["pairwise_exact_mcnemar.csv"]) == 9, "McNemar inventory is incomplete")
    require(len(tables["track_a_endpoint_distributions.csv"]) == 126, "Endpoint inventory is incomplete")
    dimensions = {str(row["dimension"]) for row in tables["track_a_mandatory_strata.csv"]}
    require(dimensions == {"modality_class", "transform_model", "condition", "severity", "source_role", "source_id"}, "Mandatory strata are incomplete")
    runtime = tables["runtime_failure_similarity.csv"]
    require(sum(int(row["method_runtime_count"]) for row in runtime) == 294, "Method runtime is incomplete")
    require(all(row["comparison_status"] == "NOT_EVALUABLE_NO_COMMON_THRESHOLD" for row in runtime), "Similarity comparison status changed")


def _bar_svg(
    title: str,
    labels: Sequence[str],
    series: Sequence[tuple[str, Sequence[float], str]],
    *,
    y_label: str,
    note: str,
    maximum: float | None = None,
) -> str:
    require(labels and series, "Figure data are empty")
    require(all(len(values) == len(labels) for _, values, _ in series), "Figure series length mismatch")
    values = [float(value) for _, group, _ in series for value in group]
    require(all(math.isfinite(value) and value >= 0 for value in values), "Figure values are invalid")
    top = max(float(maximum or 0), max(values or [0]), 1e-12)
    width, height = 960, 540
    left, upper, plot_w, plot_h = 85, 72, 847, 323
    group_w = plot_w / len(labels)
    bar_w = min(30.0, group_w * 0.72 / len(series))
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540" role="img">',
        f"<title>{html.escape(title)}</title>",
        '<rect width="960" height="540" fill="#ffffff"/>',
        f'<text x="480" y="31" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="20" font-weight="700" fill="#14213d">{html.escape(title)}</text>',
    ]
    for tick in range(6):
        value = top * tick / 5
        y = upper + plot_h - plot_h * tick / 5
        out.extend([
            f'<line x1="{left}" y1="{y:.2f}" x2="{left + plot_w}" y2="{y:.2f}" stroke="#d8dee9"/>',
            f'<text x="{left - 9}" y="{y + 4:.2f}" text-anchor="end" font-family="DejaVu Sans, sans-serif" font-size="11" fill="#4a5568">{value:.2f}</text>',
        ])
    out.extend([
        f'<line x1="{left}" y1="{upper}" x2="{left}" y2="{upper + plot_h}" stroke="#14213d"/>',
        f'<line x1="{left}" y1="{upper + plot_h}" x2="{left + plot_w}" y2="{upper + plot_h}" stroke="#14213d"/>',
        f'<text x="18" y="{upper + plot_h / 2:.2f}" transform="rotate(-90 18 {upper + plot_h / 2:.2f})" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="12" fill="#14213d">{html.escape(y_label)}</text>',
    ])
    for index, label in enumerate(labels):
        centre = left + group_w * (index + 0.5)
        start = centre - bar_w * len(series) / 2
        for series_index, (_, group, color) in enumerate(series):
            value = float(group[index])
            bar_h = plot_h * value / top
            x, y = start + series_index * bar_w, upper + plot_h - bar_h
            out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(1, bar_w - 2):.2f}" height="{bar_h:.2f}" fill="{color}"/>')
        out.append(f'<text x="{centre:.2f}" y="{upper + plot_h + 16}" transform="rotate(38 {centre:.2f} {upper + plot_h + 16})" text-anchor="start" font-family="DejaVu Sans, sans-serif" font-size="10" fill="#263238">{html.escape(str(label))}</text>')
    legend_x = left
    for name, _, color in series:
        out.extend([
            f'<rect x="{legend_x}" y="47" width="12" height="12" fill="{color}"/>',
            f'<text x="{legend_x + 17}" y="57" font-family="DejaVu Sans, sans-serif" font-size="11" fill="#263238">{html.escape(name)}</text>',
        ])
        legend_x += 28 + 7 * len(name)
    out.extend([
        f'<text x="{left}" y="520" font-family="DejaVu Sans, sans-serif" font-size="11" fill="#4a5568">{html.escape(note)}</text>',
        "</svg>",
    ])
    return "\n".join(out) + "\n"


def build_figures(summary: Mapping[str, Any], tables: Mapping[str, Sequence[Mapping[str, Any]]]) -> dict[str, str]:
    overall = tables["track_a_overall.csv"][0]
    strata = tables["track_a_mandatory_strata.csv"]
    modality = [row for row in strata if row["dimension"] == "modality_class"]
    conditions = [row for row in strata if row["dimension"] == "condition"]
    runtime = list(tables["runtime_failure_similarity.csv"])
    repeated_groups: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for row in summary["track_a"]["attempts"]:
        if row["condition"] == "repeated_pattern":
            repeated_groups[str(row["method_id"])].append(row)
    repeated_methods = sorted(repeated_groups)
    repeated_success = [sum(item["geometric_within_tolerance"] is True for item in repeated_groups[name]) for name in repeated_methods]
    repeated_noncompleted = [sum(item["execution_status"] != "completed" for item in repeated_groups[name]) for name in repeated_methods]
    policy = tables["track_b_overall.csv"][0]
    figures = {
        "track_a_overall_rates.svg": _bar_svg(
            "R3 Track A overall rates", ["completion", "geometric success", "conditional accuracy"],
            [("rate", [overall["execution_completion_rate_value"], overall["geometric_success_rate_value"], overall["conditional_accuracy_value"]], "#2f6690")],
            y_label="Proportion", maximum=1.0,
            note="Raw denominators: 280/294, 272/294, and 272/280; Wilson 95% intervals are tabulated.",
        ),
        "track_a_modality_rates.svg": _bar_svg(
            "R3 Track A by modality class", [str(row["stratum"]) for row in modality],
            [("geometric success", [float(row["geometric_success_rate_value"]) for row in modality], "#2f6690"),
             ("conditional accuracy", [float(row["conditional_accuracy_value"]) for row in modality], "#f4a261")],
            y_label="Proportion", maximum=1.0,
            note="Simulated multimodal evidence is synthetic and does not establish modality-wide validity.",
        ),
        "track_a_condition_rates.svg": _bar_svg(
            "R3 geometric success by condition", [str(row["stratum"]) for row in conditions],
            [("geometric success", [float(row["geometric_success_rate_value"]) for row in conditions], "#2a9d8f")],
            y_label="Proportion", maximum=1.0,
            note="Repeated patterns are the weakest condition; exact counts and uncertainty remain tabulated.",
        ),
        "track_a_method_runtime.svg": _bar_svg(
            "R3 method runtime by method", [str(row["method_id"]) for row in runtime],
            [("median ms", [float(row["method_runtime_median_ms"]) for row in runtime], "#457b9d"),
             ("p95 ms", [float(row["method_runtime_p95_ms"]) for row in runtime], "#e76f51")],
            y_label="Milliseconds",
            note="Method-only runtime is present for all 294 attempts and is descriptive for this environment.",
        ),
        "repeated_pattern_outcomes.svg": _bar_svg(
            "R3 repeated-pattern outcomes by method", repeated_methods,
            [("geometric successes", repeated_success, "#2a9d8f"), ("failed or check", repeated_noncompleted, "#e63946")],
            y_label="Attempts",
            note="Track B selected 0/3 repeated-pattern pairs, so mandatory-stratum consistency failed.",
        ),
        "similarity_geometry_availability.svg": _bar_svg(
            "R3 similarity and geometry evidence availability", [str(row["method_id"]) for row in runtime],
            [("similarity available", [float(row["common_similarity_available"]) for row in runtime], "#457b9d"),
             ("threshold-comparable", [float(row["similarity_geometry_comparable"]) for row in runtime], "#f4a261")],
            y_label="Attempts",
            note="No common similarity threshold was frozen; similarity-versus-geometry disagreement is not evaluable.",
        ),
        "track_b_policy.svg": _bar_svg(
            "R3 Track B policy disposition", ["selected", "abstained", "invalid", "missing"],
            [("pairs", [float(policy["selected_pairs"]), float(policy["abstained_pairs"]), float(policy["invalid_pairs"]), float(policy["missing_decision_pairs"])], "#264653")],
            y_label="Policy-eligible pairs", maximum=24,
            note="18/24 were selected and all 18 were correct, but the frozen minimum of 20 selections was not met.",
        ),
    }
    require(tuple(figures) == FIGURE_FILES, "Figure inventory mismatch")
    return figures


def _verify_original_bundle(root: Path, module: Any, summary: Mapping[str, Any]) -> dict[str, Any]:
    summary_path, plan_path = root / SUMMARY_REL, root / PLAN_REL
    table_dir, manifest_path = root / ORIGINAL_TABLE_DIR_REL, root / ORIGINAL_MANIFEST_REL
    module.check_bundle(summary_path, plan_path, table_dir, manifest_path)
    manifest = load_json(manifest_path)
    payload = dict(manifest)
    recorded = payload.pop("payload_sha256", None)
    require(recorded == canonical_sha256(payload), "Original reporting manifest self-hash mismatch")
    with (table_dir / "track_a_overall.csv").open("r", encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 1, "Original overall table is malformed")
    original_sum = sum(int(rows[0][name]) for name in ("completed", "check", "failed"))
    sealed_attempts = int(summary["track_a"]["overall"]["planned_attempts"])
    require(int(rows[0]["check"]) == 0 and original_sum == sealed_attempts - 1 and summary["track_a"]["overall"]["status_counts"].get("check") == 1, "Preserved reporting-defect signature is absent")
    return {
        "manifest_file_sha256": sha256_file(manifest_path), "manifest_payload_sha256": recorded,
        "verified_status": manifest.get("status"),
        "defect": {
            "classification": "reporting_only_non_outcome_affecting",
            "cause": "lowercase_check_status_was_queried_as_uppercase_CHECK",
            "original_terminal_status_sum": original_sum,
            "sealed_terminal_status_sum": sealed_attempts,
            "corrected_in_this_version": True, "original_bundle_preserved": True,
        },
    }


def _verify_phase91(root: Path) -> dict[str, Any]:
    path = root / PHASE91_REL
    document = load_json(path)
    require(str(document.get("status", "")).startswith("PASS"), "Phase 9.1 is not passing")
    payload = _verify_self_hash(document, ("report_payload_sha256", "payload_sha256"), "Phase 9.1 report")
    return {"path": PHASE91_REL.as_posix(), "sha256": sha256_file(path), "payload_sha256": payload}


def _artifact_records(directory: Path, names: Sequence[str], public_prefix: Path) -> dict[str, dict[str, Any]]:
    result = {}
    for name in names:
        path = directory / name
        require(path.is_file(), f"Missing artifact: {name}")
        _validate_sanitized(path.read_bytes(), name)
        result[name] = {"path": (public_prefix / name).as_posix(), "size_bytes": path.stat().st_size, "sha256": sha256_file(path)}
    return result


def generate_bundle(
    root: Path,
    *,
    generated_utc: str,
    table_dir: Path,
    figure_dir: Path,
    manifest_path: Path,
) -> dict[str, Any]:
    """Generate the corrected, sanitized Phase 9.2 public bundle."""
    root = root.resolve()
    generated_utc = _validate_utc(generated_utc)
    module = _load_reporting_module(root)
    summary_path = root / SUMMARY_REL
    plan_path = root / PLAN_REL
    summary = load_json(summary_path)
    plan = load_json(plan_path)

    original = _verify_original_bundle(root, module, summary)
    phase91 = _verify_phase91(root)
    raw_tables = module.build_tables(summary, plan)
    tables = correct_status_counts(raw_tables, summary)
    _validate_real_outcome(summary, tables)

    table_dir.mkdir(parents=True, exist_ok=True)
    for name in TABLE_FILES:
        content = _csv_bytes(tables[name])
        _validate_sanitized(content, name)
        _atomic_write(table_dir / name, content)

    figures = build_figures(summary, tables)
    figure_dir.mkdir(parents=True, exist_ok=True)
    for name in FIGURE_FILES:
        content = figures[name].encode("utf-8")
        _validate_sanitized(content, name)
        _atomic_write(figure_dir / name, content)

    table_records = _artifact_records(table_dir, TABLE_FILES, TABLE_DIR_REL)
    figure_records = _artifact_records(figure_dir, FIGURE_FILES, FIGURE_DIR_REL)
    overall_a = summary["track_a"]["overall"]
    overall_b = summary["track_b"]["overall"]
    recommendation = summary["recommendation_validation"]
    runtime = summary["track_a"]["runtime"]
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": "PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW",
        "identity": {
            "phase": "9.2",
            "work_package": "r3_final_analysis",
            "generated_utc": generated_utc,
            "cycle_id": "week08-r3-confirmatory-20261116",
        },
        "inputs": {
            "evaluation_summary_sha256": sha256_file(summary_path),
            "evaluation_plan_sha256": sha256_file(plan_path),
            "bound_plan_sha256": plan.get("plan_sha256"),
            "phase9_1": phase91,
            "preserved_original_reporting_bundle": original,
        },
        "contract": {
            "confidence_level": 0.95,
            "binomial_interval": "wilson_score",
            "z_value": FROZEN_WILSON_Z,
            "mandatory_strata": list(module.MANDATORY_STRATA),
            "endpoint_metrics": list(module.ENDPOINT_METRICS),
            "required_tables": list(TABLE_FILES),
        },
        "artifacts": {
            "tables": table_records,
            "figures": figure_records,
        },
        "headline_results": {
            "track_a": {
                "planned_attempts": overall_a["planned_attempts"],
                "status_counts": overall_a["status_counts"],
                "geometric_successes": overall_a["geometric_successes"],
                "execution_completion_rate": overall_a["execution_completion_rate"],
                "geometric_success_rate": overall_a["geometric_success_rate"],
                "conditional_accuracy": overall_a["conditional_accuracy"],
                "overall_method_runtime_ms": runtime["overall_method_runtime_ms"],
                "overall_total_runtime_ms": runtime["overall_total_runtime_ms"],
            },
            "track_b": {
                "eligible_pairs": overall_b["eligible_pairs"],
                "selected_pairs": overall_b["selected_pairs"],
                "abstained_pairs": overall_b["abstained_pairs"],
                "correct_selected_pairs": overall_b["correct_selected_pairs"],
                "coverage": overall_b["coverage"],
                "selective_correctness": overall_b["selective_correctness"],
            },
            "recommendation_disposition": recommendation["outcome"],
            "failed_preregistered_gates": [
                "minimum_selected_pairs",
                "consistent_direction_in_mandatory_strata",
            ],
        },
        "reporting_correction": {
            "classification": "versioned_reporting_only_correction",
            "preserved_original_bundle": True,
            "original_terminal_status_sum": original["defect"]["original_terminal_status_sum"],
            "corrected_terminal_status_sum": 294,
            "scientific_outcomes_rates_or_recommendation_changed": False,
        },
        "privacy": {
            "classification": "tracked_sanitized_aggregate",
            "raw_source_identifiers_emitted": False,
            "pair_or_attempt_identifiers_emitted": False,
            "pixels_arrays_labels_or_transforms_emitted": False,
            "source_identity_output": "deterministic_ordinal_alias_only",
        },
        "claim_scope": {
            "scope": "source_specific_software_evidence_only",
            "policy_status": "non_deployed",
            "prohibited_claims": [
                "anatomical_generalization",
                "clinical_recommendation",
                "external_validity",
                "modality_wide_generalization",
                "population_generalization",
                "source_provider_endorsement",
            ],
        },
        "limitations": [
            "The evaluation contains one independent artwork source and synthetic-after-freeze ground truth.",
            "Attempt-level Wilson intervals are descriptive because cases share one source.",
            "No common similarity threshold was frozen, so similarity-versus-geometric disagreement is not evaluable.",
            "Only 18 pairs were selected, below the preregistered minimum of 20.",
            "Repeated-pattern coverage was 0/3, so mandatory-stratum consistency failed.",
        ],
        "review": {
            "developer_analyst": {"status": "COMPLETE"},
            "scientific_reviewer": {"status": "PENDING"},
            "release_reviewer": {"status": "PENDING"},
        },
        "next": "Phase 9.3 documentation and Phase 9.4 scientific review; keep the policy non-deployed.",
    }
    manifest["manifest_payload_sha256"] = canonical_sha256(manifest)
    content = (json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    _validate_sanitized(content, manifest_path.name)
    _atomic_write(manifest_path, content)
    return manifest


def verify_bundle(
    root: Path,
    *,
    manifest_path: Path | None = None,
    table_dir: Path | None = None,
    figure_dir: Path | None = None,
) -> dict[str, Any]:
    """Rebuild the bundle privately and compare every published byte."""
    root = root.resolve()
    manifest_path = manifest_path or root / MANIFEST_REL
    table_dir = table_dir or root / TABLE_DIR_REL
    figure_dir = figure_dir or root / FIGURE_DIR_REL
    recorded = load_json(manifest_path)
    require(recorded.get("schema_version") == SCHEMA_VERSION, "Unexpected Phase 9.2 schema")
    generated_utc = recorded.get("identity", {}).get("generated_utc")
    require(isinstance(generated_utc, str), "Phase 9.2 manifest lacks generated_utc")
    payload = dict(recorded)
    recorded_hash = payload.pop("manifest_payload_sha256", None)
    require(recorded_hash == canonical_sha256(payload), "Phase 9.2 manifest self-hash mismatch")

    with tempfile.TemporaryDirectory(prefix="week08-r3-phase92-") as temporary:
        base = Path(temporary)
        expected_tables = base / "tables"
        expected_figures = base / "figures"
        expected_manifest = base / "manifest.json"
        generate_bundle(
            root,
            generated_utc=generated_utc,
            table_dir=expected_tables,
            figure_dir=expected_figures,
            manifest_path=expected_manifest,
        )
        require(manifest_path.read_bytes() == expected_manifest.read_bytes(), "Phase 9.2 manifest is not reproducible")
        for name in TABLE_FILES:
            require((table_dir / name).read_bytes() == (expected_tables / name).read_bytes(), f"Table is not reproducible: {name}")
        for name in FIGURE_FILES:
            require((figure_dir / name).read_bytes() == (expected_figures / name).read_bytes(), f"Figure is not reproducible: {name}")
    return recorded


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--write", action="store_true", help="Write the corrected tracked bundle")
    action.add_argument("--check", action="store_true", help="Rebuild privately and compare every tracked byte")
    parser.add_argument("--generated-utc", help="Initial UTC timestamp for --write")
    parser.add_argument("--preview-dir", type=Path, help="Optional copy of generated SVG figures")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.check:
        manifest = verify_bundle(root)
    else:
        generated_utc = args.generated_utc
        if generated_utc is None:
            parser.error("--generated-utc is required with --write")
        manifest = generate_bundle(
            root,
            generated_utc=generated_utc,
            table_dir=root / TABLE_DIR_REL,
            figure_dir=root / FIGURE_DIR_REL,
            manifest_path=root / MANIFEST_REL,
        )
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)
        for name in FIGURE_FILES:
            shutil.copy2(root / FIGURE_DIR_REL / name, args.preview_dir / name)
    print(json.dumps({
        "status": manifest["status"],
        "manifest_payload_sha256": manifest["manifest_payload_sha256"],
        "tables": len(TABLE_FILES),
        "figures": len(FIGURE_FILES),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
