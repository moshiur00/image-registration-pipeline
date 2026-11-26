# Reproduction and Project Operations Guide

This document contains the operational commands that were intentionally moved out of the main README. The README is kept focused on the research objective, methodology, validated findings, and portfolio-level project overview.

## Environment setup

Python 3.12 is recommended.

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

Validate the environment:

```powershell
pip check
pytest -v
```

Test counts grow with the project. Use the current suite result rather than the historical Week 5 count as the environment check.

## Week 8 R3 archived-run and scientific-review verification

The corrected R3r6 evaluation has already executed exactly once and labels
have been revealed. Do not run prepare, decide, or evaluate again. With the
authorized restricted evidence attached at its canonical ignored paths, run:

```powershell
.venv\Scripts\python.exe -B scripts\week08_r3_phase8_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_data_quality_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_final_analysis.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_scientific_review.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_public_release.py check
.venv\Scripts\python.exe -B scripts\week08_r3_g8_closure.py --check
```

These commands verify the deterministic restricted archive, reconcile all
sealed metadata, rebuild seven sanitized tables and seven SVG figures, and
reproduce the automated scientific review. They do not open source images,
prepared arrays, or label payloads, and they do not execute registration.
The final command verifies the separate named-review G8 closure without
rewriting the approved public evidence package.

The first private R3 reporting bundle is preserved with a reporting-only
status-key defect. It displayed zero CHECK rows because it queried uppercase
`CHECK` while v2 evidence records lowercase `check`. The versioned public R3
tables restore the one CHECK and enforce all denominators. The scientific
outcomes and non-deployment decision do not change.

A lightweight checkout can validate the tracked public layer with:

```powershell
.venv\Scripts\python.exe -B -m pytest tests\test_week08_r3_phase9_final_analysis.py tests\test_week08_r3_phase9_scientific_review.py tests\test_week08_r3_g8_closure.py -q -p no:cacheprovider
```

Private rebuild tests skip when the restricted evidence is absent; public
self-hashes, artifact hashes, denominators, privacy checks, and claim-boundary
tests still run. See [WEEK08_R3_FINAL_ANALYSIS.md](WEEK08_R3_FINAL_ANALYSIS.md).

Named scientific and release review passed only within the pre-authorized
source-specific software-evidence scope. The recommendation policy remains
non-deployed because only 18 pairs were selected against the required minimum
of 20 and repeated-pattern coverage was 0/3. The closure is recorded in
[WEEK08_R3_G8_CLOSURE.md](WEEK08_R3_G8_CLOSURE.md), and the authorized final
tag is `week08-r3-g8-20261127`. These checks do not authorize another run,
deployment, source redistribution, or broader claims.

## Historical R2 archived-run and scientific-review verification

The Week 8 evaluation has already run and labels have been revealed under the signed one-run authorization. A post-label scientific audit found that the evaluator used `z=1.96` rather than the frozen Wilson quantile `1.959963984540054`, two frozen secondary endpoints were not captured, two recommendation-integrity checks were not evidence-derived, and required reporting was incomplete. The run is archived but invalid for preregistration-conformant confirmatory claims; G8 is blocked and the policy remains non-deployed. The commands in this section verify sanitized historical evidence and the versioned corrective supplement; they do **not** rerun registration, preparation, decision, or evaluation.

### Public or lightweight checkout

Run the tracked aggregate/integrity tests:

```powershell
.venv\Scripts\python.exe -B -m pytest tests\test_week08_phase9_final_analysis.py -q -p no:cacheprovider
.venv\Scripts\python.exe -B -m pytest tests\test_week08_phase9_scientific_review_audit.py -q -p no:cacheprovider
```

Without the restricted `outputs/week08_final/` evidence, the public aggregate, hash, privacy, SVG, scientific-finding, and supplement checks run while private-evidence byte-rebuild checks skip. This verifies the historical headline values and artifacts, the blocked confirmatory disposition, and the five sanitized supplement tables and their hashes; it does not independently regenerate them from unavailable private evidence.

The archived result is summarized in [WEEK08_FINAL_ANALYSIS.md](WEEK08_FINAL_ANALYSIS.md). Its original artifact set remains bound by `reports/week08_phase9_final_analysis.json`; the superseding disposition and supplement are bound by `reports/week08_phase9_scientific_review_finding.json`.

### Authorized attached sealed evidence

When the authorized private evidence package has been restored to its canonical ignored locations, run:

```powershell
.venv\Scripts\python.exe -B scripts\week08_phase9_data_quality_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_phase9_final_analysis.py --check
.venv\Scripts\python.exe -B scripts\week08_phase9_scientific_review_audit.py --check
```

