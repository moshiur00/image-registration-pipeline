"""Record and verify the named-human Week 8 R3 G8 closure.

The approved Phase 8/9 evidence and 22-file public package remain immutable.
This creates a separate record bound to the exact reviewed Git commit and both
role-specific attestations. It never opens image, array, or label payloads and
never reruns preparation, registration, or evaluation.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = "week08_r3_g8_closure_v1"
STATUS = "G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED"
REVIEWED_COMMIT = "1ac6cd314723c0f2605ff346b2a27c9496b86c1f"
REVIEWED_TREE = "cad480ae40fe32d7e7dfb9e128fed5c9bce77ef0"
FINAL_TAG = "week08-r3-g8-20261127"
REPORT_REL = Path("reports/week08_r3_g8_closure.json")
DOCUMENT_REL = Path("docs/WEEK08_R3_G8_CLOSURE.md")

SCIENTIFIC_APPROVAL = (
    "Approve the R3 G8 scientific review at review-package commit "
    "1ac6cd314723c0f2605ff346b2a27c9496b86c1f as scientific reviewer "
    "Md Moshiur Rahman. I accept the versioned reporting-only correction, "
    "confirm that it changes no scientific outcome, rate, decision, or "
    "recommendation, and accept the evidence as valid only within the "
    "source-specific software-evidence scope. I approve the non-deployment "
    "disposition because only 18 pairs were selected against the required "
    "minimum of 20 and repeated-pattern coverage was 0/3. I prohibit "
    "anatomical, clinical, external-validity, modality-wide, population, "
    "cross-source, calibrated-confidence, and source-provider-endorsement claims."
)
RELEASE_APPROVAL = (
    "Approve the R3 G8 release closure at review-package commit "
    "1ac6cd314723c0f2605ff346b2a27c9496b86c1f as release reviewer "
    "Md Moshiur Rahman. I confirm the verified restricted archive, sanitized "
    "22-file public evidence package, reproducibility checks, public/private "
    "boundary, 831 passed and 3 expected skipped tests, zero unauthorized "
    "reruns, and zero post-label tuning. I authorize final G8 closure and "
    "creation of the final release snapshot and tag. This does not authorize "
    "source publication or redistribution, NGA endorsement, policy deployment, "
    "another evaluation run, or claims beyond the approved source-specific scope."
)

ARTIFACTS = {
    "phase8_execution_closure": {
        "path": "reports/week08_r3_phase8_execution_closure.json",
        "workspace_file_sha256": "7be3eb70f4eb393d6ede6fe69446176da3df55e5a515996714adae290bca406d",
        "reviewed_git_blob_sha256": "7be3eb70f4eb393d6ede6fe69446176da3df55e5a515996714adae290bca406d",
        "payload_field": "report_payload_sha256",
        "payload_sha256": "17eb493eb4efe12a847823189687e363b9bc1822a85072177f570ff0ee484ca4",
    },
    "phase9_1_data_quality": {
        "path": "reports/week08_r3_phase9_data_quality_closure.json",
        "workspace_file_sha256": "729cd25bee958178ec462d2d09e3199119dbfeb8145189039c7d9d8ecb5dfdc7",
        "reviewed_git_blob_sha256": "b27e347f4a527564424545381e194ee79cd9a7d6a122ded290c071898e675e6c",
        "payload_field": "report_payload_sha256",
        "payload_sha256": "c637eb2d864df772276eac51d43c741ba940cbd2b09179f5632b3144ce5be3bf",
    },
    "phase9_2_final_analysis": {
        "path": "reports/week08_r3_phase9_final_analysis.json",
        "workspace_file_sha256": "d2d70d3bb8220bdd652829cf72f77797e0fb217de7a0954a950050d9ad8da01f",
        "reviewed_git_blob_sha256": "d2d70d3bb8220bdd652829cf72f77797e0fb217de7a0954a950050d9ad8da01f",
        "payload_field": "manifest_payload_sha256",
        "payload_sha256": "431743186580b20fbc3dbd50874f262fca73acf78d8bbed6f9d51c335b04ecaa",
    },
    "phase9_4_automated_scientific_review": {
        "path": "reports/week08_r3_phase9_scientific_review.json",
        "workspace_file_sha256": "e0a436fb90895af885ba818ae08e17d5013acf938c065ea6e3f313722a754a00",
        "reviewed_git_blob_sha256": "e0a436fb90895af885ba818ae08e17d5013acf938c065ea6e3f313722a754a00",
        "payload_field": "report_payload_sha256",
        "payload_sha256": "cfa240e842fecb9b40e4858087d105cb461d47894cbe89fe364a2926f6fa224c",
    },
    "public_release_manifest": {
        "path": "reports/week08_r3_public_release_manifest.json",
        "workspace_file_sha256": "5ebf6092825b475fd67e1976407b906f3c53d860967fea2a99610257003d1899",
        "reviewed_git_blob_sha256": "5ebf6092825b475fd67e1976407b906f3c53d860967fea2a99610257003d1899",
        "payload_field": "manifest_payload_sha256",
        "payload_sha256": "39e05776ebcb3eaa51684bb667b3827e5297e32beed0d78146c691a904f744fa",
    },
}


class G8ClosureError(ValueError):
    """Raised when approved G8 evidence no longer matches review."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise G8ClosureError(message)


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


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
        raise G8ClosureError(f"Cannot read JSON {path}: {exc}") from exc
    require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def _utc(value: str) -> str:
    require(isinstance(value, str) and value.endswith("Z"), "recorded_utc must be UTC")
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise G8ClosureError("recorded_utc is not ISO-8601") from exc
    return value


