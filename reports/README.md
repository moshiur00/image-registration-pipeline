# Report Snapshots

This directory keeps compact, machine-readable progress summaries with the source repository so later technical-report generation does not depend only on local `outputs/` folders.

The project uses two result layers:

1. `outputs/` contains complete run artifacts such as CSV/JSON tables, resolved configurations, plots, images, logs, and per-case diagnostics. These files can be large and are intentionally excluded from Git and lightweight sharing archives.
2. `reports/` contains compact JSON snapshots of validated milestones and experiment summaries. These files are small and are tracked with the project.

Narrative context is stored separately in `docs/daily/` and `docs/weekly/`.

For future report generation, use all three sources when available:

- `reports/` for compact quantitative summaries;
- `docs/daily/` and `docs/weekly/` for implementation decisions and interpretation;
- the local `outputs/` directory for full tables, figures, and case-level evidence.

Week 3 experiment scripts write or refresh their compact report snapshot automatically after a successful run.

## Week 3 baseline snapshots

Week 3 stores one compact JSON snapshot for each experimental day. Day 5 also writes an integrated baseline snapshot containing method-level, condition-level, and motion-model summaries. The raw CSV/JSON tables and figures remain under `outputs/`, while the compact snapshot stays tracked with the repository.
## Consolidated findings

`findings_days_01_15.json` preserves the main measured evidence, observations, interpretations, limitations, and source-record paths from Days 1 to 15. It is intended as a compact input for later technical-report writing.

`week03_summary.json` provides a compact Week 3 milestone summary and links the five detailed Week 3 experiment snapshots.

Future experimental days should follow `docs/EXPERIMENT_REPORTING_STANDARD.md` so quantitative evidence and narrative observations are stored together.


## Week 4 feature-based snapshots

`week04_day01_orb_features.json` stores Day 16 ORB detection and descriptor evidence, including per-case feature counts, descriptor counts, response statistics, spatial coverage, runtime, observations, interpretation, limitations, and target-machine validation status.

`week04_day02_orb_matching.json` stores Day 17 descriptor-matching evidence for KNN ratio filtering and cross-check matching. It includes accepted-match counts, Hamming-distance summaries, correspondence coverage, the ratio-threshold sweep, observations, limitations, and target-validation status.

`week04_day03_ransac_similarity.json` stores the validated Day 18 similarity-model evidence, including RANSAC inlier diagnostics, reprojection residuals, ground-truth transform errors, the controlled correspondence-outlier experiment, and target Windows validation.

`week04_day04_ransac_affine_robustness.json` stores the validated Day 19 affine-model evidence, including correspondence degeneracy checks, transform plausibility diagnostics, texture stratification, similarity-versus-affine comparison, the matching/RANSAC threshold sweep, and target Windows validation.

`week04_day05_integrated_feature_baseline.json` stores the Day 20 integrated monomodal comparison across frequency-, intensity-, and feature-based methods. It keeps translation, rigid, and affine shared-case groups separate, preserves feature-specific diagnostic failures, and records target-validation status.

Week 4 snapshots follow `docs/EXPERIMENT_REPORTING_STANDARD.md`. Days 16 through 20 include completed target Windows validation. `week04_summary.json` provides the compact completed-week milestone summary.

`findings_week04.json` is the consolidated Week 4 findings registry. Each completed experimental day should append its measured evidence, observations, interpretation, limitations, decision, and source-record paths there.

## Week 4 optional SIFT extension

`week04_sift_extension_summary.json` records the three-stage optional SIFT comparison started after completion of the core Week 4 ORB + RANSAC work.

`week04_sift_stage01_features_matching.json` stores Stage 1 SIFT detection, 128-dimensional float descriptors, L2 KNN ratio matching, spatial coverage, runtime, ratio-threshold sweep, observations, interpretation, limitations, and target-validation status.

