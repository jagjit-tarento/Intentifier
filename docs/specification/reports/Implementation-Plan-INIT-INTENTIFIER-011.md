---
goal: INIT-INTENTIFIER-011 — W1 IN extract gold + baseline miss report
initiative: INIT-INTENTIFIER-011
status: Active
date_created: 2026-08-03
updated: 2026-08-03
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-011.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-011.md
adr: docs/specification/adr/ADR-010-indian-vernacular.md
---

# Implementation plan — INIT-INTENTIFIER-011

**Branch:** `feature/indian-vernacular-011`  
**Active slice:** **W2** — gazetteer + filler frames (after W1).  
**W0 tip:** `1eb3b0b`  
**W1 tip:** _(set after commit)_

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-010 @ `1eb3b0b` |
| W1 | **Done** | IN gold + baseline; S2 Met — tip after commit |
| W2–W5 | **Stub** | Expand at `/pre-implement` per wave |

---

## W1 locked decisions (feasibility SF1–SF3 / Blocking Q1 — applied)

PM Blocking Q1 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/indian-vernacular-011` |
| Gold `args_json` form | **(A) Surface / today’s extract span** — honest baseline. Canonical alias forms become normative in **W2** when gazetteer lands. Amend contracts §7 wording in W1 docs task. |
| Unit CI on IN | **Load-smoke only** — do **not** parametrize IN into `test_extract_matches_gold` (exact green) until W2+ |
| Baseline harness | **Sibling** `tests/verify/verify_extract_baseline_in.py` — do **not** change EN paths / INIT-010 W6 report path in `verify_extract_bakeoff.py` |
| Engines | **`regex` only** for W1 baseline (no hybrid/spacy legs) |
| Row counts | Clean **≥20**, ASR **≥12**; cover P0 themes + representative P1 (call, weather/places, music optional) |
| Metrics | Reuse `is_exact` / `is_false_complete` / completeness defs from INIT-010 W1 |
| Report path | `docs/specification/reports/Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` |
| Decision text | Measurement-only baseline; **no** extract promote; default `EXTRACT_ENGINE` unchanged |
| EN gate | `test_extract_matches_gold` + existing ASR smoke still green; EN bake-off untouched |
| CI Done | `make check && make test` green without spaCy |
| Out of W1 | Gazetteer, filler/strong-rule frames, bank paraphrases, cues, `assistant_eval_in`, canonical normalize |

### Baseline procedure (normative)

```text
[author] Write args_gold_in.tsv (≥20) + args_gold_asr_in.tsv (≥12).
         Columns: utterance, intent_id, args_json, missing_required (§7c).
         args_json = surface forms matching what current regex would emit on a
         hit, OR empty/missing when current path cannot fill (expected misses).
         intent_id is given (gold does not re-test classify).

[unit]   Load-smoke: fixtures parse; each row extract_args(..., engine=regex)
         runs without error (no exact assert on IN).

[verify] poetry run python -m tests.verify.verify_extract_baseline_in
         → scores regex on clean_in + asr_in
         → writes Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md
         → Overall / place_clock / strong_rule tables (mirror INIT-010 W1 shape)
         → Decision: measurement baseline only; remain regex

[docs]   Contracts §7: IN fixtures live; W1 surface-form note; canonical → W2.
         Spec S2 Met; as-built; tests/README; plan tip; verify_all register.

[gate]   make check && make test
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0-01 | S1 | Spec + ADR-010 Accepted; trackers Active | Done @ `1eb3b0b` |
| REQ-W1-01 | S2 | Add `args_gold_in.tsv` (≥20 P0/P1 Hinglish) | G1; plan themes |
| REQ-W1-02 | S2 | Add `args_gold_asr_in.tsv` (≥12 ASR-style IN) | G1 |
| REQ-W1-03 | S2 | Baseline report: exact / completeness / false-complete / extract_ms vs regex | SF2; V2 |
| REQ-W1-04 | S2 | Units load IN fixtures (smoke); EN clean gold still green | SF3; V1 |
| REQ-W1-05 | S2 / contracts | §7 Planned→live; surface-form W1 / canonical W2 wording | SF1 |
| REQ-W1-06 | Traceability | Spec S2 Met; as-built; tests/README; plan tip; verify_all | F5/F6 |

