# Image Registration Pipeline

A reproducible study of classical image registration under controlled geometric
and appearance changes, paired with a Streamlit workbench for inspecting how
and why individual methods succeed or fail.

Registration is easy to demonstrate and much harder to evaluate. An optimizer
can return a plausible transform while still being geometrically wrong. This
repository is built around that distinction. Its central question is:

> Which registration method is reliable under which conditions, and what does
> its failure look like when those conditions change?

The project does not claim a universally best method. It compares compatible
methods on shared cases, preserves failed and uncertain outcomes, and reports
execution, plausibility, geometric correctness, runtime, and abstention as
separate pieces of evidence.

## Research scope

| Area | Coverage |
|---|---|
| Registration settings | 2D monomodal, simulated multimodal, and technical 3D CT/MR registration |
| Methods | Phase Correlation, ECC, ORB + RANSAC, optional SIFT + RANSAC, Mattes Mutual Information |
| Transform models | Translation, rigid, similarity, and affine |
| Data | Known-ground-truth synthetic pairs, visible-image samples, simulated modality changes, and RIRE CT/MR-T1 |
| Evaluation | TRE, transform-parameter error, overlap-aware similarity, runtime, diagnostics, and explicit terminal states |
| Interface | Manual registration, automatic candidate comparison, benchmark examples, and a method reference |

The reusable backend, experiment runners, evidence validators, and interface
are kept separate. The Streamlit layer calls framework-neutral services and
adapters; it does not contain registration algorithms.

## Research contributions

- A common Moving -> Fixed transform contract across frequency-domain,
  intensity-based, feature-based, and mutual-information methods.
- Controlled benchmarks with known transforms, deterministic degradations, and
  condition-specific failure analysis.
- A unified evaluation model that distinguishes method completion, transform
  plausibility, and geometric correctness.
- Resumable experiment journals, frozen configurations, dataset fingerprints,
  structured reports, and reproducible analysis artifacts.
- An evidence-oriented workbench that exposes diagnostics and abstentions
  without presenting an unvalidated global recommendation.

## Final controlled evaluation

The final research cycle ran once on an independently enrolled source under the
valid release chain, with synthetic-after-freeze ground truth. All 150 prepared
pairs, 294 compatible Track A attempts, and 24 Track B policy decisions are
accounted for; there were no scientific infrastructure incidents, unauthorized
reruns, post-label tuning, or scientific-method changes.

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

The recommendation policy remains **non-deployed**. Although all 18 selected
pairs were geometrically correct, the frozen protocol required at least 20
selections. It also required coverage across mandatory strata, while the policy
abstained on all three repeated-pattern pairs. Reporting 18/18 without the
18/24 coverage denominator would misrepresent the result.

Repeated patterns were the dominant final failure mode: they accounted for 11
of 13 failures and the only CHECK, with 22/36 geometric successes. Similarity
versus geometric disagreement is recorded as
`NOT_EVALUABLE_NO_COMMON_THRESHOLD`, not zero; the protocol did not define a
shared threshold across method families.

The condition results were 36/36 for Gaussian blur, Gaussian noise,
illumination, and no added stress; 35/36 for low texture; 34/36 for partial
overlap; 31/36 for occlusion; and 22/36 for repeated patterns. These labels
identify associated stresses, not proven failure mechanisms.

The final evidence supports **source-specific software evidence only**. It
comes from one independently enrolled artwork source, and the attempts share
source content. The confidence intervals are therefore descriptive, not
cross-source estimates.

## Selected benchmark results

These earlier controlled studies informed the final design. They are reported
by experiment rather than combined into a universal ranking.

| Study | Result | Interpretation |
|---|---|---|
| Clean translation baseline | Phase Correlation passed 12/12 cases; mean translation error 0.0544 px | Strong baseline under clean, compatible motion |
| Affine ECC capture range | Multiresolution ECC passed 9/9 cases versus 7/9 at one resolution | Coarse-to-fine optimization improved recovery |
| Feature comparison | ORB passed 10/12 and SIFT 11/12; mean runtime 18.98 ms versus 55.57 ms | SIFT recovered one additional case at roughly three times the runtime |
| Simulated multimodal benchmark | Mutual Information passed 11/13 cases versus ECC 7/13 | MI had a condition-specific advantage under several intensity mappings |
| Paired multimodal outcomes | 7 both-pass, 4 MI-only, 0 ECC-only, 2 both-CHECK | The aggregate difference was driven by specific appearance changes |
| RIRE CT/MR-T1 | 2/2 rigid MI variants passed technical validation | Physical metadata was preserved; anatomical correctness was not established |
| Combined-stress development set | 61/88 geometric successes and 11 execution failures | Useful for failure analysis, not independent reliability estimation |