The first command verifies the tracked Phase 9.1 reconciliation report. The second privately rebuilds all seven historical aggregate CSV tables and seven SVG figures from sealed metadata/results and compares every tracked byte. The third reproduces the scientific-review finding, corrected frozen-quantile intervals, all mandatory strata, endpoint-availability/distribution summaries, and nine exact-McNemar comparisons. All three commands are read-only reporting checks: they do not open source images, prepared arrays, or sealed label content, and they do not execute registration or evaluation.

The public Week 8 result layer contains only sanitized aggregate evidence. `outputs/week08_final/`, the prepared holdout, and the private evidence archive remain restricted and are restored or distributed only through the authorized evidence workflow. Never use `week08_prepare_holdout.py` or the `decide`/`evaluate` commands as post-label reproduction steps. Do not use the current holdout for a corrected confirmatory rerun. The evaluator and evidence-derived integrity gates must be fixed and frozen in a new G5/G6/G7 cycle, and any corrected confirmatory evaluation requires a newly reserved, unexposed holdout.

## Real-data preparation

Prepare the tracked general real-image subset and validate any locally available RIRE data:

```powershell
python scripts/week02_day04_prepare_real_data.py --config configs/week02_day04_real_datasets.yaml
```

The preferred RIRE input pair is:

```text
data/raw/rire/training_001/mha/
├── training_001_ct.mha
└── training_001_mr_T1.mha
```

If the Zenodo `data.zip` archive is downloaded manually, store it as:

```text
data/raw/rire/training_001/archives/zenodo_data.zip
```

The preparation command verifies the archive and extracts only the required CT and MR-T1 MHA files. Optional streamed download support is available with:

```powershell
python scripts/week02_day04_prepare_real_data.py --config configs/week02_day04_real_datasets.yaml --download-zenodo
```

Large medical data is intentionally excluded from Git and lightweight project archives.

## Week 1 smoke test

Run the end-to-end pipeline smoke test:

```powershell
python scripts/run_experiment.py --config configs/day05_week01_smoke_test.yaml
```

The runner executes:

```text
load
  -> validate
  -> preprocess
  -> apply configured Moving -> Fixed transform
  -> warp
  -> evaluate
  -> visualize
  -> save structured results
```

The provided smoke test uses the tracked Week 1 sample pair, a known similarity transform, and seed 42.

Typical run output:

```text
outputs/<experiment_name>_<config_hash>/
├── figures/
├── metadata.json
├── metrics.csv
├── metrics.json
├── resolved_config.yaml
├── run.log
├── run_summary.json
├── timing.json
└── transform.json
```

See `docs/CONFIGURATION_AND_RUN_OUTPUTS.md` for the configuration and output schema.

## Experiment command reference

### Week 1

Day 1, translation and homogeneous-coordinate checks:

```powershell
python scripts/day01_demo.py --config configs/day01_translation_demo.yaml
```

Day 2, rotation and rigid-transform checks:

```powershell
python scripts/day02_rigid_demo.py --config configs/day02_rigid_demo.yaml
```

Day 3, similarity, affine, image warping, and interpolation:

```powershell
python scripts/day03_warping_demo.py --config configs/day03_warping_demo.yaml
```

Day 4, image loading, preprocessing, evaluation, and visualization:

```powershell
python scripts/day04_io_preprocessing_evaluation_demo.py --config configs/day04_io_preprocessing_evaluation_demo.yaml
```

### Week 2

Day 6, deterministic synthetic ground-truth pairs:

```powershell
python scripts/week02_day01_synthetic_demo.py --config configs/week02_day01_synthetic_ground_truth.yaml
```

Day 7, controlled degradations and partial overlap:

```powershell
python scripts/week02_day02_degradations_overlap_demo.py --config configs/week02_day02_degradations_overlap.yaml
```

Day 8, simulated multimodal mappings and difficulty tiers:

```powershell
python scripts/week02_day03_multimodal_difficulty_demo.py --config configs/week02_day03_multimodal_difficulty.yaml
```

Day 9, real-data preparation and integrity validation:

```powershell
python scripts/week02_day04_prepare_real_data.py --config configs/week02_day04_real_datasets.yaml
```

Day 10, integrated 60-case benchmark generation:

```powershell
python scripts/week02_day05_generate_benchmark.py --config configs/week02_day05_integrated_benchmark.yaml
```

The Week 2 final generator creates 20 easy, 20 moderate, and 20 hard cases. Run the same command again with unchanged inputs to verify that the dataset fingerprint reports `MATCH`.

