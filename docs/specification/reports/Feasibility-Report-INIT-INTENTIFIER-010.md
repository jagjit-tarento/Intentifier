# Feasibility report — INIT-INTENTIFIER-010 W5

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-010 |
| Wave | **W5** (ask-merge dialogue + re-extract/re-route) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-010.md`](../product/INIT-INTENTIFIER-010.md) |
| ADR | [`docs/specification/adr/ADR-009-extract-reliability.md`](../adr/ADR-009-extract-reliability.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §8e (Planned) |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-010.md`](Implementation-Plan-INIT-INTENTIFIER-010.md) |
| Prior | W0–W4 **Done** (S5 Met @ `0216856`); tip `95eebb6`; this review is incremental for W5 |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/extract-reliability-010` |

## Summary

**W5 is buildable** on existing `route=ask` + FakeLlmPort ask messages + Type/Select TUI + `extract_args` / `choose_route`. Work is **dialogue state + sticky-intent re-extract + TUI follow-up UX**, not new classify math or hybrid changes. **0 Critical.** Before coding: expand Implementation-Plan Phase W5 and lock (1) merge semantics (concat vs slot-merge), (2) Type-only vs Select-in-scope, (3) behavior when still missing after the one allowed follow-up.

**Findings:** 10 total (0 Critical, 4 Should fix, 3 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **322** collected | `pytest --collect-only` |
| Tip | `95eebb6` (W4 tip); deliver `0216856` | `git` |
| Ask today | Single-shot: incomplete → LlmPort → `ROUTE_ASK` + `ask_message`; next Type submit is a **fresh** classify | `pipeline.classify_and_route`; `tui/screens/type.py` `_submit` |
| Merge state | **None** — no pending intent/slots on screen or session | Type/Select screens; `RuntimeSession` has no dialogue fields |
| LLM repair | Fake asks without filling; openai_compat may fill missing; `apply_repair_fills` merges dict fills | `llm/fake.py`; `llm/repair.py` |
| Contracts §8e | Planned: 1 follow-up; sticky `intent_id`; re-extract+re-score; no re-classify by default | contracts L488–497 |
| Spec S6 | Type (+ Select if shared session path); llm repair still for residual missing | INIT-010 L105 |
| Plan Phase W5 | **Stub only** | Implementation-Plan L117–119 |
| As-built | Ask-merge **Planned** INIT-010 W5 | as-built L144 / L51 |
| Select UX | Pick bank sentence → one-shot classify (no free follow-up input today) | `tui/screens/select.py` |

## Traceability matrix (W5 / S6)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S6 ask-merge | Follow-up after ask → merge → re-extract → re-route | Ask exists; merge/dialogue **absent** | need state + pipeline helpers | Type Pilot optional | **gap** |
| S6 sticky intent | Keep `intent_id` (contracts default) | Every probe re-classifies | — | — | **gap** — need sticky extract path |
| S6 Type | Multi-turn on Type | Type is single classify button | `test_tui_type` | `verify_tui_type_classify` | **partial** |
| S6 Select | “If shared session path” | Select has session but no follow-up utterance entry | — | — | **unlocked** |
| S6 llm residual | Repair still for leftover missing | Fake/openai repair already in route path | exists | — | **exists** — keep after merge |
| §8e max turns | Default **1** follow-up | — | — | — | **partial** — lock stop behavior |
| OOS W5 | Hybrid promote, Pi bake-off | W6 | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 / F11 | **No Phase W5 TASK/FILE/TEST** — plan stub only. Cut Phase W5 before coding. | Plan L117–119; Spec S6 L105 |
| SF2 | F10 | **Merge semantics unlocked.** Spec/ADR: “merge into utterance/slots.” Options: (A) concatenate follow-up onto original probe then re-extract sticky intent, (B) extract follow-up alone and merge non-empty fills into prior `ArgsResult`, (C) both. Affects fillers that need full sentence context vs slot answers (“Marina Beach”). | Spec L44, L88; ADR-009 L31; contracts §8e L490 |
| SF3 | F10 | **Select scope unlocked.** S6 names Type “and Select if shared session path.” Select has no free-text follow-up UI; forcing Select may be outsized. Lock Type-first Done bar; Select optional/defer. | Spec L105; `select.py` vs `type.py` |
| SF4 | F10 | **Post-merge still-missing policy unlocked.** §8e: “Ask again or stop with clarify — no `direct`.” With max turns=1, second ask vs forced abstain/clarify must be chosen. | contracts L494–496 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F2 | Need library API e.g. `continue_ask_merge(prior_decision, follow_up, …)` or screen-local state calling `extract_args(intent_id=sticky)` + `choose_route` + optional LlmPort — **without** re-`classify` by default. | `pipeline.classify_and_route` always classifies first |
| V2 | F3 / F8 | S6 Done is **unit + TUI Pilot** heavy; HF not required if FakeEmbedder/inject. Optional live `verify_tui_type_classify` extension. `VERIFY_HF=0` / no spaCy still green. | Spec Testing L144–146; existing TUI verifies |
| V3 | F7 | Assert merge/sticky logic in `tests/unit/`; Pilot asserts labels/route after follow-up — avoid duplicating extract gold in verify. | `tests/README.md` overlap policy |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built ask-merge **Planned** — accurate until W5 lands. | as-built L144 |
| G2 | F4 | New units: ask-merge state machine; sticky extract; FakeLlmPort two-step; Type screen Pilot follow-up. Cascade: logging second `runs.tsv` row? | impact surface |
| G3 | F9 | Cara/HTTP N/A; Batch likely stays single-shot (defer). | Spec Textual surface |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Library dialogue / sticky extract | `pipeline.py` and/or new `intentifier/dialogue.py` / `ask_merge.py` | new unit module |
| Type screen | `tui/screens/type.py` | `test_tui_type.py`; optional verify |
| Select (if in scope) | `tui/screens/select.py` | select units / verify |
| Contracts / Spec / as-built / README / plan | docs | — |
| Out of W5 | default engine flip; Pi hybrid bake-off; unused_spans populate | W6 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Concat-only merge confuses fillers (“yes Marina Beach” alone works better as slot answer) | Prefer B or C; lock in plan with examples |
| A2 | Re-classify on follow-up jumps intent mid-dialogue | Stick to contracts default: **no** re-classify in W5 |
| A3 | Infinite ask loops if “ask again” unbounded | Cap at 1 follow-up; then clarify/abstain |
| A4 | Second TSV row semantics unclear | Append follow-up as new run with same mode; document |
| A5 | Select half-implement confuses Done | Type-only Met unless PM expands |

## Recommended spec / plan edits

- Expand **Phase W5** Implementation-Plan: REQ/TASK/FILE/TEST + locks below.
- Lock merge: recommend **(C)** keep prior filled args; extract follow-up text (and optionally `original + " " + follow_up` if follow-up-only miss); merge non-empty fills into prior slots; sticky intent; then constraints/validators/score/llm.
- Lock surface: **Type required**; Select **defer** unless trivial shared helper.
- Lock turn cap: **1** follow-up; if still `missing_required` → show clarify / stay ask **without** `direct` (no second merge).
- Contracts §8e Planned → live on tip; as-built Done.

## PM questions

### Blocking

1. **Merge semantics:** (A) concat utterances only, (B) slot-merge from follow-up extract only, or (C) prior slots + follow-up extract (optional concat fallback)? (Recommend: **C**.)
2. **Select in W5 Done bar?** Type-only, or Type+Select both required? (Recommend: **Type-only**; Select defer.)
3. **After 1 follow-up still missing:** allow another ask UI, or stop with clarify/abstain message (no further merge)? (Recommend: **stop with clarify**; no `direct`.)

### Defer

1. Ever re-classify on follow-up in a later wave?
2. Raise max turns above 1?
3. New dedicated `verify_ask_merge` vs extend Type Pilot units only?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 322 units; ask single-shot; §8e Planned; plan stub |
| F2 Spec → service | FAIL | no dialogue/merge/sticky extract path |
| F3 Spec → verify | PASS | unit+Pilot sufficient; HF optional |
| F4 Spec → unit | FAIL | need ask-merge + TUI units |
| F5 As-built drift | PASS | Planned row accurate |
| F6 Docs drift | FAIL | Phase W5 stub |
| F7 Overlap risk | PASS | keep merge logic in unit |
| F8 CI vs live | PASS | no spaCy/HF required for Done |
| F9 Cross-service | PASS | Cara OOS; batch defer |
| F10 Assumptions | FAIL | merge / Select / post-merge stop unlocked |
| F11 Effort drivers | PASS | TUI state + sticky extract helper; no classify change |
| F12 PM questions | PASS | 3 blocking + 3 defer |