## Key findings

**Method choice is conditional.** Phase Correlation is precise for compatible
translations, ECC benefits from good initialization and image pyramids,
feature methods depend on correspondence quality, and MI is useful when
intensity relationships are not directly comparable.

**Completion is not correctness.** Optimizer convergence and a plausible
matrix are useful diagnostics, but neither substitutes for geometric evidence.
Eight completed attempts in the final cycle missed the frozen geometric
criterion.

**Low texture and repeated structure fail differently.** Low texture may
prevent enough reliable matches from being formed. Repeated structure can
produce locally plausible correspondences that support the wrong global
transform. The latter was the main final-cycle failure mode.

**ORB and SIFT offer a practical trade-off.** ORB remains the faster feature
baseline. SIFT is retained as an optional complement because it recovered one
additional difficult case in the frozen comparison, at substantially higher
runtime.

**Mutual Information is not a blanket solution.** It handled several
inversion, bias-field, and partial-overlap cases better than ECC, while
edge-emphasized appearance remained difficult for both methods.

**Abstention protected correctness but limited coverage.** The final policy
made no incorrect selections among the cases it supported, yet its six
abstentions and lack of repeated-pattern coverage prevented deployment.

## Methods and evidence

| Method family | Supported role | Evidence captured |
|---|---|---|
| Phase Correlation | 2D translation, primarily monomodal | Shift estimate, response, geometric error, runtime |
| ECC | Translation, rigid, and affine intensity registration | Convergence, objective trace, transform plausibility, geometric error |
| ORB + RANSAC | Similarity and affine registration on textured images | Matches, inliers, residuals, plausibility, geometric error |
| SIFT + RANSAC | Optional similarity and affine feature method | The same evidence contract as ORB, with separate runtime analysis |
| Mattes MI | 2D rigid and affine multimodal registration | Sampling and optimizer diagnostics, transform and geometric error |
| 3D Mattes MI | Technical rigid CT/MR registration | Physical-space transform and metadata preservation |

Core evaluation signals include TRE and parameter error, RANSAC inliers and
reprojection residuals, transform plausibility, overlap-aware NCC/SSIM/MI,
method-only and total runtime, optimizer diagnostics, and explicit Completed,
CHECK, and Failed states.

## Research workbench

The Streamlit application provides four views:

- **Registration Workbench** for configuring and inspecting a single method.
- **Automatic Comparison** for running compatible candidates and comparing
  normalized descriptive evidence without forcing a winner.
- **Benchmark Examples** for opening curated cases with known provenance.
- **Method Reference** for supported transforms, intended use, diagnostics,
  and interpretation rules.

Known-ground-truth examples may display TRE and parameter error. Unknown
uploads do not receive a geometric PASS or hidden ground-truth metrics; they
show descriptive image metrics, diagnostics, transform plausibility, runtime,
and warnings. Automatic-analysis exports are assembled in memory and do not
write into the tracked evidence directories.

## Architecture and conventions

```text
Input images and metadata
        |
        v
Preprocessing and initialization
        |
        v
Registration method / adapter
        |
        v
Moving -> Fixed transform
        |
        v
Warping and resampling
        |
        v
Ground-truth and diagnostic evaluation
        |
        v
Structured evidence, figures, and reports
```

The interface boundary is deliberately small:

```text
Streamlit -> RegistrationService -> method adapters -> research backend
```

Project-wide conventions:

- Fixed is the reference image; Moving is the source image.
- Stored transforms map **Moving -> Fixed**.
- Coordinates use `(x, y) = (column, row)`; arrays use `image[y, x]`.
- Homogeneous points are column vectors `[x, y, 1]^T`.
- Positive displayed-image rotation is counterclockwise and expressed in degrees.
- Masks use nearest-neighbor interpolation.
- SimpleITK spacing, origin, and direction are preserved.

## Reproducibility