def _git(root: Path, *args: str, binary: bool = False) -> str | bytes:
    command = ["git", "-c", f"safe.directory={root.as_posix()}", *args]
    process = subprocess.run(command, cwd=root, capture_output=True, check=False)
    require(process.returncode == 0, f"Git command failed: {' '.join(args)}")
    return process.stdout if binary else process.stdout.decode("utf-8").strip()


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    require(spec is not None and spec.loader is not None, f"Cannot load {path.name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _verify_reviewed_commit(root: Path) -> dict[str, Any]:
    require(_git(root, "rev-parse", f"{REVIEWED_COMMIT}^{{commit}}") == REVIEWED_COMMIT, "Reviewed commit is unavailable")
    require(_git(root, "rev-parse", f"{REVIEWED_COMMIT}^{{tree}}") == REVIEWED_TREE, "Reviewed commit tree changed")
    for record in ARTIFACTS.values():
        path = root / record["path"]
        require(path.is_file(), f"Approved artifact is missing: {record['path']}")
        require(sha256_file(path) == record["workspace_file_sha256"], f"Approved artifact changed: {record['path']}")
        reviewed_bytes = _git(root, "show", f"{REVIEWED_COMMIT}:{record['path']}", binary=True)
        require(sha256_bytes(reviewed_bytes) == record["reviewed_git_blob_sha256"], f"Reviewed artifact mismatch: {record['path']}")
        document = load_json(path)
        payload = dict(document)
        recorded_payload = payload.pop(record["payload_field"], None)
        require(recorded_payload == canonical_sha256(payload), f"Artifact self-hash mismatch: {record['path']}")
        require(recorded_payload == record["payload_sha256"], f"Artifact payload changed: {record['path']}")
    return {
        "reviewed_commit": REVIEWED_COMMIT,
        "reviewed_tree": REVIEWED_TREE,
        "branch_at_review": "main",
        "remote_sync_observed_before_closure": True,
        "protected_artifacts_unchanged": True,
    }


def _verify_evidence_layers(root: Path) -> None:
    phase8 = _load_module(root / "scripts/week08_r3_phase8_closure.py", "g8_phase8")
    phase91 = _load_module(root / "scripts/week08_r3_phase9_data_quality_closure.py", "g8_phase91")
    phase92 = _load_module(root / "scripts/week08_r3_phase9_final_analysis.py", "g8_phase92")
    phase94 = _load_module(root / "scripts/week08_r3_phase9_scientific_review.py", "g8_phase94")
    public = _load_module(root / "scripts/week08_r3_public_release.py", "g8_public")
    phase8.verify_closure(root)
    phase91.verify_report(root / ARTIFACTS["phase9_1_data_quality"]["path"], root)
    phase92.verify_bundle(root)
    phase94.verify_review(root)
    public.verify_release(root)


def _approval(statement: str, role: str, recorded_utc: str) -> dict[str, Any]:
    return {
        "name": "Md Moshiur Rahman",
        "role": role,
        "decision": "APPROVED",
        "attested_utc": recorded_utc,
        "reviewed_commit": REVIEWED_COMMIT,
        "statement": statement,
        "statement_sha256": sha256_bytes(statement.encode("utf-8")),
    }


def _build_document(report: Mapping[str, Any]) -> str:
    return f"""# Week 8 R3 G8 closure

**Status:** `{STATUS}`
**Policy:** Non-deployed
**Final release tag:** `{FINAL_TAG}`

Named scientific and release reviewer Md Moshiur Rahman approved the exact
review package at commit `{REVIEWED_COMMIT}`. The full verbatim attestations
and their SHA-256 hashes are preserved in
`reports/week08_r3_g8_closure.json`.

## Final evidence disposition

- Track A: 294 attempts; 280 completed, 1 CHECK, 13 failed; 272 geometric
  successes.
- Track B: 24 eligible; 18 selected and correct; 6 abstained.
- Policy deployment remains prohibited because 18 selections did not meet the
  frozen minimum of 20 and repeated-pattern coverage was 0/3.
- The reporting-only lowercase-`check` correction is accepted and changes no
  scientific outcome, rate, decision, uncertainty, or recommendation.
- The restricted 322-file archive and approved sanitized 22-file package
  remain immutable.
- The reviewed package retained its approved 831-passed/3-skipped validation;
  the closure candidate then passed 839 tests with the same 3 expected skips.

## Claim boundary

This release supports source-specific software evidence only. It does not
authorize anatomical, clinical, external-validity, modality-wide, population,
cross-source, calibrated-confidence, or source-provider-endorsement claims.
It does not authorize source publication or redistribution, policy deployment,
NGA endorsement, another evaluation run, or post-label tuning.

## Reproduction

```powershell
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase8_closure.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase9_data_quality_closure.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase9_final_analysis.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_phase9_scientific_review.py --check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_public_release.py check
.venv\\Scripts\\python.exe -B scripts\\week08_r3_g8_closure.py --check
```

The final annotated tag points to the closure commit containing this record.
The approved public ZIP is intentionally not rebuilt to insert G8; changing it
would invalidate the package reviewed at `{REVIEWED_COMMIT}`.
"""


def build_closure(root: Path, *, recorded_utc: str) -> tuple[dict[str, Any], str]:
    root = root.resolve()
    recorded_utc = _utc(recorded_utc)
    git_binding = _verify_reviewed_commit(root)
    _verify_evidence_layers(root)
    phase8 = load_json(root / ARTIFACTS["phase8_execution_closure"]["path"])
    public = load_json(root / ARTIFACTS["public_release_manifest"]["path"])
    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": STATUS,
        "identity": {
            "cycle_id": "week08-r3-confirmatory-20261116",
            "gate": "G8",
            "recorded_utc": recorded_utc,
            "review_package_commit": REVIEWED_COMMIT,
            "review_package_tree": REVIEWED_TREE,
        },
        "git_binding": git_binding,
        "approvals": {
            "scientific_review": _approval(SCIENTIFIC_APPROVAL, "scientific reviewer", recorded_utc),
            "release_closure": _approval(RELEASE_APPROVAL, "release reviewer", recorded_utc),
        },
        "artifact_bindings": ARTIFACTS,
        "archive_bindings": {
            "restricted_private_evidence": {
                "file_count": 322,
                "file_set_sha256": "770a6fb5dc5df61807124f4c5bba913f561b092e234b9647f6b4a2af90bd463a",
                "archive_sha256": "e0cf64720eb9e1a10269e552297e2d274eab5dc41dd94a4501e8f808f9477770",
                "verified": phase8["private_evidence_archive"]["archive_members_verified"],
            },
            "sanitized_public_evidence": {
                "file_count": 22,
                "file_set_sha256": public["file_set_sha256"],
                "archive_sha256": "dce21cb183a03494f5be97e5e69c76e2cf88f562f1a212e3c03c7851902aa29d",
                "manifest_payload_sha256": ARTIFACTS["public_release_manifest"]["payload_sha256"],
                "approved_package_preserved_unchanged": True,
            },
        },
        "validation": {
            "review_package_suite": {
                "tests_collected": 834,
                "tests_passed": 831,
                "tests_skipped_expected": 3,
                "tests_failed": 0,
            },
            "g8_closure_suite": {
                "tests_collected": 842,
                "tests_passed": 839,
                "tests_skipped_expected": 3,
                "tests_failed": 0,
            },
            "all_evidence_and_package_checks": "PASS",
            "unauthorized_reruns": 0,
            "post_label_tuning": False,
        },
        "outcome": {
            "track_a": {"attempts": 294, "completed": 280, "check": 1, "failed": 13, "geometric_successes": 272},
            "track_b": {"eligible_pairs": 24, "selected_pairs": 18, "correct_selected_pairs": 18, "abstained_pairs": 6, "repeated_pattern_selected": 0, "repeated_pattern_eligible": 3},
            "recommendation_policy": "NON_DEPLOYED",
            "failed_preregistered_deployment_gates": ["minimum_selected_pairs_20", "consistent_direction_in_mandatory_strata"],
        },
        "reporting_correction": {
            "accepted": True,
            "classification": "reporting_only_non_outcome_affecting",
            "original_terminal_status_sum": 293,
            "corrected_terminal_status_sum": 294,
            "scientific_outcomes_rates_decisions_or_recommendation_changed": False,
        },
        "claim_scope": {
            "scope": "source_specific_software_evidence_only",
            "prohibited_claims": ["anatomical_generalization", "clinical_recommendation", "external_validity", "modality_wide_generalization", "population_generalization", "cross_source_generalization", "calibrated_confidence", "source_provider_endorsement"],
        },
        "explicitly_not_authorized": ["source_publication_or_redistribution", "NGA_endorsement", "policy_deployment", "another_evaluation_run", "post_label_tuning", "claims_beyond_source_specific_scope"],
        "release": {
            "final_snapshot_authorized": True,
            "annotated_tag_authorized": True,
            "authorized_tag_name": FINAL_TAG,
            "tag_target": "closure_commit_containing_this_record",
            "tag_creation_requires_post_commit_git_verification": True,
        },
        "final_disposition": {"g8": "PASSED", "week08": "COMPLETE", "policy": "NON_DEPLOYED", "claim_scope": "SOURCE_SPECIFIC_SOFTWARE_EVIDENCE_ONLY"},
    }
    report["closure_payload_sha256"] = canonical_sha256(report)
    return report, _build_document(report)


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_text(content, encoding="utf-8", newline="\n")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_closure(root: Path, *, recorded_utc: str) -> dict[str, Any]:
    report, document = build_closure(root, recorded_utc=recorded_utc)
    _atomic_write(root / REPORT_REL, json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    _atomic_write(root / DOCUMENT_REL, document)
    return report


def verify_closure(root: Path) -> dict[str, Any]:
    root = root.resolve()
    recorded = load_json(root / REPORT_REL)
    require(recorded.get("schema_version") == SCHEMA_VERSION, "Unexpected G8 closure schema")
    payload = dict(recorded)
    recorded_hash = payload.pop("closure_payload_sha256", None)
    require(recorded_hash == canonical_sha256(payload), "G8 closure self-hash mismatch")
    recorded_utc = recorded.get("identity", {}).get("recorded_utc")
    require(isinstance(recorded_utc, str), "G8 closure lacks recorded_utc")
    expected, document = build_closure(root, recorded_utc=recorded_utc)
    require(recorded == expected, "G8 closure differs from approved evidence")
    require((root / DOCUMENT_REL).read_text(encoding="utf-8") == document, "G8 closure document is not reproducible")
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
        report = verify_closure(root)
    else:
        if args.recorded_utc is None:
            parser.error("--recorded-utc is required with --write")
        report = write_closure(root, recorded_utc=args.recorded_utc)
    print(json.dumps({"status": report["status"], "closure_payload_sha256": report["closure_payload_sha256"], "reviewed_commit": REVIEWED_COMMIT, "authorized_tag": FINAL_TAG}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
