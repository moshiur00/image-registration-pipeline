# Image Registration Pipeline

A reproducible study of classical image registration under controlled geometric
and appearance changes, paired with a Streamlit workbench for inspecting how
and why individual methods succeed or fail.

Registration is easy to demonstrate and harder to evaluate. An optimizer can
return a plausible transform while still being geometrically wrong. This
repository asks a narrower and more useful question:

> Which registration method is reliable under which conditions, and what does
> its failure look like when those conditions change?

The project does not claim a universally best method. It compares compatible
methods on shared cases and reports execution, plausibility, geometric
correctness, runtime, failure, and abstention as separate evidence.

## Results at a glance

| Registration attempts | Geometric success | Selection policy | Release validation |
|---:|---:|---:|---:|
| 294 | 272/294 (92.52%) | 18/24 selected; 18/18 correct among selections | 839 passed; 3 expected skips |

The selection policy is **non-deployed**. It fell below the frozen minimum of
20 selections and abstained on all three repeated-pattern pairs.

## Research contributions

- A common Moving -> Fixed contract across frequency-domain, intensity-based,
  feature-based, and mutual-information methods.
- Controlled benchmarks with known transforms, deterministic degradations, and
  condition-specific failure analysis.
- A unified evidence model that separates completion, transform plausibility,
  geometric correctness, and policy abstention.
- Reproducible experiment journals, frozen configurations, artifact hashes,
  structured reports, and a framework-neutral research workbench.

## Methods and study design

| Method family | Supported role | Main evidence |
|---|---|---|
| Phase Correlation | 2D translation, primarily monomodal | Shift, response, geometric error, runtime |
| ECC | Translation, rigid, and affine intensity registration | Convergence, objective trace, plausibility, geometric error |
| ORB + RANSAC | Similarity and affine registration on textured images | Matches, inliers, residuals, plausibility, geometric error |
| SIFT + RANSAC | Optional similarity and affine feature method | ORB-compatible evidence with separate runtime analysis |
| Mattes MI | 2D rigid and affine multimodal registration | Sampling and optimizer diagnostics, transform and geometric error |
| 3D Mattes MI | Technical rigid CT/MR registration | Physical-space transform and metadata preservation |

The study covers known-ground-truth synthetic pairs, visible-image samples,
simulated modality changes, and technical RIRE CT/MR-T1 registration.
Evaluation includes TRE and parameter error, overlap-aware NCC/SSIM/MI,
RANSAC diagnostics, method-only and total runtime, optimizer diagnostics, and
explicit Completed, CHECK, and Failed states.

## Final controlled evaluation

The final cycle ran once on an independently enrolled source under the valid
release chain, with synthetic-after-freeze ground truth. It reconciles 150
prepared pairs, 294 compatible method attempts, and 24 policy decisions, with
no scientific infrastructure incidents, unauthorized reruns, post-label
tuning, or scientific-method changes.

- **Track A** is the method-level evaluation: every compatible method/pair
  attempt is scored against geometric ground truth.
- **Track B** is the pair-level policy evaluation: one sealed method selection
  or abstention is recorded for each eligible pair.

| Endpoint | Result | Wilson 95% CI |
|---|---:|---:|
| Execution completion | 280/294 (95.24%) | 92.17%-97.14% |
| Geometric success | 272/294 (92.52%) | 88.93%-95.01% |
| Conditional accuracy among completed attempts | 272/280 (97.14%) | 94.46%-98.55% |
| Policy coverage | 18/24 (75.00%) | 55.10%-88.00% |
| Policy abstention | 6/24 (25.00%) | 12.00%-44.90% |
| Selective correctness | 18/18 selected pairs (100%) | 82.41%-100% |

Track A ended with **280 completed, 1 CHECK, and 13 failed** attempts. Median
method runtime was 65.955 ms (p95 367.933 ms); median total runtime was 88.460
ms (p95 392.870 ms).

The monomodal stratum produced 221/240 geometric successes; the simulated
multimodal stratum produced 51/54. These are descriptive strata with different
compatible methods and case composition, not evidence of a modality-wide
effect.

The condition results were 36/36 for Gaussian blur, Gaussian noise,
illumination, and no added stress; 35/36 for low texture; 34/36 for partial
overlap; 31/36 for occlusion; and 22/36 for repeated patterns. Condition labels
identify associated stresses, not proven failure mechanisms.

![Geometric success by condition](docs/assets/readme/condition_success.svg)

