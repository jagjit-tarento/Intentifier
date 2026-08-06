---
goal: INIT-INTENTIFIER-011 — W5 dual IN acceptance + INIT Done
initiative: INIT-INTENTIFIER-011
status: Done
date_created: 2026-08-03
updated: 2026-08-03
active_wave: none
source_spec: docs/specification/product/INIT-INTENTIFIER-011.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-011.md
adr: docs/specification/adr/ADR-010-indian-vernacular.md
---

# Implementation plan — INIT-INTENTIFIER-011

**Branch:** `feature/indian-vernacular-011`  
**Active slice:** none — INIT Done (W0–W5; S1–S6 Met).  
**W0 tip:** `1eb3b0b`  
**W1 tip:** `59e9998`  
**W2 tip:** `8b3e4d1`  
**W3 tip:** `6ea35a1`  
**W4 tip:** `c4a0944`  
**W5 tip:** (deliver commit — dual acceptance; S6 Met)

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-010 @ `1eb3b0b` |
| W1 | **Done** | IN gold + baseline; S2 Met @ `59e9998` |
| W2 | **Done** | Gazetteer + filler frames; S3 Met @ `8b3e4d1` |
| W3 | **Done** | Strong-rule Hinglish; S4 Met @ `6ea35a1` |
| W4 | **Done** | Bank + P0 cues; S5 Met @ `c4a0944` — EN eval 96.5% / 98.2% |
| W5 | **Done** | Dual acceptance; S6 Met — IN classify 100%/100%; extract 100%/100%; EN 96.5%/98.2% |

---

## W5 locked decisions (feasibility SF1–SF5 / Blocking Q1–Q4 — applied)

PM Blocking Q1–Q4 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/indian-vernacular-011` |
| Scope | Dual IN acceptance + close — **additive** `assistant_eval_in`; optional small `music_play` Hinglish filler; no bank/cue reopen beyond music extract; no EN suite replace |
| `assistant_eval_in` | Same §5f columns as EN; ≥**20** Latin-Hinglish rows; ≥1 row each for P0 (`navigate_direct`, `distance`, `set_reminder`) + locked P1 (`traffic`, `transit_directions`, `places_search_text`, `places_search_type`, `music_play`, `make_call`, `current_weather`, `rain_forecast`); not required to cover all 17 capabilities |
| IN classify floors | intent ≥**80%** / capability ≥**85%** when HF on |
| IN extract floors | overall exact ≥**90%** on clean_in **and** asr_in; strong-rule exact **100%** both; FC report-only |
| Music | **Add** `gaana chalao` (+ close) track/query frame on regex `music_play` filler so IN gold music rows exact |
| Verify classify | Sibling `tests/verify/verify_assistant_eval_in.py`; register in `verify_all`; intent/cap only (no route/args floor in W5) |
| Verify extract | Extend `verify_extract_baseline_in` for W5 acceptance path (default or `INIT011_IN_REPORT=w5`) writing dual/extract section without clobbering W1–W3 |
| Dual report | `docs/specification/reports/Dual-Acceptance-INIT-INTENTIFIER-011-W5.md` — EN floors + IN classify + IN extract + remain `regex` |
| EN regress | `assistant_eval.tsv` untouched; `verify_assistant_eval` still ≥90%/≥92% |
| Close | Spec Status **Done** / S6 Met; as-built INIT-011 **Done**; AGENTS Active → none (list Done); contracts `assistant_eval_in` **live**; profile Done |
| CI | `make check && make test` without spaCy; HF verifies skip-or-pass when `VERIFY_HF=0` |
| Out of W5 | Devanagari; Indic NER; multilingual embedder; default hybrid flip; soft re-rank; replacing EN eval |

### W5 procedure (normative)

```text
[music]  Optional-but-locked: gaana chalao filler → IN music gold exact.
[eval]   Author assistant_eval_in.tsv (≥20; P0+P1 coverage).
[unit]   Load-smoke for assistant_eval_in; music filler unit; EN suites untouched.
[verify] verify_assistant_eval_in (floors 80%/85%); EN verify_assistant_eval hold;
         verify_extract_baseline_in W5 path (overall ≥90%; strong-rule 100%).
