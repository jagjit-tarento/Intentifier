# Feasibility report — INIT-INTENTIFIER-011 W5

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-011 |
| Wave | **W5** (`assistant_eval_in` + IN extract floors + dual acceptance + INIT Done / ground-spec close) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-011.md`](../product/INIT-INTENTIFIER-011.md) |
| ADR | [`docs/specification/adr/ADR-010-indian-vernacular.md`](../adr/ADR-010-indian-vernacular.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §5f eval schema; §7 `assistant_eval_in` **Planned** W5 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-011.md`](Implementation-Plan-INIT-INTENTIFIER-011.md) — active_wave W5; Phase W5 still **stub** |
| Prior | W4 **Done** @ `c4a0944` (tip record `56a90a1`); EN eval **96.5% / 98.2%**; IN extract overall **95.5% / 92.9%**; strong-rule **100%/100%** |
| Repo | Intentifier |
| Date | 2026-08-03 |
| Branch | `feature/indian-vernacular-011` |

## Summary

**W5 is buildable** by cloning the EN assistant-eval path: add `tests/fixtures/assistant_eval_in.tsv` (same §5f columns), extend or sibling `verify_assistant_eval` for IN floors, lock IN extract floors on existing gold + `verify_extract_baseline_in`, write a dual-acceptance report, and mark INIT Done (Spec/as-built/AGENTS/profile). Loader/metrics already live in `intentifier.eval.assistant_suite`. **0 Critical** after locking IN classify floors, IN extract floor (and whether `gaana chalao` must exact), and suite coverage. Recommend proceed with documented defaults if PM silent.

