# Feasibility report — INIT-INTENTIFIER-012 W1

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-012 |
| Wave | **W1** (open-place India gold/eval + baseline miss report — measure before fix) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-012.md`](../product/INIT-INTENTIFIER-012.md) |
| ADR | [`docs/specification/adr/ADR-011-india-production-nlu.md`](../adr/ADR-011-india-production-nlu.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 INIT-012 open-place rows **Planned** W1 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-012.md`](Implementation-Plan-INIT-INTENTIFIER-012.md) — active_wave **W1** |
| Prior | INIT-011 **Done** @ `c4245d9`; W0 Spec @ `7b687c0`; dual IN suites live; tiny `gazetteer_in`; remain MiniLM + `regex` |
| Repo | Intentifier |
| Date | 2026-08-04 |
| Branch | `feature/india-production-nlu-012` |

## Summary

**W1 is buildable** as measure-only by cloning the INIT-011 W1 pattern: additive open-place extract + classify fixtures, load-smoke units, **sibling** verify scripts (do not extend INIT-011 verifiers), and `Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md`. Harness reuse is strong (`gold_metrics`, `assistant_suite`, regex extract). **0 Critical** after locking expected intent for `where is <locality>?`, fixture filenames/sizes, and whether ASR twin + dual HF classify baseline are in W1 Done. Recommend proceed with documented defaults if PM silent.

