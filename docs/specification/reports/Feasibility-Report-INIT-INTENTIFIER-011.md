# Feasibility report — INIT-INTENTIFIER-011 W1

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-011 |
| Wave | **W1** (IN extract gold + baseline miss report — measure before fix) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-011.md`](../product/INIT-INTENTIFIER-011.md) |
| ADR | [`docs/specification/adr/ADR-010-indian-vernacular.md`](../adr/ADR-010-indian-vernacular.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7c INIT-011 gold/gazetteer (Planned) |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-011.md`](Implementation-Plan-INIT-INTENTIFIER-011.md) |
| Prior | W0 **Done** @ `1eb3b0b` (Spec + ADR-010 Accepted) |
| Repo | Intentifier |
| Date | 2026-08-03 |
| Branch | `feature/indian-vernacular-011` |

## Summary

**W1 is buildable** as a **measurement-only** slice: additive TSV fixtures + baseline report reuse existing `gold_metrics` / extract bake-off patterns; **no** gazetteer or filler changes required for S2. Main gap is operational: bake-off cannot score IN suites without a small harness/script change, and contracts currently say place gold expects **canonical** forms while gazetteer lands in **W2** — that chicken-egg must be locked before authoring gold. **0 Critical** for coding start after one blocking PM lock on gold `args_json` form. Recommend proceed with documented assumption (surface-form gold in W1).

