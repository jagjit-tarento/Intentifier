---
goal: INIT-INTENTIFIER-011 — W2 gazetteer + Hinglish filler frames
initiative: INIT-INTENTIFIER-011
status: Active
date_created: 2026-08-03
updated: 2026-08-03
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-011.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-011.md
adr: docs/specification/adr/ADR-010-indian-vernacular.md
---

# Implementation plan — INIT-INTENTIFIER-011

**Branch:** `feature/indian-vernacular-011`  
**Active slice:** **W3** — strong-rule synonym frames (S4); expand at `/pre-implement`.  
**W0 tip:** `1eb3b0b`  
**W1 tip:** `59e9998`  
**W2 tip:** *(record at commit)*

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-010 @ `1eb3b0b` |
| W1 | **Done** | IN gold + baseline; S2 Met @ `59e9998` |
| W2 | **Done** | Gazetteer + filler frames; S3 Met — clean_in 63.6% / asr_in 42.9% (W1 36.4% / 14.3%) |
| W3–W5 | **Stub** | Expand at `/pre-implement` per wave |

---

## W2 locked decisions (feasibility SF1–SF4 / Blocking Q1–Q3 — applied)

PM Blocking Q1–Q3 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/indian-vernacular-011` |
| Scope | **Fillers + gazetteer only** — **no** `rules_*` changes (W3) |
| Default engine | Remain `EXTRACT_ENGINE=regex`; hybrid opt-in unchanged |
| Canonical cities | **EN-gold aligned:** `bangalore`/`bengaluru`→`Bangalore`; `bombay`/`mumbai`→`Mumbai`; `madras`/`chennai`→`Chennai`; `mysore`/`mysuru`→`Mysore`; `calcutta`/`kolkata`→`Kolkata`; `gurgaon`/`gurugram`→`Gurugram`. Localities (**Indiranagar**, **Cubbon Park**, …): identity |
| Honorifics | Strip trailing `ji` / `sir` / `madam` on contact (and place if trailing) |
| Kinship | **Defer** (`papa`/`bhai` …) — not W2 |
| Clock W2 | Small filler lexicon: `kal`→`tomorrow`, `aaj`→`today`, `subah`/`shaam`/`raat`, optional `N baje`. Reminder strong-rule Hinglish → **W3** |
| Normalize hook | `extract._finalize_filled` so strong-rule **and** filler paths get alias/honorific strip |
| Alias storage | `src/intentifier/args/gazetteer_in.py` + optional `data/place_aliases_in.tsv`; cap ≤300 place rows |
| IN gold | Flip `args_json` to **canonical** where normalize applies; leave untouched slots unchanged |
| EN gold | Untouched; `test_extract_matches_gold` must stay green |
| W2 Done bar | Units green; EN hold; IN overall exact **improves** vs W1 (36.4% / 14.3%) — **no hard floor**; strong-rule miss OK |
| Progress report | `docs/specification/reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md` — **do not** overwrite W1 baseline |
| Units | Gazetteer + filler Hinglish units; keep IN load-smoke; optional exact subset for W2-covered filler rows only |
| CI Done | `make check && make test` without spaCy |
| Out of W2 | `rules_*`, bank/cues, `assistant_eval_in`, kinship, Devanagari, default hybrid flip |

### W2 procedure (normative)

```text
[gazetteer] Add gazetteer_in (+ optional TSV): city aliases + honorific strip.
[hook]      Call normalize from _finalize_filled (after enum validators).
[frames]    Hinglish synonyms in place.py / text.py (contact) / clock.py
            — anchored (ko call, ke paas, mein …); avoid bare se/mein greed.
[gold]      Flip IN clean+ASR args_json to canonical where normalize applies.
[unit]      test_gazetteer_in + extender test_arg_fillers; EN exact hold.
[verify]    Run verify_extract_baseline_in → write Extract-Progress-IN-…-W2.md
            (or extend verifier to accept report path); keep W1 baseline file.
[docs]      Contracts gazetteer live; Spec S3 Met; as-built; tests/README; plan tip.
[gate]      make check && make test
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W1 | S1–S2 | Prior waves | Done @ `1eb3b0b` / `59e9998` |
| REQ-W2-01 | S3 | Tiny IN gazetteer + honorific strip on regex path | SF1; G1 |
| REQ-W2-02 | S3 | Hook normalize in `_finalize_filled` | G1; ADR-010 |
| REQ-W2-03 | S3 | Place / contact / clock Hinglish filler frames | SF3–SF4 |
| REQ-W2-04 | S3 / contracts | Flip IN gold to canonical where normalize applies; EN gold hold | SF1 |
| REQ-W2-05 | S3 | Units green (gazetteer + frames); no spaCy required | V2–V3 |
| REQ-W2-06 | S3 | Progress report vs W1 baseline (exact improves; no hard floor) | V1; SF4 |
| REQ-W2-07 | Traceability | Spec S3 Met; as-built; tests/README; plan tip | F5/F6 |