Python 3.12 is recommended. The research dependencies are pinned in
`requirements.txt`; Streamlit remains an optional interface dependency.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
```

Run the regression suite:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Install and launch the workbench:

```powershell
.\.venv\Scripts\python.exe -m pip install -r ui/requirements.txt
.\.venv\Scripts\python.exe -m streamlit run ui/streamlit_app.py
```

The tagged closure passed **839 tests with 3 expected skips**. Full evidence
reconstruction requires the authorized restricted artifacts at their canonical
ignored paths. The exposed final holdout must not be prepared, registered, or
evaluated again. See the [reproduction guide](docs/REPRODUCTION_GUIDE.md) for
public checks, restricted-evidence checks, experiment commands, and dataset
preparation.

## Evidence model

```text
outputs/   local detailed experiment artifacts
reports/   tracked quantitative summaries, manifests, and findings
docs/      methods, interpretation, limitations, and project history
```

Configurations are versioned in YAML, random seeds are fixed where applicable,
and reports use deterministic JSON/CSV/SVG outputs with dataset and artifact
hashes. Failed and CHECK cases remain in the denominators.

The final release binds a 322-file restricted archive and a sanitized 22-file
public evidence package. A reporting-only correction restored one lowercase
`check` record that an earlier table queried as uppercase `CHECK`; it changed no
scientific outcome, rate, policy decision, or recommendation. The original
artifact remains preserved.

## Repository layout

```text
image-registration-pipeline/
|-- src/image_registration/   reusable registration and evaluation modules
|-- ui/                       Streamlit workbench and framework-neutral services
|-- configs/                  experiment and release configurations
|-- data/                     manifests and small tracked samples
|-- scripts/                  experiment, analysis, and verification entry points
|-- reports/                  compact quantitative evidence and manifests
|-- docs/                     methods, interpretation, and historical record
|-- tests/                    backend and evidence-contract tests
|-- pyproject.toml
|-- requirements.txt
`-- README.md
```

Large raw datasets, private final evidence, and detailed runtime outputs are not
committed to the lightweight repository.

## Documentation and release evidence

Research results:

- [Final R3 analysis](docs/WEEK08_R3_FINAL_ANALYSIS.md)
- [Scientific review](docs/WEEK08_R3_PHASE9_SCIENTIFIC_REVIEW.md)
- [Named G8 closure](docs/WEEK08_R3_G8_CLOSURE.md)
- [Machine-readable closure](reports/week08_r3_g8_closure.json)
- [Public evidence manifest](reports/week08_r3_public_release_manifest.json)

Methods and evaluation:

- [Transform conventions](docs/TRANSFORM_CONVENTIONS.md)
- [Unified evaluation contract](docs/UNIFIED_EVALUATION_CONTRACT.md)
- [Phase Correlation study](docs/PHASE_CORRELATION.md)
- [ECC registration](docs/ECC_REGISTRATION.md)
- [ORB and SIFT comparison](docs/ORB_VS_SIFT_COMPARISON.md)
- [Mutual Information registration](docs/MUTUAL_INFORMATION_REGISTRATION.md)

Using and understanding the repository:

- [Reproduction guide](docs/REPRODUCTION_GUIDE.md)
- [Workbench documentation](ui/README.md)
- [Experiment reporting standard](docs/EXPERIMENT_REPORTING_STANDARD.md)
- [Project development history](docs/PROJECT_HISTORY.md)
- [Evidence index](reports/README.md)

The reviewed final-analysis documents intentionally preserve their pre-signoff
state. The later G8 closure records the authoritative final approval without
rewriting the package that was reviewed.

## Scope and limitations

- The final cycle uses one independently enrolled artwork source with
  synthetic-after-freeze ground truth; it is not cross-source replication.
- Attempts share source content and are not independent source samples.
- Runtime measurements describe one environment.
- Monomodal and simulated-multimodal strata differ in compatible methods and
  case composition; their rates do not establish a modality-wide effect.
- No common similarity threshold was frozen across method families.
- The real RIRE result is technical physical-space validation only because
  verified landmarks and masks are not integrated.
- The recommendation policy did not meet its frozen coverage requirements and
  is not deployed.

The evidence does not support anatomical, clinical, population,
external-validity, modality-wide, cross-source, calibrated-confidence, or
source-provider-endorsement claims.

## Release

The reviewed research cycle is closed as
`G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED`.

- Release tag: `week08-r3-g8-20261127`
- Closure commit: `012ee6520abccf183e5f953f77b7ae934afcba10`
- Policy disposition: non-deployed
- Claim boundary: source-specific software evidence only

The release tag preserves the reviewed evidence package and the separate named
scientific and release approvals.

## License

No open-source license has been selected. Add an appropriate license before
redistributing the repository under open-source terms.
