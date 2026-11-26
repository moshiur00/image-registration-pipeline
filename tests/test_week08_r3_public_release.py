"""Tests for the deterministic sanitized R3 public evidence package."""

from __future__ import annotations

import importlib.util
import json
import shutil
import zipfile
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/week08_r3_public_release.py"


def load_module():
    spec = importlib.util.spec_from_file_location("week08_r3_public_release_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tracked_manifest_is_self_hashed_and_privacy_scoped() -> None:
    module = load_module()
    manifest = json.loads((ROOT / module.MANIFEST_REL).read_text(encoding="utf-8"))
    payload = dict(manifest)
    recorded = payload.pop("manifest_payload_sha256")
    assert recorded == module.canonical_sha256(payload)
    assert manifest["status"] == "READY_PENDING_NAMED_HUMAN_G8_SIGNOFF"
    assert manifest["archive"]["file_count"] == 22
    assert manifest["claim_scope"]["policy_status"] == "non_deployed"
    assert all(value is False for key, value in manifest["privacy"].items() if key.startswith("contains_"))


def test_public_file_records_are_exact_and_exclude_private_evidence() -> None:
    module = load_module()
    manifest = json.loads((ROOT / module.MANIFEST_REL).read_text(encoding="utf-8"))
    assert [record["path"] for record in manifest["files"]] == list(module.PUBLIC_FILES)
    assert manifest["file_set_sha256"] == module.canonical_sha256(manifest["files"])
    for record in manifest["files"]:
        path = ROOT / record["path"]
        assert record["size_bytes"] == path.stat().st_size
        assert record["sha256"] == module.sha256_file(path)
        lowered = record["path"].lower()
        assert "outputs/" not in lowered
        assert "holdout" not in lowered
        assert "label" not in lowered


def test_public_archive_verifies_with_fixed_metadata() -> None:
    module = load_module()
    manifest = module.verify_release(ROOT)
    archive_path = ROOT / module.ARCHIVE_REL
    assert manifest["archive"]["sha256"] == module.sha256_file(archive_path)
    with zipfile.ZipFile(archive_path) as archive:
        members = archive.infolist()
        assert [member.filename for member in members] == list(module.PUBLIC_FILES)
        assert all(member.date_time == module.FIXED_TIMESTAMP for member in members)
        assert all(member.compress_type == zipfile.ZIP_STORED for member in members)


def _copy_public_fixture(module, target: Path) -> None:
    for relative in module.PUBLIC_FILES:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, destination)


def test_repeated_builds_are_byte_identical_and_tampering_fails(tmp_path: Path) -> None:
    module = load_module()
    root = tmp_path / "project"
    _copy_public_fixture(module, root)
    first = module.build_release(root)
    archive = root / module.ARCHIVE_REL
    manifest = root / module.MANIFEST_REL
    first_archive = archive.read_bytes()
    first_manifest = manifest.read_bytes()
    second = module.build_release(root)
    assert second == first
    assert archive.read_bytes() == first_archive
    assert manifest.read_bytes() == first_manifest
    public_file = root / module.PUBLIC_FILES[0]
    public_file.write_text(public_file.read_text(encoding="utf-8") + "tampered\n", encoding="utf-8")
    with pytest.raises(module.PublicReleaseError, match="file records changed"):
        module.verify_release(root)

