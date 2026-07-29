# Feasibility report — INIT-INTENTIFIER-008 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-008 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-008.md](../product/INIT-INTENTIFIER-008.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-008-w2-bank-hygiene` @ `0ed8ddd` |
| Review scope | **W3 only** — type-based extract platform; majority arg-intents non-default; family gold; S4. Forward W4–W6 flagged only — **not** implement |
| Canon | INIT W3 L154; S4 L182; Goals L60; ADR-007 §4; unit/verify L166; contracts §7 |
| Prior | W0–W2 Done; suite classify 100%/100%; bake-off keep MiniLM; extract still **3** strong `_RULES` |

## Summary

**W3 is buildable** on the existing `intentifier.args` package (`extract_args`, full-bank `data/arg_schemas.yaml`, `args_gold.tsv`, strength constants). **0 Critical** for cutting an Implementation-Plan. Main gaps: **no type-filler platform yet** (`default_fill` returns `{}`); only **3/37** arg-bearing intents leave the weak path on first bank example; **S4 floor unlocked**; **“majority non-default”** and **family gold** undefined; Implementation-Plan W3 still a stub. Largest effort driver in INIT-008 after bank hygiene — expect shared fillers by `type` (`place`, `number`, `clock_or_datetime`, `text`, `enum`, `duration`) + thin intent glue, expanded gold, and suite `args_json` fill for arg-bearing rows.

