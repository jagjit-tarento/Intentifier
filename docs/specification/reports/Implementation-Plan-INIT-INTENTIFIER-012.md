---
goal: INIT-INTENTIFIER-012 — W3 open-place bank/cues/frames (S4)
initiative: INIT-INTENTIFIER-012
status: Active
date_created: 2026-08-04
updated: 2026-08-04
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-012.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-012.md
adr: docs/specification/adr/ADR-011-india-production-nlu.md
---

# Implementation plan — INIT-INTENTIFIER-012

**Branch:** `feature/india-production-nlu-012`  
**Active slice:** **W4** — multilingual encoder bake-off (after W3 open-place hygiene).  
**W0 tip:** `7b687c0`  
**W1 tip:** `a71e6ae`  
**W2 tip:** `9532a6f`  
**W3 tip:** (deliver commit — bank/cues/frames; S4 Met)

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-011 @ `7b687c0` |
| W1 | **Done** | Open-place baseline @ `a71e6ae` — extract 75.0%; classify 33.3%/46.7% |
| W2 | **Done** | PlaceResolve + fat table + thin ask hook; S3 Met @ `9532a6f` |
| W3 | **Done** | Open-place bank/cues/frames; S4 Met — extract 100% on ask-gold; progress report |
| W4 | **Planned** | Multilingual encoder bake-off |
| W5 | **Planned** | LLM structured repair + acceptance close |

---

## W3 locked decisions (feasibility SF1–SF6 / Blocking Q1–Q3 — silent defaults applied)

PM Blocking Q1–Q3 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend). Defer Q1–Q4 also locked as recommended:

| Topic | Lock |
|-------|------|
| Branch | `feature/india-production-nlu-012` |
| Scope | Additive bank paraphrases + places lexical cues + `X kahan hai` query frames; gold policy for ambiguity; re-precompute; EN/IN regress hold; **no** PlaceResolve re-wire; **no** encoder/LLM repair; **no** picker TUI; **no** GeoNames; **no** fixture n expand beyond W1 suites |
| PlaceResolve | **Assume W2 live** — honorific → resolve → constraints unchanged |
| Ambiguous gold (Q1→A) | N-match success = **missing required** + non-empty `place_candidates` (ask); **not** filled surface; update `args_gold_open_place` Gandhi Nagar rows accordingly |
| Unique localities | Keep utterance surface / EN-aligned identity; no ASR-only title-case force |
| P0 utterances (Q2→A) | **In:** W1 extract `kahan hai` foursome; W1 classify where-is / `kahan hai` / `find … near me` → `places_search_text`; type: `nazdeek hospital kahan hai` + hospital/petrol where-type rows already in suites. **Out:** `navigate_with_stops` |
| Slots | Text search fills **`query`**; type fills **`place_type`** (± `near`); nav/distance only when intent is nav/distance |
| Cues | High-precision: `where(?:'s|\s+is)\s+` → `places_search_text` when span is **not** place_type lexicon / “nearest\|best … hospital\|petrol…”; trailing `\bkahan\s+hai\b` → `places_search_text` unless type token → `places_search_type`; must not beat existing `how far` distance or `navigate`/`le chalo` cues (cue order: keep distance/navigate before or ensure non-overlap) |
| Bank | Additive examples under `places_search_text` / minimal type; collision-first; re-precompute centroids |
| Frames | `X kahan hai` → `query` for `places_search_text`; guard so type/`nazdeek … kahan hai` does not pollute `near` with `hospital kahan hai` |
| Floors (Q3→A) | **Report-only** open-place lift vs W1 + **hard hold** EN ≥90%/≥92% and INIT-011 IN ≥80%/≥85% (+ IN extract floors). Numeric open-place acceptance floors remain **W5** |
| Progress report | Write [`Open-Place-Progress-INIT-INTENTIFIER-012-W3.md`](Open-Place-Progress-INIT-INTENTIFIER-012-W3.md); **do not clobber** W1 baseline file |
| City bias / GPS | Flat candidate list (Defer Q1) |
| Ask UX | English ask string + Type follow-up only (Defer Q2) |
| Fixture size | Keep n≈16/15; frames/cues against existing suites (Defer Q3) |
| Type depth | Minimal: `nazdeek … kahan hai` + existing hospital/petrol where-type (Defer Q4) |
| Spec edit | Same PR: W3 wave text drops “wire resolve”; S4 notes P0 + ambiguous→ask + `query` slot |
| CI | `make check && make test` without spaCy/cloud; HF verify skip-or-pass |
| Out of W3 | Encoder; LLM repair; GeoNames; Devanagari; picker TUI; open-place numeric floors; `EXTRACT_ENGINE` flip; INIT-011 report edits; PlaceResolve API redesign |

### W3 P0 checklist (normative)

