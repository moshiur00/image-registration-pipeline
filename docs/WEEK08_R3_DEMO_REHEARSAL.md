# Week 8 R3 timed demo rehearsal

**Target duration:** 6 minutes 30 seconds.  
**Safety rule:** This is a report-verification demo. Never run prepare, decide,
or evaluate on the exposed R3 holdout.

## 0:00–0:45 — State the question and boundary

Open `README.md` at “Week 8 final evaluation and analysis.” Explain that the
goal is condition-specific reliability and honest abstention, not a universal
best method. State the one-source, synthetic-ground-truth claim boundary.

## 0:45–1:30 — Show one-run integrity

Open `reports/week08_r3_phase8_execution_closure.json` and point to:

- `PHASE8_COMPLETED_ARCHIVED`;
- 294 terminal attempts and 24 decisions;
- one post-seal label-open event;
- zero resume and zero scientific infrastructure incident; and
- the verified 322-file restricted archive.

Do not open the private archive or any source, array, or label file.

## 1:30–2:30 — Show Track A

Open `docs/figures/week08_r3_phase9/track_a_overall_rates.svg`, then
`track_a_condition_rates.svg`.

Narration:

- 280 completed, 1 CHECK, 13 failed;
- 272/294 geometric successes;
- 272/280 conditional accuracy; and
- repeated patterns are the weakest observed condition.

## 2:30–3:15 — Show runtime and endpoints

Open `track_a_method_runtime.svg` and the endpoint-distribution CSV. State that
method and total runtime exist for all 294 attempts, overlap obeys the
281-present/13-null transform contract, and TRE is available for 280 completed
evaluable attempts.

## 3:15–4:15 — Show Track B and the non-deployment decision

Open `track_b_policy.svg`.

Narration:

- 18 selected, 6 abstained, all 18 selections correct;
- frozen minimum was 20 selections; and
- repeated-pattern coverage was 0/3.

Conclude that non-deployment is the preregistered result, not a failure hidden
after the fact.

## 4:15–5:00 — Explain the reporting correction

Show the corrected `track_a_overall.csv`: 280 + 1 + 13 = 294. Explain that the
preserved first report queried uppercase `CHECK` while v2 evidence stores
lowercase `check`. No scientific result changed.

## 5:00–6:00 — Run read-only verification

Run only:

```powershell
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_final_analysis.py --check
.venv\Scripts\python.exe -B scripts\week08_r3_phase9_scientific_review.py --check
```

Expected results:

- Phase 9.2: `PASS_PENDING_SCIENTIFIC_AND_RELEASE_REVIEW`, seven tables, seven
  figures.
- Scientific review: `PASS_PENDING_NAMED_HUMAN_G8_SIGNOFF`.

## 6:00–6:30 — Close with limitations

State that this is source-specific software evidence from one artwork source
with synthetic-after-freeze ground truth. No clinical, anatomical, external,
population, modality-wide, cross-source, calibrated-confidence, or provider
endorsement claim is allowed. Named human G8 signoff remains pending.

## Rehearsal acceptance checklist

- [ ] Finished within 6:30.
- [ ] No private artifact was opened or displayed.
- [ ] No prepare, decide, or evaluate command was run.
- [ ] Counts and denominators were stated exactly.
- [ ] Reporting correction was disclosed.
- [ ] Policy non-deployment and claim restrictions were explicit.
