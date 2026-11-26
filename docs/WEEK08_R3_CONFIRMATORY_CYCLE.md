# Week 8 R3 corrected confirmatory cycle

## Decision and boundary

The project owner instructed the recommended corrected cycle to begin on 2026-11-16. That instruction starts remediation only. It is not a release-review attestation, data-custodian attestation, source-access authorization, G5 freeze, G6 enrollment, or G7 execution authorization.

R3 begins from commit `68e2ecf1cd7c3e1172dea1d8bfd93127d2a1cd16` and the self-hashed Phase 9 scientific-review finding at that commit. The R2 run remains archived, scientifically nonconfirmatory, and limited to source-specific software evidence. Its pixels, labels, transforms, decisions, outputs, and archives must not be copied into or rerun as R3 evidence.

## Required order

1. Finish the v2 evaluator and reporting contract.
2. Prove the frozen Wilson quantile is bound and propagated.
3. Prove method runtime and geometric valid-overlap endpoints are captured and validated.
4. Prove integrity and no-post-label-change gates are derived from verified evidence, not caller-provided booleans.
5. Prove evaluation is one-shot and fails closed on pre-existing label-access or evaluation artifacts.
6. Pass renewed development tests and G3 review.
7. Create and review a new G5 release freeze in the R3 namespace.
8. Only after G5, enroll a genuinely new, unexposed source through G6.
9. Obtain a new one-run G7 authorization before prepare → decide → evaluate.
10. Complete G8 scientific review from the R3 evidence package.

No step may be inferred from an earlier R2 approval.

## Fresh-source rule

The R2 source `nasa_pia18033_earth` is exposed and permanently ineligible for corrected confirmatory reuse. Rejection is based on all of the following, not merely the filename:

- path or prior holdout-root match;
- byte-hash match;
- canonical dataset, subject, case, acquisition, or source identity match;
- any shared lineage ancestor;
- a rename, copy, crop, transcode, or other derivative of a prior source; or
- incomplete or ambiguous provenance and lineage.

At cycle start, the R3 ledger and holdout manifest intentionally contained no
fresh source. After the final R3r6 G5 freeze, the custodian approved and bound
one previously unexposed source through G6. That source was decoded only after
the separate G7 one-run authorization.

## Namespaces

R3 uses only these new paths:

- configuration and ledger: `configs/week08_r3_*`
- holdout manifest: `data/manifests/week08_r3_holdout_sources.json`
- private intake boundary: `data/holdout/week08_r3/`
- prepared evidence: `outputs/week08_r3_holdout/`
- evaluated evidence: `outputs/week08_r3_final/`
- private archive: `outputs/week08_r3_archives/`
- public reports: `reports/week08_r3_*`

The historical R2 paths remain unchanged.

## Current gate state

Technical remediation completed on 2026-11-17 and is recorded in
`reports/week08_r3_g3_remediation.json`. Following five historical failed-closed
chains, R3r6 completed renewed G5, G6, and G7 controls and executed exactly
once on 2026-11-26. The failed-closed chains remain immutable and ineligible.

| Gate | State | Reason |
|---|---|---|
| Corrected G3 | Passed technical remediation | Evaluator, endpoints, integrity gates, reporting enforcement, and full regression tests passed. |
| G5 | Passed | Release commit `e32dfbd48c7cc9133a84fdf25c870cc203b751c7` is frozen by tag `pre-week08-g5r3r6-20261124`. |
| G6 | Passed | The fresh-source enrollment is bound to reviewed commit `fb48cf9f713bc0bdcb83db48a1c9859e315e7f41`. |
| G7 | Passed and consumed | Authorization `g7-r3r6-nga106382-20261126` permitted exactly one sequence; that sequence completed without resume. |
| Phase 8 | Completed and archived | 294/294 attempts and 24/24 decisions are terminal; 322 restricted evidence files are archived and verified. |
| Phase 9.1 | Passed | Counts, IDs, events, hashes, endpoints, and privacy boundaries reconcile. |
| Phase 9.2 | Passed | Seven corrected tables and seven figures rebuild byte-for-byte. |
| Automated scientific review | Passed within claim scope | The corrected evaluator contract is satisfied; the policy remains non-deployed. |
| G8 | Passed | Named scientific and release reviewers approved review-package commit `1ac6cd314723c0f2605ff346b2a27c9496b86c1f`; the policy remains non-deployed. |

The final Track A outcome is 280 completed, 1 CHECK, 13 failed, and 272
geometric successes from 294 attempts. Track B selected 18/24 pairs correctly
and abstained on 6/24. Deployment remains prohibited because the frozen
minimum of 20 selections was not met and repeated-pattern coverage was 0/3.
The claim scope remains source-specific software evidence only.

The cycle boundary is recorded in `reports/week08_r3_cycle_start.json`; Phase 8
closure is `reports/week08_r3_phase8_execution_closure.json`; the automated
review is `reports/week08_r3_phase9_scientific_review.json`; and the separate
named-review closure is `reports/week08_r3_g8_closure.json`, documented in
`docs/WEEK08_R3_G8_CLOSURE.md`. The authorized final release tag is
`week08-r3-g8-20261127`. Week 8 is complete within the source-specific
software-evidence scope; no rerun or broader claim is authorized.
