"""Build and verify the sanitized Week 8 R3 public evidence archive."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import zipfile
from pathlib import Path
from typing import Any, Mapping, Sequence


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = "week08_r3_public_release_manifest_v1"
ARCHIVE_REL = Path("deliverables/week08_r3_public_evidence.zip")
MANIFEST_REL = Path("reports/week08_r3_public_release_manifest.json")
FIXED_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
FIXED_MODE = stat.S_IFREG | 0o644
PUBLIC_FILES = tuple(sorted((
    "reports/week08_r3_phase8_execution_closure.json",
    "reports/week08_r3_phase9_data_quality_closure.json",
    "reports/week08_r3_phase9_final_analysis.json",
    "reports/week08_r3_phase9_scientific_review.json",
    "reports/week08_r3_phase9_tables/pairwise_exact_mcnemar.csv",
    "reports/week08_r3_phase9_tables/runtime_failure_similarity.csv",
    "reports/week08_r3_phase9_tables/track_a_endpoint_distributions.csv",
    "reports/week08_r3_phase9_tables/track_a_mandatory_strata.csv",
    "reports/week08_r3_phase9_tables/track_a_overall.csv",
    "reports/week08_r3_phase9_tables/track_b_mandatory_strata.csv",
    "reports/week08_r3_phase9_tables/track_b_overall.csv",
    "docs/figures/week08_r3_phase9/repeated_pattern_outcomes.svg",
    "docs/figures/week08_r3_phase9/similarity_geometry_availability.svg",
    "docs/figures/week08_r3_phase9/track_a_condition_rates.svg",
    "docs/figures/week08_r3_phase9/track_a_method_runtime.svg",
    "docs/figures/week08_r3_phase9/track_a_modality_rates.svg",
    "docs/figures/week08_r3_phase9/track_a_overall_rates.svg",
    "docs/figures/week08_r3_phase9/track_b_policy.svg",
    "docs/WEEK08_R3_FINAL_ANALYSIS.md",
    "docs/WEEK08_R3_PHASE9_SCIENTIFIC_REVIEW.md",
    "docs/WEEK08_R3_PRESENTATION.md",
    "docs/WEEK08_R3_DEMO_REHEARSAL.md",
)))


class PublicReleaseError(ValueError):
    """Raised when the public package is incomplete or unsafe."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PublicReleaseError(message)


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


def _is_link_or_reparse(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0)
        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    )