---

## 2. Implementation phases

### Phase W0–W1 — **Done**

| Wave | Tip |
|------|-----|
| W0 | `@1eb3b0b` |
| W1 | `@59e9998` (tip record `ae35f57`) — clean_in exact 36.4%; asr_in 14.3% |

### Phase W2 — Gazetteer + filler frames — **Done** (S3 Met)

**GOAL-W2:** Met S3 — gazetteer + honorific strip + Hinglish place/contact/clock frames on default regex path; IN gold canonical where applicable; units green; EN exact hold; progress report shows overall exact improvement; **no** `rules_*` changes.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Add `gazetteer_in` module (+ optional `data/place_aliases_in.tsv`) with locked city aliases + honorific strip; phones opaque | Unit: alias→canonical + strip `ji`; cap documented | `feature/indian-vernacular-011` |
| TASK-W2-02 | Call gazetteer normalize from `_finalize_filled` (after enum validators) | Alias normalize on strong-rule + filler paths (`Bangalore`/`Mysore`/…); EN exact hold | same |
| TASK-W2-03 | Extend `fillers/place.py` with anchored Hinglish (e.g. `ke paas` / `paas` / `nazdeek` / `mein` location; avoid breaking EN) | Filler units for place Hinglish; EN place units still pass | same |
| TASK-W2-04 | Extend contact in `fillers/text.py`: `X ko (call\|phone) (karo\|lagao)`; honorific via gazetteer | Units for `Neha ko call karo` → contact `Neha` | same |
| TASK-W2-05 | Extend `fillers/clock.py` with small lexicon (`kal`/`aaj`/`subah`/`shaam`/`raat`/`baje`) — not reminder strong-rule rewrite | Clock filler units; EN clock units pass | same |
| TASK-W2-06 | Flip `args_gold_in.tsv` + `args_gold_asr_in.tsv` to canonical where normalize applies; keep load-smoke; optional exact subset for W2-covered filler rows only | Fixtures match post-normalize; EN `test_extract_matches_gold` green | same |
| TASK-W2-07 | Write/run progress verify → `Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md` (W1 baseline file untouched); overall exact > W1 | Report committed; Decision = W2 progress; remain regex | same |
| TASK-W2-08 | Docs: contracts gazetteer **live** + alias path; Spec S3 Met + revision; as-built W2; tests/README; plan tip | Trackers say W2 Done / S3 Met | same |
| TASK-W2-09 | Gate | `make check && make test` exit 0 | same |

**S3 Done checklist**

- [x] `gazetteer_in` + honorific strip + `_finalize_filled` hook
- [x] Place/contact/clock Hinglish filler frames + units
- [x] IN gold flipped where normalize applies; EN gold green
- [x] Progress report W2 (W1 baseline preserved); overall exact improved (63.6% / 42.9%)
- [x] Spec S3 Met; as-built; tests/README; plan tip
- [x] `make check && make test` green
- [x] **No** `rules_*` / bank / cues edits

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/args/gazetteer_in.py` | **create** |
| FILE-W2-02 | `data/place_aliases_in.tsv` (optional) | **create** if not inline-only |
| FILE-W2-03 | `src/intentifier/args/extract.py` | edit — `_finalize_filled` normalize |
| FILE-W2-04 | `src/intentifier/args/fillers/place.py` | edit — Hinglish frames |
| FILE-W2-05 | `src/intentifier/args/fillers/text.py` | edit — contact Hinglish |
| FILE-W2-06 | `src/intentifier/args/fillers/clock.py` | edit — small lexicon |
| FILE-W2-07 | `src/intentifier/args/__init__.py` | edit if exporting helpers |
| FILE-W2-08 | `tests/unit/test_gazetteer_in.py` | **create** |
| FILE-W2-09 | `tests/unit/test_arg_fillers.py` | edit — Hinglish cases |
| FILE-W2-10 | `tests/fixtures/args_gold_in.tsv` | edit — canonical flip |
| FILE-W2-11 | `tests/fixtures/args_gold_asr_in.tsv` | edit — canonical flip |
| FILE-W2-12 | `tests/unit/test_args_gold_in.py` | edit optional — exact subset |
| FILE-W2-13 | `tests/verify/verify_extract_baseline_in.py` | edit — optional progress report path / CLI |
| FILE-W2-14 | `docs/specification/reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md` | **create** |
| FILE-W2-15 | `docs/specification/product/03-data-contracts.md` | edit — gazetteer live |
| FILE-W2-16 | `docs/specification/product/INIT-INTENTIFIER-011.md` | edit — S3 Met |
| FILE-W2-17 | `docs/specification/as-built/implementation-status.md` | edit — W2 Done |
| FILE-W2-18 | `tests/README.md` | edit — W2 feature map |
| FILE-W2-19 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-011.md` | edit — tip |
| FILE-W2-20 | `AGENTS.md` / `00-service-profile.md` | edit — W0–W2 Done status |