**Findings:** 12 total (0 Critical, 4 Should fix, 2 Verify, 6 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **232** collected | `pytest --collect-only` @ `0ed8ddd` |
| Extract API | Live: `extract_args` → `ArgsResult` + `rule_strength` | `src/intentifier/args/extract.py` |
| Strong rules | **3**: `navigate_direct`, `distance`, `set_reminder` | `_RULES` L19–23 |
| Default path | `default_fill` → always `{}` → `STRENGTH_DEFAULT_WEAK` (0.3) | `default_extract.py` L8–13 |
| Arg schemas | Full bank parity with intents | `data/arg_schemas.yaml`; INIT-007 W1 |
| Arg-bearing intents | **~37** with args; **~26** zero-arg | schema load snapshot |
| First-example strength | zero **26**; default_weak **34**; stronger **3** (the `_RULES` set) | probe script @ tip |
| Arg types in schemas | `place`, `text`, `enum`, `clock_or_datetime`, `duration`, `number` | contracts §7; schema types |
| Gold | **75** rows / **18** intents (60 strong + sparse zero/weak) | `tests/fixtures/args_gold.tsv` |
| Suite §5f args | `args_json` mostly `{}` / `-`; **not scored** yet | `assistant_eval.tsv`; contracts §5f L265 |
| As-built | Type-based extract platform **Planned** W3 | `implementation-status.md` L43 |
| Implementation-Plan W3 | Stub only | Plan L160–166 area |
| Verify for extract | Units only (no HF) — Spec L166 | `test_extract_args.py` |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| W3 L154 | Extract platform; majority arg-intents non-default; gold by family | `_RULES`×3; `default_fill` empty | gold units exist | — (no HF) | **gap** |
| Goals L60 / ADR-007 §4 | Type-based fillers first; LLM only on `route=llm` | No type dispatcher; LLM fill still Fake/W5 | — | — | **gap** |
| S4 L182 | Completeness / family gold ≥ floor | Floor **unset**; suite args unscored | partial gold | — | **gap** (assumption) |
| L166 | Extract platform / gold: unit yes, verify — | `test_extract_args.py` | yes | n/a | **aligned** (policy) |
| Contracts §7 | Arg types + `ArgsResult.rule_strength` | Live | yes | — | **aligned** |
| §5f args cols | Scored from W3 | Suite columns present; empty gold | — | — | **partial** |
| W4 boost | Needs strong-complete extract | W3 enables; boost not in W3 | — | — | forward |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None — platform hooks and schemas already exist | `extract_args` + full `arg_schemas.yaml` |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F12 | **Lock S4 floors.** Spec still “≥ floor for arg-bearing intents” with no number (e.g. % complete on family gold, or % of arg-bearing intents with `rule_strength ≥ 0.5` on gold). | INIT S4 L182; baseline rule L188 |
| SF2 | F4 / F11 | **Cut detailed Implementation-Plan W3** (type filler modules, dispatcher, per-family gold expansion, suite `args_json` policy, Done metrics). | Plan stub only |
| SF3 | F2 / F10 | **Define “majority arg-intents non-default.”** Today 3/37 stronger on first example. Propose: among intents with ≥1 non-omit arg, ≥ **50%+1** return `rule_strength > STRENGTH_DEFAULT_WEAK` on their family gold (or on ≥1 representative utterance). Clarify zero-arg excluded. | W3 L154; probe 3/37 |
| SF4 | F10 | **Family gold scope:** Which families are in W3 Done — (A) all arg-bearing intents ≥N gold rows, (B) priority families only (`place`/`number`/`clock`/`navigate`/`distance`/`reminder`/`volume`/`places_search_*`), (C) expand `args_gold.tsv` + fill `assistant_eval` args for arg-bearing suite rows? | Goals L41 extract; §5f; 75 gold rows |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | W3 verify focus “—” — **Done bar remains** `VERIFY_HF=0 make check && make test && verify_all`. No new live HF required. | INIT L154, L166 |
| V2 | F7 | Overlap OK: extract gold in unit only; do not re-assert classify cosine. | INIT L171 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F11 | Demo-critical still weak: `places_search_text`, `set_volume`, most climate/comms — empty args → incomplete → never `direct` | `_RULES` miss; `default_fill` |
| G2 | F11 | Type filler design: share `place` / `number` / `clock_or_datetime` across intents vs proliferating `_RULES` modules — ADR-007 prefers shared types | ADR-007 §4; schema types |
| G3 | F2 | Existing strong rules (`distance`, `navigate`, `reminder`) should **call into** shared fillers rather than duplicate regex forever | `rules_*.py` |
| G4 | F6 | Trackers say W0–W2 Done / W3 Planned — no drift | as-built L43; AGENTS |
| G5 | F9 | No cross-service; contracts §7 live; no new Cara HTTP | §7 |
| G6 | F11 | XOR constraints (`set_reminder` time/delay) already in schema — type platform must honor `_apply_schema_constraints` | `extract.py` L76+ |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Type fillers | `src/intentifier/args/fillers_*.py` (new) or `default_extract.py` rewrite | unit |
| Dispatcher | `extract.py` — type-based path before/instead of empty default | `test_extract_args.py` |
| Intent glue | Thin wrappers or schema-driven fill by arg name/type | gold rows |
| Gold | `tests/fixtures/args_gold.tsv` expand by family | parametrize |
| Suite (optional same PR) | `assistant_eval.tsv` `args_json` / `missing_required` for arg-bearing rows + metrics helper | `test_assistant_eval_*` |
| Docs | Spec S4; as-built L43; tests README | same PR |
| Out of W3 | `route/` boost/abstain; real LlmPort; bank rewrites | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Brittle regex overfit to gold | Prefer typed patterns; gold near-misses; don’t claim 100% complete |
| R2 | “Majority” gamed by tiny fillers that set strength without useful args | Floor on **completeness** (missing_required empty when utterance contains slots) not strength alone |
| R3 | Scope = all 37 arg-bearing in one PR too large | SF4 priority families first; rest weak OK if majority Met |
| A1 | Default S4 if unanswered: ≥**60%** of arg-bearing intents non-default on family gold **and** existing 60 strong gold rows stay green | Lock in plan |
| A2 | Default family scope: priority arg families + places/volume/climate/comms; suite args fill for rows with clear slots | SF4-B+C hybrid |

## Recommended spec edits

- Lock S4 numeric floors (completeness % and/or non-default %).
- Define majority denominator (arg-bearing only; exclude zero-arg).
- State whether `assistant_eval` args columns become scored in W3 or only `args_gold.tsv`.
- Note type-filler platform supersedes empty `default_fill` while keeping strength bands.

## PM questions

### Blocking

1. **S4 floor (SF1):** What closes W3 — (A) ≥60% arg-bearing intents non-default (`rule_strength > 0.3`) on family gold, (B) ≥70% complete when gold expects filled slots, (C) both A+B, or (D) other?
2. **Majority definition (SF3):** Confirm denominator = intents with ≥1 non-omit arg (~37), target ≥ **19/37** non-default — OK?
3. **Gold / suite scope (SF4):** (A) expand `args_gold.tsv` only, (B) also fill `assistant_eval` args for arg-bearing probes, or (C) priority families in gold + suite args for navigate/distance/volume/places only?

### Defer

1. Refactor existing `rules_distance` / `navigate` / `reminder` onto shared fillers in W3 vs leave as-is and only lift `default_fill` path?
2. Minimum gold rows per arg-bearing intent (e.g. 3) vs representative 1–2 for long-tail?
3. Enum/`duration` fillers in W3 or only place/number/clock/text?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 232 units; 3 strong rules; 34/37 default weak |
| F2 Spec→service | PASS | `args/` package; type platform missing |
| F3 Spec→verify | PASS | No new live verify required (V1) |
| F4 Spec→unit | PASS | Expand `test_extract_args`; SF2 plan stub |
| F5 As-built | PASS | W3 Planned aligned |
| F6 Docs | PASS | Trackers match W2 Done |
| F7 Overlap | PASS | Extract unit-only |
| F8 CI vs live | PASS | VERIFY_HF=0 Done bar |
| F9 Cross-service | PASS / N/A | None |
| F10 Assumptions | FAIL | SF1 floors; SF3 majority; SF4 gold scope |
| F11 Effort | PASS | G1–G3, G6 drivers |
| F12 PM questions | PASS | 3 blocking + 3 defer |

**W3 coding: proceed after Implementation-Plan + answers (or documented defaults) for SF1–SF4.** Suggested defaults: **S4 = (C) both** ≥60% non-default among arg-bearing **and** ≥70% slot-complete on gold rows that expect fills; majority = **≥19/37**; gold scope = **(C)** priority families + suite args for navigate/distance/volume/places.