**Extract / gold (`args_gold_open_place`):**

| Utterance | Intent | W3 expect |
|-----------|--------|-----------|
| `Gandhi Nagar kahan hai` | `places_search_text` | After frame: surface fill then N→**missing `query`** + candidates (gold: empty args + `query` missing) |
| `Koramangala` / `Indiranagar` / `Whitefield` `kahan hai` | `places_search_text` | `query` filled (unique / none-resolve) |
| `where is Gandhi Nagar?` / `find Gandhi Nagar near me` | `places_search_text` | N→ ask (missing `query`) |
| `Navigate me to Gandhi Nagar` / `how far is Gandhi Nagar` | nav / distance | N→ missing `destination` + candidates (gold update) |
| Unique `where is` / `where's` localities | `places_search_text` | `query` filled (existing EN frame) |
| Type hospital/petrol/restaurants rows | `places_search_type` | `place_type` filled (regress) |

**Classify / cues (`assistant_eval_open_place` — report-only lift):**

| Class | Examples | Target leaf |
|-------|----------|-------------|
| where-is locality | `where is Gandhi Nagar?`, Koramangala, Indiranagar, HSR, Cubbon | `places_search_text` |
| kahan hai locality | `Gandhi Nagar kahan hai`, `Koramangala kahan hai` | `places_search_text` |
| find near me | `find Gandhi Nagar near me` | `places_search_text` |
| type Hinglish / where-type | `nazdeek hospital kahan hai`; petrol/hospital where-type | `places_search_type` |
| **Excluded** | `navigate to Gandhi Nagar with a stop at Indiranagar` | out of W3 |

### W3 procedure (normative)