**Findings:** 8 total (0 Critical, 3 Should fix, 2 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit layout | `tests/unit/` via `make test`; fixtures not collected | `pyproject.toml` `testpaths`; `Makefile` |
| EN clean gold | **95** rows; exact-match CI via parametrize | `tests/fixtures/args_gold.tsv`; `test_extract_matches_gold` |
| EN ASR gold | **33** rows; load+extract smoke (no exact floor) | `args_gold_asr.tsv`; `test_asr_gold_loads_and_extracts` |
| Metrics | `is_exact` / `is_false_complete` live | `src/intentifier/args/gold_metrics.py`; `test_gold_metrics.py` |
| Bake-off verify | Hardcoded EN paths; ASR n&lt;30 gate; report → INIT-010 W6 path | `verify_extract_bakeoff.py` L32–33, L37–38 |
| IN fixtures | **Absent** | no `args_gold_in.tsv` / `args_gold_asr_in.tsv` |
| Baseline report | **Absent** (named in plan) | plan → `Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` |
| Prior report template | INIT-010 W1 bake-off (Overall / place_clock / strong_rule) | `Extract-Bakeoff-INIT-INTENTIFIER-010-W1.md` |
| Place normalize | **None** for cities (platform aliases only) | no `gazetteer_in`; `fillers/text.py` `_normalize_platform` |
| EN gold place forms | Colloquial / surface (`Bangalore`, `Mysore`) | `args_gold.tsv` distance row etc. |
| As-built | INIT-011 **Planned**; verify matrix no/no | `implementation-status.md` L53, L95 |
| Active INIT | INIT-011 Accepted W0; W1–W5 Planned | `AGENTS.md` |
| Tip | `1eb3b0b` | `git` |

## Traceability matrix (W1 / S2)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S2 / W1 | `args_gold_in.tsv` (~20) | fixture absent | planned load-smoke | — | **gap** |
| S2 / W1 | `args_gold_asr_in.tsv` (~12) | fixture absent | planned load-smoke | — | **gap** |
| S2 / W1 | Baseline miss report (exact / completeness / FC) | `gold_metrics` + bake-off pattern exist; IN path not wired | n/a | harness change or sibling script | **partial** |
| S2 / W1 | EN clean gold still green | `test_extract_matches_gold` | exists | leave EN bake-off alone | **exists** |
| S2 / W1 | Units load IN fixtures | no IN loader yet | add mirror of ASR smoke | — | **gap** |
| Contracts §7 | Place gold expects **canonical** after normalize | gazetteer Planned W2; no normalize live | — | — | **drift / chicken-egg** |
| Plan W1 | Contracts Planned→live after fixtures land | §7 still Planned | — | — | **planned** (W1 Done flip) |
| S3–S6 | Gazetteer / frames / bank / dual eval | OOS W1 | — | — | **defer** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Canonical chicken-egg:** contracts §7 say IN place `args_json` expects canonical alias forms; gazetteer/normalize is W2. Authoring W1 gold as canonical will make baseline exact look artificially bad vs current regex surface spans. | Spec L58–59; contracts §7 INIT-011 table; plan L37 “Place gold \| Canonical”; no `gazetteer_in` in `src/` |
| SF2 | F3 | **Bake-off cannot score IN without change:** `CLEAN_GOLD_PATH` / `ASR_GOLD_PATH` hardcoded; ASR gate `len < 30` would reject ~12-row IN ASR if swapped; report path still INIT-010 W6. Need optional IN suites **or** thin sibling verifier writing `Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md`. | `verify_extract_bakeoff.py` L32–38; plan L55 |
| SF3 | F4 | **Do not wire IN into `test_extract_matches_gold` in W1** — that parametrize requires exact green; Hinglish will fail until W2/W3. W1 unit bar = load-smoke (+ optional metrics helpers), mirror `test_asr_gold_loads_and_extracts`. | `test_extract_args.py` L49–66 vs L ASR smoke |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Confirm IN fixtures stay additive paths; EN `GOLD_PATH` / bake-off unchanged. | plan Gate L57; Spec L139 |
| V2 | F8 | Baseline is report-only (like INIT-010 W1); regex-only engine sufficient; `VERIFY_SPACY=0` irrelevant for W1 baseline. | Spec S2; `Extract-Bakeoff-INIT-INTENTIFIER-010-W1.md` “measurement only” |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | W1 is fixtures/docs/report — **no** `src/` extract change required for S2. | Spec W1 L111; plan W1 table |
| G2 | F11 | Effort drivers: author ~20+~12 Hinglish rows (P0/P1 themes), small unit smoke, baseline report writer, contracts status flip, tests/README + as-built W1 Done. | plan L49–57 |
| G3 | F9 | No cross-service / Cara contract change in W1. | Spec OOS; FakeToolPort Done |

## Impact surface (W1)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Fixtures | `tests/fixtures/args_gold_in.tsv`, `args_gold_asr_in.tsv` | load-smoke unit |
| Metrics reuse | `intentifier.args.gold_metrics` (unchanged) | existing `test_gold_metrics` |
| Baseline harness | extend `verify_extract_bakeoff.py` **or** new `tests/verify/verify_extract_baseline_in.py` | live skip-or-pass |
| Report | `docs/specification/reports/Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` | authored by harness |
| Docs | contracts §7 Planned→live; as-built; tests/README; Spec S2 Met; plan tip | W1 Done |
| **Not W1** | `gazetteer_in`, fillers, strong rules, `intents.yaml`, cues | W2–W4 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Canonical gold in W1 vs no normalize → misleading baseline | **Lock W1 gold = current extract surface / utterance span**; document canonical as W2+ expectation; amend contracts §7 wording |
| R2 | Extending bake-off regresses EN INIT-010 W6 path | Prefer sibling verifier **or** optional suite flags; never replace EN paths |
| R3 | Authoring Hinglish gold without extract fix → near-zero exact | Expected; report is baseline miss rate, not CI floor |
| A1 | ~20 / ~12 row counts are enough for S2 | Plan lock; expand later if P0 themes thin |
| A2 | P0/P1 intent_ids in gold are given (extract gold does not re-test classify) | Same as §7c; classify IN suite is W5 |

## Recommended spec / plan edits (no silent fixes)

1. **Contracts §7 INIT-011 row:** change W1 place gold note from “expect canonical after normalize” to “W1 gold uses **surface / current-regex** forms for baseline; canonical forms become normative when gazetteer lands (W2).”
2. **Implementation Plan W1:** lock harness choice — **(B) sibling verifier** recommended to avoid touching INIT-010 W6 bake-off report path; engines = **regex only**.
3. **Implementation Plan W1 unit gate:** explicit “load-smoke only; no exact-match CI on IN until W2+.”
4. Point plan frontmatter `feasibility_report` at this file.

## PM questions

### Blocking

1. **W1 gold `args_json` form:** For place/contact values before gazetteer exists, should gold record (A) **surface / today’s regex span** (recommended for honest baseline), (B) **canonical** forms with mismatches labeled “known W2 gap” in the report, or (C) delay canonical language in contracts until W2?

### Defer

1. Bake-off integration shape: sibling `verify_extract_baseline_in` vs flags on existing bake-off — pick at `/pre-implement` W1 (recommend sibling).
2. Exact row counts (~20 / ~12) vs minimum theme coverage — expand only if P0 themes under-covered.
3. Whether W1 baseline includes `hybrid`/`spacy` legs (recommend **regex-only**; hybrid India policy is W2+).

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | EN gold/metrics live; IN absent; as-built Planned |
| F2 Spec → service map | PASS | W1 = fixtures/report/docs; no extract code required |
| F3 Spec → verify map | FAIL | SF2 — harness cannot score IN without change |
| F4 Spec → unit map | PASS | SF3 guidance — smoke only, not exact parametrize |
| F5 As-built drift | PASS | Correctly Planned for pre-W1 |
| F6 Docs drift | PASS | Contracts/plan/AGENTS aligned on Planned W1; SF1 wording fix needed |
| F7 Overlap risk | PASS | V1 — keep EN suites separate |
| F8 CI vs live boundary | PASS | V2 — report-only baseline; units load smoke |
| F9 Cross-service touch | SKIPPED | N/A for W1 (no Cara/HTTP change) |
| F10 Assumptions | FAIL | SF1 — canonical vs W2 gazetteer |
| F11 Effort drivers | PASS | G2 — low complexity measurement wave |
| F12 PM questions | PASS | 1 Blocking + 3 Defer |

## Merge / proceed recommendation

| Question | Answer |
|----------|--------|
| Spec W0 mergeable? | Yes (already Accepted @ `1eb3b0b`) |
| Start W1 implement? | **Yes** — Blocking Q1 locked **(A) surface-form** in Implementation Plan W1 (2026-08-03) |
| W1 blocks on new models? | No |
