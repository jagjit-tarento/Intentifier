---
goal: INIT-INTENTIFIER-010 — W4 validators + hybrid extract engine
initiative: INIT-INTENTIFIER-010
status: Accepted
date_created: 2026-07-30
updated: 2026-07-30
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-010.md
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch:** `feature/extract-reliability-010`  
**Active slice:** **W5** next (ask-merge). W4 S5 Met.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-009 @ `5a9bd59` |
| W1 | **Done** | ASR gold + false-complete + TUI `(zero-arg)`; S2 Met @ `bb5f96d` |
| W2 | **Done** | Thin-list hygiene + assistant_eval 100%/100%; S3 Met @ `0ecf746` |
| W3 | **Done** | Structured music / make_call; S4 Met @ `783cfdf` |
| W4 | **Done** | Validators + `hybrid`; S5 Met — tip pending commit |
| W5 | **Planned** | Ask-merge |
| W6 | **Planned** | Full-bank acceptance + Pi bake-off + close |

---

## W4 locked decisions (feasibility SF1–SF4 / blocking Q1–Q3 — applied)

PM blocking questions unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/extract-reliability-010` |
| Default engine | Stay **`regex`** — do **not** flip default to `hybrid` (W6 Pi gate only) |
| Allowed engines | `regex` \| `hybrid` \| `spacy` in `ALLOWED_EXTRACT_ENGINES` + `.env.example` |
| `hybrid` semantics | **Regex first** for type fillers; spaCy only on **per-arg miss** for `place` / `clock_or_datetime` / `contact` (not `text` blobs / music track) |
| Legacy `spacy` | Unchanged spaCy-**first** then regex fallback (INIT-009) |
| Soft-miss | `hybrid` without spaCy/model → behave as regex (same soft path as `spacy` warm miss) |
| Strong rules | `navigate_direct` / `distance` / `set_reminder` remain regex SSOT for fill source; still run through validators after fill |
| Hybrid resolve | `_resolve_engine`: load/retain `nlp` for `hybrid` and `spacy`; never collapse `hybrid`→regex before fill when model available |
| Runtime warm | Soft-warm spaCy when engine ∈ `{hybrid, spacy}` |
| Validator MVP | **Enum membership only**: if arg `type=enum` and filled value ∉ schema `values` (case-normalize as needed) → **clear** that arg, add to `missing_required` if required/xor incomplete, set strength to incomplete/weak (≤ `STRENGTH_STRONG_INCOMPLETE` / `STRENGTH_DEFAULT_WEAK` as appropriate). No open-ended place/contact “garbage” heuristics |
| Validators scope | Apply after constraints to **all** fills (strong-rule + type-platform) |
| `unused_spans` | **Keep `()`** for W4; S5 Met via clear + strength policy documented in contracts; populate spans deferred |
| Bake-off | **No** new hybrid leg required for S5 Done (defer to W6). Optional smoke OK; `VERIFY_SPACY=0` must not fail core |
| Units w/o spaCy | `make test` green without spaCy installed; hybrid/spacy behavior covered with mocked `nlp` where needed |
| Docs | Spec S5 Met; contracts §3 `hybrid` live; as-built Done; README; plan tip |
| Out of W4 | Ask-merge; default flip; Pi promote bake-off; numeric-range validators; unused_spans population |

### Hybrid fill algorithm (normative)

```text
for each non-omit arg in schema (type-platform path):
  if engine == spacy:
    try spaCy (place/clock/contact only) then regex if miss
  elif engine == hybrid:
    try regex first
    if miss and type in {place, clock_or_datetime} or name==contact:
      try spaCy
  else:  # regex
    regex only