The extension is intentionally kept separate from the five completed Week 4 working days. Stage 1 is complete and validated on the target Windows environment with 327 tests passing in 9.44s. `week04_sift_stage02_ransac.json` stores the completed Stage 2 SIFT + shared RANSAC evidence. Target Windows validation on 2026-09-29 recorded 329 tests passing in 8.73s and 12 / 13 cases inside the configured geometric tolerances. `week04_orb_vs_sift_comparison.json` stores the frozen Stage 3 paired comparison. Target Windows validation completed with 333 tests passing in 3.57s, and SIFT was retained as an optional complement.

## Week 5 snapshots

`week05_day01_mi_rigid.json` stores the completed Day 21 rigid Mutual Information target evidence. The validated Windows run recorded 340 tests passing in 3.73s, 6 / 6 method executions, 4 / 6 registrations inside the configured geometric tolerance, and preserved the histogram-remap and edge-emphasized CHECK cases.

`week05_day02_mi_rigid_study.json` stores the completed Day 22 validation study. Target Windows validation recorded 347 tests passing in 8.65s. The frozen confirmation reached 5 / 5 cases within tolerance with median TRE 0.0173 px, and the selected rigid MI configuration uses identity initialization, 32 histogram bins, full metric sampling, and Gaussian smoothing with sigma 1.0.

`week05_day03_mi_affine_multiresolution.json` stores the completed Day 23 affine MI comparison. Target Windows validation recorded 352 tests passing in 8.68s. Single-resolution and multiresolution affine MI each reached 5 / 7 cases within tolerance; multiresolution reduced median TRE but did not add any within-tolerance cases.

`week05_day04_rire_physical_registration.json` stores the completed Day 24 real RIRE CT/MR-T1 technical evidence. Target Windows validation recorded 358 tests passing in 4.59s. Both configured rigid 3D initialization variants passed the technical checks and preserved metadata. TRE, Dice, and anatomical correctness are not reported because verified landmarks or masks are not integrated.

`week05_day05_integrated_benchmark.json` stores the frozen Day 25 final synthetic benchmark and Week 5 closure evidence. Target Windows validation recorded 364 tests passing in 4.56s. The benchmark contains 13 final cases and 26 registrations. Mutual Information reached 11 / 13 cases within tolerance and ECC reached 7 / 13; all failure and CHECK records remain retained.

`week05_summary.json` is the compact completed-week index linking Days 21 through 25, their target validations, frozen configuration decisions, and the next Week 6 action.

`findings_week05.json` consolidates the validated Week 5 measured evidence, observations, interpretations, limitations, decisions, and source-record paths for later technical-report generation.

Full figures, CSV tables, resolved configurations, and per-case diagnostics remain under local `outputs/` and are intentionally excluded from Git and lightweight shared ZIPs.

## Week 6 snapshots

`week06_day01_unified_evaluation.json` defines the Day 26 method-independent evaluation contract. It records the common metric catalog, reference-evidence policy, valid-overlap requirements, and scenario-specific metric availability. Target Windows validation completed with 376 / 376 backend tests and 64 / 64 UI tests passing.

`week06_day02_metric_validation.json` stores the Day 27 metric implementation evidence. It records hand-constructed validation for model-aware parameter error, TRE in pixel and physical units, Dice including explicit empty-mask policy, overlap-aware MAE/MSE/NCC/SSIM, evaluation Mutual Information, valid-overlap handling, and no-overlap rejection. Target Windows validation completed with 390 / 390 backend tests, 64 / 64 UI tests, and 18 / 18 hand-constructed metric checks passing.

### Week 6 current validation

