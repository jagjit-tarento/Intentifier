# Feasibility report — INIT-INTENTIFIER-011 W3

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-011 |
| Wave | **W3** (strong-rule synonym frames: navigate / distance / reminder) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-011.md`](../product/INIT-INTENTIFIER-011.md) |
| ADR | [`docs/specification/adr/ADR-010-indian-vernacular.md`](../adr/ADR-010-indian-vernacular.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 IN gold + gazetteer **live** W2 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-011.md`](Implementation-Plan-INIT-INTENTIFIER-011.md) — active_wave W3; Phase W3 still **stub** |
| Prior | W2 **Done** @ `8b3e4d1` (tip record `2707d76`); clean_in exact **63.6%** / asr_in **42.9%**; strong-rule clean **30.0%** / asr **0.0%** |
| Repo | Intentifier |
| Date | 2026-08-03 |
| Branch | `feature/indian-vernacular-011` |

## Summary

**W3 is buildable** on the existing `_RULES` SSOT (`rules_navigate` / `rules_distance` / `rules_reminder`) plus post-fill `gazetteer_in` already hooked in `_finalize_filled`. Scope is additive Hinglish synonym regex for the seven clean_in / seven asr_in strong-rule misses (`le chalo` / `chalo` / `mujhe … le chalo`, `X se Y kitna door`, `yaad dilana` + time/task). **0 Critical** for coding after locking reminder **time form**, ASR destination **casing**, and S4 **Done bar**. Do **not** touch bank/cues (`W4`), fillers-only leaves (`music_play`), or EN `args_gold` rows. Recommend proceed with documented defaults below if PM silent.

