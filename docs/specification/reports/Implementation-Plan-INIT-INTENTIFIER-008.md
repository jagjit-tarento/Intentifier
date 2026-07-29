---
goal: INIT-INTENTIFIER-008 — W3 type-based extract platform + S4
initiative: INIT-INTENTIFIER-008
status: W3 Done
date_created: 2026-07-29
updated: 2026-07-29
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-008.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-008.md
adr: docs/specification/adr/ADR-007-assistant-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-008

**Product lock:** Spec Accepted; **W0–W3 Done**. **Next:** W4 boost + abstain.

**Active slice:** **W4** (stub until planned). W3 delivered type fillers; S4 Met (≥27/37 non-default; ~91% gold completeness).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec / ADR-007 |
| W1 | **Done** | Suite + bake-off keep MiniLM @ `8355c78` |
| W2 | **Done** | Bank hygiene; S3 100%/100% @ `0ed8ddd` |
| W3 | **Done** | Type extract platform; S4 Met |
| W4–W6 | Stub | Boost+abstain / LlmPort / close-out |

### W3 locked decisions (Spec + Feasibility defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-008-w3-extract-platform` from W2 tip `0ed8ddd` |
| SF1 S4 floors | **Both:** (1) ≥ **60%** of arg-bearing intents non-default (`rule_strength > STRENGTH_DEFAULT_WEAK` / 0.3) on family gold; (2) ≥ **70%** of gold rows that expect non-empty `args_json` are **slot-complete** (`missing_required` empty and args match gold) |
| SF3 majority | Denominator = intents with ≥1 non-omit arg (~**37**). Non-default count ≥ **19** (ceil(50%+ε) / majority). Zero-arg intents excluded |
| SF4 gold scope | **(C)** Expand `tests/fixtures/args_gold.tsv` for **priority families** + fill `assistant_eval.tsv` `args_json` / `missing_required` for suite rows whose gold intent is in `{navigate_direct, distance, set_volume, places_search_text, places_search_type}` (and existing strong reminder rows if present) |
| Priority families (must leave weak path) | `place`-heavy navigate/distance/places_*; `number` volume + climate temp; `clock_or_datetime` / reminder (already strong); `text` contact/`query`/`place_type` for call + places; thin glue as needed |
| Architecture | **Shared type fillers** (`place`, `number`, `clock_or_datetime`, `text`; optional `enum`/`duration` if cheap) invoked from a schema-driven path in `extract_args` when no intent `_RULES` entry. LLM fill still **out** (W5) |
| Existing `_RULES` | **Keep** `navigate_direct` / `distance` / `set_reminder` as-is for W3 (defer full refactor onto fillers). New coverage must **not** regress their 60 gold rows |
| Strength bands | Unchanged: zero-arg 1.0; strong complete 0.9 / incomplete 0.5; type-platform fills that satisfy required → **0.9** if complete else **0.5**; still-empty default → **0.3** |
| Suite metrics | Extend `intentifier.eval` (or extract helper) to score extract completeness on rows with non-empty gold `args_json`; units assert math; **no** HF verify required |
| Done bar | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |
| Overlap | Extract gold in **unit only**; do not re-assert cosine / timing |
| Product boundaries | Touch `src/intentifier/args/**` + gold/suite/docs. Prefer **no** `route/` / `llm/` / bank hygiene beyond extract needs |

### Priority intent checklist (lift off default_fill)

| Intent | Key args (types) | Notes |
|--------|------------------|-------|
| `places_search_text` | `query` text, `near` place? | Tesla / mall probes |
| `places_search_type` | `place_type` text, `near` place? | restaurants / charging |
| `set_volume` | `level` number | “50 percent” |
| `set_cabin_temperature` | `temperature` number | “22 degrees” |
| `make_call` | `contact` text | “Call Neha” |
| `navigate_with_stops` / other place intents | place(+text) | as schema requires |
| Existing strong | navigate / distance / reminder | must stay green |

Long-tail arg-bearing intents: prefer type fillers alone so they contribute to the **19/37** count without per-intent modules.

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W2 | INIT W0–W2 | Docs / suite / bank | Done |
| REQ-W3-S4 | INIT W3 L154; S4 L182; Goals L60; ADR-007 §4 | Type platform; majority non-default; family+suite gold; floors Met | SF1–SF4 defaults |
| REQ-W4 | INIT W4; §8d | Boost + abstain | Stub |
| REQ-W5 | INIT W5 | Real LlmPort | Stub |
| REQ-W6 | INIT W6 | UX + close-out | Stub |