All 18 selected Track B pairs were geometrically correct, but the protocol
required at least 20 selections and coverage across mandatory strata. The
policy abstained on 6/24 pairs, including every repeated-pattern pair.

![Selection and abstention policy](docs/assets/readme/policy_coverage.svg)

These figures are deterministic presentation views of the sanitized
[Track A condition table](reports/week08_r3_phase9_tables/track_a_mandatory_strata.csv)
and [Track B policy table](reports/week08_r3_phase9_tables/track_b_overall.csv).
Reproduce them with `python scripts/readme_portfolio_figures.py --check`.

Repeated patterns accounted for 11 of 13 failures and the only CHECK.
Similarity-versus-geometry disagreement is
`NOT_EVALUABLE_NO_COMMON_THRESHOLD`, not zero; the protocol did not define a
shared threshold across method families.

## Selected benchmark results

Earlier controlled studies informed the final design. They should not be
combined into a universal method ranking.

| Study | Result | Evidence |
|---|---|---|
| Clean translation baseline | Phase Correlation passed 12/12; mean translation error 0.0544 px | [Report](reports/week03_day01_phase_correlation.json) |
| Affine ECC capture range | Multiresolution ECC passed 9/9 cases versus 7/9 at one resolution | [Report](reports/week03_day04_ecc_affine_multiresolution.json) |
| Feature comparison | ORB passed 10/12 and SIFT 11/12; mean runtime 18.98 ms versus 55.57 ms | [Report](reports/week04_sift_extension_summary.json) |
| Simulated multimodal benchmark | Mutual Information passed 11/13 cases versus ECC 7/13; 7 both-pass, 4 MI-only, 0 ECC-only, 2 both-CHECK | [Summary](reports/week05_summary.json) |
| RIRE CT/MR-T1 | 2/2 rigid MI variants passed technical validation; anatomical correctness was not established | [Summary](reports/week05_summary.json) |
| Combined-stress development set | 61/88 geometric successes and 11 execution failures | [Closure](reports/week07_day05_closure.json) |

## Key findings

- **Completion is not correctness.** Eight completed final attempts missed the
  frozen geometric criterion.
- **Initialization and scale matter.** Coarse-to-fine ECC recovered controlled
  affine cases that single-resolution optimization missed.
- **ORB and SIFT trade speed for coverage.** SIFT recovered one additional
  difficult case at roughly three times ORB's runtime.
- **MI has a condition-specific advantage.** It handled several inversion,
  bias-field, and partial-overlap cases better than ECC, while edge-emphasized
  appearance remained difficult for both.
- **Repeated structure is a distinct failure mode.** Locally plausible matches
  can support the wrong global transform; repetition dominated final failures.
- **Abstention protected correctness but limited coverage.** The policy made no
  incorrect selections among supported pairs, yet its coverage was insufficient
  for deployment.

## Research workbench

The Streamlit application provides a manual registration workbench, automatic
candidate comparison, curated benchmark examples, and a method reference.
Known-ground-truth examples may display TRE and parameter error. Unknown
uploads do not receive a geometric PASS or hidden ground-truth metrics; they
show descriptive metrics, diagnostics, plausibility, runtime, and warnings.

Automatic comparison runs compatible candidates and presents normalized
evidence without forcing a winner. Exports are assembled in memory and do not
write into tracked evidence directories. See the [workbench documentation](ui/README.md)
for controls, visual diagnostics, provenance, and export contents.

## Quick start

Python 3.12 is recommended. Install the pinned research environment and the
package in editable mode.

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe examples\quickstart.py
```

macOS or Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -e .
.venv/bin/python examples/quickstart.py
```

The example creates a deterministic translated pair, estimates its Moving ->
Fixed translation with Phase Correlation, and prints the translation error. It
writes no files and uses no private evidence.

Install the optional UI dependencies and launch the workbench:

```powershell
.\.venv\Scripts\python.exe -m pip install -r ui/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run ui/streamlit_app.py
```

Run the regression suite with `python -m pytest`; platform-specific interpreter
paths may be substituted as above.

## Architecture and conventions

```text
Input + metadata -> preprocessing -> method adapter -> Moving -> Fixed transform
                 -> resampling -> evaluation -> structured evidence

Streamlit -> RegistrationService -> method adapters -> research backend
```

- Stored transforms map **Moving -> Fixed**.
- Coordinates use `(x, y) = (column, row)`; arrays use `image[y, x]`.
- SimpleITK spacing, origin, and direction are preserved.

