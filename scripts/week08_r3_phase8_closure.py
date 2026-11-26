"""Close and archive the single authorized Week 8 R3r6 Phase 8 run.

The frozen pre-execution release manifest is evidence and is never rewritten by
this utility.  The private archive contains the exact prepared/evaluated output
trees.  Only aggregate counts, hashes, authority bindings, and the archive
summary are emitted to the tracked public closure report.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat
from typing import Any, Iterable, Mapping, Sequence
import zipfile


SCHEMA_VERSION = "week08_r3_phase8_execution_closure_v1"
PRIVATE_MANIFEST_SCHEMA = "week08_r3_private_evidence_archive_v1"
RUN_ID_DEFAULT = "week08-final-r3r6-20261126T181912Z"
RELEASE_COMMIT = "e32dfbd48c7cc9133a84fdf25c870cc203b751c7"
RELEASE_TAG = "pre-week08-g5r3r6-20261124"
REVIEWED_G6_COMMIT = "fb48cf9f713bc0bdcb83db48a1c9859e315e7f41"
AUTHORIZATION_COMMIT = "7635ae3560fc90734eaf867712b9b80cc0884164"
AUTHORIZATION_ID = "g7-r3r6-nga106382-20261126"
AUTHORIZATION_SHA256 = "93f06f7e4675f8fa764d98b79fb0a0ccde5086f115a8c468b071c2a468c56745"
RELEASE_MANIFEST_SHA256 = "7a3b89b0214ee74ad6484eecd80f03c0a43d243d5507b8563f239dba01d8820e"
EXPECTED_FILE_SET_SHA256 = "770a6fb5dc5df61807124f4c5bba913f561b092e234b9647f6b4a2af90bd463a"
EXPECTED_ROOT_COUNTS = {
    "outputs/week08_r3_final": 18,
    "outputs/week08_r3_holdout": 304,
}
EXPECTED_EXTENSION_COUNTS = {"csv": 9, "json": 10, "jsonl": 3, "npy": 300}
EXPECTED_FILE_COUNT = 322
EXPECTED_SOURCE_BYTES = 15_571_533
FIXED_ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
FIXED_FILE_MODE = stat.S_IFREG | 0o644
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
SAFE_RUN_ID = re.compile(r"week08-final-r3r6-[0-9]{8}T[0-9]{6}Z\Z")
FINAL_ROOT = "outputs/week08_r3_final"
HOLDOUT_ROOT = "outputs/week08_r3_holdout"
DEFAULT_REPORT = "reports/week08_r3_phase8_execution_closure.json"


class ClosureError(ValueError):
    """Raised when Phase 8 evidence cannot be closed without ambiguity."""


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


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _duplicate_key(pairs: Sequence[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        require(key not in value, f"Duplicate JSON key: {key}")
        value[key] = item
    return value


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_duplicate_key)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ClosureError(f"Cannot read JSON {path}: {exc}") from exc
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            require(bool(line.strip()), f"Blank JSONL row in {path}:{line_number}")
            value = json.loads(line, object_pairs_hook=_duplicate_key)
            require(isinstance(value, dict), f"Non-object JSONL row in {path}:{line_number}")
            rows.append(value)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ClosureError(f"Cannot read JSONL {path}: {exc}") from exc
    return rows


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _stable_json(value: Mapping[str, Any]) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _verify_self_hash(value: Mapping[str, Any], field: str, label: str) -> str:
    payload = dict(value)
    recorded = payload.pop(field, None)
    require(isinstance(recorded, str) and HEX64.fullmatch(recorded) is not None, f"{label} lacks {field}")
    require(canonical_sha256(payload) == recorded, f"{label} self-hash mismatch")
    return recorded


def _safe_relative(value: str) -> PurePosixPath:
    require(isinstance(value, str) and value == value.strip() and bool(value), "Invalid archive path")
    require("\\" not in value and "\0" not in value and not value.startswith("/"), f"Unsafe archive path: {value}")
    windows = PureWindowsPath(value)
    parts = value.split("/")
    require(not windows.drive and not windows.root, f"Unsafe archive path: {value}")
    require(all(part not in {"", ".", ".."} for part in parts), f"Unsafe archive path: {value}")
    result = PurePosixPath(value)
    require(result.as_posix() == value, f"Non-canonical archive path: {value}")
    return result


def _is_link_or_reparse(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0)
        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    )


def _checked_workspace_file(root: Path, relative: str) -> Path:
    current = root
    for part in _safe_relative(relative).parts:
        current = current / part
        require(current.exists(), f"Missing evidence file: {relative}")
        require(not _is_link_or_reparse(current), f"Linked evidence path is forbidden: {relative}")
    require(current.is_file(), f"Evidence path is not a file: {relative}")
    return current


def collect_evidence_records(root: Path) -> list[dict[str, Any]]:
    root = root.resolve()
    records: list[dict[str, Any]] = []
    root_counts: Counter[str] = Counter()
    extension_counts: Counter[str] = Counter()
    for root_name in (FINAL_ROOT, HOLDOUT_ROOT):
        evidence_root = root / Path(*root_name.split("/"))
        require(evidence_root.is_dir(), f"Missing evidence root: {root_name}")
        require(not _is_link_or_reparse(evidence_root), f"Linked evidence root is forbidden: {root_name}")
        for directory, dirnames, filenames in os.walk(evidence_root, followlinks=False):
            directory_path = Path(directory)
            for dirname in dirnames:
                require(not _is_link_or_reparse(directory_path / dirname), "Linked evidence directory is forbidden")
            for filename in filenames:
                path = directory_path / filename
                relative = path.relative_to(root).as_posix()
                require(not _is_link_or_reparse(path) and path.is_file(), f"Invalid evidence file: {relative}")
                record = {
                    "path": relative,
                    "sha256": file_sha256(path),
                    "size_bytes": path.stat().st_size,
                }
                records.append(record)
                root_counts[root_name] += 1
                extension_counts[path.suffix.lower().lstrip(".")] += 1
    records.sort(key=lambda item: str(item["path"]))
    require(len(records) == EXPECTED_FILE_COUNT, f"Evidence file count changed: {len(records)}")
    require(sum(int(item["size_bytes"]) for item in records) == EXPECTED_SOURCE_BYTES, "Evidence byte count changed")
    require(dict(sorted(root_counts.items())) == EXPECTED_ROOT_COUNTS, "Evidence root counts changed")
    require(dict(sorted(extension_counts.items())) == EXPECTED_EXTENSION_COUNTS, "Evidence extension counts changed")
    require(canonical_sha256(records) == EXPECTED_FILE_SET_SHA256, "Evidence file set or bytes changed")
    return records


def _all_finite(value: Any) -> bool:
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, Mapping):
        return all(_all_finite(item) for item in value.values())
    if isinstance(value, list):
        return all(_all_finite(item) for item in value)
    return True


def _ids(rows: Iterable[Mapping[str, Any]], key: str) -> list[str]:
    result = [str(row.get(key, "")) for row in rows]
    require(all(result), f"Rows lack {key}")
    return result


def validate_run_evidence(root: Path) -> dict[str, Any]:
    """Validate sealed outputs and return sanitized aggregate closure facts."""
    root = root.resolve()
    final = root / Path(*FINAL_ROOT.split("/"))
    holdout = root / Path(*HOLDOUT_ROOT.split("/"))
    release_path = root / "reports/pre_week08_r3_release_manifest.json"
    authorization_path = root / "reports/pre_week08_r3_phase7_authorization.json"
    require(file_sha256(release_path) == RELEASE_MANIFEST_SHA256, "Frozen release-manifest hash changed")
    require(file_sha256(authorization_path) == AUTHORIZATION_SHA256, "G7 authorization hash changed")
    release = load_json(release_path)
    authorization = load_json(authorization_path)
    require(release.get("release_commit") == RELEASE_COMMIT and release.get("release_tag") == RELEASE_TAG, "Release identity mismatch")
    require(authorization.get("authorization_id") == AUTHORIZATION_ID, "Authorization identity mismatch")
    require(authorization.get("release", {}).get("release_commit") == RELEASE_COMMIT, "Authorization release mismatch")
    require(authorization.get("enrollment", {}).get("reviewed_commit") == REVIEWED_G6_COMMIT, "Authorization G6 mismatch")
    require(authorization.get("authorization", {}).get("sequence") == ["prepare", "decide", "evaluate"], "Authorization sequence mismatch")

    receipt = load_json(final / "final_readiness_receipt.json")
    plan = load_json(final / "evaluation_plan.json")
    seal = load_json(final / "decision_seal.json")
    summary = load_json(final / "evaluation_summary.json")
    policy = load_json(final / "policy_decisions.json")
    prepare_receipt = load_json(holdout / "prepare_receipt.json")
    observable = load_json(holdout / "observable_manifest.json")
    events = load_jsonl(final / "attempt_events.jsonl")
    records = load_jsonl(final / "scientific_records.jsonl")
    audit = load_jsonl(final / "label_access_audit.jsonl")

    require(receipt.get("release_manifest_sha256") == RELEASE_MANIFEST_SHA256, "Readiness receipt release binding mismatch")
    require(receipt.get("phase7_authorization_sha256") == AUTHORIZATION_SHA256, "Readiness receipt authorization binding mismatch")
    require(receipt.get("phase7_authorization_id") == AUTHORIZATION_ID, "Readiness receipt authorization ID mismatch")
    require(receipt.get("release_commit") == RELEASE_COMMIT and receipt.get("release_tag") == RELEASE_TAG, "Readiness receipt release mismatch")
    require(receipt.get("readiness") == "PASS", "Final readiness did not pass")
    plan_hash = _verify_self_hash(plan, "plan_sha256", "Evaluation plan")
    seal_hash = _verify_self_hash(seal, "seal_sha256", "Decision seal")
    integrity_hash = _verify_self_hash(summary.get("integrity_evidence", {}), "evidence_sha256", "Integrity evidence")
    require(summary.get("final_evidence") is True and summary.get("mode") == "final", "Summary is not final evidence")
    require(summary.get("plan_sha256") == plan_hash == prepare_receipt.get("plan_sha256") == observable.get("plan_sha256"), "Plan linkage mismatch")
    require(summary.get("decision_seal_sha256") == seal_hash, "Summary/seal linkage mismatch")
    require(plan.get("final_readiness_receipt_sha256") == file_sha256(final / "final_readiness_receipt.json"), "Plan/readiness file linkage mismatch")
    require(seal.get("final_readiness_receipt_sha256") == plan.get("final_readiness_receipt_sha256"), "Seal/readiness linkage mismatch")
    require(seal.get("plan_sha256") == plan_hash, "Seal/plan linkage mismatch")

    tasks = plan.get("tasks")
    attempts = summary.get("track_a", {}).get("attempts")
    pairs = summary.get("track_b", {}).get("pairs")
    decisions = policy.get("decisions")
    require(isinstance(tasks, list) and isinstance(attempts, list), "Attempt evidence is missing")
    require(isinstance(pairs, list) and isinstance(decisions, list), "Policy evidence is missing")
    planned_ids = _ids(tasks, "experiment_id")
    record_ids = _ids(records, "experiment_id")
    summary_ids = _ids(attempts, "experiment_id")
    require(len(planned_ids) == len(set(planned_ids)) == 294, "Planned attempt IDs are not unique")
    require(len(record_ids) == len(set(record_ids)) == 294 and set(record_ids) == set(planned_ids), "Scientific record IDs do not reconcile")
    require(len(summary_ids) == len(set(summary_ids)) == 294 and set(summary_ids) == set(planned_ids), "Summary attempt IDs do not reconcile")

    event_types = Counter(str(row.get("event")) for row in events)
    require(event_types == {"attempt_started": 294, "scientific_outcome": 294}, "Attempt-event counts do not reconcile")
    event_keys = [(str(row.get("experiment_id")), str(row.get("event"))) for row in events]
    require(len(event_keys) == len(set(event_keys)) == 588, "Attempt events are duplicated")
    require({item[0] for item in event_keys} == set(planned_ids), "Attempt-event IDs do not reconcile")

    statuses = Counter(str(row.get("execution_status")) for row in attempts)
    require(statuses == {"completed": 280, "failed": 13, "check": 1}, "Terminal status counts changed")
    geometric_successes = sum(row.get("geometric_within_tolerance") is True for row in attempts)
    infrastructure = sum(row.get("infrastructure_incident") is True for row in attempts)
    require(geometric_successes == 272 and infrastructure == 0, "Track A outcome changed")
    overall_a = summary.get("track_a", {}).get("overall", {})
    require(overall_a.get("status_counts") == dict(statuses), "Track A sealed status counts disagree")
    require(overall_a.get("geometric_successes") == 272, "Track A sealed success count disagrees")

    decision_counts = Counter(str(row.get("decision")) for row in decisions)
    require(len(decisions) == len(pairs) == policy.get("eligible_pair_count") == 24, "Policy denominator changed")
    require(decision_counts == {"selected": 18, "abstained": 6}, "Policy disposition changed")
    pair_ids = _ids(pairs, "pair_id")
    decision_ids = _ids(decisions, "pair_id")
    require(len(pair_ids) == len(set(pair_ids)) == 24 and set(pair_ids) == set(decision_ids), "Policy IDs do not reconcile")
    correct_selected = sum(row.get("decision") == "selected" and row.get("selected_geometrically_correct") is True for row in pairs)
    require(correct_selected == 18, "Selected-pair correctness changed")

    require(len(audit) == 1, "Exactly one label-access event is required")
    label_event = audit[0]
    require(label_event.get("event") == "label_open_after_verified_decision_seal", "Label-access ordering changed")
    require(label_event.get("decision_seal_sha256") == seal_hash and label_event.get("plan_sha256") == plan_hash, "Label-access linkage mismatch")
    integrity = summary["integrity_evidence"]
    require(integrity.get("label_access_event_count") == 1, "Integrity label count changed")
    require(integrity.get("no_firewall_or_integrity_incident") is True, "Integrity incident recorded")
    require(integrity.get("no_post_label_change") is True, "Post-label change detected")
    require(integrity.get("contract_error_event_count") == 0, "Contract error recorded")
    require(_all_finite([plan, seal, summary, policy, events, records, audit]), "Non-finite evidence value found")

    recommendation = summary.get("recommendation_validation", {})
    require(recommendation.get("outcome") == "preserve_results_keep_policy_non_deployed", "Recommendation disposition changed")
    require(recommendation.get("checks", {}).get("minimum_selected_pairs") is False, "Selected-pair gate unexpectedly passed")
    require(recommendation.get("consistent_direction_in_mandatory_strata") is False, "Mandatory-strata gate unexpectedly passed")
    require(recommendation.get("distinct_independent_sources") == 1 and recommendation.get("has_real_verified_gt_subset") is False, "Scope limitation changed")

    reporting_manifest = load_json(final / "reporting_manifest.json")
    reporting_payload = dict(reporting_manifest)
    reporting_hash = reporting_payload.pop("payload_sha256", None)
    require(reporting_hash == canonical_sha256(reporting_payload), "Historical reporting manifest self-hash mismatch")
    for name, item in reporting_manifest.get("tables", {}).items():
        table_path = final / "reporting_tables" / str(name)
        require(table_path.is_file() and file_sha256(table_path) == item.get("sha256"), f"Historical reporting table changed: {name}")

    final_hashes = {
        path.relative_to(final).as_posix(): file_sha256(path)
        for path in sorted(final.rglob("*"))
        if path.is_file()
    }
    require(len(final_hashes) == EXPECTED_ROOT_COUNTS[FINAL_ROOT], "Final-evidence inventory changed")
    return {
        "plan_sha256": plan_hash,
        "decision_seal_sha256": seal_hash,
        "integrity_evidence_sha256": integrity_hash,
        "final_readiness_receipt_file_sha256": file_sha256(final / "final_readiness_receipt.json"),
        "prepare_receipt_file_sha256": file_sha256(holdout / "prepare_receipt.json"),
        "evaluation_summary_file_sha256": file_sha256(final / "evaluation_summary.json"),
        "label_access_event_sha256": str(integrity["label_access_event_sha256"]),
        "final_file_hashes": final_hashes,
        "prepared_pairs": int(prepare_receipt["prepared_pair_count"]),
        "planned_attempts": len(tasks),
        "status_counts": dict(sorted(statuses.items())),
        "geometric_successes": geometric_successes,
        "scientific_infrastructure_incidents": infrastructure,
        "policy_decisions": len(decisions),
        "selected_pairs": decision_counts["selected"],
        "abstained_pairs": decision_counts["abstained"],
        "correct_selected_pairs": correct_selected,
        "coverage": 18 / 24,
        "selective_correctness": 1.0,
        "selective_correctness_wilson_lower_95": recommendation["selective_correctness_wilson_95"]["lower"],
        "reporting_manifest_payload_sha256": str(reporting_hash),
    }


def _write_archive(root: Path, archive_path: Path, records: Sequence[Mapping[str, Any]]) -> None:
    temporary = archive_path.with_name(archive_path.name + ".tmp")
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_STORED) as archive:
            for record in records:
                relative = str(record["path"])
                content = _checked_workspace_file(root, relative).read_bytes()
                info = zipfile.ZipInfo(relative, FIXED_ZIP_TIMESTAMP)
                info.compress_type = zipfile.ZIP_STORED
                info.create_system = 3
                info.external_attr = FIXED_FILE_MODE << 16
                info.extra = b""
                info.comment = b""
                archive.writestr(info, content)
        os.replace(temporary, archive_path)
    finally:
        temporary.unlink(missing_ok=True)


def _private_manifest(run_id: str, records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "schema_version": PRIVATE_MANIFEST_SCHEMA,
        "run_id": run_id,
        "classification": "private_restricted_not_for_public_release",
        "roots": EXPECTED_ROOT_COUNTS,
        "extension_counts": EXPECTED_EXTENSION_COUNTS,
        "file_count": len(records),
        "total_source_bytes": sum(int(item["size_bytes"]) for item in records),
        "file_set_sha256": canonical_sha256(list(records)),
        "files": list(records),
    }
    manifest["manifest_self_sha256"] = canonical_sha256(manifest)
    return manifest


def verify_private_archive(root: Path, archive_path: Path, manifest_path: Path, *, require_workspace: bool = True) -> dict[str, Any]:
    manifest = load_json(manifest_path)
    require(manifest.get("schema_version") == PRIVATE_MANIFEST_SCHEMA, "Private archive manifest schema mismatch")
    _verify_self_hash(manifest, "manifest_self_sha256", "Private archive manifest")
    records = manifest.get("files")
    require(isinstance(records, list) and len(records) == EXPECTED_FILE_COUNT, "Private archive manifest file count mismatch")
    require(canonical_sha256(records) == EXPECTED_FILE_SET_SHA256, "Private archive manifest file set mismatch")
    require(manifest.get("file_set_sha256") == EXPECTED_FILE_SET_SHA256, "Private archive file-set hash mismatch")
    require(manifest.get("roots") == EXPECTED_ROOT_COUNTS, "Private archive root counts mismatch")
    require(manifest.get("extension_counts") == EXPECTED_EXTENSION_COUNTS, "Private archive extension counts mismatch")
    require(manifest.get("total_source_bytes") == EXPECTED_SOURCE_BYTES, "Private archive byte count mismatch")
    if require_workspace:
        require(collect_evidence_records(root) == records, "Workspace evidence differs from private archive manifest")
    require(archive_path.is_file(), "Private evidence archive is absent")
    expected_names = [str(item["path"]) for item in records]
    with zipfile.ZipFile(archive_path, "r") as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        require(len(names) == len(set(names)), "Private evidence archive has duplicate members")
        require(names == expected_names == sorted(names), "Private evidence archive member inventory mismatch")
        for info, record in zip(infos, records):
            require(info.compress_type == zipfile.ZIP_STORED, "Private archive member is compressed")
            require(info.date_time == FIXED_ZIP_TIMESTAMP, "Private archive member timestamp changed")
            require(stat.S_IMODE(info.external_attr >> 16) == 0o644, "Private archive member mode changed")
            content = archive.read(info.filename)
            require(len(content) == record["size_bytes"], "Private archive member size mismatch")
            require(hashlib.sha256(content).hexdigest() == record["sha256"], "Private archive member hash mismatch")
    return {
        "path": archive_path.relative_to(root).as_posix(),
        "sha256": file_sha256(archive_path),
        "size_bytes": archive_path.stat().st_size,
        "file_count": len(records),
        "total_source_bytes": EXPECTED_SOURCE_BYTES,
        "file_set_sha256": EXPECTED_FILE_SET_SHA256,
        "private_manifest_path": manifest_path.relative_to(root).as_posix(),
        "private_manifest_file_sha256": file_sha256(manifest_path),
        "private_manifest_self_sha256": manifest["manifest_self_sha256"],
        "root_counts": EXPECTED_ROOT_COUNTS,
        "extension_counts": EXPECTED_EXTENSION_COUNTS,
        "archive_members_verified": True,
        "workspace_file_set_verified_unchanged": require_workspace,
    }


def build_private_archive(root: Path, run_id: str) -> dict[str, Any]:
    require(SAFE_RUN_ID.fullmatch(run_id) is not None, "Unsafe or malformed run ID")
    records = collect_evidence_records(root)
    destination = root / "outputs/week08_r3_archives" / run_id
    archive_path = destination / f"{run_id}-evidence.zip"
    manifest_path = destination / f"{run_id}-evidence-manifest.json"
    manifest = _private_manifest(run_id, records)
    _atomic_write(manifest_path, _stable_json(manifest))
    _write_archive(root, archive_path, records)
    return verify_private_archive(root, archive_path, manifest_path)


def _validate_utc(value: str) -> str:
    require(isinstance(value, str) and value.endswith("Z"), "generated_utc must be UTC")
    datetime.fromisoformat(value[:-1] + "+00:00")
    return value


def _public_report(run_id: str, generated_utc: str, facts: Mapping[str, Any], archive: Mapping[str, Any]) -> dict[str, Any]:
    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": "PHASE8_COMPLETED_ARCHIVED",
        "identity": {
            "run_id": run_id,
            "cycle_id": "week08-r3-confirmatory-20261116",
            "release_tag": RELEASE_TAG,
            "release_commit": RELEASE_COMMIT,
            "reviewed_g6_enrollment_commit": REVIEWED_G6_COMMIT,
            "authorization_commit": AUTHORIZATION_COMMIT,
            "authorization_id": AUTHORIZATION_ID,
            "generated_utc": _validate_utc(generated_utc),
        },
        "authority_bindings": {
            "frozen_pre_execution_release_manifest_sha256": RELEASE_MANIFEST_SHA256,
            "g7_authorization_sha256": AUTHORIZATION_SHA256,
            "final_readiness_receipt_file_sha256": facts["final_readiness_receipt_file_sha256"],
            "plan_sha256": facts["plan_sha256"],
            "decision_seal_sha256": facts["decision_seal_sha256"],
            "integrity_evidence_sha256": facts["integrity_evidence_sha256"],
            "label_access_event_sha256": facts["label_access_event_sha256"],
        },
        "authorized_sequence": {
            "sequence": ["prepare", "decide", "evaluate"],
            "prepare_invocations": 1,
            "scientific_sequence_count": 1,
            "infrastructure_resumes": 0,
            "prepared_pairs": facts["prepared_pairs"],
            "planned_attempts": facts["planned_attempts"],
            "terminal_attempts": facts["planned_attempts"],
            "policy_decisions": facts["policy_decisions"],
            "evaluation_runs": 1,
            "label_access_events_after_verified_decision_seal": 1,
        },
        "outcome": {
            "track_a": {
                "status_counts": facts["status_counts"],
                "geometric_successes": facts["geometric_successes"],
                "scientific_infrastructure_incidents": facts["scientific_infrastructure_incidents"],
            },
            "track_b": {
                "eligible_pairs": facts["policy_decisions"],
                "selected_pairs": facts["selected_pairs"],
                "correct_selected_pairs": facts["correct_selected_pairs"],
                "abstained_pairs": facts["abstained_pairs"],
                "invalid_pairs": 0,
                "missing_decision_pairs": 0,
                "coverage": facts["coverage"],
                "selective_correctness": facts["selective_correctness"],
                "selective_correctness_wilson_lower_95": facts["selective_correctness_wilson_lower_95"],
            },
            "recommendation_disposition": "preserve_results_keep_policy_non_deployed",
            "failed_preregistered_gates": [
                "minimum_selected_pairs",
                "consistent_direction_in_mandatory_strata",
            ],
        },
        "integrity": {
            "status": "PASS",
            "exact_plan_record_event_and_policy_denominators_verified": True,
            "decision_and_label_linkage_verified": True,
            "exactly_one_post_seal_label_access_event": True,
            "no_firewall_or_integrity_incident": True,
            "no_post_label_change": True,
            "non_finite_evidence_values": 0,
            "unauthorized_reruns": 0,
            "final_evidence_file_hashes": facts["final_file_hashes"],
        },
        "private_evidence_archive": {
            "classification": "private_restricted_not_for_public_release",
            **archive,
        },
        "reporting_bundle_disposition": {
            "historical_bundle_payload_sha256": facts["reporting_manifest_payload_sha256"],
            "preserved_unchanged": True,
            "known_reporting_only_defect": "lowercase_check_status_omitted_from_two_display_rows",
            "sealed_outcomes_or_recommendation_affected": False,
            "correction_route": "versioned_phase9_sanitized_supplement",
        },
        "claim_scope": {
            "scope": "source_specific_software_evidence_only",
            "policy_deployed": False,
            "distinct_independent_sources": 1,
            "real_verified_ground_truth_subset": False,
            "prohibited_claims": [
                "anatomical_generalization",
                "clinical_recommendation",
                "external_validity",
                "modality_wide_generalization",
                "population_generalization",
                "source_provider_endorsement",
            ],
        },
        "privacy": {
            "classification": "tracked_sanitized_aggregate",
            "contains_raw_pixels_or_arrays": False,
            "contains_label_payload_or_ground_truth_values": False,
            "contains_pair_or_attempt_identifiers": False,
            "contains_transforms_or_method_diagnostics": False,
            "contains_private_archive_member_inventory": False,
        },
        "gate_state": {
            "G5": "PASS",
            "G6": "PASS",
            "G7": "PASS_CONSUMED_COMPLETED",
            "G8": "PENDING_PHASE9_AND_NAMED_HUMAN_SIGNOFF",
        },
        "next": "Complete R3 Phase 9.1 data-quality closure, Phase 9.2 reproducible analysis, scientific review, documentation, and named G8 signoff without rerunning Phase 8.",
    }
    report["report_payload_sha256"] = canonical_sha256(report)
    return report


def _validate_public_sanitization(report: Mapping[str, Any]) -> None:
    text = canonical_json(report)
    for pattern in (r"\bw8-[0-9a-f]+\b", r"\bfinal-[0-9a-f]+\b", r"sealed_labels", r"labels\.json", r"\.npy"):
        require(re.search(pattern, text, re.IGNORECASE) is None, f"Private identifier leaked into closure report: {pattern}")
    archive = report.get("private_evidence_archive", {})
    require("files" not in archive, "Private archive member inventory leaked into closure report")


def write_closure(root: Path, *, run_id: str, generated_utc: str) -> dict[str, Any]:
    root = root.resolve()
    facts = validate_run_evidence(root)
    archive = build_private_archive(root, run_id)
    report = _public_report(run_id, generated_utc, facts, archive)
    _validate_public_sanitization(report)
    _atomic_write(root / DEFAULT_REPORT, _stable_json(report))
    return report


def verify_closure(root: Path, report_path: Path | None = None) -> dict[str, Any]:
    root = root.resolve()
    path = report_path or root / DEFAULT_REPORT
    recorded = load_json(path)
    require(recorded.get("schema_version") == SCHEMA_VERSION, "Closure report schema mismatch")
    _verify_self_hash(recorded, "report_payload_sha256", "Phase 8 closure report")
    _validate_public_sanitization(recorded)
    run_id = str(recorded.get("identity", {}).get("run_id", ""))
    generated_utc = str(recorded.get("identity", {}).get("generated_utc", ""))
    require(SAFE_RUN_ID.fullmatch(run_id) is not None, "Closure report run ID is malformed")
    archive_record = recorded.get("private_evidence_archive", {})
    require(isinstance(archive_record, Mapping), "Closure report lacks private archive summary")
    archive_path = root / Path(*_safe_relative(str(archive_record.get("path", ""))).parts)
    manifest_path = root / Path(*_safe_relative(str(archive_record.get("private_manifest_path", ""))).parts)
    verified_archive = verify_private_archive(root, archive_path, manifest_path)
    require({"classification": "private_restricted_not_for_public_release", **verified_archive} == archive_record, "Tracked archive summary does not verify")
    facts = validate_run_evidence(root)
    expected = _public_report(run_id, generated_utc, facts, verified_archive)
    require(recorded == expected, "Tracked Phase 8 closure differs from sealed evidence")
    return recorded


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--run-id", default=RUN_ID_DEFAULT)
    parser.add_argument("--generated-utc")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.write:
        generated_utc = args.generated_utc or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        report = write_closure(args.root, run_id=args.run_id, generated_utc=generated_utc)
    else:
        report = verify_closure(args.root)
    print(json.dumps({
        "status": report["status"],
        "run_id": report["identity"]["run_id"],
        "archive_sha256": report["private_evidence_archive"]["sha256"],
        "report_payload_sha256": report["report_payload_sha256"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