---

## 2. Implementation phases

### Phase W0–W2 — delivered (archive)

Tips: W1 `8355c78`; W2 `0ed8ddd`. Extract still 3 `_RULES` + empty `default_fill`.

---

### Phase W3 — Type-based extract platform

**GOAL-W3:** Schema-driven type fillers so ≥19/37 arg-bearing intents are non-default on family gold; ≥70% expected-fill gold rows complete; priority suite args filled; S4 **Met**; existing strong gold green.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Add type filler modules: at least `place`, `number`, `text`, `clock_or_datetime` (enum/duration optional) with pure functions `(utterance, ArgDef) -> str \| None` | Unit tests for each filler edge cases | `…-w3-extract-platform` |
| TASK-W3-02 | Wire schema-driven fill in `extract_args`: if no `_RULES[intent]`, run fillers per non-omit arg; then `_apply_schema_constraints`; set strength 0.9/0.5/0.3 | Arg-bearing intents without dedicated rules can fill; zero-arg unchanged | same |
| TASK-W3-03 | Thin intent glue only where type alone is insufficient (e.g. `place_type` vs free `query` cues) — prefer patterns in fillers over new `_RULES` entries | Document any new `_RULES` keys in Spec note (aim: **zero** new intent modules) | same |
| TASK-W3-04 | Expand `tests/fixtures/args_gold.tsv` for priority families (≥3 rows each target intent; keep 60 navigate/distance/reminder rows) | All gold rows pass `test_extract_args` | same |
| TASK-W3-05 | Fill suite `args_json` / `missing_required` for navigate/distance/volume/places_* rows; leave others `-`/`{}` | Suite load + gold-vs-bank still green | same |
| TASK-W3-06 | Metrics: helper to compute non-default rate among arg-bearing intents + completeness on gold-with-slots; unit asserting floors | Floors computable in pytest without HF | same |
| TASK-W3-07 | Prove S4: unit (or small script under tests) reports ≥60% non-default (≥19/37) and ≥70% complete on expected-fill gold | Numbers recorded in Spec S4 | same |
| TASK-W3-08 | Spec / as-built / tests README / AGENTS: W3 **Done**; S4 **Met**; extract platform live | Trackers aligned | same |
| TASK-W3-09 | Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` green | same |

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/args/fillers/__init__.py` | create |
| FILE-W3-02 | `src/intentifier/args/fillers/place.py` | create |
| FILE-W3-03 | `src/intentifier/args/fillers/number.py` | create |
| FILE-W3-04 | `src/intentifier/args/fillers/text.py` | create |
| FILE-W3-05 | `src/intentifier/args/fillers/clock.py` | create |
| FILE-W3-06 | `src/intentifier/args/default_extract.py` | edit — orchestrate fillers by schema types **or** replace callers |
| FILE-W3-07 | `src/intentifier/args/extract.py` | edit — call type platform when no `_RULES` |
| FILE-W3-08 | `tests/unit/test_arg_fillers.py` | create |
| FILE-W3-09 | `tests/unit/test_extract_args.py` | edit — expanded gold + platform cases |
| FILE-W3-10 | `tests/unit/test_extract_s4_floors.py` | create — majority + completeness assertions |
| FILE-W3-11 | `tests/fixtures/args_gold.tsv` | edit — priority families |
| FILE-W3-12 | `tests/fixtures/assistant_eval.tsv` | edit — args for priority suite rows |
| FILE-W3-13 | `src/intentifier/eval/assistant_suite.py` | edit — optional extract score helper |
| FILE-W3-14 | `docs/specification/product/INIT-INTENTIFIER-008.md` | edit — W3 Done; S4 Met + numbers |
| FILE-W3-15 | `docs/specification/as-built/implementation-status.md` | edit — extract platform Done |
| FILE-W3-16 | `tests/README.md` / `AGENTS.md` / spec README | edit — wave status |

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `poetry run pytest tests/unit/test_arg_fillers.py tests/unit/test_extract_args.py -q` | Fillers + gold |
| TEST-W3-U2 | unit | `poetry run pytest tests/unit/test_extract_s4_floors.py -q` | S4 floors |
| TEST-W3-U3 | unit | `make test` | Full suite; strong rules unregressed |
| TEST-W3-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | No new HF; gate green |

