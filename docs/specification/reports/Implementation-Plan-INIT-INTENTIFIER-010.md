---
goal: INIT-INTENTIFIER-010 — W5 ask-merge dialogue
initiative: INIT-INTENTIFIER-010
status: Accepted
date_created: 2026-07-30
updated: 2026-07-30
active_wave: W6
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-010.md
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch:** `feature/extract-reliability-010`  
**Active slice:** **W6** (full-bank + Pi). W0–W5 Done (S2–S6 Met).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-009 @ `5a9bd59` |
| W1 | **Done** | ASR gold + false-complete + TUI `(zero-arg)`; S2 Met @ `bb5f96d` |
| W2 | **Done** | Thin-list hygiene + assistant_eval 100%/100%; S3 Met @ `0ecf746` |
| W3 | **Done** | Structured music / make_call; S4 Met @ `783cfdf` |
| W4 | **Done** | Validators + `hybrid`; S5 Met @ `0216856` |
| W5 | **Done** | Type ask-merge; S6 Met — tip on commit |
| W6 | **Planned** | Full-bank acceptance + Pi bake-off + close |

---

## W5 locked decisions (feasibility SF1–SF4 / blocking Q1–Q3 — applied)

PM blocking questions unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/extract-reliability-010` |
| Surface | **Type screen required** for S6 Met. **Select deferred** (no free-text follow-up UI this wave) |
| Max follow-ups | **1** (two extract passes total: initial + one merge) |
| Intent | **Sticky** — keep `prediction.intent_id`; **no** re-classify on follow-up |
| Merge semantics (**C**) | Keep prior non-empty fills; `extract_args(follow_up, sticky_intent)`; merge new non-empty keys over prior; if still missing required/xor, also try `extract_args(original + " " + follow_up, sticky_intent)` and merge again; then constraints + validators |
| Post-merge still missing | **Stop** — show clarify message (reuse abstain/clarify phrasing or dedicated “still missing” text); route stays **ask** or moves to **abstain**; **never** `direct`. **No** second merge turn |
| LLM residual | After merge, still run existing LlmPort repair path when incomplete (Fake asks / openai may fill) before final branch — same as initial route |
| Cancel | Escape / empty submit / new Classify when not in pending-ask clears pending state (fresh classify) |
| TSV | Append a **second** `runs.tsv` row for the follow-up pass (`mode=type`); document in contracts if needed |
| Batch / Random | Stay single-shot (OOS) |
| Library | Prefer small `ask_merge` / dialogue helper + `route_with_sticky_extract` (or equivalent) callable from Type without full re-classify |
| Live verify | Unit + Type Pilot sufficient; no new verify script required; `VERIFY_HF=0` / no spaCy still green |
| Docs | Spec S6 Met; contracts §8e live; as-built Done; README; plan tip |
| Out of W5 | Select ask-merge; re-classify on follow-up; max turns >1; hybrid default flip; Pi bake-off |

### Ask-merge algorithm (normative)

```text
[turn 0] classify_and_route(utterance0) → decision0
if decision0.route != ask:
  show result; clear pending; done
else:
  pending = {intent_id, utterance0, args0, prediction0, followups_used=0}
  show ask_message; prompt follow-up

[turn 1] user enters utterance1 (pending set, followups_used==0):
  args_f = extract(utterance1, intent_id)
  merged = prior_args ⊕ non_empty(args_f)
  if still incomplete:
    args_c = extract(utterance0 + " " + utterance1, intent_id)
    merged = merged ⊕ non_empty(args_c)
  apply validators/constraints (via extract finalize or shared helper)
  score + LlmPort repair if needed → decision1  (sticky Prediction)
  append runs.tsv row
  if decision1 complete → route as today (direct/llm/…)
  else → clarify/stop (no further merge); clear or freeze pending
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W4 | S1–S5 | Prior waves | Done through `0216856` |
| REQ-W5-01 | S6 | Library sticky extract + slot merge (C) | SF2; V1 |
| REQ-W5-02 | S6 | Cap 1 follow-up; stop with clarify if still missing | SF4 |
| REQ-W5-03 | S6 | Type screen pending-ask UX + follow-up submit | SF3 → Type-only |
| REQ-W5-04 | S6 | LlmPort residual repair after merge | Spec S6 |
| REQ-W5-05 | Testing | Units (FakeLlmPort two-step) + Type Pilot; no spaCy/HF required | V2–V3 |
| REQ-W5-06 | Traceability | Spec S6 Met; contracts §8e live; as-built; README; plan tip | G1 |

---

## 2. Implementation phases

### Phase W0–W4 — **Done**

| Wave | Tip |
|------|-----|
| W0–W3 | `@5a9bd59` / `@bb5f96d` / `@0ecf746` / `@783cfdf` |
| W4 | `@0216856` (tip record `95eebb6`) |

### Phase W5 — Ask-merge — **Done**

