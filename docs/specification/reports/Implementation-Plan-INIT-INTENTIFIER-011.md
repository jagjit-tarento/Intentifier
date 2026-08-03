---
goal: INIT-INTENTIFIER-011 — W3 strong-rule Hinglish synonym frames
initiative: INIT-INTENTIFIER-011
status: Active
date_created: 2026-08-03
updated: 2026-08-03
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-011.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-011.md
adr: docs/specification/adr/ADR-010-indian-vernacular.md
---

# Implementation plan — INIT-INTENTIFIER-011

**Branch:** `feature/indian-vernacular-011`  
**Active slice:** **W4** — bank paraphrases + Hinglish cues (S5); expand at `/pre-implement`.  
**W0 tip:** `1eb3b0b`  
**W1 tip:** `59e9998`  
**W2 tip:** `8b3e4d1`  
**W3 tip:** `6ea35a1`

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-010 @ `1eb3b0b` |
| W1 | **Done** | IN gold + baseline; S2 Met @ `59e9998` |
| W2 | **Done** | Gazetteer + filler frames; S3 Met @ `8b3e4d1` — clean_in 63.6% / asr_in 42.9% |
| W3 | **Done** | Strong-rule Hinglish; S4 Met @ `6ea35a1` — strong-rule 100%/100%; overall 95.5% / 92.9% |
| W4–W5 | **Stub** | Expand at `/pre-implement` per wave |

---

## W3 locked decisions (feasibility SF1–SF4 / Blocking Q1–Q3 — applied)

