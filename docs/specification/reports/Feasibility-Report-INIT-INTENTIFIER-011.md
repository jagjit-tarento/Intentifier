# Feasibility report — INIT-INTENTIFIER-011 W2

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-011 |
| Wave | **W2** (gazetteer + place/contact/clock Hinglish frames on regex path) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-011.md`](../product/INIT-INTENTIFIER-011.md) |
| ADR | [`docs/specification/adr/ADR-010-indian-vernacular.md`](../adr/ADR-010-indian-vernacular.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 IN gold live; gazetteer Planned W2 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-011.md`](Implementation-Plan-INIT-INTENTIFIER-011.md) |
| Prior | W1 **Done** @ `59e9998` (tip record `ae35f57`); baseline clean_in exact **36.4%** / asr_in **14.3%** |
| Repo | Intentifier |
| Date | 2026-08-03 |
| Branch | `feature/indian-vernacular-011` |

## Summary

**W2 is buildable** on the existing regex filler + `_finalize_filled` stack: add tiny `gazetteer_in` (copy platform-alias pattern), hook normalize after fill, extend place/contact/clock Hinglish frames, flip IN gold to canonical where normalize applies. **Do not** change `rules_*` (W3). Expect **partial** IN exact lift — P0 strong-rule Hinglish (`le chalo`, `se…kitna door`, `yaad dilana`) mostly waits for W3. **0 Critical** for coding after locking alias table + kinship/clock scope. Recommend proceed with documented defaults below if PM silent.

