# Project development history

This document preserves the chronological development record that was formerly
embedded in the repository README. It is an implementation and validation
history, not the current scientific claim. Current results and limitations are
summarized in the [project README](../README.md); the final gate disposition is
recorded in [WEEK08_R3_G8_CLOSURE.md](WEEK08_R3_G8_CLOSURE.md).

## Eight-week plan

| Week | Focus | Final state |
|---|---|---|
| 1 | Registration foundations and pipeline skeleton | Complete |
| 2 | Controlled data, degradations, and known-ground-truth evaluation | Complete |
| 3 | Phase Correlation and ECC baselines | Complete |
| 4 | ORB + RANSAC and the optional SIFT comparison | Complete |
| 5 | Multimodal Mutual Information and RIRE technical validation | Complete |
| 6 | Unified evaluation, reproducible benchmarking, and method comparison | Complete and target-validated |
| 7 | Robustness, runtime analysis, failure diagnosis, and policy exploration | Complete and target-validated |
| 8 | Final controlled evaluation, analysis, review, and release closure | Complete; policy non-deployed |

## Foundations and controlled data

The first two weeks established the Moving -> Fixed transform convention,
translation/rigid/affine warping, image I/O, preprocessing, synthetic
ground-truth generation, controlled degradations, partial-overlap cases,
simulated multimodal difficulty tiers, and dataset manifests. The intent was to
make later method comparisons share the same coordinate, transform, and
reporting rules.

Detailed records:

- [Week 1 summary](weekly/week_01_summary.md)
- [Week 2 summary](weekly/week_02_summary.md)
- [Synthetic ground-truth benchmark](SYNTHETIC_GROUND_TRUTH_BENCHMARK.md)
- [Controlled degradations and overlap](CONTROLLED_DEGRADATIONS_PARTIAL_OVERLAP.md)

## Baseline and feature methods

The baseline work introduced Phase Correlation and ECC, including robustness,
initialization, and multiresolution studies. The feature work then added ORB
matching, similarity and affine RANSAC, plausibility checks, and a frozen ORB
versus SIFT comparison.

Selected outcomes were 12/12 clean Phase Correlation translations within
tolerance, 9/9 multiresolution affine ECC cases versus 7/9 at one resolution,
and 10/12 ORB versus 11/12 SIFT cases in the frozen feature comparison. ORB
remained the faster baseline; SIFT remained an optional complement.

Detailed records:

- [Baseline comparison](WEEK03_BASELINE_COMPARISON.md)
- [Feature baseline comparison](WEEK04_FEATURE_BASELINE_COMPARISON.md)
- [ORB versus SIFT](ORB_VS_SIFT_COMPARISON.md)
- [Week 3 summary](weekly/week_03_summary.md)
- [Week 4 summary](weekly/week_04_summary.md)

## Multimodal and physical-space work

The fifth week added 2D Mattes Mutual Information for rigid and affine
registration, multiresolution controls, and technical 3D physical-space
registration on an RIRE CT/MR-T1 pair. The controlled multimodal benchmark
reported 11/13 MI cases and 7/13 ECC cases within tolerance. Both RIRE variants
passed technical validation with physical metadata preserved, but the absence
of verified landmarks or masks prevented TRE, Dice, or anatomical claims.

Detailed records:

- [Mutual Information registration](MUTUAL_INFORMATION_REGISTRATION.md)
- [RIRE data and provenance](datasets/RIRE_MULTIMODAL.md)
- [Week 5 summary](weekly/week_05_summary.md)

## Unified evaluation and automation

The sixth week unified method outputs, metric validation, resumable benchmark
journals, automatic multi-method execution, and descriptive transform
agreement. Registration execution, plausibility, and geometric correctness
were deliberately kept separate. The Streamlit workbench used the same
framework-neutral contracts through services and adapters.

Detailed records:

- [Unified evaluation contract](UNIFIED_EVALUATION_CONTRACT.md)
- [Benchmark runner](WEEK06_BENCHMARK_RUNNER.md)
- [Automatic multi-method comparison](WEEK06_AUTOMATIC_MULTI_METHOD.md)
- [Agreement and closure](WEEK06_AGREEMENT_AND_CLOSURE.md)
- [UI development record](../ui/DEVELOPMENT_STAGES.md)

## Robustness and failure analysis

The seventh week was a development study. Its results informed the final
protocol but were not independent confirmation.

### Design and controlled sweeps

The Day 31 severity grid reused the frozen benchmark runner and did not alter
validated registration methods. Its full grid was a plan; the small pilot was
used only for feasibility.

Day 32 executed 963 compatible attempts across 486 image pairs. Of those, 840
met the experimental geometric criterion; all 4 CHECK and 25 Failed cases were
retained. Target validation recorded 468 backend and 149 UI tests.

### Analysis and exploratory policy

