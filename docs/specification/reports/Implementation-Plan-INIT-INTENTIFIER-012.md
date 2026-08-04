---
goal: INIT-INTENTIFIER-012 — W1 open-place India baseline (measure before fix)
initiative: INIT-INTENTIFIER-012
status: Active
date_created: 2026-08-04
updated: 2026-08-04
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-012.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-012.md
adr: docs/specification/adr/ADR-011-india-production-nlu.md
---

# Implementation plan — INIT-INTENTIFIER-012

**Branch:** `feature/india-production-nlu-012`  
**Active slice:** **W2** — PlaceResolve port + fat gazetteer (after W1 baseline).  
**W0 tip:** `7b687c0`  
**W1 tip:** (deliver commit — open-place baseline; S2 Met)

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-011 @ `7b687c0` |
| W1 | **Done** | Open-place fixtures + baseline; S2 Met — extract 75.0%; classify intent 33.3% / cap 46.7% |
| W2 | **Planned** | PlaceResolve port + fat gazetteer/local cache |
| W3 | **Planned** | Open-place bank/cues/frames + wire resolve |
| W4 | **Planned** | Multilingual encoder bake-off; remain or promote |
| W5 | **Planned** | LLM structured repair + acceptance close |

---

## W1 locked decisions (feasibility SF1–SF5 / Blocking Q1–Q3 — silent defaults applied)

PM Blocking Q1–Q3 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/india-production-nlu-012` |
| Scope | Measure-only — additive open-place fixtures + sibling verify + baseline report; **no** PlaceResolve / bank / cues / encoder / LLM product changes |
| `where is <locality>?` gold intent | **`places_search_text`** + `query` = locality **surface** span (e.g. `Gandhi Nagar`); `navigate_direct` / `navigate_with_stops` appear as **classify confusable** rows only |
| Extract fixture | `tests/fixtures/args_gold_open_place.tsv` — §7c columns; **≥16** rows; surface-form gold (desired fills / missing as today); do not replace `args_gold_in` |
| ASR twin | **Deferred** past W1 (optional later) |
| Classify fixture | `tests/fixtures/assistant_eval_open_place.tsv` — §5f columns; **≥15** rows; ≥1 each `places_search_text`, `places_search_type`; ≥1 nav confusable (`navigate_direct` or `navigate_with_stops`); mix EN + Latin-Hinglish open localities |
| Gold form | Surface / today’s capture semantics for extract (INIT-011 W1 chicken-egg); canonicalization waits PlaceResolve W2+ |
| Verify | **Sibling** scripts only — do **not** extend `verify_extract_baseline_in` / `verify_assistant_eval_in` |
| Extract verify | `tests/verify/verify_extract_baseline_open_place.py` — regex measure; report-only exact/completeness/FC; **no** W5-style floor fail |
| Classify verify | `tests/verify/verify_assistant_eval_open_place.py` — MiniLM measure when HF on; **report-only** (no CI floor); `VERIFY_HF=0` → SKIP |
| Combined report | `docs/specification/reports/Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` — extract + classify sections; miss classes; Decision = `measurement_baseline` |
| HF Done bar | **Yes** — one `VERIFY_HF=1` run to fill classify section before W1 Done; CI remains skip-or-pass |
| Regress | EN `assistant_eval` + INIT-011 IN suites / gold untouched; floors unchanged |
| Open-place floors | **Unlocked** until post-W1 plan amend (Spec L66) |
| CI | `make check && make test` without spaCy/HF/cloud |
| Out of W1 | PlaceResolve; fat gazetteer grow; bank/cues; encoder swap; LLM repair; Devanagari; ASR open-place twin |

### W1 procedure (normative)

```text
[fixtures] Author args_gold_open_place.tsv (≥16) + assistant_eval_open_place.tsv (≥15).
[unit]     Load-smoke only for both fixtures (no exact / no MiniLM floors).
[verify]   Sibling extract baseline (regex) + sibling classify measure (HF skip-or-pass);
           register both in verify_all; do not touch INIT-011 verifies.
[report]   Write Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md (extract + classify).
[docs]     Contracts Planned→live for W1 fixtures/report; as-built W1 Done; Spec S2 Met;
           tests/README; plan tip; AGENTS remains Active INIT-012 (W2 next).
