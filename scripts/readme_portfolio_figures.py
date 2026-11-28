"""Build the portfolio-facing README figures from sanitized final tables.

The reviewed Phase 9 figures are release evidence and remain untouched. This
script produces a separate, deterministic presentation layer for the README.
It reads aggregate CSV files only; no source pixels or restricted evidence are
required.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence


ROOT = Path(__file__).resolve().parents[1]
CONDITION_TABLE = Path("reports/week08_r3_phase9_tables/track_a_mandatory_strata.csv")
POLICY_TABLE = Path("reports/week08_r3_phase9_tables/track_b_overall.csv")
POLICY_STRATA_TABLE = Path(
    "reports/week08_r3_phase9_tables/track_b_mandatory_strata.csv"
)
OUTPUT_DIRECTORY = Path("docs/assets/readme")
CONDITION_FIGURE = "condition_success.svg"
POLICY_FIGURE = "policy_coverage.svg"
WILSON_Z = 1.959963984540054

CONDITION_ORDER = (
    ("none", "No added stress"),
    ("gaussian_blur", "Gaussian blur"),
    ("gaussian_noise", "Gaussian noise"),
    ("illumination", "Illumination shift"),
    ("low_texture", "Low texture"),
    ("multimodal_mapping", "Simulated multimodal mapping"),
    ("occlusion", "Occlusion"),
    ("partial_overlap", "Partial overlap"),
    ("repeated_pattern", "Repeated pattern"),
)
EXPECTED_CONDITION_COUNTS = {
    "none": (36, 36),
    "gaussian_blur": (36, 36),
    "gaussian_noise": (36, 36),
    "illumination": (36, 36),
    "low_texture": (36, 35),
    "multimodal_mapping": (6, 6),
    "occlusion": (36, 31),
    "partial_overlap": (36, 34),
    "repeated_pattern": (36, 22),
}
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"
INK = "#13233A"
MUTED = "#5D6B7A"
GRID = "#DDE4EA"
TRACK = "#EEF2F5"
BLUE = "#286F9B"
TEAL = "#176F78"
AMBER = "#E1AD55"
RED = "#B6423C"


class FigureError(ValueError):
    """Raised when the sanitized inputs no longer match the final results."""


@dataclass(frozen=True)
class ConditionResult:
    key: str
    label: str
    attempts: int
    successes: int
    rate: float
    lower: float
    upper: float


@dataclass(frozen=True)
class PolicyResult:
    eligible: int
    selected: int
    abstained: int
    invalid: int
    missing: int
    correct_selected: int
    coverage: float
    coverage_lower: float
    coverage_upper: float
    repeated_eligible: int
    repeated_selected: int


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FigureError(message)


def _read_csv(path: Path) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
    except (OSError, UnicodeError, csv.Error) as exc:
        raise FigureError(f"Cannot read sanitized table {path}: {exc}") from exc
    require(bool(rows), f"Sanitized table is empty: {path}")
    return rows


def _integer(row: Mapping[str, str], field: str) -> int:
    try:
        value = int(row[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise FigureError(f"Invalid integer field: {field}") from exc
    require(value >= 0, f"Negative count in field: {field}")
    return value


def _number(row: Mapping[str, str], field: str) -> float:
    try:
        value = float(row[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise FigureError(f"Invalid numeric field: {field}") from exc
    require(math.isfinite(value), f"Non-finite value in field: {field}")
    return value


def _wilson(successes: int, total: int) -> tuple[float, float]:
    require(total > 0 and 0 <= successes <= total, "Invalid Wilson interval counts")
    proportion = successes / total
    z_squared = WILSON_Z * WILSON_Z
    denominator = 1 + z_squared / total
    centre = (proportion + z_squared / (2 * total)) / denominator
    spread = (
        WILSON_Z
        * math.sqrt(
            proportion * (1 - proportion) / total
            + z_squared / (4 * total * total)
        )
        / denominator
    )
    return max(0.0, centre - spread), min(1.0, centre + spread)


def _condition_results(root: Path) -> list[ConditionResult]:
    rows = [
        row
        for row in _read_csv(root / CONDITION_TABLE)
        if row.get("dimension") == "condition"
    ]
    indexed = {row.get("stratum", ""): row for row in rows}
    require(len(rows) == len(EXPECTED_CONDITION_COUNTS), "Duplicate condition rows found")
    require(
        set(indexed) == set(EXPECTED_CONDITION_COUNTS),
        "Condition inventory no longer matches the reviewed final table",
    )

    results: list[ConditionResult] = []
    for key, label in CONDITION_ORDER:
        row = indexed[key]
        attempts = _integer(row, "geometric_success_rate_denominator")
        successes = _integer(row, "geometric_success_rate_numerator")
        require(
            (attempts, successes) == EXPECTED_CONDITION_COUNTS[key],
            f"Reviewed condition counts changed: {key}",
        )
        rate = _number(row, "geometric_success_rate_value")
        lower = _number(row, "geometric_success_rate_ci_lower")
        upper = _number(row, "geometric_success_rate_ci_upper")
        expected_lower, expected_upper = _wilson(successes, attempts)
        require(abs(rate - successes / attempts) < 1.1e-6, f"Rate mismatch: {key}")
        require(abs(lower - expected_lower) < 1.1e-6, f"Lower CI mismatch: {key}")
        require(abs(upper - expected_upper) < 1.1e-6, f"Upper CI mismatch: {key}")
        results.append(
            ConditionResult(key, label, attempts, successes, rate, lower, upper)
        )

    require(sum(item.attempts for item in results) == 294, "Attempt total changed")
    require(sum(item.successes for item in results) == 272, "Success total changed")
    return results


def _policy_result(root: Path) -> PolicyResult:
    rows = _read_csv(root / POLICY_TABLE)
    require(len(rows) == 1 and rows[0].get("scope") == "overall", "Invalid policy table")
    row = rows[0]
    eligible = _integer(row, "eligible_pairs")
    selected = _integer(row, "selected_pairs")
    abstained = _integer(row, "abstained_pairs")
    invalid = _integer(row, "invalid_pairs")
    missing = _integer(row, "missing_decision_pairs")
    correct_selected = _integer(row, "correct_selected_pairs")
    require(
        (eligible, selected, abstained, invalid, missing, correct_selected)
        == (24, 18, 6, 0, 0, 18),
        "Reviewed policy counts changed",
    )
    coverage = _number(row, "coverage_value")
    coverage_lower = _number(row, "coverage_ci_lower")
    coverage_upper = _number(row, "coverage_ci_upper")
    expected_lower, expected_upper = _wilson(selected, eligible)
    require(abs(coverage - selected / eligible) < 1.1e-6, "Policy coverage mismatch")
    require(abs(coverage_lower - expected_lower) < 1.1e-6, "Policy lower CI mismatch")
    require(abs(coverage_upper - expected_upper) < 1.1e-6, "Policy upper CI mismatch")

    strata = [
        item
        for item in _read_csv(root / POLICY_STRATA_TABLE)
        if item.get("dimension") == "condition"
        and item.get("stratum") == "repeated_pattern"
    ]
    require(len(strata) == 1, "Repeated-pattern policy stratum is missing")
    repeated_eligible = _integer(strata[0], "eligible_pairs")
    repeated_selected = _integer(strata[0], "selected_pairs")
    require(
        (repeated_eligible, repeated_selected) == (3, 0),
        "Repeated-pattern policy result changed",
    )
    return PolicyResult(
        eligible,
        selected,
        abstained,
        invalid,
        missing,
        correct_selected,
        coverage,
        coverage_lower,
        coverage_upper,
        repeated_eligible,
        repeated_selected,
    )


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _percent(value: float) -> str:
    percentage = 100 * value
    if abs(percentage - round(percentage)) < 0.05:
        return f"{round(percentage):.0f}%"
    return f"{percentage:.1f}%"


def _svg_text(
    x: float,
    y: float,
    value: str,
    *,
    size: float = 14,
    fill: str = INK,
    weight: int = 400,
    anchor: str = "start",
    letter_spacing: float | None = None,
) -> str:
    spacing = (
        "" if letter_spacing is None else f' letter-spacing="{letter_spacing:g}"'
    )
    return (
        f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
        f'font-family="{FONT}" font-size="{size:g}" font-weight="{weight}" '
        f'fill="{fill}"{spacing}>{html.escape(value)}</text>'
    )


def _condition_svg(root: Path, results: Sequence[ConditionResult]) -> str:
    width, height = 1000, 660
    plot_left, plot_right = 252.0, 790.0
    value_x = 818.0
    first_y, row_gap = 128.0, 49.0

    def scale(value: float) -> float:
        return plot_left + value * (plot_right - plot_left)

    source_hash = _sha256(root / CONDITION_TABLE)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}" role="img" '
            'focusable="false" aria-labelledby="condition-title condition-desc">'
        ),
        '<title id="condition-title">Geometric success by condition</title>',
        (
            '<desc id="condition-desc">Horizontal dot and interval chart of geometric '
            'success for nine benchmark conditions. Repeated patterns had the lowest '
            'observed success, 22 of 36 attempts. Whiskers are Wilson 95 percent '
            'confidence intervals.</desc>'
        ),
        (
            '<metadata>Derived from reports/week08_r3_phase9_tables/'
            f'track_a_mandatory_strata.csv; source-sha256={source_hash}</metadata>'
        ),
        f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>',
        _svg_text(34, 43, "Geometric success by condition", size=24, weight=700),
        _svg_text(
            34,
            71,
            "Final source-specific evaluation · 272 of 294 compatible attempts met the geometric criterion",
            size=14,
            fill=MUTED,
        ),
        _svg_text(
            34,
            101,
            "CONDITION",
            size=11,
            fill=MUTED,
            weight=700,
            letter_spacing=1.1,
        ),
        _svg_text(
            value_x,
            101,
            "SUCCESS / ATTEMPTS",
            size=11,
            fill=MUTED,
            weight=700,
            letter_spacing=1.0,
        ),
    ]

    grid_top = first_y - 19
    grid_bottom = first_y + row_gap * (len(results) - 1) + 23
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = scale(tick)
        lines.append(
            f'<line x1="{x:.2f}" y1="{grid_top:.2f}" x2="{x:.2f}" '
            f'y2="{grid_bottom:.2f}" stroke="{GRID}" stroke-width="1"/>'
        )

    for index, item in enumerate(results):
        y = first_y + row_gap * index
        highlighted = item.key == "repeated_pattern"
        color = RED if highlighted else BLUE
        lines.extend(
            [
                _svg_text(
                    34,
                    y + 5,
                    item.label,
                    size=14,
                    fill=RED if highlighted else INK,
                    weight=650 if highlighted else 400,
                ),
                (
                    f'<line x1="{plot_left:.2f}" y1="{y:.2f}" '
                    f'x2="{plot_right:.2f}" y2="{y:.2f}" '
                    f'stroke="{TRACK}" stroke-width="3" stroke-linecap="round"/>'
                ),
                (
                    f'<line x1="{scale(item.lower):.2f}" y1="{y:.2f}" '
                    f'x2="{scale(item.upper):.2f}" y2="{y:.2f}" '
                    'stroke="#778899" stroke-width="3" stroke-linecap="round"/>'
                ),
                (
                    f'<line x1="{scale(item.lower):.2f}" y1="{y - 6:.2f}" '
                    f'x2="{scale(item.lower):.2f}" y2="{y + 6:.2f}" '
                    'stroke="#778899" stroke-width="2"/>'
                ),
                (
                    f'<line x1="{scale(item.upper):.2f}" y1="{y - 6:.2f}" '
                    f'x2="{scale(item.upper):.2f}" y2="{y + 6:.2f}" '
                    'stroke="#778899" stroke-width="2"/>'
                ),
                (
                    f'<circle cx="{scale(item.rate):.2f}" cy="{y:.2f}" r="7" '
                    f'fill="{color}" stroke="#FFFFFF" stroke-width="2"/>'
                ),
                _svg_text(
                    value_x,
                    y + 5,
                    f"{item.successes}/{item.attempts}  ·  {_percent(item.rate)}",
                    size=14,
                    fill=RED if highlighted else INK,
                    weight=650 if highlighted else 500,
                ),
            ]
        )

    axis_y = grid_bottom + 25
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        lines.append(
            _svg_text(
                scale(tick),
                axis_y,
                f"{int(tick * 100)}%",
                size=12,
                fill=MUTED,
                anchor="middle",
            )
        )
    lines.extend(
        [
            _svg_text(
                (plot_left + plot_right) / 2,
                axis_y + 27,
                "GEOMETRIC SUCCESS RATE",
                size=11,
                fill=MUTED,
                weight=700,
                anchor="middle",
                letter_spacing=1.0,
            ),
            f'<line x1="34" y1="613" x2="966" y2="613" stroke="{GRID}"/>',
            _svg_text(
                34,
                638,
                "Points show observed success; whiskers show Wilson 95% CIs. Attempts share one source, so intervals are descriptive.",
                size=12,
                fill=MUTED,
            ),
            "</svg>",
        ]
    )
    return "\n".join(lines) + "\n"


def _policy_svg(root: Path, result: PolicyResult) -> str:
    width, height = 1000, 410
    bar_left, bar_right = 44.0, 956.0
    bar_top, bar_height = 139.0, 58.0
    bar_width = bar_right - bar_left

    def scale(value: float) -> float:
        return bar_left + bar_width * value / result.eligible

    selected_right = scale(result.selected)
    minimum = 20
    minimum_x = scale(minimum)
    source_hashes = ",".join(
        (
            _sha256(root / POLICY_TABLE),
            _sha256(root / POLICY_STRATA_TABLE),
        )
    )
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}" role="img" '
            'focusable="false" aria-labelledby="policy-title policy-desc">'
        ),
        '<title id="policy-title">Selection policy: coverage and abstention</title>',
        (
            '<desc id="policy-desc">Stacked horizontal bar showing 18 selected and '
            '6 abstained among 24 eligible pairs. A marker at 20 shows the unmet '
            'deployment minimum. All 18 selections were geometrically correct, and '
            'repeated-pattern coverage was zero of three.</desc>'
        ),
        (
            '<metadata>Derived from reports/week08_r3_phase9_tables/track_b_overall.csv '
            'and track_b_mandatory_strata.csv; source-sha256='
            f'{source_hashes}</metadata>'
        ),
        f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>',
        _svg_text(
            44,
            43,
            "Selection policy: coverage and abstention",
            size=24,
            weight=700,
        ),
        _svg_text(
            44,
            71,
            "24 eligible pairs · one method selection or abstention per pair",
            size=14,
            fill=MUTED,
        ),
        _svg_text(
            44,
            108,
            "POLICY-ELIGIBLE PAIRS",
            size=11,
            fill=MUTED,
            weight=700,
            letter_spacing=1.0,
        ),
        _svg_text(
            956,
            108,
            "24 TOTAL",
            size=11,
            fill=MUTED,
            weight=700,
            anchor="end",
            letter_spacing=1.0,
        ),
        (
            f'<rect x="{bar_left:.2f}" y="{bar_top:.2f}" width="{bar_width:.2f}" '
            f'height="{bar_height:.2f}" rx="4" fill="{TRACK}"/>'
        ),
        (
            f'<path d="M {bar_left + 4:.2f} {bar_top:.2f} H {selected_right:.2f} '
            f'V {bar_top + bar_height:.2f} H {bar_left + 4:.2f} '
            f'Q {bar_left:.2f} {bar_top + bar_height:.2f} {bar_left:.2f} '
            f'{bar_top + bar_height - 4:.2f} V {bar_top + 4:.2f} '
            f'Q {bar_left:.2f} {bar_top:.2f} {bar_left + 4:.2f} {bar_top:.2f} Z" '
            f'fill="{TEAL}"/>'
        ),
        (
            f'<path d="M {selected_right:.2f} {bar_top:.2f} H {bar_right - 4:.2f} '
            f'Q {bar_right:.2f} {bar_top:.2f} {bar_right:.2f} {bar_top + 4:.2f} '
            f'V {bar_top + bar_height - 4:.2f} Q {bar_right:.2f} '
            f'{bar_top + bar_height:.2f} {bar_right - 4:.2f} '
            f'{bar_top + bar_height:.2f} H {selected_right:.2f} Z" fill="{AMBER}"/>'
        ),
        (
            f'<line x1="{minimum_x:.2f}" y1="120" x2="{minimum_x:.2f}" y2="211" '
            f'stroke="{RED}" stroke-width="3"/>'
        ),
        _svg_text(
            minimum_x,
            115,
            "minimum 20",
            size=12,
            fill=RED,
            weight=700,
            anchor="middle",
        ),
        _svg_text(
            (bar_left + selected_right) / 2,
            bar_top + 36,
            "Selected 18 (75%)",
            size=15,
            fill="#FFFFFF",
            weight=700,
            anchor="middle",
        ),
        _svg_text(
            880,
            bar_top + 36,
            "6 abstained · 25%",
            size=14,
            fill=INK,
            weight=700,
            anchor="middle",
        ),
    ]

    for tick in (0, 6, 12, 18, 24):
        x = scale(tick)
        lines.extend(
            [
                f'<line x1="{x:.2f}" y1="200" x2="{x:.2f}" y2="207" stroke="{MUTED}"/>',
                _svg_text(x, 224, str(tick), size=12, fill=MUTED, anchor="middle"),
            ]
        )

    lines.extend(
        [
            _svg_text(44, 274, "18/18", size=25, fill=TEAL, weight=700),
            _svg_text(
                44,
                297,
                "selected pairs geometrically correct",
                size=13,
                fill=MUTED,
            ),
            '<line x1="326" y1="253" x2="326" y2="309" stroke="#DDE4EA"/>',
            _svg_text(366, 274, "0/3", size=25, fill=RED, weight=700),
            _svg_text(
                366,
                297,
                "repeated-pattern pairs selected",
                size=13,
                fill=MUTED,
            ),
            '<line x1="645" y1="253" x2="645" y2="309" stroke="#DDE4EA"/>',
            _svg_text(686, 274, "NOT DEPLOYED", size=21, fill=RED, weight=700),
            _svg_text(
                686,
                297,
                "selection minimum and stratum gate not met",
                size=13,
                fill=MUTED,
            ),
            f'<line x1="44" y1="334" x2="956" y2="334" stroke="{GRID}"/>',
            _svg_text(
                44,
                360,
                (
                    f"Coverage: {_percent(result.coverage)} "
                    f"(descriptive Wilson 95% CI {100 * result.coverage_lower:.1f}–"
                    f"{100 * result.coverage_upper:.1f}%) · 0 invalid · 0 missing decisions"
                ),
                size=12,
                fill=MUTED,
            ),
            _svg_text(
                44,
                386,
                "The policy is retained as research evidence only; the frozen deployment criteria were not met.",
                size=12,
                fill=MUTED,
            ),
            "</svg>",
        ]
    )
    return "\n".join(lines) + "\n"


def build_figures(root: Path) -> dict[str, bytes]:
    root = root.resolve()
    conditions = _condition_results(root)
    policy = _policy_result(root)
    return {
        CONDITION_FIGURE: _condition_svg(root, conditions).encode("utf-8"),
        POLICY_FIGURE: _policy_svg(root, policy).encode("utf-8"),
    }


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_figures(root: Path) -> dict[str, bytes]:
    figures = build_figures(root)
    for name, content in figures.items():
        _atomic_write(root / OUTPUT_DIRECTORY / name, content)
    return figures


def check_figures(root: Path) -> dict[str, bytes]:
    figures = build_figures(root)
    for name, expected in figures.items():
        path = root / OUTPUT_DIRECTORY / name
        require(path.is_file(), f"README figure is missing: {path}")
        require(
            path.read_bytes() == expected,
            f"README figure is not reproducible: {path}",
        )
    return figures


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--write", action="store_true", help="Write both README SVGs")
    action.add_argument("--check", action="store_true", help="Verify both README SVGs")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        figures = check_figures(root) if args.check else write_figures(root)
    except (FigureError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    action_name = "verified" if args.check else "written"
    details = ", ".join(
        f"{name} ({len(content)} bytes)" for name, content in figures.items()
    )
    print(f"README figures {action_name}: {details}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