---

## 2. Implementation phases

### Phase W0 — Spec accept — **Done**

**GOAL-W0:** S1 Met @ `1eb3b0b`.

### Phase W1 — IN gold + baseline — **Done**

**GOAL-W1:** Met S2 — additive IN extract gold (clean+ASR), regex baseline miss report, EN gold still green, contracts/as-built aligned; **no** extract-engine or gazetteer code.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Author `tests/fixtures/args_gold_in.tsv` (≥20). Themes: `le chalo`/`chalo`, `se…tak`/`kitna door`, `ko call karo`, `ji`, `ke paas`, `kal`/`baje`, `+91`. P0 required; P1 sample (`make_call`, weather/places; music optional). Surface-form `args_json`. | File exists; ≥20 data rows; valid TSV §7c; every `intent_id` in `arg_schemas.yaml` | `feature/indian-vernacular-011` |
| TASK-W1-02 | Author `tests/fixtures/args_gold_asr_in.tsv` (≥12) — lowercase/ASR-ish variants of same themes | File exists; ≥12 rows; same columns | same |
| TASK-W1-03 | Unit load-smoke for IN fixtures (new tests or extend `test_extract_args.py`) — parse rows; `extract_args` runs; **no** exact match assert on IN | `pytest` tests pass; EN `test_extract_matches_gold` unchanged | same |
| TASK-W1-04 | Create sibling `tests/verify/verify_extract_baseline_in.py` — reuse load/score patterns from bake-off (`is_exact` / `is_false_complete` / slices); regex-only; write baseline report path; register in `verify_all.py` | Module runs; report file written; EN `verify_extract_bakeoff` untouched | same |
| TASK-W1-05 | Run baseline verify; commit `Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` with Overall / place_clock / strong_rule + Decision (measurement only) | Report on branch; Decision states baseline / remain regex | same |
| TASK-W1-06 | Docs: contracts §7 IN fixtures **live** + surface-form W1 / canonical W2; Spec S2 Met + revision; as-built W1; tests/README; plan tip SHA; service-profile if needed | Trackers say W1 Done / S2 Met; no “Planned” left on IN gold rows | same |
| TASK-W1-07 | Gate | `make check && make test` exit 0 | same |

**S2 Done checklist**

