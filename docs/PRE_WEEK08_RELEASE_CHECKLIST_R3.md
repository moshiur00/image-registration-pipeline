# Pre-Week 8 R3 release checklist

**Prepared:** 26 November 2026

**Status:** RENEWED G5 APPROVED - TAG CREATION AUTHORIZED

**Cycle:** `week08-r3-confirmatory-20261116`

**Implementation checkpoint:** `2721133ff337c3924dc55a581a832270ae2b6e6d`

**Proposed tag:** `pre-week08-g5r3r6-20261124`

This is a technical review package, not a release approval. It binds the
cycle-specific readiness-receipt bridge repair, five incident dispositions,
and the restored tracked pre-enrollment boundary. Historical tags
`pre-week08-g5r3-20261117`, `pre-week08-g5r3r2-20261117`,
`pre-week08-g5r3r3-20261119`, `pre-week08-g5r3r4-20261120`, and
`pre-week08-g5r3r5-20261123` remain immutable evidence but are ineligible for
their respective next gates or execution.

## Corrected readiness bridge and evaluation boundary

- [x] R3 receipts require the exact passing check
  `r3_g7_one_run_authorization`; legacy receipts require the exact passing
  check `strict_phase7_authorization`.
- [x] The verifier selects the required check from the configured cycle and
  does not permissively accept either name.
- [x] A live R3 receipt-generator-to-verifier regression test and a negative
  legacy-name rejection test cover the production bridge.
- [x] The strict final-readiness bridge still invokes the machine-enforced R3
  gate immediately before first decode.
- [x] Evaluation remains one-shot and fails closed on prior label access or an
  existing evaluation artifact.
- [x] The exposed R2 holdout remains permanently closed.

## Incident dispositions

- [x] `r3-g5-post-tag-phase-state-test-20261117` remains recorded and
  remediated; its historical tag is ineligible for G6.
- [x] `r3-g6-post-enrollment-phase-state-test-20261118` remains recorded and
  remediated; its historical G5/G6 chain is ineligible for G7.
- [x] `r3-g5r3-post-tag-validation-schema-test-20261119` remains recorded and
  remediated; its historical freeze is ineligible for G6.
- [x] `r3-g7-post-authorization-module-alias-test-20261123` remains recorded
  and remediated; its unconsumed authorization cannot transfer.
- [x] `r3-g7r5-predecode-receipt-check-name-mismatch-20261124` records one
  failed-closed prepare invocation that wrote only a metadata receipt before
  the verifier rejected the R3 authorization-check name.
- [x] The R3r5 prepare attempt reached no source preview or decode, synthetic
  generation, label or outcome access, pair preparation, registration
  attempt, policy decision, evaluation, or canonical scientific output.
- [x] The R3r5 authorization is treated as consumed by the non-infrastructure
  prepare failure and cannot resume or transfer.
- [x] The receipt-bridge defect is remediated and the fifth incident is in the
  exact critical-artifact inventory.

## R3 release and authorization boundary

- [x] Missing, malformed, stale, or tampered G5, G6, or G7 metadata blocks
  final preparation before its first decoder call.
- [x] The private R3 intake path remains ignored by Git.
- [x] A fresh source must differ from exposed R2 sources by path, byte hash,
  canonical identity, and complete lineage.
- [x] One-run G7 authorization must bind the tag, reviewed G6 commit, source
  metadata, runtime files, incident dispositions, claim limits, and exact
  prepare -> decide -> evaluate sequence.
- [x] No historical G6 or G7 approval can transfer to a renewed freeze.

## Validation evidence

- [x] Candidate preflight: PASS, metadata-only, zero image or label decoding.
- [x] Targeted receipt-bridge regression tests: 2 passed, 0 failed.
- [x] Focused R3 gate suite: 100 passed, 0 skipped, 0 failed.
- [x] Full regression suite: 782 passed, 3 skipped, 0 failed (785 collected).
- [x] Tests used fresh Git-ignored E: temp roots with pytest cache disabled.
- [x] Git diff check passes.
- [x] R3 has zero currently enrolled sources, decoded source bytes, accessed
  labels or outcomes, registration attempts, policy decisions, and runs.
- [x] R3 output roots are absent or empty.

## Stage B inheritance

- [x] The inherited base remains
  `reports/pre_week08_stage_b_validation.json` with SHA-256
  `1d807cb94b1e93be6113b8b9b2ce967d932a45d5bdc836089ca56e846c433398`.
- [x] Changes under `ui/` since the tested checkpoint remain Markdown only.
- [x] No UI runtime or UI test path changed.
- [x] The original 5/5 scenarios and 5/5 supplemental checks are unchanged
  inherited observations, not a new manual run.
- [x] Release reviewer Md Moshiur Rahman approved renewed Stage B inheritance
  and all five incident dispositions at `2026-11-26T13:07:18Z`.

## Pre-enrollment and source boundary

- [x] Tracked `fresh_sources` is empty and all execution counters are zero.
- [x] The tracked R3 source registration and G7 authorization are absent.
- [x] The active R3 metadata-only readiness receipt was removed only after
  its file, payload, and preflight hashes were recorded in the incident.
- [x] The NGA source and all private intake/rebinding sidecars remain
  Git-ignored and scientifically unexposed.
- [x] Raw NGA bytes were transferred and hashed without preview or decode;
  no labels, outcomes, synthetic ground truth, completed preparation,
  decision, registration attempt, or evaluation ran.
- [x] Scientific freshness remains preserved. Rebinding requires a valid new
  G5 freeze and a separate renewed data-custodian approval.
- [x] G6 and G7 remain blocked.

## Required G5 decision

- **Requested reviewer:** Md Moshiur Rahman
- **Role:** release reviewer
- **Decision: APPROVED**
- **Attested UTC:** `2026-11-26T13:07:18Z`
- **Reviewed implementation:** `2721133ff337c3924dc55a581a832270ae2b6e6d`
- **Reviewed package:** `8f0c300a258845647faef2434e1c1ce02001789a`
- **Candidate tag:** `pre-week08-g5r3r6-20261124` authorized for creation

Recorded approval statement:

> Approve the renewed R3 G5 release freeze and Stage B rebinding for
> implementation checkpoint 2721133ff337c3924dc55a581a832270ae2b6e6d,
> reviewed through package commit 8f0c300a258845647faef2434e1c1ce02001789a,
> including disposition of incidents r3-g5-post-tag-phase-state-test-20261117,
> r3-g6-post-enrollment-phase-state-test-20261118,
> r3-g5r3-post-tag-validation-schema-test-20261119,
> r3-g7-post-authorization-module-alias-test-20261123, and
> r3-g7r5-predecode-receipt-check-name-mismatch-20261124, under proposed tag
> pre-week08-g5r3r6-20261124 as release reviewer Md Moshiur Rahman. I approve
> the cycle-specific readiness-receipt bridge remediation, inherited Stage B
> evidence, and restored pre-enrollment boundary with zero enrolled sources,
> source-byte decoding, label or outcome access, synthetic-ground-truth
> generation, registration attempts, policy decisions, or evaluations. I
> acknowledge that all historical tags through pre-week08-g5r3r5-20261123
> remain immutable and ineligible for their respective next gates or
> execution, and that G7 authorization g7-r3r5-nga106382-20261124 was consumed
> by a failed-closed predecode prepare attempt and cannot transfer. This
> approval does not authorize G6 source rebinding, synthetic-ground-truth
> generation, G7, or benchmark execution.

This approval is limited to renewed G5, the five incident dispositions, and
Stage B rebinding. G6 enrollment and G7 one-run authorization remain separate
gates.