```text
[spec]    Edit Spec W3/S4 notes (no resolve re-wire; P0; ambiguous→ask; query slot).
[gold]    Update open-place gold: Gandhi Nagar rows → missing required (ask path).
[frame]   Add X kahan hai → query; fix type/nazdeek near pollution.
[cue]     Add places where-is / kahan hai cues with type exclusions; unit collisions.
[bank]    Additive paraphrases; collision-first; re-precompute.
[unit]    cues + fillers + open-place gold load/exact; EN extract regress.
[verify]  Progress report W3 (no W1 clobber); EN+IN floors hold (HF skip-or-pass).
[docs]    Spec S4 Met; contracts §7 W3 live; as-built; tests/README; plan tip.
[gate]    make check && make test
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0/W1 | S1–S2 | Spec + open-place baseline | Done |
| REQ-W2-* | S3 | PlaceResolve + ask | Done @ `9532a6f` |
| REQ-W3-01 | S4 / L40 | Additive open-place bank paraphrases (`places_search_text` + minimal type) | G2 bank; V2 |
| REQ-W3-02 | S4 / L80 | Lexical cues: where-is / kahan hai → correct places leaf | G2 cues; SF5; Q2→A |
| REQ-W3-03 | S4 / L82 | Extract frames: `X kahan hai` → `query`; type path clean | G1; V3 |
| REQ-W3-04 | S4 / SF2 | Ambiguous gold = ask (missing + candidates); unique fill | Q1→A |
| REQ-W3-05 | S4 / L64–65 | Re-precompute; EN + INIT-011 IN floors hold | V2 |
| REQ-W3-06 | S4 / Q3→A | Open-place progress report vs W1 (no floor); no W1 clobber | V1; SF4 |
| REQ-W3-07 | Testing | Units green; gate green; HF skip-or-pass | Spec L145 |
| REQ-W3-08 | Traceability | Spec S4 Met; contracts live; as-built; tests/README; plan tip; Spec L116 fixed | SF1; SF6 |

---

## 2. Implementation phases

### Phase W0–W2 — **Done**

| Wave | Tip |
|------|-----|
| W0 | `7b687c0` |
| W1 | `a71e6ae` (tip `a4714ce`) — Open-Place-Baseline |
| W2 | `9532a6f` (tip `cb0050c`) — PlaceResolve; S3 Met |

### Phase W3 — Open-place bank/cues/frames — **Done**

**GOAL-W3:** Met S4 — P0 open-place bank + cues + frames; ambiguous → ask gold; unique query/place_type fill; open-place progress reported vs W1 without clobber; EN/IN regress floors hold; gate green. Does **not** claim numeric open-place acceptance floors (W5) or encoder/LLM repair.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Spec edit: W3 wave drops “wire resolve”; S4 notes P0 list, ambiguous→ask, `query`/`place_type` slots | Spec text matches locks | same |
| TASK-W3-02 | Update `args_gold_open_place.tsv`: Gandhi Nagar text/nav/distance rows → empty args + missing required (`query` or `destination`) | Unit gold load/exact green for ambiguous ask path | same |
| TASK-W3-03 | Frame: `X kahan hai` → `query` in text filler; do not steal type `nazdeek … kahan hai` | Units: four locality kahan hai fill; type hospital still `place_type` | same |
| TASK-W3-04 | Fix place/`near` pollution on `nazdeek hospital kahan hai` if still wrong | `places_search_type` extract exact on gold type rows | same |
| TASK-W3-05 | Cues: where-is → `places_search_text` with type lexicon exclusion; `kahan hai` → text or type | `test_cues` covers P0 + non-steal hospital/how-far/navigate | same |
| TASK-W3-06 | Bank: additive `where is` / locality `kahan hai` / find-near paraphrases under `places_search_text` (+ minimal type if needed); collision-first | `test_bank_collisions` + intents load green | same |
| TASK-W3-07 | Re-precompute centroids after bank hash change | `verify_precompute_hf_fixture` PASS or SKIP | same |
| TASK-W3-08 | Units: cues, fillers, open-place gold, EN `test_extract_args` smoke | Focused pytest green | same |
| TASK-W3-09 | Progress verify: measure open-place extract (+ classify if HF); write **W3 progress** report; leave W1 baseline file untouched | `Open-Place-Progress-INIT-INTENTIFIER-012-W3.md` exists; W1 file unchanged | same |
| TASK-W3-10 | Regress verify: EN `verify_assistant_eval` floors; IN `verify_assistant_eval_in` (+ extract IN if needed); skip-or-pass | Floors hold or SKIP | same |
| TASK-W3-11 | Docs: Spec S4 Met; contracts §7 bank/cues/frames **live**; as-built W3 Done; tests/README; plan tip; AGENTS/profile W0–W3 Done | Trackers aligned | same |
| TASK-W3-12 | Gate | `make check && make test` exit 0 | same |

**S4 Done checklist**

- [x] Spec W3/S4 text updated (no resolve re-wire; P0; ask gold; slots)
- [x] Open-place gold ambiguous → missing required
- [x] `X kahan hai` query frame + type path clean
- [x] Places where-is / kahan hai cues (non-steal)
- [x] Bank paraphrases + re-precompute
- [x] Units green; EN extract regress
- [x] W3 progress report written; W1 baseline untouched
- [x] EN/IN floors hold (or HF SKIP documented)
- [x] Spec/contracts/as-built/tests/README/plan tip
- [x] `make check && make test` green
- [x] **No** encoder/LLM/GeoNames/picker; **no** open-place numeric floors; **no** `navigate_with_stops` claim; **no** INIT-011 report clobber

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `docs/specification/product/INIT-INTENTIFIER-012.md` | edit — S4 Met; W3 wave text; notes |
| FILE-W3-02 | `tests/fixtures/args_gold_open_place.tsv` | edit — ambiguous ask gold |
| FILE-W3-03 | `src/intentifier/args/fillers/text.py` | edit — `kahan hai` query frame |
| FILE-W3-04 | `src/intentifier/args/fillers/place.py` | edit — if needed for nazdeek/near |
| FILE-W3-05 | `src/intentifier/cues.py` | edit — places cues |
| FILE-W3-06 | `data/intents.yaml` | edit — additive paraphrases |
| FILE-W3-07 | artifacts / centroids (repo path as today) | regenerate via precompute |
| FILE-W3-08 | `tests/unit/test_cues.py` | edit |
| FILE-W3-09 | `tests/unit/test_arg_fillers.py` | edit |
| FILE-W3-10 | `tests/unit/test_args_gold_open_place.py` | edit — ask-path expectations |
| FILE-W3-11 | `tests/unit/test_bank_collisions.py` | edit if new collision cases |
| FILE-W3-12 | `tests/verify/verify_extract_baseline_open_place.py` (± sibling) | edit — W3 progress path / no W1 clobber |
| FILE-W3-13 | `tests/verify/verify_assistant_eval_open_place.py` | edit — optional write to W3 progress |
| FILE-W3-14 | `docs/specification/reports/Open-Place-Progress-INIT-INTENTIFIER-012-W3.md` | **create** |
| FILE-W3-15 | `docs/specification/product/03-data-contracts.md` | edit — §7 W3 live + gold ask policy |
| FILE-W3-16 | `docs/specification/as-built/implementation-status.md` | edit — W3 Done |
| FILE-W3-17 | `tests/README.md` | edit — feature map |
| FILE-W3-18 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-012.md` | edit — tip |
| FILE-W3-19 | `AGENTS.md` / `00-service-profile.md` / `docs/specification/README.md` | edit — W0–W3 Done; W4–W5 Planned |

