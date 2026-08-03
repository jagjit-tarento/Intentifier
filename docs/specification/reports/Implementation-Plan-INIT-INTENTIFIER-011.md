---
goal: INIT-INTENTIFIER-011 — Indian vernacular readiness (Latin Hinglish)
initiative: INIT-INTENTIFIER-011
status: Active
date_created: 2026-08-03
updated: 2026-08-03
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-011.md
feasibility_report: (per-wave before implement; W0 Spec Accepted)
adr: docs/specification/adr/ADR-010-indian-vernacular.md
---

# Implementation plan — INIT-INTENTIFIER-011

**Branch:** `feature/indian-vernacular-011`  
**Active slice:** **W1** — IN extract gold + baseline miss report (after W0 Spec Accept).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-010 Accepted (this commit) |
| W1 | **Planned** | `args_gold_in` + `args_gold_asr_in` + baseline report |
| W2 | **Planned** | Gazetteer + filler Hinglish frames |
| W3 | **Planned** | Strong-rule synonym frames |
| W4 | **Planned** | Bank paraphrases + cues; EN floors hold |
| W5 | **Planned** | `assistant_eval_in` + dual acceptance + Done |

---

## Locked decisions (W0 — apply all waves)

| Topic | Lock |
|-------|------|
| Branch | `feature/indian-vernacular-011` |
| Script | Latin / romanized Hinglish only; Devanagari OOS |
| Mechanism | Regex + tiny gazetteer; **no** new model |
| Default engine | Remain `regex`; hybrid opt-in unchanged |
| Place gold | Canonical alias forms after normalize |
| EN floors | intent ≥90% / capability ≥92% must hold |
| IN classify floors (W5 start) | intent ≥80% / capability ≥85% unless W1/W4 evidence amends plan |
| P0 intents | `navigate_direct`, `distance`, `set_reminder` |
| P1 intents | traffic/transit, places search (+ on_route), `music_play`, `make_call`, `current_weather`, `rain_forecast` |
| Ask copy | English remain |
| CI Done | `make check && make test` without spaCy |

---

## Wave stubs (expand at `/pre-implement` per wave)

### W1 — Measure

| Deliverable | Path / note |
|-------------|-------------|
| Clean IN gold | `tests/fixtures/args_gold_in.tsv` (~20 rows; P0/P1) |
| ASR IN gold | `tests/fixtures/args_gold_asr_in.tsv` (~12 rows) |
| Baseline report | `docs/specification/reports/Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md` — exact/completeness/false-complete vs current regex |
| Contracts | Mark IN fixtures Planned→live in §7 |
| Gate | EN `args_gold` / `args_gold_asr` still green; units load IN fixtures |

Example utterance themes: `le chalo …`, `… se … kitna door`, `… ko call karo`, `… ji`, `… ke paas`, `kal subah … baje`, `+91 …`.

### W2 — Gazetteer + fillers

| Deliverable | Path / note |
|-------------|-------------|
| Gazetteer module | `src/intentifier/args/gazetteer_in.py` and/or `data/place_aliases_in.tsv` |
| Fillers | `fillers/place.py`, `fillers/text.py`, `fillers/clock.py` |
| Units | Normalize + Hinglish frame tests |
| Hybrid note | Document gazetteer before spaCy (ADR-010); no spaCy promote |

### W3 — Strong rules

| Deliverable | Path / note |
|-------------|-------------|
| Rules | `rules_navigate.py`, `rules_distance.py`, `rules_reminder.py` |
| Gate | EN strong-rule exact 100% + new IN strong-rule gold rows |

### W4 — Bank + cues

| Deliverable | Path / note |
|-------------|-------------|
| Bank | `data/intents.yaml` P0/P1 Hinglish paraphrases; re-precompute |
| Cues | `src/intentifier/cues.py` + `tests/unit/test_cues.py` |
| Report | `Bank-Hygiene-IN-INIT-INTENTIFIER-011-W4.md` |
| Gate | EN `assistant_eval` floors hold |

### W5 — Dual acceptance + close

| Deliverable | Path / note |
|-------------|-------------|
| IN classify suite | `tests/fixtures/assistant_eval_in.tsv` |
| Reports | IN extract bake-off rollup + Bank-Hygiene / acceptance |
| Verify | Wire IN fixtures into verify harness as needed |
| Close | Spec S6 Met; INIT **Done**; AGENTS Active none; as-built Done |

---

## 1. Requirements (REQ) — W0

| ID | Source | Summary |
|----|--------|---------|
| REQ-W0-01 | S1 | Spec + ADR-010 Accepted; trackers Active INIT-011 |
| REQ-W1-01 | S2 | IN gold fixtures + baseline report |
| REQ-W2-01 | S3 | Gazetteer + filler frames |
| REQ-W3-01 | S4 | Strong-rule synonyms |
| REQ-W4-01 | S5 | Bank + cues; EN hold |
| REQ-W5-01 | S6 | Dual acceptance; Done |

---

## Out of initiative (remind)

Indic NER / multilingual embedder / Devanagari / localized ask copy / GeoNames / default hybrid flip — see Spec OOS. Candidate for **INIT-012+** only after W5 evidence.