**Do not touch in W2:** `rules_navigate.py`, `rules_distance.py`, `rules_reminder.py`, `data/intents.yaml`, `cues.py`, EN `args_gold.tsv`, `verify_extract_bakeoff.py` W6 path.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_gazetteer_in.py tests/unit/test_arg_fillers.py -q` | aliases + Hinglish frames |
| TEST-W2-U2 | unit | `poetry run pytest tests/unit/test_extract_args.py tests/unit/test_args_gold_in.py -q` | EN exact + IN smoke |
| TEST-W2-U3 | unit | `make test` | full regress without spaCy |
| TEST-W2-V1 | live | `poetry run python -m tests.verify.verify_extract_baseline_in` (progress path) | W2 progress report; exact ↑ |
| TEST-W2-V2 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | exit 0 |
| TEST-W2-G | gate | `make check && make test` | W2 Done bar |

### Phase W3–W5 — **Stub**

| Wave | Goal (spec) | Expand when |
|------|-------------|-------------|
| W3 | Strong-rule synonym frames (S4); EN+IN strong-rule exact | After W2 tip |
| W4 | Bank paraphrases + cues; EN floors hold (S5) | After W3 |
| W5 | `assistant_eval_in` + dual acceptance; Done (S6) | After W4 |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W2-01 | W1 tip `59e9998` | W2 start |
| DEP-W2-02 | TASK-W2-01 gazetteer | TASK-W2-02…06 |
| DEP-W2-03 | TASK-W2-02…05 | TASK-W2-06 gold flip |
| DEP-W2-04 | TASK-W2-01…06 | TASK-W2-07 progress report |
| DEP-W2-05 | TASK-W2-01…07 | TASK-W2-08 docs |
| DEP-W2-06 | W2 tip | W3 `/pre-implement` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W2-01 | Greedy Hinglish frames → false-complete | Anchored patterns; watch FC in progress report |
| RISK-W2-02 | Treating strong-rule miss as W2 FAIL | Done bar = filler/normalize delta only (SF4) |
| RISK-W2-03 | Canonical flip without normalize → depressed exact | Flip only keys gazetteer touches; hook before remeasure |
| RISK-W2-04 | EN place/contact regress | Keep EN filler units; `test_extract_matches_gold` gate |
| RISK-W2-05 | Honorific strip damages names | Trailing token strip only |

---

## 5. Out of scope (W2)

- `rules_*` synonym frames (W3)
- Bank paraphrases / cues / re-precompute (W4)
- `assistant_eval_in` / classify floors (W5)
- Kinship normalize; Devanagari; Indic NER; multilingual embedder
- Default `EXTRACT_ENGINE` flip; GeoNames dump
- Hard IN exact CI floor for all IN gold rows

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W2-01…07 (+ prior Done) |
| P2 Every REQ ≥1 TASK | PASS — TASK-W2-01…09 |
| P3 Every TASK has FILE paths | PASS — FILE-W2-01…20 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W2-* |
| P6 No scope beyond Spec | PASS — S3 only; rules_* OOS |
| P7 Feasibility blockers | PASS — Q1–Q3 locked to recommended defaults |
| P8 Wave order / deps | PASS — DEP-W2-* |
| P9 As-built / README in PR | PASS — TASK-W2-08 |
| P10 Self-contained | PASS — locks + procedure + commands |

---

## Fresh-agent W2 start

1. Read Spec S3 + W2 locks + Feasibility SF1–SF4.  
2. Implement gazetteer + `_finalize_filled` hook.  
3. Add filler Hinglish frames (place/contact/clock).  
4. Flip IN gold to canonical where normalize applies.  
5. Units + progress report (keep W1 baseline).  
6. Docs S3 Met; `make check && make test`; record tip SHA.