**Do not touch in W3:** `EMBEDDING_MODEL` promote; LLM repair prompts; PlaceResolve Protocol redesign; INIT-011 Dual-Acceptance / IN baseline reports; full GeoNames; Select picker TUI; `assistant_eval_open_place` row for `navigate_with_stops` as W3 success claim.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `poetry run pytest tests/unit/test_cues.py tests/unit/test_arg_fillers.py -q` | Cues + kahan hai frames |
| TEST-W3-U2 | unit | `poetry run pytest tests/unit/test_args_gold_open_place.py tests/unit/test_place_resolve_port.py -q` | Ask gold + resolve still N |
| TEST-W3-U3 | unit | `poetry run pytest tests/unit/test_bank_collisions.py tests/unit/test_extract_args.py -q` | Bank + EN gold |
| TEST-W3-U4 | unit | `make test` | Full unit green |
| TEST-W3-V1 | verify | progress open-place extract (+ classify if HF) → W3 progress md | Lift vs W1 reported; W1 file intact |
| TEST-W3-V2 | verify | `VERIFY_HF=0\|1 poetry run python -m tests.verify.verify_precompute_hf_fixture` | Centroids |
| TEST-W3-V3 | verify | `VERIFY_HF=0\|1 poetry run python -m tests.verify.verify_assistant_eval` | EN floors |
| TEST-W3-V4 | verify | `VERIFY_HF=0\|1 poetry run python -m tests.verify.verify_assistant_eval_in` | IN floors |
| TEST-W3-G | gate | `make check && make test` | W3 Done bar |

### Phase W4–W5 — stubs

| Wave | Outcome |
|------|---------|
| W4 | Multilingual encoder bake-off; remain or promote |
| W5 | LLM structured repair; open-place numeric floors; INIT Done |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W1 open-place baseline Done | P0 miss list; progress vs 75%/33.3% |
| DEP-02 | W2 PlaceResolve live | Ambiguous ask path; no re-wire |
| DEP-03 | Feasibility W3 silent defaults (this plan) | Implement start |
| DEP-04 | INIT-011 W4 bank+cues pattern | Implementation shape |
| DEP-05 | W3 bank/cues Done | W4 encoder bake-off on improved open-place leaf |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W3-01 | where-is cue steals hospital/petrol type | Type lexicon / nearest\|best exclusion in cue |
| RISK-W3-02 | kahan hai steals navigate | Trailing `\bkahan\s+hai\b` only; navigate cues stay specific (`le chalo`, `take me`, …) |
| RISK-W3-03 | Ambiguous “fill” undoes W2 ask | Gold + S4 metrics = missing + candidates |
| RISK-W3-04 | Bank collision drops EN floors | Collision-first; remeasure before Done |
| RISK-W3-05 | W1 baseline clobber | Separate W3 progress path; assert W1 file untouched in TASK-W3-09 |
| RISK-W3-06 | Scope creep to navigate_with_stops / floors | Explicit out of W3; W5 floors |

---

## 5. Out of scope

**W3:** Encoder bake-off; LLM repair; GeoNames; Devanagari; picker TUI; numeric open-place floors; PlaceResolve redesign; GPS city bias; expanding open-place fixture n; claiming `navigate_with_stops`; INIT-011 report edits; `EXTRACT_ENGINE` flip.

**Initiative later / never:** Always-on LLM classify; Indic NER default; full GeoNames in git; always-on cloud geocode.

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | **PASS** — REQ-W3-01…08; prior Done |
| P2 Every REQ ≥1 TASK | **PASS** — TASK-W3-01…12 |
| P3 Every TASK has FILE paths or docs | **PASS** — FILE-W3-01…19 |
| P4 Every TASK has done when | **PASS** |
| P5 Test TASKs name unit/verify + command | **PASS** — TEST-W3-* |
| P6 No scope beyond Spec | **PASS** — S4 only; W4–W5 deferred |
| P7 Feasibility blockers addressed | **PASS** — Q1–Q3→A; Defer Q1–Q4 locked |
| P8 Wave order / deps | **PASS** |
| P9 As-built / README in same PR | **PASS** — TASK-W3-11 |
| P10 Self-contained for fresh agent | **PASS** — locks + P0 tables + procedure + checklist |

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-08-04 | W0 Accepted; W1 Planned stub |
| 0.2 | 2026-08-04 | W1 executable plan — silent defaults |
| 0.3 | 2026-08-04 | W1 Done — open-place baseline; active_wave W2 |
| 0.4 | 2026-08-04 | W2 executable plan — PlaceResolve silent defaults (Q1–Q3→A) |
| 0.5 | 2026-08-04 | W2 Done — PlaceResolve; S3 Met; active_wave W3 |
| 0.6 | 2026-08-04 | W3 executable plan — bank/cues/frames; Q1–Q3→A silent defaults |
| 0.7 | 2026-08-04 | W3 Done — S4 Met; active_wave W4 |