[gate]     make check && make test
[hf]       VERIFY_HF=1 classify sibling once → commit report numbers
```

**Classify fixture coverage (minimum):**

| expected_intent | Role |
|-----------------|------|
| `places_search_text` | Primary — `where is <open locality>?` / POI text |
| `places_search_type` | Type search peer (≥1) |
| `navigate_direct` or `navigate_with_stops` | Confusable negative (≥1) — documents Gandhi-Nagar-class cascade |

**Extract fixture guidance:** gold `intent_id` matches locked intent for that utterance; `args_json` / `missing_required` = surface desired fills (often empty/`query` miss today — that is the baseline).

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0-01 | S1 | Spec + ADR-011 + trackers Planned | Done @ `7b687c0` |
| REQ-W1-01 | S2 | `args_gold_open_place.tsv` (≥16; surface-form; where-is / open localities) | SF2; Q2→A |
| REQ-W1-02 | S2 | `assistant_eval_open_place.tsv` (≥15; places + nav confusable) | SF2; Q1→A; Q2→A |
| REQ-W1-03 | S2 | Sibling extract + classify verify; no INIT-011 clobber | SF3; V1–V2 |
| REQ-W1-04 | S2 | `Open-Place-Baseline-…-W1.md` with extract + MiniLM classify miss classes | SF4; Q3→A |
| REQ-W1-05 | S2 | EN + INIT-011 IN regress still green (untouched) | F8 |
| REQ-W1-06 | Testing | Load-smoke units; `make check`/`test` without HF/spaCy | V3–V4 |
| REQ-W1-07 | Traceability | Contracts live; as-built W1; Spec S2 Met; tests/README; plan tip | F5/F6 |

---

## 2. Implementation phases

### Phase W0 — Spec Accept — **Done**

**GOAL-W0:** S1 Met — Spec + ADR-011 + Planned trackers + plan stub.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W0-01 | Spec / ADR / plan / trackers | Status Accepted; S1 | `feature/india-production-nlu-012` |

### Phase W1 — Open-place baseline — **Done**

**GOAL-W1:** Met S2 — open-place extract + classify fixtures; sibling verifies; baseline report with miss classes (Gandhi-Nagar-class); EN + INIT-011 IN regress hold; gate green; **no** product extract/classify fixes.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Create `tests/fixtures/args_gold_open_place.tsv` (≥16; §7c; surface-form; `places_search_text` primary) | File committed; intents exist in bank/schemas | same |
| TASK-W1-02 | Create `tests/fixtures/assistant_eval_open_place.tsv` (≥15; §5f; coverage table above) | Loader would accept; bank gold intents | same |
| TASK-W1-03 | Unit `tests/unit/test_args_gold_open_place.py` — load-smoke (≥16; extract runs; no exact floor) | Focused pytest green | same |
| TASK-W1-04 | Unit `tests/unit/test_assistant_eval_open_place.py` — load-smoke (≥15; required columns; intents in bank; Latin-only) | Focused pytest green | same |
| TASK-W1-05 | Create `tests/verify/verify_extract_baseline_open_place.py` — regex measure; write/update open-place baseline report extract section; **no** floor exit-fail | Runs; report section populated | same |
| TASK-W1-06 | Create `tests/verify/verify_assistant_eval_open_place.py` — MiniLM measure; report classify section; `VERIFY_HF=0` SKIP; **no** floor exit-fail | HF SKIP or PASS with numbers; not Dual-Acceptance-011 | same |
| TASK-W1-07 | Register both siblings in `tests/verify/verify_all.py` | Listed in `REGISTERED` | same |
| TASK-W1-08 | Run extract sibling + `VERIFY_HF=1` classify sibling; finalize `Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` | Report committed; Decision=`measurement_baseline`; miss classes listed | same |
| TASK-W1-09 | Docs: Spec S2 Met; contracts §7 W1 rows **live** (paths named); as-built W1 Done; tests/README feature map; plan tip; leave Active INIT-012 for W2 | Trackers aligned | same |
| TASK-W1-10 | Regress smoke: EN/IN gold units still green; do not edit INIT-011 fixtures/reports | `make test` includes prior load-smoke | same |
| TASK-W1-11 | Gate | `make check && make test` exit 0 | same |

**S2 Done checklist**

- [x] `args_gold_open_place.tsv` (≥16; surface-form)
- [x] `assistant_eval_open_place.tsv` (≥15; places + nav confusable)
- [x] Load-smoke units for both
- [x] Sibling extract + classify verifies registered; INIT-011 verifies untouched
- [x] `Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` with extract + classify numbers
- [x] Contracts / as-built / Spec S2 / tests/README / plan tip
- [x] `make check && make test` green
- [x] **No** PlaceResolve / bank / cues / encoder / LLM product code; **no** INIT-011 report clobber

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `tests/fixtures/args_gold_open_place.tsv` | **create** |
| FILE-W1-02 | `tests/fixtures/assistant_eval_open_place.tsv` | **create** |
| FILE-W1-03 | `tests/unit/test_args_gold_open_place.py` | **create** — clone `test_args_gold_in.py` |
| FILE-W1-04 | `tests/unit/test_assistant_eval_open_place.py` | **create** — clone `test_assistant_eval_in.py` (open-place coverage) |
| FILE-W1-05 | `tests/verify/verify_extract_baseline_open_place.py` | **create** — clone measure helpers from `verify_extract_baseline_in.py`; new paths/report |
| FILE-W1-06 | `tests/verify/verify_assistant_eval_open_place.py` | **create** — clone measure from `verify_assistant_eval_in.py`; **no** Dual-Acceptance-011 write; **no** IN extract call |
| FILE-W1-07 | `tests/verify/verify_all.py` | edit — register two siblings |
| FILE-W1-08 | `docs/specification/reports/Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` | **create** |
| FILE-W1-09 | `docs/specification/product/INIT-INTENTIFIER-012.md` | edit — S2 Met; revision |
| FILE-W1-10 | `docs/specification/product/03-data-contracts.md` | edit — open-place W1 rows **live** + concrete paths |
| FILE-W1-11 | `docs/specification/as-built/implementation-status.md` | edit — open-place baseline **Done** |
| FILE-W1-12 | `tests/README.md` | edit — W1 feature map + verify inventory |
| FILE-W1-13 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-012.md` | edit — W1 tip / Done |