then: apply schema constraints (xor/required)
then: apply enum validators (clear invalid → recompute missing/strength)
strong-rule path: rule fill → constraints → validators (no spaCy)
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W3 | S1–S4 | Prior waves | Done through `783cfdf` |
| REQ-W4-01 | S5 | Allow + wire `EXTRACT_ENGINE=hybrid` (default remains regex) | SF2 |
| REQ-W4-02 | S5 | Per-arg regex-then-spaCy-on-miss for place/clock/contact | V1; blocking Q3 → per-arg |
| REQ-W4-03 | S5 | Preserve legacy `spacy` spaCy-first; soft-miss without model | A3; defer Q3 |
| REQ-W4-04 | S5 | RuntimeSession soft-warm for `hybrid` | V2 |
| REQ-W4-05 | S5 | Enum validator MVP: clear invalid + strength/missing policy | SF3; blocking Q1 → enum-only |
| REQ-W4-06 | S5 | Document `unused_spans` remain empty; strength/clear = policy | SF4; blocking Q2 → B |
| REQ-W4-07 | Testing | Units without spaCy pass; mock-nlp hybrid/spacy cases | Spec Testing |
| REQ-W4-08 | Traceability | Spec S5 Met; contracts; as-built; README; plan tip | G1 |

---

## 2. Implementation phases

### Phase W0–W3 — **Done**

| Wave | Tip |
|------|-----|
| W0–W2 | `@5a9bd59` / `@bb5f96d` / `@0ecf746` |
| W3 | `@783cfdf` (tip record `0ed82c5`) |

### Phase W4 — Validators + hybrid — **Done**

**GOAL-W4:** Met S5 — enum validators + strength/clear policy; `hybrid` wired; units green without spaCy; default stays `regex`.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01…08 | Config + hybrid fillers + runtime warm + enum validate + docs + gate | **Met** — S5; `make check` + 322 units | `feature/extract-reliability-010` |

**S5 Done checklist**

- [x] `hybrid` accepted by Settings; default still `regex`
- [x] Hybrid: regex-first, spaCy on per-arg miss (place/clock/contact only)
- [x] Legacy `spacy` spaCy-first unchanged
- [x] Soft-miss without model → regex behavior; units pass without spaCy install
- [x] Runtime soft-warms for `hybrid`
- [x] Enum validator clears invalid values; strength/missing updated
- [x] `unused_spans` policy documented as empty for W4
- [x] Spec S5 Met + contracts + as-built + README
- [x] `make check && make test` green

### Phase W5+ — stubs

Do **not** implement until W4 tip recorded. Cut Phase W5 plan before ask-merge coding.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W4-01 | W3 Done @ `783cfdf` | W4 start |
| DEP-W4-02 | INIT-009 spaCy fillers + soft-miss | TASK-W4-02…05 |
| DEP-W4-03 | Schema `enum` + `values` (e.g. `distance.mode`) | TASK-W4-06 |
| DEP-W4-04 | W4 Done | W5 ask-merge |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W4-01 | Hybrid accidentally spaCy-first | Explicit regex-first branch; unit asserts spaCy not called when regex hits |
| RISK-W4-02 | Enum case mismatch clears good fills | Case-fold / alias normalize in validator; gold for `distance.mode` |
| RISK-W4-03 | Soft-miss hides misconfig | Document; runtime still soft; bake-off optional |
| RISK-W4-04 | Validators fight strong-rule gold | Enum-only MVP; run full `test_extract_args` before Done |

---

## 5. Out of scope (W4)

- Ask-merge dialogue (W5)
- Default `EXTRACT_ENGINE` flip / Pi hybrid-vs-regex promote (W6)
- Required hybrid bake-off leg
- Numeric range / place / contact garbage heuristics
- Populating `unused_spans`
- spaCy on `text` / music structured fields
- Larger spaCy models; requiring spaCy for CI Done

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — W0–W4 REQs |
| P2 Every REQ ≥1 TASK | PASS — REQ-W4-01…08 → TASK-W4-01…08 |
| P3 Every TASK has FILE paths | PASS — FILE-W4-01…19 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W4-* |
| P6 No scope beyond Spec | PASS — S5 only |
| P7 Feasibility blockers | PASS — locked defaults (enum-only / spans empty / per-arg miss) |
| P8 Wave order / deps | PASS — DEP table |
| P9 As-built / README in PR | PASS — TASK-W4-07 |
| P10 Self-contained | PASS — algorithm + locks + commands |

**Next:** `/pre-implement` then implement W5 on `feature/extract-reliability-010` (ask-merge); do not start until S5 Met tip recorded.
