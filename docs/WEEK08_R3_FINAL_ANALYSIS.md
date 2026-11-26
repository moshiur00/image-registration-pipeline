# Week 8 R3 final analysis

**Automated status:** Phase 8 archived; Phase 9.1 and Phase 9.2 reproducible; automated scientific review passed within the pre-authorized source-specific scope.  
**Recommendation policy:** Non-deployed.  
**G8:** Pending named human scientific and release approval.

This report summarizes the single authorized R3r6 prepare → decide → evaluate
sequence. It does not rerun registration, reopen labels, change the frozen
policy, or inspect source pixels. The evidence comes from one independently
enrolled artwork source with synthetic-after-freeze ground truth. Claims are
therefore restricted to source-specific software evidence.

## Evidence and integrity

- 150 prepared pairs, 294 compatible Track A attempts, and 24 policy-eligible
  Track B pairs are fully reconciled.
- All 294 attempts have one start event, one scientific outcome, and one
  terminal record. No attempt was resumed or rerun.
- The pre-label decision seal and all bound artifact hashes verify.
- Exactly one label-open event occurred after the verified seal.
- There were zero contract errors, prior evaluation artifacts, prior label
  accesses, scientific infrastructure incidents, or post-label changes.
- The deterministic restricted archive contains 322 files and is bound by
  file-set SHA-256
  `770a6fb5dc5df61807124f4c5bba913f561b092e234b9647f6b4a2af90bd463a`.

## Track A completion and geometric performance

| Endpoint | Result | Wilson 95% CI |
|---|---:|---:|
| Execution completion | 280/294 (95.24%) | 92.17%–97.14% |
| Geometric success | 272/294 (92.52%) | 88.93%–95.01% |
| Conditional accuracy | 272/280 (97.14%) | 94.46%–98.55% |
| Scientific infrastructure incidents | 0/294 (0%) | 0%–1.29% |

Terminal outcomes were 280 completed, 1 CHECK, and 13 failed. Eight completed
attempts did not meet the frozen geometric criterion. Attempt-level Wilson
intervals use the exact frozen quantile `1.959963984540054`; they are
descriptive because cases share one source.

![Track A overall rates](figures/week08_r3_phase9/track_a_overall_rates.svg)

Data: [Track A overall table](../reports/week08_r3_phase9_tables/track_a_overall.csv)

## Runtime and endpoint completeness

Method-only and total runtime are present for all 294 attempts.

| Runtime scope | Median | Mean | p95 | Range |
|---|---:|---:|---:|---:|
| Method only | 65.955 ms | 126.135 ms | 367.933 ms | 2.003–1122.704 ms |
| Total | 88.460 ms | 144.723 ms | 392.870 ms | 5.889–1152.277 ms |

Valid overlap is present for all 281 attempts with an estimated transform and
is null for all 13 attempts without one. TRE endpoints are present for all 280
geometrically evaluable completed attempts. These counts satisfy the frozen
endpoint contract.

![Method runtime](figures/week08_r3_phase9/track_a_method_runtime.svg)

Data: [runtime, failure, and similarity table](../reports/week08_r3_phase9_tables/runtime_failure_similarity.csv) and [endpoint distributions](../reports/week08_r3_phase9_tables/track_a_endpoint_distributions.csv)

## Monomodal and simulated-multimodal results

| Modality class | Terminal outcomes | Geometric success | Conditional accuracy |
|---|---:|---:|---:|
| Monomodal | 226 completed, 1 CHECK, 13 failed / 240 | 221/240 (92.08%) | 221/226 (97.79%) |
| Simulated multimodal | 54 completed / 54 | 51/54 (94.44%) | 51/54 (94.44%) |

These strata differ in compatible methods and case composition. The comparison
is descriptive and does not establish a modality-wide effect or external
validity.

![Modality results](figures/week08_r3_phase9/track_a_modality_rates.svg)

Data: [mandatory-strata table](../reports/week08_r3_phase9_tables/track_a_mandatory_strata.csv)

## Condition-specific behavior

