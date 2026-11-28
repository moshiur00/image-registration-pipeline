"""Reproducibility and integrity checks for the README presentation figures."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/readme_portfolio_figures.py"
FIGURE_DIRECTORY = ROOT / "docs/assets/readme"
SVG_NAMESPACE = "http://www.w3.org/2000/svg"


def _normalized_text(root: ET.Element) -> str:
    return " ".join(" ".join(root.itertext()).split())


def test_readme_figures_are_reproducible_from_sanitized_tables() -> None:
    process = subprocess.run(
        [sys.executable, "-B", str(SCRIPT), "--root", str(ROOT), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert process.returncode == 0, process.stderr
    assert "README figures verified" in process.stdout


def test_readme_figures_are_accessible_self_contained_svg() -> None:
    expected = {
        "condition_success.svg": ("condition-title", "condition-desc"),
        "policy_coverage.svg": ("policy-title", "policy-desc"),
    }
    for name, labelled_by in expected.items():
        root = ET.parse(FIGURE_DIRECTORY / name).getroot()
        assert root.tag == f"{{{SVG_NAMESPACE}}}svg"
        assert root.attrib["role"] == "img"
        assert tuple(root.attrib["aria-labelledby"].split()) == labelled_by
        title = root.find(f"{{{SVG_NAMESPACE}}}title")
        description = root.find(f"{{{SVG_NAMESPACE}}}desc")
        metadata = root.find(f"{{{SVG_NAMESPACE}}}metadata")
        assert title is not None and title.text
        assert description is not None and description.text
        assert metadata is not None and metadata.text
        assert re.search(r"source-sha256=[0-9a-f]{64}", metadata.text)
        assert not any(element.tag.endswith("script") for element in root.iter())
        assert not any(
            attribute.endswith("href")
            for element in root.iter()
            for attribute in element.attrib
        )


def test_condition_figure_preserves_counts_uncertainty_and_scope() -> None:
    root = ET.parse(FIGURE_DIRECTORY / "condition_success.svg").getroot()
    text = _normalized_text(root)
    for label in (
        "No added stress",
        "Gaussian blur",
        "Gaussian noise",
        "Illumination shift",
        "Low texture",
        "Simulated multimodal mapping",
        "Occlusion",
        "Partial overlap",
        "Repeated pattern",
    ):
        assert label in text
    for count in (
        "36/36 · 100%",
        "35/36 · 97.2%",
        "31/36 · 86.1%",
        "34/36 · 94.4%",
        "22/36 · 61.1%",
    ):
        assert count in text
    assert "272 of 294 compatible attempts" in text
    assert "Wilson 95% CIs" in text
    assert "Attempts share one source" in text


def test_policy_figure_shows_the_unmet_frozen_gates() -> None:
    root = ET.parse(FIGURE_DIRECTORY / "policy_coverage.svg").getroot()
    text = _normalized_text(root)
    for statement in (
        "Selected 18 (75%)",
        "6 abstained · 25%",
        "minimum 20",
        "18/18",
        "0/3",
        "NOT DEPLOYED",
        "descriptive Wilson 95% CI 55.1–88.0%",
        "0 invalid · 0 missing decisions",
    ):
        assert statement in text


def test_reviewed_release_figures_remain_byte_identical() -> None:
    manifest = json.loads(
        (ROOT / "reports/week08_r3_public_release_manifest.json").read_text(
            encoding="utf-8"
        )
    )
    records = {record["path"]: record["sha256"] for record in manifest["files"]}
    frozen_paths = (
        "docs/figures/week08_r3_phase9/track_a_condition_rates.svg",
        "docs/figures/week08_r3_phase9/track_b_policy.svg",
    )
    for relative in frozen_paths:
        digest = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        assert digest == records[relative]
    assert not any(path.startswith("docs/assets/readme/") for path in records)