PM Blocking Q1–Q3 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/indian-vernacular-011` |
| Scope | **`rules_navigate` / `rules_distance` / `rules_reminder` only** — no bank/cues; no filler-only leaves (`music_play`) |
| Default engine | Remain `EXTRACT_ENGINE=regex`; hybrid opt-in unchanged; S4 Met **must** hit on regex (no hybrid on-miss dependency) |
| Reminder `time` | **Surface** Hinglish as captured (match current IN gold: `kal subah 7 baje`, `aaj shaam`); do **not** run through `fillers/clock.py` `_HINGLISH_MAP` |
| Reminder task | After `yaad dilana` / `yaad dilaana` (allow spelling variant); strip trailing punct; no English `to` required |
| Navigate frames | Gold-covering: `le chalo X`, `chalo X`, `mujhe X le chalo` (+ close variants only if units need); preserve case; keep `_INVALID_DEST` |
| Distance frames | `X se Y kitna door` (+ optional `hai`); origin=`X` destination=`Y`; gazetteer normalize after via existing `_finalize_filled` |
| Casing | **Preserve utterance case** for non-alias places (ASR lowercase localities stay lowercase) |
| Synonym breadth | **Gold-covering set first**; defer `le jao` / `kitni door` / `yaad dilao` unless needed for units |
| EN hold | `test_extract_matches_gold` stays green (100% on committed EN gold) |
| IN Done bar | Strong-rule slice exact **100%** on clean_in (n=10) + asr_in (n=7); overall exact **report-only** improve; FC watch report-only |
| Progress report | `docs/specification/reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md` — **do not** overwrite W1 baseline or W2 progress |
| Verify gate | Default `verify_extract_baseline_in` → W3 report; fail if strong-rule exact &lt; 100% on either suite |
| Units | New `tests/unit/test_rules_in.py` (or equivalent) for Hinglish frames; keep IN load-smoke; no full-suite exact in unit |
| CI Done | `make check && make test` without spaCy |
| Out of W3 | Bank, cues, re-precompute, `assistant_eval_in`, kinship, Devanagari, filler-only Hinglish, default hybrid flip |

### W3 procedure (normative)

```text
[nav]    Extend rules_navigate: le chalo X / chalo X / mujhe X le chalo (preserve case).
[dist]   Extend rules_distance: X se Y kitna door [hai]; origin=X dest=Y.
[remind] Extend rules_reminder: (time…) yaad dilana|dilaana (task); surface time; xor time/delay unchanged.
[unit]   test_rules_in Hinglish cases + EN test_extract_matches_gold hold.
[verify] verify_extract_baseline_in → Extract-Progress-IN-…-W3.md; strong-rule 100%.
[docs]   Spec S4 Met; as-built; tests/README; plan tip; AGENTS/profile status.
[gate]   make check && make test
```

**Gold-covering utterances (must exact after W3):**

| Suite | Utterance | Intent | Expected (summary) |
|-------|-----------|--------|--------------------|
| clean | `le chalo Indiranagar` | navigate_direct | destination=`Indiranagar` |
| clean | `chalo Cubbon Park` | navigate_direct | destination=`Cubbon Park` |
| clean | `mujhe airport le chalo` | navigate_direct | destination=`airport` |
| clean | `mysore se bangalore kitna door` | distance | origin=`Mysore` destination=`Bangalore` |
| clean | `bangalore se chennai kitna door hai` | distance | origin=`Bangalore` destination=`Chennai` |
| clean | `kal subah 7 baje yaad dilana call mom` | set_reminder | task=`call mom` time=`kal subah 7 baje` |
| clean | `aaj shaam ko yaad dilana buy milk` | set_reminder | task=`buy milk` time=`aaj shaam` |
| asr | same seven Hinglish rows (lowercase localities where gold says so) | … | match `args_gold_asr_in.tsv` |

EN-shaped strong-rule rows already in IN gold must continue to exact (contribute to 100% slice).

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W2 | S1–S3 | Prior waves | Done @ `1eb3b0b` / `59e9998` / `8b3e4d1` |
| REQ-W3-01 | S4 | Hinglish synonym frames in `rules_navigate` | G1; SF3 |
| REQ-W3-02 | S4 | Hinglish synonym frames in `rules_distance` | G1 |
| REQ-W3-03 | S4 | Hinglish synonym frames in `rules_reminder` (surface time) | SF1 |
| REQ-W3-04 | S4 | EN strong-rule / EN gold exact hold | V4; EN hold lock |
| REQ-W3-05 | S4 | IN strong-rule slice exact 100% (clean + asr) | SF2 |
| REQ-W3-06 | S4 | Units for Hinglish frames; no spaCy required | V2–V3 |
| REQ-W3-07 | S4 | W3 progress report; W1/W2 reports preserved | V1 |
| REQ-W3-08 | Traceability | Spec S4 Met; as-built; tests/README; plan tip | F5/F6; G3 |

---

## 2. Implementation phases

### Phase W0–W2 — **Done**

| Wave | Tip | Note |
|------|-----|------|
| W0 | `@1eb3b0b` | Spec + ADR-010 |
| W1 | `@59e9998` (tip record `ae35f57`) | clean_in 36.4%; asr_in 14.3% |
| W2 | `@8b3e4d1` (tip record `2707d76`) | gazetteer + fillers; overall 63.6% / 42.9%; strong-rule 30% / 0% |

### Phase W3 — Strong-rule synonym frames — **Done** (S4 Met)

**GOAL-W3:** Met S4 — Hinglish synonym frames on `navigate_direct` / `distance` / `set_reminder` regex SSOT; EN gold exact hold; IN strong-rule slice exact 100% on clean_in + asr_in; W3 progress report; units green; **no** bank/cues/filler-primary edits.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Extend `rules_navigate.py` with gold-covering Hinglish frames; preserve case; keep invalid dest | Units: three clean nav utterances fill destination; EN nav gold still exact | `feature/indian-vernacular-011` |
| TASK-W3-02 | Extend `rules_distance.py` with `X se Y kitna door` (+ optional `hai`); origin/dest order locked | Units: mysore/bangalore + bangalore/chennai rows; EN distance gold exact | same |
| TASK-W3-03 | Extend `rules_reminder.py` with `yaad dilana`/`dilaana` + surface time capture; task after verb; do not map time via `_HINGLISH_MAP`; xor time/delay unchanged | Units: both reminder IN rows exact args; EN reminder gold exact | same |
| TASK-W3-04 | Add `tests/unit/test_rules_in.py` (Hinglish rule cases only — not full IN suite exact) | Focused pytest green | same |
| TASK-W3-05 | Extend `verify_extract_baseline_in`: default report → W3 progress path; gate strong-rule exact ≥ 1.0 on both suites; keep `INIT011_IN_REPORT=w1\|w2` for prior rewrites | `poetry run python -m tests.verify.verify_extract_baseline_in` PASS; writes W3 report | same |
| TASK-W3-06 | Run progress verify; commit `Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md` | Strong-rule 100%/100%; Decision = W3 progress; remain regex; W1/W2 files untouched | same |
| TASK-W3-07 | Docs: Spec S4 Met + revision; as-built W3; tests/README; AGENTS + `00-service-profile` status; plan tip | Trackers say W3 Done / S4 Met | same |
| TASK-W3-08 | Gate | `make check && make test` exit 0 | same |

**S4 Done checklist**

- [x] Navigate / distance / reminder Hinglish frames on regex SSOT
- [x] Surface reminder time (no clock EN map in rule)
- [x] EN `test_extract_matches_gold` green
- [x] IN strong-rule slice exact 100% clean_in + asr_in
- [x] W3 progress report (W1/W2 preserved)
- [x] Spec S4 Met; as-built; tests/README; plan tip
- [x] `make check && make test` green
- [x] **No** bank / cues / `intents.yaml` / filler-primary / EN bake-off Decision clobber

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/args/rules_navigate.py` | edit — Hinglish nav frames |
| FILE-W3-02 | `src/intentifier/args/rules_distance.py` | edit — `se…kitna door` |
| FILE-W3-03 | `src/intentifier/args/rules_reminder.py` | edit — `yaad dilana` + surface time |
| FILE-W3-04 | `tests/unit/test_rules_in.py` | **create** |
| FILE-W3-05 | `tests/unit/test_extract_args.py` | touch only if needed for EN edge (prefer leave) |
| FILE-W3-06 | `tests/verify/verify_extract_baseline_in.py` | edit — W3 report path + strong-rule gate |
| FILE-W3-07 | `docs/specification/reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md` | **create** (via verify) |
| FILE-W3-08 | `docs/specification/product/INIT-INTENTIFIER-011.md` | edit — S4 Met |
| FILE-W3-09 | `docs/specification/as-built/implementation-status.md` | edit — W3 Done |
| FILE-W3-10 | `tests/README.md` | edit — W3 feature map / verify inventory |
| FILE-W3-11 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-011.md` | edit — tip after commit |
| FILE-W3-12 | `AGENTS.md` / `00-service-profile.md` | edit — W0–W3 Done status |
| FILE-W3-13 | `docs/specification/product/03-data-contracts.md` | edit only if contracts need a strong-rule synonym note (optional; frames need no schema change) |

**Do not touch in W3:** `data/intents.yaml`, `cues.py`, `fillers/*` as primary deliverable, `gazetteer_in.py` (unless bugfix), EN `args_gold.tsv`, `verify_extract_bakeoff.py` Decision rewrite, `assistant_eval*`.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `poetry run pytest tests/unit/test_rules_in.py -q` | Hinglish strong-rule frames |
| TEST-W3-U2 | unit | `poetry run pytest tests/unit/test_extract_args.py tests/unit/test_args_gold_in.py -q` | EN exact + IN smoke |
| TEST-W3-U3 | unit | `make test` | full regress without spaCy |
| TEST-W3-V1 | live | `poetry run python -m tests.verify.verify_extract_baseline_in` | W3 progress; strong-rule 100% |
| TEST-W3-V2 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | exit 0 (restore EN bake-off if rewrite noise) |
| TEST-W3-G | gate | `make check && make test` | W3 Done bar |

### Phase W4–W5 — **Stub**

| Wave | Goal (spec) | Expand when |
|------|-------------|-------------|
| W4 | Bank paraphrases + Hinglish cues; EN floors hold (S5) | After W3 tip |
| W5 | `assistant_eval_in` + dual acceptance; Done (S6) | After W4 |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W3-01 | W2 tip `8b3e4d1` | W3 start |
| DEP-W3-02 | TASK-W3-01…03 frames | TASK-W3-04 units + TASK-W3-05/06 verify |
| DEP-W3-03 | TASK-W3-05 verifier path | TASK-W3-06 progress report |
| DEP-W3-04 | TASK-W3-01…06 | TASK-W3-07 docs |
| DEP-W3-05 | TASK-W3-01…07 | TASK-W3-08 gate |
| DEP-W3-06 | W3 tip | W4 `/pre-implement` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W3-01 | Greedy `chalo` / bare `se` → EN regress or FC | Anchored patterns; EN gold gate; watch FC in W3 report |
| RISK-W3-02 | Reminder time EN-mapped via clock filler path | Surface capture only in rule (SF1 lock) |
| RISK-W3-03 | Title-casing localities breaks ASR gold | Preserve utterance case (SF3) |
| RISK-W3-04 | Gating on overall exact while strong-rule still miss | Done bar = strong-rule slice 100% (SF2) |
| RISK-W3-05 | `verify_all` rewrites EN bake-off timings | Restore bake-off before commit if dirty (V4) |

---

## 5. Out of scope (W3)

- Bank paraphrases / cues / re-precompute (W4)
- `assistant_eval_in` / classify floors (W5)
- Filler-only Hinglish (`gaana chalao`, …) as W3 Done requirement
- Kinship normalize; Devanagari; Indic NER; multilingual embedder
- Default `EXTRACT_ENGINE` flip; GeoNames dump
- Hard IN overall exact CI floor for all IN gold rows
- Changing EN `args_gold.tsv` rows

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W3-01…08 (+ prior Done) |
| P2 Every REQ ≥1 TASK | PASS — TASK-W3-01…08 |
| P3 Every TASK has FILE paths | PASS — FILE-W3-01…13 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W3-* |
| P6 No scope beyond Spec | PASS — S4 only; bank/cues OOS |
| P7 Feasibility blockers | PASS — Q1–Q3 locked to recommended defaults (A/A/A) |
| P8 Wave order / deps | PASS — DEP-W3-* |
| P9 As-built / README in PR | PASS — TASK-W3-07 |
| P10 Self-contained | PASS — locks + gold table + procedure + commands |

---

## Fresh-agent W3 start

1. Read Spec S4 + W3 locks + Feasibility SF1–SF4.  
2. Implement navigate / distance / reminder Hinglish frames (gold-covering).  
3. Surface reminder time; preserve place case; rely on existing gazetteer finalize.  
4. Units (`test_rules_in`) + EN gold hold.  
5. Verify → W3 progress report; strong-rule 100%; keep W1/W2 reports.  
6. Docs S4 Met; `make check && make test`; record tip SHA.