### Week 3

Day 11, Phase Correlation:

```powershell
python scripts/week03_day01_phase_correlation_demo.py --config configs/week03_day01_phase_correlation.yaml
```

Day 12, Phase Correlation robustness:

```powershell
python scripts/week03_day02_phase_robustness.py --config configs/week03_day02_phase_robustness.yaml
```

Day 13, ECC translation and rigid registration:

```powershell
python scripts/week03_day03_ecc_demo.py --config configs/week03_day03_ecc_translation_rigid.yaml
```

Day 14, affine ECC and multiresolution:

```powershell
python scripts/week03_day04_ecc_affine_multiresolution.py --config configs/week03_day04_ecc_affine_multiresolution.yaml
```

Day 15, integrated monomodal baseline benchmark:

```powershell
python scripts/week03_day05_integrated_baselines.py --config configs/week03_day05_integrated_baselines.yaml
```

### Week 4

Day 16, ORB detection and descriptors:

```powershell
python scripts/week04_day01_orb_features.py --config configs/week04_day01_orb_features.yaml
```

Day 17, ORB matching:

```powershell
python scripts/week04_day02_orb_matching.py --config configs/week04_day02_orb_matching.yaml
```

Day 18, similarity RANSAC:

```powershell
python scripts/week04_day03_ransac_similarity.py --config configs/week04_day03_ransac_similarity.yaml
```

Day 19, affine RANSAC and robustness:

```powershell
python scripts/week04_day04_ransac_affine_robustness.py --config configs/week04_day04_ransac_affine_robustness.yaml
```

Day 20, integrated feature benchmark:

```powershell
python scripts/week04_day05_integrated_feature_baseline.py --config configs/week04_day05_integrated_feature_baseline.yaml
```

Optional SIFT Stage 1, detection and L2 matching:

```powershell
python scripts/week04_sift_stage01_features_matching.py --config configs/week04_sift_stage01_features_matching.yaml
```

Optional SIFT Stage 2, shared RANSAC registration:

```powershell
python scripts/week04_sift_stage02_ransac.py --config configs/week04_sift_stage02_ransac.yaml
```

Optional SIFT Stage 3, frozen ORB vs SIFT comparison:

```powershell
python scripts/week04_orb_vs_sift_comparison.py --config configs/week04_orb_vs_sift_comparison.yaml
```

### Week 5

Day 21, rigid Mattes Mutual Information:

```powershell
python scripts/week05_day01_mi_rigid.py --config configs/week05_day01_mi_rigid.yaml --overwrite
```

Day 22, rigid MI controlled validation study:

```powershell
python scripts/week05_day02_mi_rigid_study.py --config configs/week05_day02_mi_rigid_study.yaml --overwrite
```

Day 23, affine MI and multiresolution study:

```powershell
python scripts/week05_day03_mi_affine_multiresolution.py --config configs/week05_day03_mi_affine_multiresolution.yaml --overwrite
```

Day 24, real RIRE CT/MR-T1 rigid physical-space registration:

```powershell
python scripts/week05_day04_rire_physical_registration.py --config configs/week05_day04_rire_physical_registration.yaml --overwrite
```

Day 25, frozen integrated multimodal benchmark:

```powershell
python scripts/week05_day05_integrated_benchmark.py --config configs/week05_day05_integrated_benchmark.yaml --overwrite
```

## Result locations

Detailed experiment artifacts are written under local `outputs/` directories. These may include figures, CSV files, resolved configurations, optimizer traces, per-case JSON files, registered images, and logs.

Compact validated evidence is tracked under `reports/`. Human-readable methodology, findings, interpretations, limitations, and progress summaries are tracked under `docs/`.

The reporting split is intentional:

```text
outputs/   detailed local experiment evidence, not committed
reports/   compact machine-readable evidence, committed
docs/      narrative technical evidence, committed
```

## Cleanup after extracting repository updates

Extracting a project update over an existing repository does not remove obsolete local files. Run:

```powershell
python scripts/cleanup_obsolete_files.py
```

The cleanup utility removes known obsolete project artifacts when they are present, including the retired `PROJECT_MANIFEST.json`, `scripts/scripts.txt`, and generated `src/image_registration_pipeline.egg-info` paths.

## Create a lightweight project archive

```powershell
python scripts/zip_project.py
```

The archive includes source code, tests, configurations, documentation, compact reports, and small sample data. It excludes virtual environments, Git internals, caches, generated outputs, build artifacts, and large datasets.