**Findings:** 14 total (0 Critical, 5 Should fix, 5 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W0 Spec `7b687c0` on `feature/india-production-nlu-012` | `git log` |
| Unit layout | `tests/unit/` only (`testpaths`); pytest 8 | `pyproject.toml` `[tool.pytest.ini_options]` |
| EN extract gold | `args_gold.tsv` n≈95; exact parametrize | `test_extract_args.py` |
| IN extract gold | `args_gold_in.tsv` n=22; ASR n=14; **load-smoke only** | `test_args_gold_in.py` |
| Open-place gold | **Absent** | no `args_gold_open_place*.tsv` |
| EN / IN eval | `assistant_eval.tsv` n=57; `assistant_eval_in.tsv` n=25 | fixtures + units |
| Open-place eval | **Absent** | no `assistant_eval_open_place.tsv` |
| Extract baseline verify | `verify_extract_baseline_in.py` hardcoded IN paths; `INIT011_IN_REPORT`; default W5 floors | L22–23, L160–169 |
| Classify verify | `verify_assistant_eval` / `_in` hardcoded fixtures; IN rewrite Dual-Acceptance-011 | `verify_assistant_eval_in.py` |
| Aggregator | `verify_all.REGISTERED` has EN+IN eval + IN extract; **no** open-place | `tests/verify/verify_all.py` |
| Metrics | `is_exact` / `is_false_complete` | `src/intentifier/args/gold_metrics.py` |
| Eval loader | path-parameterized | `intentifier.eval.assistant_suite.load_assistant_eval` |
| Gazetteer | tiny city aliases; **no** `PlaceResolvePort` | `gazetteer_in.py`; ports = Tool/Llm only |
| `where is` gold | **Zero** rows in all `args_gold*` / `assistant_eval*` | fixture grep |
| Bank places | `places_search_text` 10 / `places_search_type` 13 / `navigate_direct` 16 examples; hospital/parking “where” but no Gandhi-Nagar open locality | `data/intents.yaml` |
| Cues | No places / where-is cues | `src/intentifier/cues.py` |
| As-built | INIT-012 / open-place baseline **Planned** | `implementation-status.md` |
| AGENTS | Active INIT-012 Accepted W0; W1–W5 Planned | `AGENTS.md` |
| CI | Local `make check`/`test`; HF skip-or-pass; no GHA | `tests/README.md` |

## Traceability matrix (W1 / S2)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S2 / W1 | Open-place India extract gold | absent; contracts Planned | load-smoke planned | sibling extract baseline | **gap** |
| S2 / W1 | Open-place classify/eval rows | absent; contracts Planned | load-smoke planned | sibling classify measure | **gap** |
| S2 / W1 | Baseline miss report (Gandhi-Nagar-class) | plan names `Open-Place-Baseline-…-W1.md` | — | new writer | **gap** |
| S2 / W1 | EN + INIT-011 IN suites still green | fixtures + verifies live | untouched | regress hold | **exists** (regress) |
| Plan W1 lock | Surface-form gold; no PlaceResolve | INIT-011 W1 pattern; PlaceResolve W2 | — | measure-only | **planned** |
| Plan W1 lock | Sibling verify; no INIT-011 clobber | IN verifiers hardcoded + W5 floors | — | new scripts | **partial** (pattern exists) |
| Spec L66 | Open-place floors lock **after** W1 | — | — | report-only W1 | **defer** |
| OOS | PlaceResolve / encoder / LLM repair | W2–W5 | — | — | **defer** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Expected intent for `where is <locality>?` unlocked.** Demo failed as `navigate_with_stops`; schemas offer `places_search_text` (`query`) vs `navigate_direct` (`destination`). Gold labels must lock before authoring fixtures. | Spec L23; `arg_schemas.yaml` `places_search_text` / `navigate_direct` / `navigate_with_stops`; probe narrative |
| SF2 | F10 | **Open-place fixture filenames + sizes unlocked.** Contracts say “fixture(s)” without paths; plan says “sizes locked in feasibility.” | Contracts §7 INIT-012; Plan TASK-W1-02 |
| SF3 | F3 | **Must not extend `verify_extract_baseline_in` / `verify_assistant_eval_in`.** Hardcoded paths, INIT-011 report names, Dual-Acceptance rewrite, default W5 floors fight measure-only open-place baseline. | `verify_extract_baseline_in.py`; `verify_assistant_eval_in.py`; Plan L56–57; RISK-05 |
| SF4 | F10 | **W1 Done bar for HF classify baseline unlocked.** Extract baseline needs no HF; classify miss classes vs MiniLM need one HF run to commit report. Confirm SKIP-when-`VERIFY_HF=0` still OK for CI Done. | Spec S2; Plan L49–51; `verify_assistant_eval*.py` HF skip |
| SF5 | F10 | **ASR open-place twin optional vs required.** INIT-011 W1 shipped clean+ASR; contracts say “fixture(s)” only. | INIT-011 W1 report; Contracts §7 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Add sibling `verify_extract_baseline_open_place.py` (or equiv.) writing measurement report only (no W5 floors). | Clone `_load_gold` / `_slice_metrics` from `verify_extract_baseline_in.py` |
| V2 | F3 | Add sibling classify measure (path → `assistant_eval_open_place.tsv`) **or** one combined baseline writer; register in `verify_all`. | `assistant_suite.run_suite_classify`; `verify_all.py` |
| V3 | F4 | Units: load-smoke only (`test_args_gold_open_place.py`, `test_assistant_eval_open_place.py`); no exact/MiniLM floors in unit. | `test_args_gold_in.py`; `test_assistant_eval_in.py` |
| V4 | F8 | `make test` without HF/spaCy/cloud; EN + INIT-011 IN verifies remain skip-or-pass regress. | Spec L13; Testing table L139–145 |
| V5 | F2 | Extract baseline calls `extract_args(intent_id, utterance)` with **gold intent** — classify errors are a separate suite; do not conflate in extract exact %. | `verify_extract_baseline_in.measure_in_extract` pattern |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F1 | No open-place fixtures/scripts/report yet (expected pre-W1 implement). | fixture / verify glob |
| G2 | F2 | `PlaceResolvePort` absent — correct for W1 measure-only. | Spec W2; `src/` ports |
| G3 | F4 | No places/where-is cues — W3 scope; W1 only measures cascade. | `cues.py`; Spec W3 |
| G4 | F11 | Authoring cost: open localities + ambiguity rows + intentional nav confusable negatives. | Spec problem table; bank gaps |

## Impact surface (W1 only)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Fixtures | `tests/fixtures/args_gold_open_place.tsv`; `tests/fixtures/assistant_eval_open_place.tsv` (± optional ASR) | new |
| Units | `tests/unit/test_args_gold_open_place.py`; `tests/unit/test_assistant_eval_open_place.py` | load-smoke |
| Verify | `tests/verify/verify_extract_baseline_open_place.py`; classify sibling or combined; `verify_all.py` | measure + SKIP HF |
| Report | `docs/specification/reports/Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` | new |
| Docs | contracts Planned→live; as-built W1; `tests/README.md`; plan tip | no `src/` product code |
| **Do not touch** | `args_gold_in*`; `assistant_eval_in.tsv`; INIT-011 baseline/progress/dual reports; extract/gazetteer/cues (except harness) | regress |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Surface-form gold will show low extract exact (like INIT-011 W1 36%) | Expected; report miss classes; no promote gate |
| A2 | Wrong gold intent for where-is poisons W2–W3 | **Blocking Q1** |
| A3 | Extending INIT-011 verify clobbers Done reports | Sibling only (SF3) |
| A4 | Classify baseline skipped forever if HF never run | Document one HF run for committed report; CI SKIP OK |
| A5 | Ambiguity rows need multi-city same name | Author ≥2 “Gandhi Nagar”-class localities; resolve accuracy waits W2 |

## Recommended defaults (if PM silent)

| Topic | Default |
|-------|---------|
| `where is <locality>?` expected intent | **`places_search_text`** with `query` = locality surface span (e.g. `Gandhi Nagar`); treat `navigate_*` as confusable negatives in classify suite |
| Extract fixture | `tests/fixtures/args_gold_open_place.tsv` — §7c columns; **≥16** rows; surface-form; mix EN + Latin-Hinglish; include empty/miss rows reflecting today’s regex |
| ASR twin | **Optional** W1 (`args_gold_open_place_asr.tsv` ≥10) — defer if schedule tight |
| Classify fixture | `tests/fixtures/assistant_eval_open_place.tsv` — §5f columns; **≥15** rows; ≥1 each `places_search_text`, `places_search_type`, plus nav confusable (`navigate_direct` / `navigate_with_stops`) |
| Report | Single `Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` with extract + classify sections |
| Verify | Sibling scripts; register in `verify_all`; no INIT-011 floors on open-place |
| HF | Required once to fill classify section of report; `VERIFY_HF=0` → SKIP; unit CI no HF |
| Code | **No** PlaceResolve / bank / cue / encoder changes in W1 |

## Recommended spec / plan edits

- Lock filename/size/intent defaults above into Implementation Plan W1 (after PM or silent-default).
- Contracts §7: name concrete fixture paths when W1 lands (Planned→live).
- Spec S2: clarify that open-place **floors** remain unlocked until post-baseline plan amend (measurement only).

## PM questions

### Blocking

1. For gold label `where is Gandhi Nagar?` (and peers), expected intent = **(A)** `places_search_text` + `query` (**recommended**), **(B)** `navigate_direct` + `destination`, or **(C)** mix by utterance family (document mapping)?
2. W1 fixture bar = **(A)** extract ≥16 + classify ≥15 as recommended, **(B)** mirror INIT-011 (≥20 extract + ≥20 classify), or **(C)** other sizes?
3. W1 Done requires committed classify MiniLM miss rates (**HF once**) = **(A)** yes (**recommended**), or **(B)** extract-only report OK and classify deferred?

### Defer

1. ASR open-place twin in W1 vs W2+?
2. Numeric open-place acceptance floors (post-W1 baseline, per Spec L66)?
3. Single combined baseline verify vs two siblings (implementation detail)?
4. City/GPS bias env shape for PlaceResolve (W2)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Layout, pytest unit-only, verify inventory, as-built Planned documented |
| F2 Spec → service map | PASS | W1 measure-only; extract/classify/eval modules exist; PlaceResolve N/A until W2 |
| F3 Spec → verify map | FAIL | Open-place verify/report absent; INIT-011 scripts unsafe to reuse as-is (SF3, V1–V2) |
| F4 Spec → unit map | FAIL | Open-place load-smoke units absent (V3, G1) |
| F5 As-built drift | PASS | Spec W1 Planned matches as-built Planned rows |
| F6 Docs drift | PASS | AGENTS Active INIT-012; tests/README lists INIT-012 Accepted; contracts Planned |
| F7 Overlap risk | PASS | Plan forbids dual-gating same fixtures in unit exact + verify floors; load-smoke only |
| F8 CI vs live boundary | PASS | Unit no HF; classify baseline skip-or-pass; no cloud required (SF4) |
| F9 Cross-service touch | PASS | No HTTP/Cara required; Fake ports later waves |
| F10 Assumptions | FAIL | Intent label, sizes, HF Done bar, ASR twin unlocked (SF1–SF2, SF4–SF5) |
| F11 Effort drivers | PASS | Authoring open-place rows + sibling harness clone; no src product change |
| F12 PM questions | PASS | Blocking Q1–Q3 cover unlocked assumptions |

## Verdict

| Question | Answer |
|----------|--------|
| Buildable in-repo today? | **Yes** (measure-only) |
| Merge / implement W1? | **Yes** after Blocking Q1–Q3 or silent defaults above |
| Touch `src/` product code in W1? | **No** (harness/fixtures/docs only) |
| PlaceResolve / encoder / LLM in W1? | **No** — W2–W5 |