The full coordinate, rotation, interpolation, and resampling rules are in
[TRANSFORM_CONVENTIONS.md](docs/TRANSFORM_CONVENTIONS.md).

## Reproducibility and release evidence

Experiment configurations are versioned, random seeds are fixed where
applicable, and reports use deterministic JSON, CSV, and SVG outputs with
dataset and artifact hashes. Failed and CHECK cases stay in their denominators.

```text
outputs/   local detailed experiment artifacts
reports/   tracked summaries, manifests, and findings
docs/      methods, interpretation, limitations, and project history
```

The reviewed release binds a 322-file restricted archive and a sanitized
22-file public evidence package. A reporting-only correction restored one
lowercase `check` record that an earlier table queried as uppercase `CHECK`; it
changed no scientific outcome, rate, policy decision, or recommendation.

- Scientific and release review: complete
- Policy: non-deployed
- Claim boundary: source-specific software evidence only
- Release tag: `week08-r3-g8-20261127`
- Closure commit: `012ee6520abccf183e5f953f77b7ae934afcba10`
- Evidence record: [machine-readable G8 closure](reports/week08_r3_g8_closure.json)

The tagged closure passed 839 tests with 3 expected skips. Full evidence
reconstruction requires authorized restricted artifacts at their canonical
ignored paths. The exposed final holdout must not be prepared, registered, or
evaluated again. See the [reproduction guide](docs/REPRODUCTION_GUIDE.md) for
public and restricted-evidence checks.

## Data availability

Synthetic pairs are generated from versioned configurations. Small sample
images and SHA-256 manifests are tracked under `data/samples/` and
`data/manifests/`; upstream and asset-specific terms still apply.

RIRE CT/MR-T1 volumes are not committed. Retrieval and hash validation are
documented in [RIRE_MULTIMODAL.md](docs/datasets/RIRE_MULTIMODAL.md). The final
source is NGA object 106382, documented as Open Access/CC0 in the
[source-registration record](reports/pre_week08_r3_source_registration.json),
but its raw bytes and generated holdout artifacts are not redistributed.

The [public-release manifest](reports/week08_r3_public_release_manifest.json)
describes a sanitized 22-file evidence package. It excludes source bytes,
prepared arrays, labels, pair/attempt identities, estimated transforms, raw
diagnostics, and the restricted archive.

## Repository guide

```text
image-registration-pipeline/
|-- src/image_registration/   registration and evaluation modules
|-- ui/                       Streamlit workbench and service layer
|-- examples/                 small runnable examples
|-- configs/                  experiment and release configurations
|-- data/                     manifests and tracked samples
|-- scripts/                  experiment, analysis, and verification entry points
|-- reports/                  quantitative evidence and manifests
|-- docs/                     methods, interpretation, and project history
`-- tests/                    regression and evidence-contract tests
```

| Purpose | Entry point |
|---|---|
| Final results | [R3 final analysis](docs/WEEK08_R3_FINAL_ANALYSIS.md) |
| Final approval | [Named G8 closure](docs/WEEK08_R3_G8_CLOSURE.md) |
| Reproduction | [Reproduction guide](docs/REPRODUCTION_GUIDE.md) |
| Evaluation rules | [Unified evaluation contract](docs/UNIFIED_EVALUATION_CONTRACT.md) |
| Evidence index | [Reports index](reports/README.md) |
| Development chronology | [Project development history](docs/PROJECT_HISTORY.md) |

The reviewed analysis documents intentionally preserve their pre-signoff state.
The later G8 closure records final approval without rewriting the package that
was reviewed.

## Scope and limitations

- The final cycle uses one independently enrolled artwork source with
  synthetic-after-freeze ground truth; it is not cross-source replication.
- Attempts share source content and are not independent source samples.
- Runtime measurements describe one environment.
- Monomodal and simulated-multimodal strata differ in compatible methods and
  case composition; their rates do not establish a modality-wide effect.
- No common similarity threshold was frozen across method families.
- The RIRE result is technical physical-space validation only because verified
  landmarks and masks are not integrated.
- The recommendation policy did not meet its frozen coverage requirements and
  is not deployed.

The evidence does not support anatomical, clinical, population,
external-validity, modality-wide, cross-source, calibrated-confidence, or
source-provider-endorsement claims.

## Citation and license

Citation metadata is provided in [CITATION.cff](CITATION.cff).

The project code is released under the [MIT License](LICENSE). This license
applies to the software and project-authored documentation; it does not
override the separate terms of third-party datasets, sample images, or source
assets. Check the linked provenance records before redistributing data.