def _public_records(root: Path) -> list[dict[str, Any]]:
    require(tuple(sorted(PUBLIC_FILES)) == PUBLIC_FILES, "Public file allowlist is not sorted")
    records: list[dict[str, Any]] = []
    for relative in PUBLIC_FILES:
        require("\\" not in relative and not relative.startswith("/") and ".." not in Path(relative).parts, f"Unsafe public path: {relative}")
        path = root / relative
        require(path.is_file(), f"Missing public release file: {relative}")
        require(not _is_link_or_reparse(path), f"Linked public release file is forbidden: {relative}")
        content = path.read_bytes()
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise PublicReleaseError(f"Public release file is not UTF-8: {relative}") from exc
        lowered = text.lower()
        require("sealed_labels" not in lowered and "data/holdout" not in lowered, f"Private locator leaked into {relative}")
        require("<script" not in lowered, f"Executable markup is forbidden: {relative}")
        records.append({
            "path": relative,
            "size_bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        })
    return records


def _write_zip(root: Path, archive_path: Path, records: Sequence[Mapping[str, Any]]) -> None:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = archive_path.with_name(archive_path.name + ".tmp")
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_STORED) as archive:
            for record in records:
                relative = str(record["path"])
                info = zipfile.ZipInfo(relative, FIXED_TIMESTAMP)
                info.compress_type = zipfile.ZIP_STORED
                info.create_system = 3
                info.external_attr = FIXED_MODE << 16
                info.extra = b""
                info.comment = b""
                archive.writestr(info, (root / relative).read_bytes())
        os.replace(temporary, archive_path)
    finally:
        temporary.unlink(missing_ok=True)


def _manifest(root: Path, archive_path: Path, records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    phase94 = json.loads((root / "reports/week08_r3_phase9_scientific_review.json").read_text(encoding="utf-8"))
    require(phase94.get("status") == "PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF", "Scientific review is not ready for release review")
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": "READY_PENDING_NAMED_HUMAN_G8_SIGNOFF",
        "cycle_id": "week08-r3-confirmatory-20261116",
        "archive": {
            "path": ARCHIVE_REL.as_posix(),
            "format": "zip",
            "compression": "stored",
            "size_bytes": archive_path.stat().st_size,
            "sha256": sha256_file(archive_path),
            "file_count": len(records),
        },
        "files": list(records),
        "file_set_sha256": canonical_sha256(list(records)),
        "privacy": {
            "classification": "sanitized_public_aggregate_evidence",
            "contains_source_pixels": False,
            "contains_prepared_arrays": False,
            "contains_label_payloads": False,
            "contains_pair_or_attempt_identifiers": False,
            "contains_transforms_or_per_attempt_diagnostics": False,
            "contains_private_archive": False,
        },
        "claim_scope": {
            "scope": "source_specific_software_evidence_only",
            "policy_status": "non_deployed",
            "g8": "PENDING_NAMED_HUMAN_SIGNOFF",
        },
        "excluded": [
            "source image bytes",
            "prepared image arrays",
            "sealed labels and per-case ground truth",
            "pair-level and attempt-level identifiers",
            "estimated transforms and raw diagnostics",
            "restricted private evidence archive",
        ],
    }
    manifest["manifest_payload_sha256"] = canonical_sha256(manifest)
    return manifest


def _write_manifest(path: Path, manifest: Mapping[str, Any]) -> None:
    content = json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_text(content, encoding="utf-8", newline="\n")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def build_release(root: Path) -> dict[str, Any]:
    root = root.resolve()
    archive_path, manifest_path = root / ARCHIVE_REL, root / MANIFEST_REL
    records = _public_records(root)
    _write_zip(root, archive_path, records)
    manifest = _manifest(root, archive_path, records)
    _write_manifest(manifest_path, manifest)
    verify_release(root)
    return manifest


def verify_release(root: Path) -> dict[str, Any]:
    root = root.resolve()
    archive_path, manifest_path = root / ARCHIVE_REL, root / MANIFEST_REL
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(isinstance(manifest, dict), "Public release manifest is not an object")
    payload = dict(manifest)
    recorded_hash = payload.pop("manifest_payload_sha256", None)
    require(recorded_hash == canonical_sha256(payload), "Public release manifest self-hash mismatch")
    require(manifest.get("schema_version") == SCHEMA_VERSION, "Unexpected public release schema")
    records = _public_records(root)
    require(manifest.get("files") == records, "Public release file records changed")
    require(manifest.get("file_set_sha256") == canonical_sha256(records), "Public file-set hash mismatch")
    archive = manifest.get("archive", {})
    require(archive.get("file_count") == len(records), "Public archive count mismatch")
    require(archive.get("size_bytes") == archive_path.stat().st_size, "Public archive size mismatch")
    require(archive.get("sha256") == sha256_file(archive_path), "Public archive hash mismatch")
    with zipfile.ZipFile(archive_path, "r") as zip_file:
        members = zip_file.infolist()
        require(len(members) == len(records), "Public archive member count mismatch")
        require(len({member.filename for member in members}) == len(members), "Duplicate public archive member")
        require([member.filename for member in members] == list(PUBLIC_FILES), "Public archive inventory/order mismatch")
        for member, record in zip(members, records):
            require(member.compress_type == zipfile.ZIP_STORED, "Public archive compression changed")
            require(member.date_time == FIXED_TIMESTAMP, "Public archive timestamp changed")
            content = zip_file.read(member)
            require(len(content) == record["size_bytes"], f"Archived size mismatch: {member.filename}")
            require(hashlib.sha256(content).hexdigest() == record["sha256"], f"Archived hash mismatch: {member.filename}")
            require(content == (root / member.filename).read_bytes(), f"Archived bytes differ: {member.filename}")
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "check"))
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    manifest = build_release(args.root) if args.command == "build" else verify_release(args.root)
    print(json.dumps({
        "status": manifest["status"],
        "archive_sha256": manifest["archive"]["sha256"],
        "file_count": manifest["archive"]["file_count"],
        "manifest_payload_sha256": manifest["manifest_payload_sha256"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