**Findings:** 12 total (0 Critical, 5 Should fix, 4 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W4 deliver `c4a0944` | `git log` |
| EN eval | n=57; 17 caps; floors 96.5%/98.2% | `assistant_eval.tsv`; W4 verify |
| IN eval fixture | **Absent** | no `assistant_eval_in.tsv`; contracts §7 Planned |
| Eval loader | §5f columns enforced | `assistant_suite.load_assistant_eval` |
| EN verify | `verify_assistant_eval` floors 90%/92% | `tests/verify/verify_assistant_eval.py` |
| IN extract | clean 95.5% / asr 92.9%; strong-rule 100%; **only** `gaana chalo` miss | W3 progress; remeasure 2026-08-03 |
| Suggested IN classify floors | intent ≥80% / capability ≥85% | Spec L66 (lock in plan W5) |
| IN extract floors | **Unlocked** numeric | Spec L102 “IN extract floors Met” |
| As-built | INIT-011 In progress; W5 Planned | `implementation-status.md` |
| Plan | active_wave **W5**; stub | Implementation-Plan L16–30 |
| Aggregator | `verify_all` has EN eval + IN extract; no IN classify | `verify_all.py` |
| CI | Local make; HF skip-or-pass | `tests/README.md` |

## Traceability matrix (W5 / S6)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S6 / W5 | `assistant_eval_in` fixture | absent | load-smoke planned | IN classify verify | **gap** |
| S6 / W5 | IN extract floors Met | gold + baseline verify live; floors unlocked | optional exact | gate on progress/acceptance | **partial** |
| S6 / W5 | Dual acceptance / hygiene reports | EN bake-off + IN progress exist; no dual close report | — | new report | **gap** |
| S6 / W5 | INIT Done; gate green | trackers still In progress / Planned | — | `make check`/`test` | **gap** (close-out) |
| Spec L66 | Softer IN classify floors | suggested 80%/85% | — | lock in plan | **planned** |
| Spec L88 | EN + IN reported separately | EN verify only today | — | sibling or path param | **gap** |
| Contracts §7 | `assistant_eval_in` Planned→live | §7 row | — | — | **planned** |
| Spec L115 | ground-spec close | as-built / AGENTS Active | — | docs | **gap** |
| OOS | Devanagari / new NER / hybrid default | unchanged | — | — | **defer** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **IN classify floors unlocked.** Spec suggests intent ≥80% / capability ≥85% — must lock in Implementation Plan W5 before Done. | Spec L66, L102 |
| SF2 | F10 | **IN extract floor unlocked.** Overall exact is 95.5%/92.9% with sole miss `gaana chalao` (music filler). Need floor: e.g. overall ≥90% both suites **or** require 100% including music frame. | Spec L102; IN gold miss list |
| SF3 | F10 | **`assistant_eval_in` coverage unlocked.** EN suite covers all 17 capabilities (n=57). IN suite could be P0/P1-focused Hinglish vs full-cap mirror. | Spec L67; `assistant_eval.tsv`; contracts §5f “≥1 family per capability” is EN rule — clarify for IN |
| SF4 | F7 | **W5 must not reopen W2–W4 extract/bank scope** except optional `music_play` Hinglish filler if extract floor requires it. No Devanagari / embedder swap. | Spec OOS; SF2 |
| SF5 | F10 | **Dual acceptance report shape unlocked.** Need filename + contents: EN floors + IN classify floors + IN extract floors + remain-regex note (vs rewriting EN bake-off Decision). | Spec L102 “hygiene/bake-off reports”; W3/W4 reports |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Add `verify_assistant_eval_in` **or** path/env on existing verify (`ASSISTANT_EVAL_PATH` / `INIT011_EVAL=in`) with IN floors; register in `verify_all`. | `verify_assistant_eval.py`; `verify_all.py` |
| V2 | F3 | Gate IN extract floors via `verify_extract_baseline_in` (extend for W5 acceptance path / numeric floor) without clobbering W1–W3 history. | `verify_extract_baseline_in.py` |
| V3 | F4 | Unit: load-smoke `assistant_eval_in` (header/size/gold intents in bank); FakeEmbedder optional; do not duplicate full MiniLM suite exact in unit. | `test_assistant_eval_suite.py` pattern |
| V4 | F8 | EN `verify_assistant_eval` must still PASS when HF on; core `make test` without HF/spaCy. | Spec L65; L13 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Reuse `load_assistant_eval` / `run_suite_classify`; new fixture + verify + docs close. Optional music filler in `fillers/text.py` if SF2 requires. | `assistant_suite.py`; `fillers/text.py` |
| G2 | F11 | Effort: author IN eval rows; lock floors; verify wiring; dual report; ground-spec tracker Done; optional music extract. | stub plan L30 |
| G3 | F6 | README/contracts still Planned for `assistant_eval_in`; update at deliver. | contracts §7; `tests/README.md` |

## Impact surface (W5)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Fixture | `tests/fixtures/assistant_eval_in.tsv` | **create** |
| Verify | `verify_assistant_eval_in.py` and/or extend `verify_assistant_eval.py`; `verify_all.py` | IN classify floors |
| Extract gate | `verify_extract_baseline_in.py` — W5 acceptance path / floor | IN extract floors |
| Report | e.g. `Dual-Acceptance-INIT-INTENTIFIER-011-W5.md` | **create** |
| Optional extract | `fillers/text.py` / `test_arg_fillers.py` if music Hinglish required | units |
| Docs | Spec S6 Met + **Done**; as-built Done; contracts live; AGENTS Active→Done/none; profile; plan tip; tests/README | — |
| **Not W5** | New NER/embedder; Devanagari; replace EN eval; flip default engine | OOS / follow-on |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Soft IN floors still fail on hard Hinglish classify | Author P0/P1 Hinglish eval rows aligned with W4 bank/cues; SF1 |
| R2 | Requiring 100% IN extract without music frame → false FAIL | SF2 — floor ≥90% **or** ship `gaana chalao` filler |
| R3 | Clobbering EN bake-off / W3 progress as “hygiene” | Separate dual-acceptance report; restore timing noise |
| R4 | Full 17-cap IN suite too costly / sparse | SF3 — P0/P1-focused recommended |
| A1 | Eval loader reusable as-is for IN path | `load_assistant_eval` path-agnostic |
| A2 | EN floors already Met in W4; remeasure once in W5 close | V4 |

## Recommended defaults (if PM silent) — for Implementation Plan W5

| Topic | Default lock |
|-------|--------------|
| Branch | `feature/indian-vernacular-011` |
| `assistant_eval_in` | Same §5f columns; **≥20** Latin-Hinglish rows; cover **all P0 + locked P1** leaves (≥1 each); not required to cover all 17 capabilities |
| IN classify floors | intent ≥**80%** / capability ≥**85%** (Spec suggestion) |
| IN extract floors | overall exact ≥**90%** on clean_in **and** asr_in; strong-rule remain **100%**; FC report-only |
| Music miss | **In scope for W5** if needed to clear extract floor: additive `gaana chalao` / track frame on `music_play` regex filler (small); else overall already ≥90% — still fix music for cleanliness (**recommended fix**) |
| Verify | Sibling `tests/verify/verify_assistant_eval_in.py` + register in `verify_all`; extend IN extract verify for W5 acceptance report path |
| Dual report | `docs/specification/reports/Dual-Acceptance-INIT-INTENTIFIER-011-W5.md` — EN floors + IN classify + IN extract + remain `regex` |
| EN regress | `assistant_eval.tsv` untouched; floors still ≥90%/≥92% |
| Close | Spec Status **Done**; as-built INIT-011 **Done**; AGENTS Active → none/Done; contracts `assistant_eval_in` **live** |
| Out of W5 | Devanagari; Indic NER; multilingual embedder; default hybrid flip; replacing EN suite |

## Recommended spec / plan edits

- Expand Implementation-Plan **Phase W5** with REQ/TASK/FILE after locks.
- Spec revision at deliver: S6 Met + Status Done.
- Contracts §7: `assistant_eval_in` Planned→live.

## PM questions

### Blocking

1. **IN classify floors:** (A) intent ≥80% / capability ≥85% (**recommended**), (B) match EN 90%/92%, (C) other?
2. **IN extract floors:** (A) overall ≥90% both suites + strong-rule 100% (**recommended**), (B) overall 100% (forces music + any future miss), (C) strong-rule only (already Met)?
3. **`assistant_eval_in` coverage:** (A) P0+P1 Hinglish ≥20 rows (**recommended**), (B) mirror EN (≥1 per capability), (C) minimal P0-only?
4. **Music `gaana chalao`:** (A) add filler frame in W5 (**recommended**), (B) leave miss if overall ≥90%, (C) drop/relabel gold rows?

### Defer

1. Whether IN suite scores route_class / args completeness in W5 or intent/cap only (recommend **intent/cap only** like current `verify_assistant_eval`).
2. Sibling verify script vs single script + env path.
3. Whether to raise EN floors after W4 (recommend **no** — Spec L65 hold).
4. Follow-on INIT if IN classify still soft-fails hard names after W5.

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W4 Met; IN eval absent; extract near-ceiling |
| F2 Spec → service map | PASS | G1 — fixture + verify + docs close |
| F3 Spec → verify map | PASS | V1–V2 — IN classify + extract gates |
| F4 Spec → unit map | PASS | V3 — load-smoke |
| F5 As-built drift | PASS | Correctly Planned for W5 |
| F6 Docs drift | PASS | G3 — update at deliver |
| F7 Overlap / wave split | FAIL | SF4 — optional music only; no scope reopen |
| F8 CI vs live | PASS | V4 — HF skip-or-pass; EN hold |
| F9 Cross-service | SKIPPED | No Cara/HTTP for dual eval |
| F10 Assumptions | FAIL | SF1–SF3, SF5 locks needed |
| F11 Effort drivers | PASS | G2 |
| F12 PM questions | PASS | Blocking Q1–Q4 |

| Start W5 implement? | **Yes** — after Implementation-Plan W5 locks Blocking Q1–Q4 (recommended defaults above if PM silent) |
| Build Indic NER / flip hybrid? | **No** |
| Replace EN `assistant_eval`? | **No** — additive IN suite |
