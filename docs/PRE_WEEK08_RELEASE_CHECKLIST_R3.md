# Pre-Week 8 R3 release checklist

**Prepared:** 23 November 2026

**Status:** RENEWED G5 APPROVED - TAG CREATION AUTHORIZED

**Cycle:** `week08-r3-confirmatory-20261116`

**Implementation checkpoint:** `f52d05b567a4f273a6ce04f9cd7b84cb681bc26e`

**Proposed tag:** `pre-week08-g5r3r5-20261123`

This is a technical review package, not a release approval. It binds the
corrected evaluator, four incident dispositions, the phase-independent G7
blocker test, and the restored tracked pre-enrollment boundary. Historical
tags `pre-week08-g5r3-20261117`, `pre-week08-g5r3r2-20261117`,
`pre-week08-g5r3r3-20261119`, and `pre-week08-g5r3r4-20261120` remain
immutable evidence but are ineligible for their respective next gates or
execution.

## Corrected evaluator and reporting boundary

- [x] The v2 evaluator and reporting contract remain unchanged from R3r4.
- [x] The strict final-readiness bridge still invokes the machine-enforced R3
  gate immediately before first decode.
- [x] The G7 blocker test now patches the same top-level preflight module used
  by the runtime bridge and no longer depends on mutable live gate state.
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
- [x] `r3-g7-post-authorization-module-alias-test-20261123` records that final
  readiness passed but the required post-G7 focused suite produced 98 passed
  and 1 failed because the test patched a different module object.
- [x] The R3r4 G7 authorization was not consumed: no prepare, decode,
  synthetic generation, label access, decision, evaluation, or canonical
  output occurred.
- [x] The test-isolation defect is remediated without changing production
  runtime behavior, and the fourth incident is included in the exact critical
  artifact inventory.

## R3 release and authorization boundary

- [x] Missing, malformed, stale, or tampered G5, G6, or G7 metadata blocks
  final preparation before its first side effect or decoder call.
- [x] The private R3 intake path remains ignored by Git.
- [x] A fresh source must differ from exposed R2 sources by path, byte hash,
  canonical identity, and complete lineage.
- [x] One-run G7 authorization must bind the tag, reviewed G6 commit, source
  metadata, runtime files, incident disposition, claim limits, and exact
  prepare -> decide -> evaluate sequence.
- [x] The old R3r4 G6 and G7 approvals cannot transfer to a renewed freeze.

## Validation evidence

- [x] Candidate preflight: PASS, metadata-only, zero image or label decoding.
- [x] Targeted module-alias regression test: 1 passed, 0 failed.
- [x] Focused R3 gate suite: 99 passed, 0 skipped, 0 failed.
- [x] Full regression suite: 781 passed, 3 skipped, 0 failed (784 collected).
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
  and all four incident dispositions at `2026-11-23T17:59:40Z`.

## Pre-enrollment and source boundary

- [x] Tracked `fresh_sources` is empty and all execution counters are zero.
- [x] The tracked R3 source registration and G7 authorization are absent.
- [x] The NGA source and all private intake/rebinding sidecars remain
  Git-ignored and unchanged.
- [x] Raw NGA bytes were transferred and hashed without preview or decode;
  no labels, outcomes, synthetic ground truth, preparation, decision,
  registration attempt, or evaluation ran.
- [x] Scientific freshness remains preserved. Rebinding requires a valid new
  G5 freeze and a separate renewed data-custodian approval.
- [x] G6 and G7 remain blocked.

## Required G5 decision

- **Requested reviewer:** Md Moshiur Rahman
- **Role:** release reviewer
- **Decision: APPROVED**
- **Attested UTC:** `2026-11-23T17:59:40Z`
- **Reviewed implementation:** `f52d05b567a4f273a6ce04f9cd7b84cb681bc26e`
- **Reviewed package:** `403cf4c67a424db4c582944e390cffaabd413b6e`
- **Candidate tag:** `pre-week08-g5r3r5-20261123` authorized for creation

Recorded approval statement:

> Approve the renewed R3 G5 release freeze and Stage B rebinding for
> implementation checkpoint f52d05b567a4f273a6ce04f9cd7b84cb681bc26e,
> reviewed through package commit 403cf4c67a424db4c582944e390cffaabd413b6e,
> including disposition of incidents r3-g5-post-tag-phase-state-test-20261117,
> r3-g6-post-enrollment-phase-state-test-20261118,
> r3-g5r3-post-tag-validation-schema-test-20261119, and
> r3-g7-post-authorization-module-alias-test-20261123, under proposed tag
> pre-week08-g5r3r5-20261123 as release reviewer Md Moshiur Rahman. I approve
> the phase-independent blocker-test remediation, inherited Stage B evidence,
> and restored pre-enrollment boundary with zero enrolled sources, source-byte
> decoding, label or outcome access, synthetic-ground-truth generation,
> registration attempts, policy decisions, or evaluations. I acknowledge that
> pre-week08-g5r3-20261117, pre-week08-g5r3r2-20261117,
> pre-week08-g5r3r3-20261119, and pre-week08-g5r3r4-20261120 remain immutable
> historical evidence and are ineligible for their respective next gates or
> execution. I acknowledge that G7 authorization
> g7-r3r4-nga106382-20261122 was not consumed but cannot transfer to the
> renewed freeze. This approval does not authorize G6 source rebinding,
> synthetic-ground-truth generation, G7, or benchmark execution.

This approval is limited to renewed G5, the four incident dispositions, and
Stage B rebinding. G6 enrollment and G7 one-run authorization remain separate
gates.