**Do not touch in W1:** `src/intentifier/**` product modules (fillers, cues, gazetteer, bank, embedder defaults); `args_gold_in*`; `assistant_eval_in.tsv`; INIT-011 baseline/progress/dual reports; default `EXTRACT_ENGINE` / `EMBEDDING_MODEL`.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_args_gold_open_place.py tests/unit/test_assistant_eval_open_place.py -q` | Load-smoke |
| TEST-W1-U2 | unit | `make test` | Full unit green; prior IN/EN load-smoke hold |
| TEST-W1-V1 | verify | `poetry run python -m tests.verify.verify_extract_baseline_open_place` | Extract miss rates; report extract section |
| TEST-W1-V2 | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_assistant_eval_open_place` | SKIP without HF |
| TEST-W1-V3 | verify | `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval_open_place` | Classify miss rates for report |
| TEST-W1-V4 | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Aggregator includes siblings; skip-or-pass |
| TEST-W1-G | gate | `make check && make test` | W1 Done bar |

### Phase W2–W5 — stubs (detail at wave start)

| Wave | Outcome (unchanged from Spec) |
|------|-------------------------------|
| W2 | `PlaceResolvePort` + Fake; fat local gazetteer/cache; ask-on-ambiguity |
| W3 | Open-place bank/cues/frames; wire resolve into finalize |
| W4 | Multilingual encoder bake-off; remain or promote |
| W5 | LLM structured repair; open-place floors (post-W1 lock); INIT Done |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | INIT-011 Done (dual IN suites live) | W1 regress baseline |
| DEP-02 | W0 Spec + ADR-011 Accepted | W1 authoring |
| DEP-03 | Feasibility W1 defaults locked (this plan) | Fixture intent labels |
| DEP-04 | W1 baseline report | W2 PlaceResolve prioritization / W5 floor lock |
| DEP-05 | HF available once for classify report section | TASK-W1-08 classify numbers (CI SKIP OK) |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W1-01 | Wrong gold intent for where-is | Locked `places_search_text`+`query` (feasibility Q1→A) |
| RISK-W1-02 | Clobber INIT-011 reports/verifies | Sibling scripts + separate report file only |
| RISK-W1-03 | Accidental exact CI on open-place gold | Load-smoke units only; verify report-only |
| RISK-W1-04 | Scope creep into PlaceResolve/bank | Hard Out of W1 list; no `src/` product edits |
| RISK-W1-05 | Classify section empty if HF never run | TASK-W1-08 requires one HF run before Done |
| RISK-W1-06 | Ambiguous locality rows without multi-city names | Author ≥2 same-name localities in classify suite |

---

## 5. Out of scope (W1 + initiative reminders)

**W1:** PlaceResolve; gazetteer grow; bank/cues; encoder; LLM repair; ASR open-place twin; open-place acceptance floors; INIT-011 file edits.

**Initiative (later / never this INIT):** Devanagari; always-on LLM classify; Indic NER default; full GeoNames in git; default extract engine flip; Hindi ask copy.

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | **PASS** — W0 + W1 REQs; W2–W5 stubbed to Spec |
| P2 Every REQ ≥1 TASK | **PASS** — REQ-W1-01…07 → TASK-W1-01…11 |
| P3 Every TASK has FILE paths or docs | **PASS** — FILE-W1-01…13 |
| P4 Every TASK has done when | **PASS** |
| P5 Test TASKs name unit/verify + command | **PASS** — TEST-W1-* |
| P6 No scope beyond Spec | **PASS** — measure-only W1 |
| P7 Feasibility blockers addressed | **PASS** — Q1–Q3 silent defaults locked; ASR deferred |
| P8 Wave order / deps | **PASS** — DEP + wave table |
| P9 As-built / README in same PR | **PASS** — TASK-W1-09 / FILE-W1-10…12 |
| P10 Self-contained for fresh agent | **PASS** — locks + procedure + checklist |

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-08-04 | W0 Accepted; W1 Planned stub |
| 0.2 | 2026-08-04 | W1 executable plan — feasibility silent defaults locked (Q1–Q3→A) |
| 0.3 | 2026-08-04 | W1 Done — open-place baseline; S2 Met; active_wave W2 |
