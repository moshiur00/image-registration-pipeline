# Week 8 R3 Phase 9 scientific review

**Automated status:** PASS within the pre-authorized source-specific software-evidence scope.  
**G8 status:** Pending named human scientific and release approval.  
**Policy status:** Non-deployed.

This review verifies the archived one-run R3 evidence and the reproducible
Phase 9 reports. It is not a human approval and does not broaden the claim
scope authorized before execution.

## Evidence validity

- The exact frozen Wilson value `1.959963984540054` was propagated.
- Method and total runtime are present for all 294 attempts.
- Geometric support overlap is present for all 281 attempts with an estimated transform and absent for all 13 attempts without one.
- All six mandatory strata, all six endpoint families, and all nine exact McNemar comparisons are reported.
- Integrity and no-post-label-change gates are derived from hash-bound evidence.
- Exactly one label-open event followed the verified pre-label decision seal.

## Track A

Track A contains 294 attempts: 280 completed,
1 CHECK, and 13 failed. Geometric success was
272/294 (92.52%);
conditional accuracy was 272/280
(97.14%). There were zero scientific infrastructure
incidents.

Repeated patterns remain the weakest condition. They account for 11 failures
and the single CHECK. These are observed associations, not proof of a
mechanistic cause.

## Track B and recommendation disposition

Track B selected 18/24 eligible pairs and abstained
on 6/24. All 18 selected pairs were
geometrically correct, giving selective correctness 100%
with a Wilson 95% lower bound of 82.41%.

The recommendation policy nevertheless remains non-deployed. The frozen
minimum required 20 selected pairs, but only 18 were selected. Repeated-pattern
coverage was 0/3, so mandatory-stratum consistency also failed. These are
preregistered decision rules, not post-result judgment.

## Versioned reporting correction

The preserved first R3 reporting bundle read uppercase `CHECK` while v2
evidence records lowercase `check`. Its overall status display therefore
summed to 293 instead of 294. The versioned Phase 9.2 tables correct that one
presentation field and enforce status-sum invariants overall and within every
stratum. Scientific outcomes, rates, decisions, uncertainty, and the
non-deployment disposition are unchanged.

## Claim boundary

The evidence uses one independent artwork source and synthetic-after-freeze
ground truth. It supports source-specific software evidence only. It does not
support anatomical, clinical, population, external-validity, modality-wide,
cross-source, calibrated-confidence, or source-provider-endorsement claims.

## Reproduction

With the authorized private evidence attached, run:

```powershell
.venv\Scripts\python.exe -B scripts\week08_r3_phase8_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_data_quality_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_final_analysis.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_scientific_review.py --check
```

These commands verify archived and aggregate evidence only. Never rerun
prepare, decide, or evaluate on this exposed holdout.

## Remaining G8 action

A named human scientific reviewer and release reviewer must inspect the exact
tracked hashes, confirm the public/private boundary and claim restrictions,
and approve or reject G8. Until then the correct state is
`PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF`.