- Day 26: 376 / 376 backend tests passed; 64 / 64 UI tests passed; 25 unified metric definitions validated.
- Day 27: 390 / 390 backend tests passed; 64 / 64 UI tests passed; 18 / 18 independent metric checks passed; no-overlap rejection passed.
- Day 28: 403 / 403 backend tests passed; 64 / 64 UI tests passed; first run executed 12 / 12 attempts; resume probe executed 0 and skipped 12 / 12 persisted IDs.
- Day 29: 418 / 418 backend tests passed; 64 / 64 UI tests passed; 4 / 4 compatible candidates completed; 0 failures; 0 validation errors; ground truth was not exposed to the automatic service; recommendation remained deferred.
- Day 30: 432 / 432 backend tests passed; 64 / 64 UI tests passed; 13 / 13 automatic candidates completed; 0 CHECK; 0 failures; 0 validation errors; ground truth remained hidden from the automatic service; final recommendation remained deferred.
- Week 6: COMPLETE and frozen.
- Next work package: Week 7 controlled robustness sweeps and calibration.

`week06_day03_benchmark_runner.json` stores the Day 28 deterministic resumable benchmark-runner evidence. The development matrix contains 3 controlled translation pairs, 2 registration configurations, and 2 seed identities for 12 planned attempts. The first development run executed all 12 attempts, and the immediate resume probe executed 0 and skipped all 12 persisted experiment IDs. The long-form table preserves modality class, degradation, configuration, seed, execution status, geometric threshold state, common metrics, timings, diagnostics, and failure fields. Target Windows validation completed with 403 / 403 backend tests and 64 / 64 UI tests passing. The first run executed 12 / 12 planned attempts with no failures or validation errors, and the resume probe executed 0 while skipping all 12 persisted experiment IDs.

Day 28 intentionally validates runner behavior with Phase Correlation and ECC translation only. Full automatic multi-method candidate orchestration remains Day 29 work.

`week06_day04_automatic_multi_method.json` stores the Day 29 automatic multi-method execution evidence. The development run uses an affine pair with hidden operation-time ground truth, audits compatible and excluded methods, executes every compatible candidate through the existing RegistrationService boundary, normalizes only Day 26 common evidence, preserves method-specific diagnostics and failures, and explicitly defers final recommendation until robustness calibration. Target Windows validation completed with 418 / 418 backend tests and 64 / 64 UI tests passing. All 4 / 4 compatible affine candidates completed with no failures or validation errors, while ground truth remained hidden from the automatic service and final recommendation remained deferred.



### Day 30: transform agreement and preliminary consensus

`week06_day05_agreement_consensus.json` stores the Day 30 closure evidence. It compares compatible candidate transforms on a common image-space control grid, reports pairwise RMS/median/p95/max disagreement, identifies a descriptive transform-medoid consensus anchor, aggregates only common Week 6 evidence by method and modality, and keeps hidden synthetic ground truth outside the automatic service.

Target Windows validation is complete. Week 6 is formally closed and frozen. The Day 30 run completed all 13 / 13 automatic candidates with no CHECK, failures, or validation errors while preserving the ground-truth firewall and deferred recommendation policy.

## Week 8 final evidence

### Corrected R3 cycle

`week08_r3_phase8_execution_closure.json` records the completed R3r6 one-run
sequence and the verified restricted archive without rewriting the frozen
pre-execution authority manifest. The archive contains 322 files; only its
aggregate inventory and hashes are tracked publicly.

`week08_r3_phase9_data_quality_closure.json` reconciles all 294 attempts, 588
journal events, 24 policy decisions, and the single post-seal label-open event.
It records 280 completed, 1 CHECK, 13 failed, 272 geometric successes, and zero
scientific infrastructure incidents.

`week08_r3_phase9_final_analysis.json` binds seven sanitized CSV tables under
`week08_r3_phase9_tables/` and seven deterministic SVG figures under
`docs/figures/week08_r3_phase9/`. The versioned tables correct a preserved
reporting-only status-key defect in the first private bundle: lowercase
`check` had been queried as uppercase `CHECK`. The original bundle remains
archived; outcomes, rates, decisions, and the recommendation are unchanged.

