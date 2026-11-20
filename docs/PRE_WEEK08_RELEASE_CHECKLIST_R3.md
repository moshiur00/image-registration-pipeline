# Pre-Week 8 R3 release checklist

**Prepared:** 20 November 2026

**Status:** RENEWED G5 APPROVED - TAG CREATION AUTHORIZED

**Cycle:** `week08-r3-confirmatory-20261116`

**Implementation checkpoint:** `4e5d09e98581a27040b5a0129c60356898814ddf`

**Proposed tag:** `pre-week08-g5r3r4-20261120`

This is a technical review package, not a release approval. It binds the
corrected evaluator, three incident dispositions, the typed validation privacy
contract, and the restored tracked pre-enrollment boundary. Historical tags
`pre-week08-g5r3-20261117`, `pre-week08-g5r3r2-20261117`, and
`pre-week08-g5r3r3-20261119` remain immutable evidence but are ineligible for
their respective next gates.

## Corrected evaluator and reporting boundary

- [x] The v2 evaluator binds the frozen Wilson quantile and propagates it into
  the plan, decision seal, evaluation summary, and reporting contract.
- [x] Method runtime, external wall-clock runtime, and geometric valid overlap
  are captured and schema-validated.
- [x] Integrity and no-post-label-change decisions are derived from verified
  evidence rather than caller-supplied booleans.
- [x] Evaluation is one-shot and fails closed on a prior label-access or
  evaluation artifact.
- [x] Mandatory strata, endpoint tables, exact paired comparisons, sanitized
  identifiers, and report hashes are machine-enforced.
- [x] The exposed R2 holdout remains permanently closed.

## Incident dispositions

- [x] `r3-g5-post-tag-phase-state-test-20261117` remains recorded and
  remediated; its historical tag is ineligible for G6.
- [x] `r3-g6-post-enrollment-phase-state-test-20261118` remains recorded and
  remediated; its historical G5/G6 chain is ineligible for G7.
- [x] `r3-g5r3-post-tag-validation-schema-test-20261119` records the rejected
  r3r3 freeze: post-tag verification found the renamed zero-decode field after
  97 focused tests passed and 1 failed; the full suite was not started.
- [x] The canonical `source_bytes_decoded` field is restored.
- [x] The review-package validator now requires every typed privacy-boundary
  field and rejects missing, renamed, wrong-type, or nonzero evidence.
- [x] The new incident is included in the exact critical artifact inventory.

## R3 release and authorization boundary

- [x] R3 uses a separate strict verifier; the historical R2 verifier remains
  unchanged evidence.
- [x] Missing, malformed, stale, or tampered G5, G6, or G7 metadata blocks
  final preparation before its first side effect or decoder call.
- [x] The private R3 intake path is ignored by Git.
- [x] A fresh source must differ from every exposed source by path, byte hash,
  canonical identity, and complete lineage.
- [x] One-run G7 authorization must bind the tag, reviewed G6 commit, source
  metadata, runtime files, incident disposition, claim limits, and exact
  prepare -> decide -> evaluate sequence.

## Validation evidence

- [x] Candidate preflight: PASS, metadata-only, zero image or label decoding.
- [x] Privacy-contract tests: 7 passed, 0 failed.
- [x] Focused R3 gate suite: 99 passed, 0 skipped, 0 failed.
- [x] Full regression suite: 781 passed, 3 skipped, 0 failed (784 collected).
- [x] Tests use a fresh Git-ignored E: temp root with pytest cache disabled,
  avoiding the ACL-problematic C: pytest temp area.
- [x] Git diff check passes.
- [x] R3 has zero currently enrolled sources, decoded source bytes, accessed
  labels or outcomes, registration attempts, policy decisions, and runs.
- [x] R3 output roots are absent or empty.

## Stage B inheritance

- [x] The inherited base is `reports/pre_week08_stage_b_validation.json`
  (`1d807cb94b1e93be6113b8b9b2ce967d932a45d5bdc836089ca56e846c433398`).
- [x] Changes under `ui/` since the tested checkpoint are Markdown only.
- [x] No UI runtime or UI test path changed.
- [x] The original 5/5 scenarios and 5/5 supplemental checks are unchanged
  inherited observations, not a new manual run.
- [x] Release reviewer Md Moshiur Rahman approved this renewed Stage B
  rebinding and all three incident dispositions at `2026-11-20T01:06:29Z`.

## Pre-enrollment and source boundary

- [x] Tracked `fresh_sources` is empty and all execution counters are zero.
- [x] The tracked R3 source registration and G7 authorization are absent.
- [x] The NGA source file and private intake sidecars remain Git-ignored.
- [x] Raw NGA bytes were previously transferred and hashed under the historical
  G6 approval, but the image was never previewed or decoded; no labels,
  outcomes, preparation, decision, registration attempt, or evaluation ran.
- [x] The NGA source is not currently enrolled. Rebinding it requires a valid
  new G5 freeze and a separate renewed custodian approval.
- [x] G6 remains blocked pending creation and binding of the renewed G5 tag,
  followed by separate custodian rebinding.
- [x] G7 remains blocked pending reviewed G5 and G6 evidence.

## Required G5 decision

- **Requested reviewer:** Md Moshiur Rahman
- **Role:** release reviewer
- **Decision: APPROVED**
- **Attested UTC:** `2026-11-20T01:06:29Z`
- **Reviewed implementation:** `4e5d09e98581a27040b5a0129c60356898814ddf`
- **Reviewed package:** `a02c1e325ec2d390eba255cd2bb1c41bdf1c0763`
- **Candidate tag:** `pre-week08-g5r3r4-20261120` authorized for creation

Recorded approval statement:

> Approve the renewed R3 G5 release freeze and Stage B rebinding for
> implementation checkpoint 4e5d09e98581a27040b5a0129c60356898814ddf,
> reviewed through final package commit a02c1e325ec2d390eba255cd2bb1c41bdf1c0763,
> including disposition of incidents r3-g5-post-tag-phase-state-test-20261117,
> r3-g6-post-enrollment-phase-state-test-20261118, and
> r3-g5r3-post-tag-validation-schema-test-20261119, under proposed tag
> pre-week08-g5r3r4-20261120 as release reviewer Md Moshiur Rahman. I approve
> the machine-enforced typed privacy-boundary contract and restored tracked
> pre-enrollment boundary with zero currently enrolled sources, zero
> source-byte decoding, zero label or outcome access, and zero prepare, decide,
> or evaluate activity. I acknowledge that pre-week08-g5r3-20261117,
> pre-week08-g5r3r2-20261117, and pre-week08-g5r3r3-20261119 remain immutable
> historical evidence and their respective chains are ineligible for further
> authorization as documented. This approval does not authorize G6 source
> rebinding, synthetic ground-truth generation, G7, or benchmark execution.

This approval is limited to renewed G5, the three incident dispositions, and
Stage B rebinding. G6 enrollment and G7 one-run authorization remain separate
gates.