Day 33 analyzed the frozen journal rather than rerunning registration. It
produced severity plots, observed failure categories, a deterministic synthetic
gallery, and optional CPU/process-RSS profiles. Target validation recorded 504
backend tests with 2 expected environmental skips and 149 UI tests; 13 charts,
12 gallery images, and 6 profiles were reviewed.

Day 34 evaluated 963 frozen attempts and 486 pair-level decisions. The
conservative exploratory three-family gate supported 51/486 development pairs
and abstained on 435; all supported cases were monomodal affine. The internal
seed audit selected 18/162 and was correct on all 18 selected pairs. These
figures did not establish calibrated confidence or independent reliability.
Target validation recorded 530 backend tests with 2 expected skips and 149 UI
tests.

### Combined-stress handoff

Day 35 retained all 88 attempts across 40 controlled combined-stress pairs: 61
geometric successes and 11 registration failures. The unchanged exploratory
gate selected 2/40 pairs and abstained on 38/40. All 88 attempts resumed from
the frozen journal with zero reruns. Target validation recorded 552 backend
tests with 3 expected skips and 149 UI tests.

Detailed records:

- [Robustness design](WEEK07_ROBUSTNESS_DESIGN.md)
- [Controlled sweeps](WEEK07_DAY32_CONTROLLED_SWEEPS.md)
- [Failure and computational analysis](WEEK07_DAY33_FAILURE_ANALYSIS.md)
- [Offline calibration](WEEK07_DAY34_OFFLINE_CALIBRATION.md)
- [Integrated validation](WEEK07_DAY35_INTEGRATED_VALIDATION.md)
- [Week closure](../reports/week07_week_closure.json)

## Final evaluation and release controls

The final week added a staged privacy and release boundary around the holdout,
including source-use ledgers, a ground-truth firewall, deterministic preflight,
frozen release manifests, separate source enrollment, one-run authorization,
and post-run evidence closure.

### Historical Stage A and Stage B checkpoints

Stage A bound the historical source ledger, the deterministic 81-file
development-evidence archive, evaluator/label firewall, dependency lock,
executable inventory, and release-candidate state. Empty source enrollment was
expected to fail the independence check until a custodian-approved source was
added.

Stage B froze the UI after deterministic QA and named Windows review. The
superseding checkpoint recorded 702 backend tests with 3 expected skips, 179 UI
tests, acceptance of 5/5 interactive scenarios, and 5/5 supplemental checks.
This checkpoint approved the interface state, not final benchmark execution or
deployment of a recommendation policy.

### R2 finding

The first confirmatory attempt was archived as historical evidence but failed
scientific review. The evaluator used `z=1.96` instead of the frozen Wilson
quantile `1.959963984540054`; two frozen secondary endpoints were absent; two
recommendation-integrity gates were not derived from evidence; and required
aggregate reporting was incomplete. Under the post-label defect rule, that run
could not support preregistration-conformant confirmatory claims and could not
be rerun on the exposed holdout.

The finding and versioned reporting supplement are preserved in
[WEEK08_PHASE9_SCIENTIFIC_REVIEW_FINDING.md](WEEK08_PHASE9_SCIENTIFIC_REVIEW_FINDING.md)
and the
[machine-readable finding](../reports/week08_phase9_scientific_review_finding.json).

### Corrected R3 cycle

The corrected cycle fixed the evaluator and enforcement before a new release
freeze and fresh-source enrollment. Five historical chains failed closed during
pre-execution validation and remain immutable. The valid R3r6 chain then ran
exactly one prepare -> decide -> evaluate sequence without a resume.

The final evidence contains 294 Track A attempts: 280 completed, 1 CHECK, 13
failed, and 272 geometric successes. Track B selected 18 of 24 eligible pairs,
made 18 geometrically correct selections, and abstained on 6. The policy was
not deployed because the minimum of 20 selections was not reached and
repeated-pattern coverage was 0/3.

Named scientific and release review accepted the source-specific evidence and
its non-deployment disposition. The final closure records 839 passed tests with
3 expected skips, zero unauthorized reruns, and zero post-label tuning. The
annotated release tag is `week08-r3-g8-20261127`.

Final records:

- [R3 cycle protocol](WEEK08_R3_CONFIRMATORY_CYCLE.md)
- [Final analysis](WEEK08_R3_FINAL_ANALYSIS.md)
- [Scientific review](WEEK08_R3_PHASE9_SCIENTIFIC_REVIEW.md)
- [G8 closure](WEEK08_R3_G8_CLOSURE.md)
- [Machine-readable closure](../reports/week08_r3_g8_closure.json)
- [Maintained integration and gate plan](PRE_WEEK08_INTEGRATION_PLAN.md)

## Detailed journals

Daily summaries are stored under [`docs/daily/`](daily/), weekly summaries and
plans under [`docs/weekly/`](weekly/), compact quantitative evidence under
[`reports/`](../reports/), and the current status registry in
[`reports/progress_registry.json`](../reports/progress_registry.json).

These records retain dated test counts and intermediate decisions for audit
purposes. They should not be read as superseding the final closure.