[report] Write Dual-Acceptance-INIT-INTENTIFIER-011-W5.md
[docs]   Spec Done; contracts live; as-built Done; AGENTS/profile; tests/README; tip.
[gate]   make check && make test
```

**P0+P1 leaves that must appear in `assistant_eval_in` (≥1 utterance each):**

`navigate_direct`, `distance`, `set_reminder`, `traffic`, `transit_directions`, `places_search_text`, `places_search_type`, `music_play`, `make_call`, `current_weather`, `rain_forecast`

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W4 | S1–S5 | Prior waves | Done through `c4a0944` |
| REQ-W5-01 | S6 | `assistant_eval_in.tsv` (≥20; P0+P1 coverage) | SF3 |
| REQ-W5-02 | S6 | IN classify floors ≥80% / ≥85% (HF) | SF1 |
| REQ-W5-03 | S6 | IN extract floors overall ≥90% + strong-rule 100% | SF2 |
| REQ-W5-04 | S6 / cleanliness | `gaana chalao` music filler so IN music gold exact | SF2; Q4 |
| REQ-W5-05 | S6 | Dual-acceptance report; EN floors remeasure hold | SF5; V4 |
| REQ-W5-06 | S6 | Units + gate without spaCy | V3 |
| REQ-W5-07 | Traceability | Spec/as-built/contracts/AGENTS/profile Done; plan tip | F5/F6 |

---

## 2. Implementation phases

### Phase W0–W4 — **Done**

| Wave | Tip |
|------|-----|
| W0–W3 | `@1eb3b0b` … `@6ea35a1` — extract vernacular Met |
| W4 | `@c4a0944` (tip record `56a90a1`) — bank+cues; EN 96.5%/98.2% |

### Phase W5 — Dual acceptance + Done — **Done**

**GOAL-W5:** Met S6 — IN classify suite + floors; IN extract floors; music Hinglish exact; dual-acceptance report; EN floors hold; INIT-011 **Done**; gate green.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Add `gaana chalao` (+ close) Hinglish frame in `fillers/text.py` for `music_play` track/query | IN gold music rows exact; EN music gold still green | `feature/indian-vernacular-011` |
| TASK-W5-02 | Create `tests/fixtures/assistant_eval_in.tsv` (≥20; P0+P1 ≥1 each; §5f header) | Loader accepts; intents exist in bank | same |
| TASK-W5-03 | Add `tests/verify/verify_assistant_eval_in.py` (floors 80%/85%); register in `verify_all` | `VERIFY_HF=1` PASS/FAIL on floors; `VERIFY_HF=0` SKIP | same |
| TASK-W5-04 | Extend `verify_extract_baseline_in` for W5 acceptance path + overall ≥90% / strong-rule 100% gates; do not clobber W1–W3 files by default | W5 report path or dual report section; PASS | same |
| TASK-W5-05 | Unit: `test_assistant_eval_in` load-smoke (+ music filler unit); keep EN suite units | Focused pytest green | same |
| TASK-W5-06 | Remeasure EN: `VERIFY_HF=1 verify_assistant_eval` | ≥90% / ≥92% | same |
| TASK-W5-07 | Remeasure IN classify + extract; write `Dual-Acceptance-INIT-INTENTIFIER-011-W5.md` | Report committed; Decision = dual acceptance / INIT Done; remain regex | same |
| TASK-W5-08 | Docs close: Spec S6 Met + Status Done; contracts §7 live; as-built Done; AGENTS Active cleared; profile; tests/README; plan tip | Trackers say INIT-011 Done | same |
| TASK-W5-09 | Gate | `make check && make test` exit 0 | same |

**S6 Done checklist**

- [ ] `gaana chalao` music filler; IN music gold exact
- [ ] `assistant_eval_in.tsv` (≥20; P0+P1 coverage)
- [ ] `verify_assistant_eval_in` floors ≥80%/≥85% (HF)
- [ ] IN extract overall ≥90% + strong-rule 100% (both suites)
- [ ] Dual-acceptance report; EN floors hold
- [ ] Spec/as-built/contracts/AGENTS/profile Done
- [ ] `make check && make test` green
- [ ] **No** EN eval replace / Devanagari / hybrid default flip

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/args/fillers/text.py` | edit — `gaana chalao` music frame |
| FILE-W5-02 | `tests/unit/test_arg_fillers.py` | edit — music Hinglish unit |
| FILE-W5-03 | `tests/fixtures/assistant_eval_in.tsv` | **create** |
| FILE-W5-04 | `tests/unit/test_assistant_eval_in.py` | **create** — load-smoke |
| FILE-W5-05 | `tests/verify/verify_assistant_eval_in.py` | **create** |
| FILE-W5-06 | `tests/verify/verify_all.py` | edit — register IN eval |
| FILE-W5-07 | `tests/verify/verify_extract_baseline_in.py` | edit — W5 path + floors |
| FILE-W5-08 | `docs/specification/reports/Dual-Acceptance-INIT-INTENTIFIER-011-W5.md` | **create** |
| FILE-W5-09 | `docs/specification/product/INIT-INTENTIFIER-011.md` | edit — S6 Met; Status Done |
| FILE-W5-10 | `docs/specification/product/03-data-contracts.md` | edit — `assistant_eval_in` live |
| FILE-W5-11 | `docs/specification/as-built/implementation-status.md` | edit — INIT-011 Done |
| FILE-W5-12 | `AGENTS.md` / `00-service-profile.md` | edit — Active cleared / Done |
| FILE-W5-13 | `tests/README.md` | edit — W5 feature map |
| FILE-W5-14 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-011.md` | edit — tip |

**Do not touch in W5:** EN `assistant_eval.tsv` contents; default `EXTRACT_ENGINE`; bank mass rewrite; Devanagari; Indic NER; soft re-rank.

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U1 | unit | `poetry run pytest tests/unit/test_arg_fillers.py tests/unit/test_assistant_eval_in.py -q` | music + IN eval load |
| TEST-W5-U2 | unit | `poetry run pytest tests/unit/test_assistant_eval_suite.py tests/unit/test_extract_args.py -q` | EN suite + EN gold hold |
| TEST-W5-U3 | unit | `make test` | full regress |
| TEST-W5-V1 | live | `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval_in` | IN classify floors |
| TEST-W5-V2 | live | `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` | EN floors hold |
| TEST-W5-V3 | live | `poetry run python -m tests.verify.verify_extract_baseline_in` (W5 path) | IN extract floors |
| TEST-W5-V4 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | aggregator |
| TEST-W5-G | gate | `make check && make test` | W5 Done bar |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W5-01 | W4 tip `c4a0944` | W5 start |
| DEP-W5-02 | TASK-W5-01 music (if before extract gate) | TASK-W5-04 extract floor |
| DEP-W5-03 | TASK-W5-02 fixture | TASK-W5-03/05 verify+unit |
| DEP-W5-04 | TASK-W5-01…04 | TASK-W5-06/07 remeasure + report |
| DEP-W5-05 | TASK-W5-01…07 | TASK-W5-08 docs |
| DEP-W5-06 | TASK-W5-01…08 | TASK-W5-09 gate |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W5-01 | IN classify below 80%/85% | Author cues-aligned P0/P1 Hinglish eval; rely on W4 bank/cues |
| RISK-W5-02 | Greedy music `chalao` steals non-music | Anchor `gaana chalao` / play-on-platform patterns; EN music gold gate |
| RISK-W5-03 | Clobber W1–W3 / EN bake-off reports | Separate dual-acceptance file; restore timing noise |
| RISK-W5-04 | Scope creep into full 17-cap IN suite | P0+P1 coverage lock only |

---

## 5. Out of scope (W5)

- Devanagari / Indic NER / multilingual embedder / soft re-rank
- Replacing EN `assistant_eval.tsv` or raising EN floors
- Default `EXTRACT_ENGINE=hybrid`
- Full GeoNames; all 63 intents vernacular-complete
- Localized ask/LLM copy

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W5-01…07 (+ prior Done) |
| P2 Every REQ ≥1 TASK | PASS — TASK-W5-01…09 |
| P3 Every TASK has FILE paths | PASS — FILE-W5-01…14 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W5-* |
| P6 No scope beyond Spec | PASS — S6 only |
| P7 Feasibility blockers | PASS — Q1–Q4 locked to recommended defaults (A/A/A/A) |
| P8 Wave order / deps | PASS — DEP-W5-* |
| P9 As-built / README in PR | PASS — TASK-W5-08 |
| P10 Self-contained | PASS — locks + leaf list + commands |

---

## Fresh-agent W5 start

1. Read Spec S6 + W5 locks + Feasibility SF1–SF5.  
2. Ship `gaana chalao` music filler; confirm IN extract floors.  
3. Author `assistant_eval_in.tsv`; add verify_assistant_eval_in + register.  
4. Dual-acceptance report; EN floors remeasure hold.  
5. Docs Done close; `make check && make test`; record tip SHA.