**Findings:** 11 total (0 Critical, 4 Should fix, 4 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W2 deliver `8b3e4d1` | `git log` |
| IN overall | clean_in exact **63.6%** (n=22); asr_in **42.9%** (n=14); FC 0% | `Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md` |
| IN strong-rule | clean **30.0%** (n=10); asr **0.0%** (n=7) — only EN-shaped rows hit | same report; remeasure 2026-08-03 |
| Strong-rule misses | `le chalo…`, `chalo…`, `mujhe airport le chalo`, `…se…kitna door`, `yaad dilana…` → `{}` | `args_gold_in.tsv` L2–4,6–7,9–10; `args_gold_asr_in.tsv` L2–8 |
| Rules modules | EN-only frames | `src/intentifier/args/rules_navigate.py`, `rules_distance.py`, `rules_reminder.py` |
| Dispatch | `_RULES` → strong then `_finalize_filled` (+ gazetteer) | `extract.py` |
| Gazetteer | **live** W2; cities EN-aligned (Bangalore/Mysore/…) | `gazetteer_in.py`; contracts §7 |
| Clock filler | Hinglish → EN map (`kal subah`→`tomorrow morning`) | `fillers/clock.py` — **not** used on regex strong-rule hit/miss |
| Unit map | No `test_rules_*.py`; EN via `test_extract_matches_gold`; IN load-smoke | `tests/unit/`; `tests/README.md` |
| Verify | `verify_extract_baseline_in` default → W2 progress path | `tests/verify/verify_extract_baseline_in.py`; README L120 |
| As-built | INIT-011 In progress; W3 Planned | `implementation-status.md` |
| Plan | active_wave **W3**; Phase W3–W5 stub | Implementation-Plan L16–26, L158–164 |
| CI | Local `make check` / `make test` only; no GH Actions | `tests/README.md` |

## Traceability matrix (W3 / S4)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S4 / W3 | Strong-rule nav/distance/reminder synonym frames | EN-only `rules_*` | planned Hinglish cases | progress remeasure | **gap** |
| S4 | EN strong-rule exact hold | `test_extract_matches_gold` on `args_gold.tsv` | must stay green | optional bake-off untouched | **exists** (regress) |
| S4 | IN strong-rule exact hold | clean 30% / asr 0% today | optional exact subset | `verify_extract_baseline_in` strong slice | **gap** |
| Spec L60 | Strong rules stay regex SSOT; gain synonym frames | `_RULES` + regex engine | — | — | **partial** (SSOT exists; no Hinglish) |
| Spec L83–84 | strong-rule intents → EN + Hinglish synonym regex | miss returns `{}` on regex | — | — | **gap** |
| Spec L112 vs L113 | W2 fillers Done; W3 = strong rules | W2 tip `8b3e4d1`; rules untouched | — | — | **exists** (wave split clear) |
| S5–S6 | Bank/cues / `assistant_eval_in` | OOS W3 | — | — | **defer** |
| Contracts §7 | Gazetteer live; IN gold canonical cities | W2 Met | — | — | **exists** (no contracts change required for frames) |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Reminder `time` gold form unlocked.** IN gold expects surface Hinglish (`kal subah 7 baje`, `aaj shaam`). W2 clock filler maps those spans to EN (`tomorrow morning`, …). If W3 reminder reuses filler mapping (or hybrid on-miss), exact fails unless gold flips. Lock: emit **surface** time from strong-rule capture **or** flip gold to EN-mapped forms. | Spec S4; `args_gold_in.tsv` L9–10; `fillers/clock.py` `_HINGLISH_MAP`; `rules_reminder.py` `_TIME_SPAN` EN-only |
| SF2 | F10 | **S4 “IN strong-rule exact hold” undefined.** Spec L100: “EN + IN strong-rule exact hold” — no numeric floor. Today clean strong-rule 30% / asr 0%. Need Done bar: e.g. **100%** on strong-rule rows in both IN suites **or** improve-only like W2. | Spec L100; W2 progress strong-rule tables |
| SF3 | F10 | **ASR destination casing.** ASR gold uses lowercase localities (`indiranagar`, `cubbon park`); clean uses title case. Frames must **preserve utterance case** (gazetteer only rewrites known cities). Document so units don’t title-case ASR. | `args_gold_asr_in.tsv` L2–3 vs `args_gold_in.tsv` L2–3; `gazetteer_in.normalize_place_alias` exact-alias only |
| SF4 | F7 / F4 | **W3 success must not absorb W4/W5 or filler-only leaves.** `gaana chalao` / bank paraphrases / cues remain later waves. Done bar = `rules_*` Hinglish + EN gold hold + IN strong-rule slice Met. | Spec L113–115; W2 miss list still includes `music_play` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Extend `verify_extract_baseline_in` to write **`Extract-Progress-IN-…-W3.md`** (keep W1 baseline + W2 progress). Fail if strong-rule exact does not meet locked Done bar; overall exact should rise as side effect. | `verify_extract_baseline_in.py`; README still documents W2 default path |
| V2 | F8 | Frames must work on **`EXTRACT_ENGINE=regex`** without spaCy. Hybrid on-miss fillers must not be required for S4 Met. | Spec L61; `extract.py` hybrid on-miss only when engine hybrid/spacy |
| V3 | F4 | Add **unit** Hinglish cases for each new frame (navigate/distance/reminder); keep IN suite **load-smoke** unless optional exact subset for strong-rule rows only. Do not duplicate full-suite exact in unit + verify. | No `test_rules_*.py`; `test_args_gold_in.py` smoke; `test_extract_matches_gold` EN |
| V4 | F8 | EN `args_gold.tsv` / `verify_extract_bakeoff` Decision report: **do not** rewrite bake-off as W3 deliverable; accidental rewrite from `verify_all` is noise — restore if touched. | W2 commit restored bake-off; plan W2 “do not touch” |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Synonym inventory implied by gold: navigate `le chalo X` / `chalo X` / `mujhe X le chalo`; distance `X se Y kitna door( hai)?`; reminder `(time) yaad dilana (task)` (task after verb, no English `to`). | IN gold rows above; empty `rules_*` matches today |
| G2 | F11 | Effort drivers: three rule modules + careful EN regress; reminder task/time ordering harder than navigate/distance; progress verifier path; Implementation-Plan W3 expand; docs S4 Met. | stub plan L158–164 |
| G3 | F6 | Plan/README still W2-centric for verify default path; expect W3 docs update at deliver (not a merge block for Spec). | Implementation-Plan L16; `tests/README.md` L102, L120 |

## Impact surface (W3)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Navigate | `src/intentifier/args/rules_navigate.py` | unit Hinglish nav; EN gold hold |
| Distance | `src/intentifier/args/rules_distance.py` | unit `se…kitna door`; EN gold hold |
| Reminder | `src/intentifier/args/rules_reminder.py` | unit `yaad dilana` + time/task; EN gold hold |
| Verify | `tests/verify/verify_extract_baseline_in.py` | W3 progress report path + strong-rule gate |
| Report | `docs/specification/reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md` | **create** |
| Docs | Spec S4 Met; as-built; tests/README; plan W3 tip; AGENTS/profile status | — |
| Optional gold | Flip reminder `time` if lock chooses EN-mapped forms; ASR casing already locked by preserve | `args_gold_*_in.tsv` |
| **Not W3** | `fillers/*` (except if reminder deliberately shares helpers), `gazetteer_in` (done), `data/intents.yaml`, `cues.py`, `assistant_eval*`, EN bake-off Decision rewrite | W4–W5 / prior |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Greedy `chalo` / bare `se` frames break EN gold or false-complete | Anchored patterns; EN `test_extract_matches_gold` gate; watch FC in progress |
| R2 | Reminder maps time via clock filler → IN exact miss | SF1 — surface capture default |
| R3 | Treating overall IN exact as S4 Done while strong-rule still miss | SF2 — gate on **strong-rule slice** |
| R4 | Assuming hybrid recovers strong-rule miss on default path | V2 — regex must hit |
| A1 | Gazetteer already normalizes city aliases after rule fill | W2 hook; distance cities → Bangalore/Mysore |
| A2 | Kinship still deferred | Spec problem mentions `papa`/`bhai`; not S4 |

## Recommended defaults (if PM silent) — for Implementation Plan W3

| Topic | Default lock |
|-------|--------------|
| Scope | **`rules_navigate` / `rules_distance` / `rules_reminder` only** — no bank/cues; no filler-only leaves |
| Reminder time | **Surface** Hinglish as captured (match current IN gold); do **not** run through `_HINGLISH_MAP` in the rule |
| Task frame | After `yaad dilana` / `yaad dilaana` (allow spelling variant); strip trailing punct |
| Navigate frames | `le chalo X`, `chalo X`, `mujhe X le chalo` (and close variants); preserve case; invalid dest set unchanged |
| Distance frames | `X se Y kitna door` (+ optional `hai`); origin=X destination=Y; gazetteer normalize after |
| Casing | Preserve utterance case for non-alias places |
| EN hold | `test_extract_matches_gold` 100% on committed EN gold |
| IN Done bar | Strong-rule slice exact **100%** on clean_in + asr_in strong-rule rows (n=10 / n=7); overall exact report-only improve |
| Progress report | `Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md` — do not overwrite W1/W2 |
| Units | Dedicated Hinglish cases (new `test_rules_in.py` or extend extract units); IN load-smoke remains |
| Out of W3 | Bank, cues, re-precompute, `assistant_eval_in`, kinship, Devanagari, `music_play` Hinglish, default engine flip |

## Recommended spec / plan edits

- Expand Implementation-Plan **Phase W3** with REQ/TASK/FILE after locks applied (currently stub).
- Spec revision at deliver: S4 Met + pointer to W3 progress report (no Spec edit required to *start* W3).
- Optionally clarify S4 wording: “IN strong-rule exact = 100% on IN strong-rule gold rows” (Defer Q).
- `tests/README.md` + verify default report path → W3 at deliver.

## PM questions

### Blocking

1. **Reminder `time` form:** (A) keep IN gold **surface** Hinglish and emit surface from the rule (**recommended**), (B) flip gold to EN-mapped forms and map in the rule (align with W2 clock filler)?
2. **S4 IN Done bar:** (A) strong-rule slice exact **100%** on clean_in + asr_in (**recommended**), (B) improve-only vs W2 strong-rule rates (30% / 0%) with no hard floor?
3. **ASR locality casing:** (A) preserve utterance case (**recommended**), (B) title-case captures and flip ASR gold?

### Defer

1. Whether Spec text should hard-code the 100% strong-rule floor now vs lock only in Implementation Plan W3.
2. How many synonym variants beyond current gold fixtures (e.g. `le jao`, `kitni door`, `yaad dilao`) — recommend **gold-covering set first**, expand only if units need it.
3. Optional IN exact-assert subset in CI for strong-rule rows in W3 vs keep smoke until W5 floors.
4. Whether reminder should accept `yaad dilaana` / `yaad dilao` spelling variants in the same wave.

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W2 metrics + EN-only `rules_*` |
| F2 Spec → service map | PASS | G1 — clear module targets |
| F3 Spec → verify map | PASS | V1 — extend progress path for W3 |
| F4 Spec → unit map | PASS | V3 — add Hinglish rule units; avoid suite duplicate |
| F5 As-built drift | PASS | Correctly Planned for W3 |
| F6 Docs drift | PASS | G3 — plan/README W3 update at deliver |
| F7 Overlap / wave split | FAIL | SF4 — document W3 vs W4/filler-only Done bar |
| F8 CI vs live | PASS | V2/V4 — regex-only S4; no bake-off clobber |
| F9 Cross-service | SKIPPED | No HTTP / Cara required for W3 frames (FakeToolPort Done; optional) |
| F10 Assumptions | FAIL | SF1–SF3 locks needed |
| F11 Effort drivers | PASS | G2 |
| F12 PM questions | PASS | Blocking Q1–Q3 |

| Start W3 implement? | **Yes** — after Implementation-Plan W3 locks Blocking Q1–Q3 (recommended defaults above if PM silent) |
| Touch `data/intents.yaml` / cues in W3? | **No** (W4) |
| Touch fillers as primary deliverable? | **No** (reminder may share small helpers only if needed) |