**Findings:** 10 total (0 Critical, 4 Should fix, 3 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W1 deliver `59e9998` | `git` |
| IN baseline | clean_in exact **36.4%** (n=22); asr_in **14.3%** (n=14); FC 0% | `Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` |
| Gold form | Surface desired fills (`bangalore`, `Neha ji`, …) | `args_gold_in.tsv`; contracts §7 |
| Gazetteer | **Absent** | no `gazetteer_in` / `place_aliases*` |
| Alias pattern | Platform aliases live | `fillers/text.py` `_PLATFORM_ALIASES` / `_normalize_platform` |
| Post-fill hook | Enum validators in `_finalize_filled` | `extract.py` `_finalize_filled`; `validate.py` |
| Place/contact/clock | EN frames only | `fillers/place.py`, `text.py`, `clock.py` |
| Strong rules | EN frames; W3 scope | `rules_navigate.py`, `rules_distance.py`, `rules_reminder.py` |
| Default engine | `regex` | `config.py` `DEFAULT_EXTRACT_ENGINE` |
| As-built | INIT-011 In progress; W2 Planned | `implementation-status.md` |
| Plan | active_wave W2; W2 still stub | Implementation-Plan L16, L150 |

## Traceability matrix (W2 / S3)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S3 / W2 | Tiny IN gazetteer + honorific strip | absent | planned | — | **gap** |
| S3 / W2 | Place/contact/clock Hinglish frames on regex | EN-only fillers | extend `test_arg_fillers` | — | **gap** |
| S3 / W2 | Canonical normalize on regex path | no place/contact normalize | gazetteer units | — | **gap** |
| Spec L85 | post-clean gazetteer after extract | `_finalize_filled` is right hook | — | — | **partial** (hook exists; no gazetteer) |
| Spec L112 vs L113 | W2 fillers; W3 strong rules | `_RULES` map in `extract.py` | — | — | **exists** (wave split clear) |
| S3 | Units green; EN gold hold | `test_extract_matches_gold` | must stay green | baseline re-run | **exists** |
| Contracts | Gazetteer Planned→live | §7 row Planned W2 | — | — | **planned** |
| S4–S6 | Strong rules / bank / dual eval | OOS W2 | — | — | **defer** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Canonical alias table unlocked.** Spec cites Bangalore↔Bengaluru, Bombay↔Mumbai; IN gold has `bangalore`/`Bangalore`/`mumbai`/`mysore`/`chennai` + localities. Need locked alias→canonical list + case policy before flipping gold. | Spec L58–59; contracts L421; `args_gold_in.tsv` |
| SF2 | F10 | **Kinship soft-conflict.** Problem table mentions `papa`/`bhai`; locked contact normalize is honorifics only (`ji`/`sir`/`madam`). Decide W2 strip/map vs defer. | Spec L25 vs L59 |
| SF3 | F10 | **Clock lexicon vs W3.** Reminder Hinglish (`kal subah…yaad dilana`) is strong-rule `set_reminder` → W3. W2 clock filler scope unclear (weather-adjacent only vs full `kal`/`aaj`/`baje`). | Spec L112–113; `clock.py`; `rules_reminder.py` |
| SF4 | F7 | **W2 success bar must not require P0 strong-rule exact.** S3 = gazetteer + filler frames + units; `le chalo` / `se…kitna door` / `yaad dilana` remain miss until W3. Document in plan. | Spec S3 vs S4; baseline strong-rule 30% / 0% |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Re-run `verify_extract_baseline_in` after W2 for delta; keep EN bake-off untouched; optional new W2 report path or append Decision note (do not overwrite W1 baseline history — prefer `Extract-Progress-IN-…-W2.md` or leave W1 + note delta in Spec revision). | `verify_extract_baseline_in.py`; W1 report |
| V2 | F8 | Gazetteer must work without spaCy; default remains `regex`. | Spec L61; ADR-010 |
| V3 | F4 | Do not wire all IN rows into `test_extract_matches_gold`. Optional: exact asserts only for W2-covered filler rows; keep load-smoke for rest. | `test_args_gold_in.py`; SF3 W1 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Copy `_PLATFORM_ALIASES` pattern; hook normalize in `_finalize_filled` so strong-rule **and** filler paths get aliases/honorifics even before W3 frames. | `text.py`; `extract.py` |
| G2 | F11 | Effort: gazetteer module/TSV, filler frames, gold flip, units, contracts→live, Spec S3 Met, as-built, expand Implementation-Plan W2, re-baseline. | plan stub L150 |
| G3 | F9 | No Cara/HTTP/ask-copy; phones opaque. | Spec L59; OOS |

## Impact surface (W2)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Gazetteer | `src/intentifier/args/gazetteer_in.py` and/or `data/place_aliases_in.tsv` | new `test_gazetteer_in.py` |
| Hook | `src/intentifier/args/extract.py` `_finalize_filled` | units via extract |
| Fillers | `fillers/place.py`, `text.py`, `clock.py` | `test_arg_fillers.py` |
| IN gold | `args_gold_in.tsv`, `args_gold_asr_in.tsv` — flip canonical where normalize applies | smoke + optional exact subset |
| Verify | re-run baseline_in; prefer progress report not clobber W1 | `verify_extract_baseline_in` |
| Docs | contracts gazetteer live; Spec S3; as-built; tests/README; plan W2 tip | — |
| **Not W2** | `rules_*`, `intents.yaml`, `cues.py`, default engine flip | W3–W4 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Greedy `se`/`mein`/`ko` frames → false-complete | Anchored patterns (`ko call`, `ke paas`, `se`…`kitna door`); watch FC in baseline re-run |
| R2 | Expecting P0 strong-rule exact in W2 → false FAIL | SF4 — filler/normalize delta only |
| R3 | Honorific strip eats name syllables | Trailing `\bji\b` / `\bsir\b` / `\bmadam\b` only |
| A1 | Cap ≤300 place alias rows | Spec L68 |
| A2 | Hybrid stays regex-first; gazetteer on finalize before any spaCy value matters | ADR-010 L24 |

## Recommended defaults (if PM silent)

| Topic | Default lock for Implementation Plan W2 |
|-------|----------------------------------------|
| Canonical cities | `bangalore`/`bengaluru`→`Bengaluru`; `bombay`/`mumbai`→`Mumbai`; `madras`/`chennai`→`Chennai`; `mysore`/`mysuru`→`Mysuru`; `calcutta`/`kolkata`→`Kolkata`; `gurgaon`/`gurugram`→`Gurugram`; case-insensitive match; localities identity (title-case optional, no rewrite) |
| Kinship | **Defer** strip/map to later wave; W2 = honorifics only |
| Clock W2 | Small filler lexicon: `kal`→tomorrow, `aaj`→today, `subah`/`shaam`/`raat`, optional `N baje`; reminder strong-rule phrases still W3 |
| W2 Done bar | Units green; EN gold exact hold; IN baseline exact **improves** vs W1 on overall (no hard floor); strong-rule miss OK |
| Progress report | Write `Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md` (keep W1 baseline file) |

## Recommended spec / plan edits

1. Expand Implementation-Plan **Phase W2** with REQ/TASK/FILE (currently stub).
2. Contracts §7: gazetteer Planned→live after deliver; document alias table location.
3. Spec revision when S3 Met; note W3 still owns strong-rule frames.

## PM questions

### Blocking

1. **Canonical alias table:** Accept recommended city defaults above, or supply an explicit list (and locality policy)?
2. **Kinship in W2:** (A) defer (recommended), (B) strip only, (C) map to English kinship tokens?
3. **Clock in W2:** (A) small filler lexicon only (recommended), (B) full reminder-phrase parsing in fillers (overlaps W3)?

### Defer

1. Hard IN exact floor for W2 vs report-only improvement (recommend report-only + units).
2. Whether to exact-assert a subset of IN gold in CI in W2 or keep smoke-only until W3.
3. Progress report filename vs overwriting baseline (recommend separate W2 progress file).

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W1 metrics + no gazetteer yet |
| F2 Spec → service map | PASS | Clear filler + `_finalize_filled` hooks |
| F3 Spec → verify map | PASS | V1 — re-run baseline_in; keep EN bake-off |
| F4 Spec → unit map | PASS | V3 — extend fillers + new gazetteer tests |
| F5 As-built drift | PASS | Correctly Planned for W2 |
| F6 Docs drift | PASS | Plan W2 stub needs expansion (not a merge block) |
| F7 Overlap / wave split | FAIL | SF4 — document W2 vs W3 Done bar |
| F8 CI vs live | PASS | V2 — regex path; no spaCy required |
| F9 Cross-service | SKIPPED | N/A |
| F10 Assumptions | FAIL | SF1–SF3 — alias / kinship / clock locks |
| F11 Effort drivers | PASS | G2 |
| F12 PM questions | PASS | 3 Blocking + 3 Defer |

## Merge / proceed recommendation

| Question | Answer |
|----------|--------|
| Start W2 implement? | **Yes** — Blocking Q1–Q3 locked to recommended defaults in Implementation Plan W2 (2026-08-03) |
| Touch `rules_*` in W2? | **No** (W3) |
| Expect clean_in exact → ~100%? | **No** — partial lift; strong-rule Hinglish waits for W3 |
