"""Run a minimal deterministic Moving -> Fixed registration example."""

from __future__ import annotations

import numpy as np

from image_registration import (
    GroundTruthTransform,
    estimate_phase_correlation,
    generate_synthetic_pair,
    invert_transform,
    translation_matrix,
)


def build_fixed_image() -> np.ndarray:
    """Create an asymmetric grayscale image with stable registration features."""
    height, width = 128, 144
    y, x = np.mgrid[:height, :width]
    image = (
        np.exp(-((x - 35.0) ** 2 + (y - 42.0) ** 2) / 180.0)
        + 0.8 * np.exp(-((x - 103.0) ** 2 + (y - 78.0) ** 2) / 320.0)
    )
    image[84:108, 18:55] += 0.6
    return image.astype(np.float32)


def main() -> None:
    """Generate a translated pair, estimate the shift, and report the error."""
    expected_vector = np.array([7.0, -5.0], dtype=np.float64)
    expected_transform = translation_matrix(tx=7.0, ty=-5.0)
    ground_truth = GroundTruthTransform(
        transform_type="translation",
        parameters={"tx": 7.0, "ty": -5.0},
        moving_to_fixed=expected_transform,
        fixed_to_moving=invert_transform(expected_transform),
    )
    pair = generate_synthetic_pair(build_fixed_image(), ground_truth)
    estimate = estimate_phase_correlation(pair.fixed, pair.moving)
    error = float(np.linalg.norm(estimate.vector - expected_vector))

    print("Expected Moving -> Fixed: tx=+7.000 px, ty=-5.000 px")
    print(
        "Estimated Moving -> Fixed: "
        f"tx={estimate.tx:+.3f} px, ty={estimate.ty:+.3f} px"
    )
    print(f"Translation error: {error:.3f} px")
    print(f"Phase response: {estimate.response:.3f}")


if __name__ == "__main__":
    main()
