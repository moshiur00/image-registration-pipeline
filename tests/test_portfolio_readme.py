"""Portfolio README, citation metadata, and public quickstart checks."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_quickstart_runs_without_private_data_or_writes(tmp_path: Path) -> None:
    process = subprocess.run(
        [sys.executable, "-B", str(ROOT / "examples/quickstart.py")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert process.returncode == 0, process.stderr
    assert "Expected Moving -> Fixed" in process.stdout
    assert "Estimated Moving -> Fixed" in process.stdout
    match = re.search(r"Translation error: ([0-9.]+) px", process.stdout)
    assert match is not None
    assert float(match.group(1)) < 0.1
    assert list(tmp_path.iterdir()) == []


def test_citation_metadata_is_public_and_matches_the_release() -> None:
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert citation["cff-version"] == "1.2.0"
    assert citation["title"] == "Image Registration Pipeline"
    assert citation["type"] == "software"
    assert citation["version"] == "0.1.0"
    assert citation["date-released"].isoformat() == "2026-11-27"
    assert citation["license"] == "MIT"
    assert citation["authors"] == [
        {"family-names": "Rahman", "given-names": "Md Moshiur"}
    ]
    assert citation["repository-code"].endswith("/image-registration-pipeline")
    assert "week08-r3-g8-20261127" in citation["url"]
    assert "email" not in citation["authors"][0]


def test_mit_license_and_package_metadata_are_consistent() -> None:
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License\n")
    assert "Copyright (c) 2026 Md Moshiur Rahman" in license_text
    assert 'license = "MIT"' in pyproject
    assert 'license-files = ["LICENSE"]' in pyproject
    assert "[MIT License](LICENSE)" in readme
    assert "does not\noverride the separate terms of third-party datasets" in readme


def test_readme_has_portfolio_navigation_without_weekly_structure() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for heading in (
        "## Results at a glance",
        "## Methods and study design",
        "## Final controlled evaluation",
        "## Research workbench",
        "## Quick start",
        "## Data availability",
        "## Scope and limitations",
    ):
        assert heading in readme
    assert "**Track A**" in readme and "**Track B**" in readme
    assert "docs/assets/readme/condition_success.svg" in readme
    assert "docs/assets/readme/policy_coverage.svg" in readme
    assert "scripts/readme_portfolio_figures.py --check" in readme
    assert "examples\\quickstart.py" in readme
    assert "examples/quickstart.py" in readme
    assert not any(line.startswith("## Week ") for line in readme.splitlines())