#### Type-filler design notes (TASK-W3-01/02)

```text
extract_args(text, intent_id):
  schema = …
  if no args: return zero-arg strength 1.0
  if intent_id in _RULES:  # legacy strong
    return rule(text, schema) + constraints + 0.9/0.5
  filled = {}
  for name, arg_def in schema.args:
    if omit: continue
    v = FILLERS[arg_def.type](text, arg_def, name=name)  # may use name for cues
    if v: filled[name] = v
  filled, missing = constraints(filled, schema)
  strength = 0.9 if not missing and filled else (0.5 if filled else 0.3)
  return ArgsResult(...)
```

- `number`: integers/percents/degrees (“50 percent”, “22 degrees”).
- `place`: to/from/near place phrases; reuse patterns from distance/navigate where practical **without** deleting `_RULES`.
- `text`: residual noun phrases for `query` / `contact` / `place_type` with light intent-name cues.
- `clock_or_datetime`: times/dates; reminder rule remains authoritative for XOR.

#### S4 measurement (TASK-W3-06/07)

1. Load `ArgSchemaBank` + `args_gold.tsv`.
2. **Non-default rate:** for each arg-bearing intent, pick its gold rows (or first bank example if no gold); intent counts as non-default if **any** gold row yields `rule_strength > 0.3`. Require count/37 ≥ 0.60 and count ≥ 19.
3. **Completeness:** among gold rows with parsed `args_json` ≠ `{}`, fraction where extract matches gold args and `missing_required` empty ≥ 0.70.
4. Record both numbers in Spec S4 status cell.

---

### Phase W4 — Boost + abstain (stub)

**GOAL-W4:** §8d boost + `abstain`; S5–S6. Depends on W3 strong-complete rate.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | (plan later) | — | `…-w4-route` |

---

### Phase W5 — Real LlmPort (stub)

**GOAL-W5:** Env-gated adapter; Fake CI; S7.

---

### Phase W6 — UX + close-out (stub)

**GOAL-W6:** Select visibility; ground-spec; Status Done; S8.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W2 Done (classify floors) | W3 meaningful on suite |
| DEP-2 | W3 Feasibility SF1–SF4 locked (this plan) | W3 coding |
| DEP-3 | W3 S4 Met (stronger extract) | W4 boost / justified `direct` |
| DEP-4 | W4 abstain + boost | W5 LLM path clarity |
| DEP-5 | W1–W5 Met | W6 Done |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W3-1 | Type fillers over-fill wrong slots | Gold near-misses; constraints/XOR; prefer empty over wrong |
| RISK-W3-2 | Regress navigate/distance/reminder | Keep `_RULES`; full gold must pass |
| RISK-W3-3 | Majority gamed by tiny strength bumps | Completeness floor on expected-fill gold |
| RISK-W3-4 | Scope creep to all 37 bespoke rules | Type platform + priority checklist; long-tail via types only |
| RISK-W3-5 | Suite args gold wrong vs extract | Only fill priority suite rows; align with `args_gold` |

---

## 5. Out of scope (W3)

- Route boost / `abstain` (W4)
- Real LlmPort repair (W5)
- Select OptionList UX (W6)
- Refactoring legacy `_RULES` onto fillers (defer)
- Soft ML / always-on LLM classify
- Bank collision rewrites (W2 closed)
- Live HF required for Done
- Mandatory gold for every long-tail arg-bearing intent beyond type coverage

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave ≥1 REQ | **PASS** |
| P2 Every REQ ≥1 TASK | **PASS** — W3 TASK-W3-01…09; W4+ stub |
| P3 FILE paths | **PASS** — FILE-W3-01…16 |
| P4 Done when | **PASS** |
| P5 Test commands | **PASS** — TEST-W3-U* / V |
| P6 Scope ≤ Spec | **PASS** — W3 = S4 / extract only |
| P7 Feasibility | **PASS** — SF1 both floors; SF3 ≥19/37; SF4 scope C; SF2=this file |
| P8 Wave order | **PASS** — DEP |
| P9 As-built/README same PR | **PASS** — TASK-W3-08 |
| P10 Self-contained W3 | **PASS** — locked decisions + design notes |

**Fresh-agent entry:** Read Spec INIT-008 W3 + this plan § W3 locked decisions → branch from `0ed8ddd` → TASK-W3-01…09 → do not implement boost/abstain/LLM in the same PR.