| Condition | Completion | Geometric success |
|---|---:|---:|
| Gaussian blur | 36/36 | 36/36 |
| Gaussian noise | 36/36 | 36/36 |
| Illumination | 36/36 | 36/36 |
| Low texture | 36/36 | 35/36 |
| Multimodal mapping | 6/6 | 6/6 |
| No added stress | 36/36 | 36/36 |
| Occlusion | 34/36 | 31/36 |
| Partial overlap | 36/36 | 34/36 |
| Repeated pattern | 24 completed, 1 CHECK, 11 failed / 36 | 22/36 |

Condition labels describe associated stresses, not proven failure mechanisms.
The eight completed geometric misses comprise three occlusion, two partial
overlap, two simulated-multimodal repeated-pattern, and one
simulated-multimodal low-texture attempt.

![Condition results](figures/week08_r3_phase9/track_a_condition_rates.svg)

## Repeated-pattern behavior

Repeated patterns account for 11 of 13 failures and the single CHECK. The
failures occurred in feature-based methods; the other two failures were ECC
attempts under occlusion. Track B abstained on all three repeated-pattern
pairs. This is the principal reason the mandatory-stratum consistency rule did
not pass.

![Repeated-pattern outcomes](figures/week08_r3_phase9/repeated_pattern_outcomes.svg)

## Similarity versus geometric correctness

**Status: `NOT_EVALUABLE_NO_COMMON_THRESHOLD`.**

Common similarity evidence is present when a transform exists, but the frozen
protocol did not define a shared similarity-support threshold across method
families. The family-native objectives are not commensurate. Consequently,
similarity-versus-geometric agreement and disagreement are unavailable, not
zero; a threshold must not be invented after label access.

![Similarity and geometry availability](figures/week08_r3_phase9/similarity_geometry_availability.svg)

The nine estimable method-pair comparisons are reported separately using exact
McNemar tests: [paired-comparison table](../reports/week08_r3_phase9_tables/pairwise_exact_mcnemar.csv).

## Track B policy result

| Endpoint | Result | Wilson 95% CI |
|---|---:|---:|
| Coverage | 18/24 (75%) | 55.10%–88.00% |
| Abstention | 6/24 (25%) | 12.00%–44.90% |
| Selective correctness | 18/18 (100%) | 82.41%–100% |
| Invalid or missing decisions | 0/24 | — |

The policy is not deployed despite 18 correct selections. Two preregistered
requirements failed:

1. at least 20 selected pairs were required, but only 18 were selected; and
2. repeated-pattern coverage was 0/3, so direction was not consistent across
   all mandatory strata.

Occlusion contributed one abstention, partial overlap two, and repeated
patterns three. This disposition follows the frozen decision rules and is not
post-result retuning.

![Track B disposition](figures/week08_r3_phase9/track_b_policy.svg)

Data: [Track B overall](../reports/week08_r3_phase9_tables/track_b_overall.csv) and [mandatory strata](../reports/week08_r3_phase9_tables/track_b_mandatory_strata.csv).

## Versioned reporting correction

The first preserved R3 reporting bundle queried uppercase `CHECK` while the v2
evidence stores lowercase `check`. Its Track A display therefore summed to 293
instead of 294, although the sealed summary, rates, decisions, and scientific
outcomes were correct. The versioned Phase 9.2 tables restore the one CHECK and
enforce terminal-status sums overall and within every stratum. The original
bundle remains unchanged in the restricted archive.

## Limitations

1. One independent artwork source does not provide cross-source replication.
2. Synthetic-after-freeze ground truth supports software evaluation, not
   anatomical or clinical conclusions.
3. Attempts share source content and are not independent source samples.
4. Runtime describes one environment.
5. Similarity-versus-geometric disagreement is not estimable without a frozen
   common threshold.
6. Track B did not meet its frozen selection-count and mandatory-stratum gates.
7. No real verified-ground-truth subset was included under the approved
   deviation.

The evidence does not support anatomical, clinical, population,
external-validity, modality-wide, cross-source, calibrated-confidence, or
source-provider-endorsement claims.

## Reproduction and review state

With authorized restricted evidence attached, run:

```powershell
.venv\Scripts\python.exe -B scripts\week08_r3_phase8_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_data_quality_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_final_analysis.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_scientific_review.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_public_release.py check
```

These commands do not execute preparation, registration, policy decisions, or
evaluation. Automated scientific review passes within the pre-authorized
source-specific scope. Named human scientific and release signoff is still
required before G8 can close.
