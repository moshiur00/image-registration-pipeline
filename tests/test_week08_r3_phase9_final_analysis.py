"""Tests for the versioned R3 Phase 9.2 reporting correction."""

from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/week08_r3_phase9_final_analysis.py"


def load_module():
    spec = importlib.util.spec_from_file_location("week08_r3_phase92_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _minimal_tables(module):
    tables = {name: [] for name in module.TABLE_FILES}
    tables["track_a_overall.csv"] = [
        {"attempts": 2, "completed": 1, "check": 0, "failed": 0}
    ]
    tables["track_a_mandatory_strata.csv"] = [
        {
            "dimension": "source_id",
            "stratum": "enrolled_source_001",
            "attempts": 2,
            "completed": 1,
            "check": 0,
            "failed": 0,
        }
    ]
    tables["runtime_failure_similarity.csv"] = [
        {"method_id": "method", "attempts": 2, "completed": 1, "check": 1, "failed": 0}
    ]
    return tables


def _minimal_summary():
    dimensions = {
        "source_id": "source-private",
        "modality_class": "monomodal",
        "transform_model": "affine",
        "condition": "none",
        "severity": "baseline",
        "source_role": "full_project_independent",
    }
    return {
        "track_a": {
            "attempts": [
                {"execution_status": "completed", "method_id": "method", **dimensions},
                {"execution_status": "check", "method_id": "method", **dimensions},
            ]
        }
    }


def test_corrects_lowercase_check_without_changing_attempt_denominator() -> None:
    module = load_module()
    corrected = module.correct_status_counts(_minimal_tables(module), _minimal_summary())
    overall = corrected["track_a_overall.csv"][0]
    assert (overall["completed"], overall["check"], overall["failed"]) == (1, 1, 0)
    assert overall["completed"] + overall["check"] + overall["failed"] == overall["attempts"] == 2
    source = corrected["track_a_mandatory_strata.csv"][0]
    assert (source["completed"], source["check"], source["failed"]) == (1, 1, 0)


def test_rejects_nonreconciling_method_statuses() -> None:
    module = load_module()
    tables = _minimal_tables(module)
    tables["runtime_failure_similarity.csv"][0]["check"] = 0
    with pytest.raises(module.AnalysisError, match="Method statuses do not reconcile"):
        module.correct_status_counts(tables, _minimal_summary())


def test_tracked_manifest_and_public_artifact_hashes_are_consistent() -> None:
    module = load_module()
    manifest_path = ROOT / module.MANIFEST_REL
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    payload = dict(manifest)
    recorded = payload.pop("manifest_payload_sha256")
    assert recorded == module.canonical_sha256(payload)
    assert manifest["status"] == "PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW"
    assert manifest["headline_results"]["track_a"]["status_counts"] == {
        "check": 1,
        "completed": 280,
        "failed": 13,
    }
    assert manifest["headline_results"]["track_b"]["selected_pairs"] == 18
    assert manifest["headline_results"]["track_b"]["abstained_pairs"] == 6
    assert manifest["reporting_correction"]["scientific_outcomes_rates_or_recommendation_changed"] is False
    for section, base in (("tables", ROOT / module.TABLE_DIR_REL), ("figures", ROOT / module.FIGURE_DIR_REL)):
        expected = module.TABLE_FILES if section == "tables" else module.FIGURE_FILES
        assert set(manifest["artifacts"][section]) == set(expected)
        for name in expected:
            record = manifest["artifacts"][section][name]
            path = base / name
            assert record["sha256"] == module.sha256_file(path)
            assert record["size_bytes"] == path.stat().st_size


def test_corrected_public_tables_reconcile_all_statuses_and_required_rows() -> None:
    module = load_module()
    table_dir = ROOT / module.TABLE_DIR_REL
    with (table_dir / "track_a_overall.csv").open(newline="", encoding="utf-8") as stream:
        overall = next(csv.DictReader(stream))
    assert sum(int(overall[name]) for name in ("completed", "check", "failed")) == int(overall["attempts"]) == 294
    assert int(overall["check"]) == 1

    with (table_dir / "track_a_mandatory_strata.csv").open(newline="", encoding="utf-8") as stream:
        strata = list(csv.DictReader(stream))
    assert {row["dimension"] for row in strata} == {
        "modality_class",
        "transform_model",
        "condition",
        "severity",
        "source_role",
        "source_id",
    }
    assert all(sum(int(row[name]) for name in ("completed", "check", "failed")) == int(row["attempts"]) for row in strata)
    assert all("source-private" not in json.dumps(row) for row in strata)

    with (table_dir / "pairwise_exact_mcnemar.csv").open(newline="", encoding="utf-8") as stream:
        assert len(list(csv.DictReader(stream))) == 9
    with (table_dir / "track_a_endpoint_distributions.csv").open(newline="", encoding="utf-8") as stream:
        assert len(list(csv.DictReader(stream))) == 126


@pytest.mark.skipif(not (ROOT / "outputs/week08_r3_final/evaluation_summary.json").is_file(), reason="restricted sealed evidence is not attached")
def test_private_rebuild_is_byte_identical_and_detects_tampering(tmp_path: Path) -> None:
    module = load_module()
    tables = tmp_path / "tables"
    figures = tmp_path / "figures"
    manifest = tmp_path / "manifest.json"
    module.generate_bundle(
        ROOT,
        generated_utc="2026-11-26T22:58:30Z",
        table_dir=tables,
        figure_dir=figures,
        manifest_path=manifest,
    )
    module.verify_bundle(ROOT, manifest_path=manifest, table_dir=tables, figure_dir=figures)
    table = tables / "track_a_overall.csv"
    table.write_text(table.read_text(encoding="utf-8") + "tampered\n", encoding="utf-8")
    with pytest.raises(module.AnalysisError, match="Table is not reproducible"):
        module.verify_bundle(ROOT, manifest_path=manifest, table_dir=tables, figure_dir=figures)


def test_public_bundle_contains_no_private_identifiers() -> None:
    module = load_module()
    paths = [ROOT / module.MANIFEST_REL]
    paths.extend((ROOT / module.TABLE_DIR_REL / name) for name in module.TABLE_FILES)
    paths.extend((ROOT / module.FIGURE_DIR_REL / name) for name in module.FIGURE_FILES)
    for path in paths:
        module._validate_sanitized(path.read_bytes(), path.name)

