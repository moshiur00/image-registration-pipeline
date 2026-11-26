# Week 8 R3 G8 closure

**Status:** `G8_PASS_SOURCE_SPECIFIC_EVIDENCE_POLICY_NON_DEPLOYED`
**Policy:** Non-deployed
**Final release tag:** `week08-r3-g8-20261127`

Named scientific and release reviewer Md Moshiur Rahman approved the exact
review package at commit `1ac6cd314723c0f2605ff346b2a27c9496b86c1f`. The full verbatim attestations
and their SHA-256 hashes are preserved in
`reports/week08_r3_g8_closure.json`.

## Final evidence disposition

- Track A: 294 attempts; 280 completed, 1 CHECK, 13 failed; 272 geometric
  successes.
- Track B: 24 eligible; 18 selected and correct; 6 abstained.
- Policy deployment remains prohibited because 18 selections did not meet the
  frozen minimum of 20 and repeated-pattern coverage was 0/3.
- The reporting-only lowercase-`check` correction is accepted and changes no
  scientific outcome, rate, decision, uncertainty, or recommendation.
- The restricted 322-file archive and approved sanitized 22-file package
  remain immutable.
- The reviewed package retained its approved 831-passed/3-skipped validation;
  the closure candidate then passed 839 tests with the same 3 expected skips.

## Claim boundary

This release supports source-specific software evidence only. It does not
authorize anatomical, clinical, external-validity, modality-wide, population,
cross-source, calibrated-confidence, or source-provider-endorsement claims.
It does not authorize source publication or redistribution, policy deployment,
NGA endorsement, another evaluation run, or post-label tuning.

## Reproduction

```powershell
.venv\Scripts\python.exe -B scripts\week08_r3_phase8_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_data_quality_closure.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_final_analysis.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_scientific_review.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_public_release.py check
.venv\Scripts\python.exe -B scripts\week08_r3_g8_closure.py --check
```

The final annotated tag points to the closure commit containing this record.
The approved public ZIP is intentionally not rebuilt to insert G8; changing it
would invalidate the package reviewed at `1ac6cd314723c0f2605ff346b2a27c9496b86c1f`.
