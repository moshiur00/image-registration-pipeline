# Week 8 R3 final presentation

## Slide 1 — Question and decision boundary

- Which registration methods remain reliable under controlled appearance and
  geometric stresses?
- Can the frozen observable-only policy select a method without seeing ground
  truth?
- Broad deployment was never required; justified abstention is an acceptable
  outcome.

## Slide 2 — Leakage-resistant design

- Fresh source enrolled only after G5.
- One signed G7 authorization for prepare → decide → evaluate.
- Observable decisions sealed before one audited label-open event.
- No resume, rerun, post-label tuning, or scientific infrastructure incident.

## Slide 3 — Evidence inventory

- 150 prepared pairs.
- 294 compatible Track A attempts.
- 24 Track B policy-eligible pairs.
- 322 files in the deterministic restricted archive.
- One independent artwork source with synthetic-after-freeze ground truth.

## Slide 4 — Track A headline result

- 280 completed, 1 CHECK, 13 failed.
- 272/294 geometric successes: 92.52%.
- 272/280 conditional accuracy: 97.14%.
- Zero scientific infrastructure incidents.

Show: `track_a_overall_rates.svg`.

## Slide 5 — Modality and runtime

- Monomodal: 221/240 geometric successes.
- Simulated multimodal: 51/54 geometric successes.
- Method-runtime median 65.955 ms; p95 367.933 ms.
- Total-runtime median 88.460 ms; p95 392.870 ms.

Show: `track_a_modality_rates.svg` and `track_a_method_runtime.svg`.

## Slide 6 — Condition-specific behavior

- Blur, noise, illumination, clean, and multimodal-mapping strata were fully
  successful.
- Occlusion: 31/36 geometric successes.
- Partial overlap: 34/36.
- Repeated pattern: 22/36, with 11 failures and the single CHECK.

Show: `track_a_condition_rates.svg` and `repeated_pattern_outcomes.svg`.

## Slide 7 — Track B policy

- Selected 18/24; abstained on 6/24.
- All 18 selected pairs were geometrically correct.
- Coverage 75%; selective correctness 100% with Wilson lower bound 82.41%.
- Policy remains non-deployed: required selection count was 20, and
  repeated-pattern coverage was 0/3.

Show: `track_b_policy.svg`.

## Slide 8 — What is not estimable

- No common similarity-support threshold was frozen across method families.
- Similarity-versus-geometric disagreement is therefore
  `NOT_EVALUABLE_NO_COMMON_THRESHOLD`, not zero.
- Family-native objectives must not be treated as a shared confidence scale.

## Slide 9 — Reporting correction and reproducibility

- The first preserved private report queried `CHECK`; v2 evidence uses
  lowercase `check`.
- One display summed to 293 instead of 294.
- Versioned tables restore the CHECK and enforce every denominator.
- Outcomes, rates, decisions, uncertainty, and policy disposition are
  unchanged.
- Phase 8, Phase 9.1, Phase 9.2, and scientific-review checks reproduce.

## Slide 10 — Defensible conclusion

- R3 evidence is valid within the pre-authorized source-specific
  software-evidence scope.
- No anatomical, clinical, external, population, modality-wide, cross-source,
  calibrated-confidence, or source-provider-endorsement claim is supported.
- Policy stays non-deployed.
- Automated scientific review passed; named human G8 approval is pending.