- [x] `args_gold_in.tsv` ≥20 + `args_gold_asr_in.tsv` ≥12
- [x] Unit load-smoke for IN; EN exact gold still green
- [x] Sibling baseline verify + report committed
- [x] Contracts §7 surface-form W1 / canonical W2; Spec S2 Met
- [x] as-built + tests/README + plan tip
- [x] `make check && make test` green

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `tests/fixtures/args_gold_in.tsv` | **create** |
| FILE-W1-02 | `tests/fixtures/args_gold_asr_in.tsv` | **create** |
| FILE-W1-03 | `tests/unit/test_extract_args.py` and/or `tests/unit/test_args_gold_in.py` | edit/create — IN load-smoke only |
| FILE-W1-04 | `tests/verify/verify_extract_baseline_in.py` | **create** — sibling harness |
| FILE-W1-05 | `tests/verify/verify_all.py` | edit — register baseline_in |
| FILE-W1-06 | `docs/specification/reports/Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` | **create** — from verify run |
| FILE-W1-07 | `docs/specification/product/03-data-contracts.md` | edit — §7 IN live + surface vs canonical wave note |
| FILE-W1-08 | `docs/specification/product/INIT-INTENTIFIER-011.md` | edit — S2 Met; revision |
| FILE-W1-09 | `docs/specification/as-built/implementation-status.md` | edit — W1 Done notes; verify matrix |
| FILE-W1-10 | `tests/README.md` | edit — W1 feature map |
| FILE-W1-11 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-011.md` | edit — tip after deliver |
| FILE-W1-12 | `docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-011.md` | edit optional — mark Q1 locked (A) |

**Do not touch in W1:** `src/intentifier/args/fillers/*`, `rules_*`, `gazetteer_in`, `data/intents.yaml`, `cues.py`, `verify_extract_bakeoff.py` EN paths / W6 report.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_extract_args.py tests/unit/test_args_gold_in.py -q` (adjust if single file) | IN smoke; EN exact still green |
| TEST-W1-U2 | unit | `make test` | full regress without spaCy |
| TEST-W1-V1 | live | `poetry run python -m tests.verify.verify_extract_baseline_in` | baseline report written |
| TEST-W1-V2 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | exit 0; new verify registered |
| TEST-W1-V3 | live | `poetry run python -m tests.verify.verify_extract_bakeoff` (optional) | EN bake-off still works / unchanged |
| TEST-W1-G | gate | `make check && make test` | W1 Done bar |

### Phase W2–W5 — **Stub** (not this plan slice)

| Wave | Goal (spec) | Expand when |
|------|-------------|-------------|
| W2 | Gazetteer + place/contact/clock Hinglish frames (S3); flip gold to canonical where normalize applies | After W1 tip |
| W3 | Strong-rule synonym frames (S4) | After W2 |
| W4 | Bank paraphrases + cues; EN floors hold (S5) | After W3 |
| W5 | `assistant_eval_in` + dual acceptance; Done (S6) | After W4 |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W1-01 | W0 tip `1eb3b0b` | W1 start |
| DEP-W1-02 | `gold_metrics` + `extract_args` + schemas live | TASK-W1-03…05 |
| DEP-W1-03 | TASK-W1-01…02 fixtures | TASK-W1-03…05 |
| DEP-W1-04 | TASK-W1-04 harness | TASK-W1-05 report |
| DEP-W1-05 | TASK-W1-01…05 | TASK-W1-06 ground-spec |
| DEP-W1-06 | W1 tip | W2 `/pre-implement` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W1-01 | Canonical gold makes baseline unreadable | Locked (A) surface-form; contracts amend |
| RISK-W1-02 | Wiring IN into EN exact parametrize fails CI | Load-smoke only (SF3) |
| RISK-W1-03 | Editing bake-off breaks INIT-010 W6 path | Sibling verifier only |
| RISK-W1-04 | Near-zero exact on Hinglish looks like “failure” | Report Decision = measurement baseline; expected |
| RISK-W1-05 | Thin theme coverage | Checklist: each P0 intent ≥3 clean rows before Done |

---

## 5. Out of scope (W1)

- Gazetteer / alias normalize / honorific strip code
- Hinglish filler or strong-rule frame changes
- Bank paraphrases / cues / re-precompute
- `assistant_eval_in` / classify floors
- Hybrid/spacy baseline legs; default engine flip
- Devanagari; Indic NER; localized ask copy
- Exact-match CI floors on IN gold

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W0 + REQ-W1-01…06 (W2–W5 stubbed) |
| P2 Every REQ ≥1 TASK | PASS — TASK-W1-01…07 map to REQ-W1-* |
| P3 Every TASK has FILE paths | PASS — FILE-W1-01…12; docs tasks listed |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W1-* |
| P6 No scope beyond Spec | PASS — S2 only; W2+ OOS |
| P7 Feasibility blockers | PASS — Q1 locked (A); sibling harness; smoke-only unit |
| P8 Wave order / deps | PASS — DEP-W1-* |
| P9 As-built / README in PR | PASS — TASK-W1-06 |
| P10 Self-contained | PASS — procedure + locks + commands |

---

## Fresh-agent W1 start

1. Read Spec S2 + this plan locks + Feasibility SF1–SF3.  
2. Author IN TSVs (surface-form).  
3. Add unit smoke; keep EN exact untouched.  
4. Add sibling verify; run; commit report.  
5. Flip docs (S2 Met); `make check && make test`.  
6. Record tip SHA in this plan.