`week08_r3_phase9_scientific_review.json` preserves the pre-signoff automated
status `PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF`. It is superseded for gate status,
but not modified, by `week08_r3_g8_closure.json`. The closure records both
verbatim named approvals and final status
`G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED`. The R3 execution is
valid within its pre-authorized source-specific software-evidence scope, but
the policy remains non-deployed: 18 selections did not meet the frozen minimum
of 20, and repeated-pattern coverage was 0/3.

The narrative is `docs/WEEK08_R3_FINAL_ANALYSIS.md`; the automated review is
`docs/WEEK08_R3_PHASE9_SCIENTIFIC_REVIEW.md`. Prepare, decide, and evaluate
must never be rerun on the exposed R3 holdout.

`week08_r3_public_release_manifest.json` binds the 22-file sanitized public
evidence package. The ZIP is ignored by Git at
`deliverables/week08_r3_public_evidence.zip`; it excludes source bytes,
prepared arrays, labels, per-case identities, transforms, diagnostics, and the
restricted archive. Its pending status is the immutable pre-signoff package
state that was reviewed at G8.

Named G8 signoff is now recorded separately in
`week08_r3_g8_closure.json`. The annotated final snapshot tag is
`week08-r3-g8-20261127`. The approved 22-file ZIP and manifest were deliberately
not rebuilt after signoff; the tag adds the closure record alongside the exact
package that was reviewed.

### Historical R2 cycle

`pre_week08_release_manifest.json` is the tracked release/run authority. Its `PHASE8_COMPLETED_ARCHIVED` status records the authorized one-run sequence, verified decision-to-label linkage, exact output inventory, final aggregate outcome, and restricted private evidence archive. The raw final evidence under `outputs/week08_final/`, prepared holdout artifacts, and private archive are controlled evidence and are not public report snapshots.

`week08_phase9_data_quality_closure.json` is the sanitized Phase 9.1 reconciliation. It accounts for all 294 Track A attempts and all 24 Track B policy decisions, records the one authorized pre-decode infrastructure resume and zero scientific infrastructure incidents, verifies evidence hashes and denominators, and contains no pair- or attempt-level identifiers.

`week08_phase9_final_analysis.json` is the self-hashed Phase 9.2 analysis manifest. It binds seven aggregate CSV tables under `week08_phase9_tables/` and seven vector SVG figures under `docs/figures/week08_phase9/`. The corresponding narrative is `docs/WEEK08_FINAL_ANALYSIS.md`.

Phase 9.1 and Phase 9.2 retain their historical self-hashed status `PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW`; those immutable records are not silently rewritten after review. The later `week08_phase9_scientific_review_finding.json` supersedes that pending disposition: the evaluator used `z=1.96` instead of the frozen `1.959963984540054`, two frozen secondary endpoints were not captured, two recommendation-integrity gates were not evidence-derived, and required aggregate reporting was incomplete. The run is invalid for preregistration-conformant confirmatory claims, automated scientific review failed, release review is blocked, and G8 is blocked.

`week08_phase9_scientific_review_finding.json` is a self-hashed sanitized finding bound to the reviewed commit, frozen code/config, Phase 8 archive manifest, Phase 9.1/9.2 payloads, and five versioned CSV files under `week08_phase9_review_tables/`. Those tables correct the frozen-quantile interval presentation and publish all mandatory strata, endpoint distributions/availability, explicit Track B denominators, and nine exact-McNemar comparisons. They do not rerun registration/evaluation or restore confirmatory validity.

The preserved counts remain 284/294 completed Track A attempts, 278/294 geometric successes, and 24/24 Track B abstentions with 0% coverage and undefined selective correctness. They may be used only as source-specific, non-confirmatory software evidence. The recommendation policy remains non-deployed. Any corrected confirmatory claim requires corrected frozen code, renewed G5/G6/G7 review, and a newly reserved, unexposed holdout. The tracked reports, tables, and figures are sanitized aggregates; they are not substitutes for the authorized private evidence package.