**GOAL-W5:** Met S6 — Type ask-merge (1 follow-up, sticky intent, merge C); llm residual; units + Pilot green.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Add library helper: merge fills + sticky extract/score/llm (no re-classify) | Unit: incomplete → follow-up fills missing → complete/direct path with Fake ports | `feature/extract-reliability-010` |
| TASK-W5-02 | Cap + stop: second incomplete → clarify, not direct, no third extract | Unit asserts | same |
| TASK-W5-03 | Type screen: detect `route=ask` → pending state; next submit is follow-up; UI status/prompt | Pilot: ask then follow-up updates route/args/response | same |
| TASK-W5-04 | Log follow-up as second `runs.tsv` row via existing append path | Unit or Pilot sees two rows for dialogue | same |
| TASK-W5-05 | Docs: Spec S6 Met; contracts §8e live; as-built; README; AGENTS if needed | Trackers aligned | same |
| TASK-W5-06 | Gate: `make check && make test` | Exit 0 | same |

**S6 Done checklist**

- [x] Sticky-intent merge helper (C) with optional concat fallback
- [x] Max 1 follow-up; still-missing → clarify/stop (no `direct`)
- [x] Type pending-ask UX works under Pilot
- [x] LlmPort still consulted after merge when incomplete
- [x] Follow-up logged to `runs.tsv`
- [x] Select unchanged / deferred
- [x] Spec S6 Met + contracts §8e + as-built + README
- [x] `make check && make test` green

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/ask_merge.py` (or `dialogue.py`) | **create** — merge + sticky continue |
| FILE-W5-02 | `src/intentifier/pipeline.py` | edit — wire helper / shared route-from-args if needed |
| FILE-W5-03 | `src/intentifier/tui/screens/type.py` | edit — pending ask state + follow-up |
| FILE-W5-04 | `tests/unit/test_ask_merge.py` | **create** — merge C, cap, clarify stop |
| FILE-W5-05 | `tests/unit/test_tui_type.py` | edit — Pilot ask → follow-up |
| FILE-W5-06 | `docs/specification/product/03-data-contracts.md` | edit — §8e live |
| FILE-W5-07 | `docs/specification/product/INIT-INTENTIFIER-010.md` | edit — S6 Met; revision |
| FILE-W5-08 | `docs/specification/as-built/implementation-status.md` | edit — ask-merge Done |
| FILE-W5-09 | `tests/README.md` | edit — W5 feature map |
| FILE-W5-10 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-010.md` | edit — tip after deliver |
| FILE-W5-11 | `AGENTS.md` | edit — Active W5 Done / W6 Planned when shipping |

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U1 | unit | `poetry run pytest tests/unit/test_ask_merge.py -q` | merge C, sticky, cap, stop |
| TEST-W5-U2 | unit | `poetry run pytest tests/unit/test_tui_type.py -q` | Type pending follow-up Pilot |
| TEST-W5-U3 | unit | `make test` | full regress |
| TEST-W5-V1 | live (optional) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_tui_type_classify` | SKIP or PASS; must not fail core |
| TEST-W5-V2 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | exit 0 |
| TEST-W5-G | gate | `make check && make test` | W5 Done bar (CI) |

### Phase W6 — stubs

Do **not** implement until W5 tip recorded. Cut Phase W6 plan before full-bank / Pi promote coding.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W5-01 | W4 Done @ `0216856` | W5 start |
| DEP-W5-02 | `classify_and_route` + FakeLlmPort ask + Type screen | TASK-W5-01…03 |
| DEP-W5-03 | W5 Done | W6 full-bank + Pi bake-off |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W5-01 | Follow-up-only extract misses place without prep | Concat fallback in merge C |
| RISK-W5-02 | Pending state stuck across probes | Clear on escape / non-ask result / successful complete |
| RISK-W5-03 | Accidental re-classify | Helper must not call `classify` |
| RISK-W5-04 | Select scope creep | Locked defer |

---

## 5. Out of scope (W5)

- Select ask-merge UI
- Re-classify on follow-up
- Max turns > 1
- Batch / Random multi-turn
- Default `EXTRACT_ENGINE` flip / Pi hybrid bake-off (W6)
- Populating `unused_spans`
- Live Cara HTTP

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — W0–W5 REQs |
| P2 Every REQ ≥1 TASK | PASS — REQ-W5-01…06 → TASK-W5-01…06 |
| P3 Every TASK has FILE paths | PASS — FILE-W5-01…11 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W5-* |
| P6 No scope beyond Spec | PASS — S6 only (Select deferred with lock) |
| P7 Feasibility blockers | PASS — locked defaults (C / Type-only / stop) |
| P8 Wave order / deps | PASS — DEP table |
| P9 As-built / README in PR | PASS — TASK-W5-05 |
| P10 Self-contained | PASS — algorithm + locks + commands |

**Next:** Commit W5 tip SHA into this plan; then `/initiative-feasibility` + expand Phase W6 before coding.
