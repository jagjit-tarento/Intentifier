# Feasibility report — INIT-INTENTIFIER-012 W5

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-012 |
| Wave | **W5** (LLM structured repair + dual/open acceptance; S6; INIT Done) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-012.md`](../product/INIT-INTENTIFIER-012.md) |
| ADR | [`docs/specification/adr/ADR-011-india-production-nlu.md`](../adr/ADR-011-india-production-nlu.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 / §8c — LLM structured repair **Planned** W5 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-012.md`](Implementation-Plan-INIT-INTENTIFIER-012.md) — `active_wave: W5` (**stub only**) |
| Prior | W4 **Done** @ `b57e8d9` (tip `e5e0563`) — remain MiniLM; S5 Met |
| Open-place W3 | intent **93.3%** / cap **100%**; extract **100%**; 1 classify miss `navigate_with_stops` |
| Repo | Intentifier |
| Date | 2026-08-04 |
| Branch | `feature/india-production-nlu-012` |

## Summary

**W5 is buildable** by extending the existing `LlmPort` / `classify_and_route` soft path from **missing-arg slot fill** (INIT-008) to **schema-validated `{intent, args}` structured repair**, then closing with EN + INIT-011 IN + open-place acceptance reports (floors + wrong-tool) and ground-spec Done. Hooks are live: Fake + `openai_compat`, `apply_repair_fills`, route `llm`→tool|ask, dual suites, open-place fixtures. **0 Critical** if scope is locked as repair-on-`route=llm` only (not always-on classify). Must lock before implement: JSON shape (intent rewrite vs args-only), open-place numeric floors / wrong-tool bar, Fake repair policy for CI, and whether `navigate_with_stops` / abstain→LLM are in Done.

**Findings:** 16 total (0 Critical, 7 Should fix, 5 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W4 tip `b57e8d9` / record `e5e0563` | `git log` |
| Default encoder | MiniLM remain (W4) | Embedder-Bakeoff-012-W4; `.env.example` |
| LlmPort Fake | Incomplete → ask; complete → ready same args; **no** intent rewrite | `llm/fake.py`; `test_llm_port.py` |
| LlmPort openai_compat | Requests JSON **missing keys only**; merge via `apply_repair_fills` | `openai_compat.py` L100–125; `repair.py` L18–21 |
| RepairDecision | `args_result` + `ready` + `ask_message` — **no** new `intent_id` field | `llm/types.py` |
| Pipeline soft path | `route=llm` (and ask fall-through) → `repair_or_decide` → tool \| ask \| knowledge | `pipeline.py` L152–196 |
| Abstain | **No** LlmPort (`llm_used=false`) | `pipeline.py` L141–149; contracts §8d L518 |
| PlaceResolve ask | N-match → missing + candidates; English ask string | W2/W3 Done; `format_ask_message` |
| Open-place suites | n=16 extract / n=15 classify; floors **unlocked** | fixtures; Spec L66; W3 progress report-only |
| EN / IN floors | ≥90%/≥92%; ≥80%/≥85% (+ IN extract) | `verify_assistant_eval*`; Dual-Acceptance-011 |
| Wrong-tool metric | Library helper live; used in INIT-008 route units | `eval/route_metrics.py`; `test_route_s5_s6_floors.py` |
| As-built | W5 row **Planned** | `implementation-status.md` L64 |
| Contracts | Structured repair **Planned** W5 | `03-data-contracts.md` L443 |
| Plan W5 | Stub one-liner | Implementation-Plan L95–99 |
| CI | Unit pytest; Fake LLM; live openai_compat skip-or-pass | Spec L13; `verify_llm_openai_compat` |
| Unit / verify | ~52 unit modules; 22 verify scripts | `tests/unit/`; `tests/verify/` |

## Traceability matrix (W5 / S6)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S6 / L42 / L60 | Schema-validated **`{intent, args}`** on `route=llm` | openai_compat returns **args fills only**; intent fixed to prediction | `test_llm_openai_compat` | `verify_llm_openai_compat` | **partial** — slot fill live; intent rewrite **gap** |
| S6 / ADR-011 L26 | Fake CI; openai_compat live-optional | Fake + openai_compat exist | `test_llm_port` | skip-or-pass | **exists** (extend Fake for new shape) |
| Spec L90 | llm → repair → re-validate → tool or ask | Pipeline + `apply_repair_fills` + enum validators | repair units | route pipeline | **partial** — validate args; not intent id against bank |
| Spec L55 | Soft path includes abstain → optional LLM | Abstain skips LLM today | — | — | **drift** vs soft-path text |
| Spec L66 / ADR L34 | Open-place floors + wrong-tool first-class in W5 | Floors never locked; wrong_tool helper exists | route units | open-place verifies report-only | **gap** |
| S6 dual/open acceptance | EN + IN + open acceptance; INIT Done | Dual-Acceptance-011 pattern; no 012 acceptance report | — | assistant_eval* | **gap** |
| Spec L26 | Soft-fail underused for wrong intent / missing place | Missing place → ask (PlaceResolve); wrong intent needs intent repair | — | open-place | **gap** (intent repair) |
| W3 residual | `navigate_with_stops` miss | Still miss in W3 progress | — | open-place classify | **gap** / scope lock |
| Cloud geocode | Soft path optional | Fake PlaceResolve only; cloud later | — | — | **exists** as OOS / defer |
| Gate | `make check` + `make test` | green at W4 tip | — | — | **exists** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **`{intent, args}` vs args-only.** Spec/contracts W5 say schema-validated `{intent, args}`; live openai_compat only fills **missing args** for predicted intent (INIT-008). Intent rewrite + bank/schema re-bind is the core W5 product delta. | Spec L42, L60; contracts L443; `openai_compat.py` L113–117; `repair.py` L18–30 |
| SF2 | F10 | **Open-place floors unlocked.** Spec deferred lock to Implementation Plan after W1; never set. S6 “dual/open acceptance” needs numeric intent / extract / wrong-tool bars. | Spec L66, L105; W3 progress “floors remain W5”; ADR-011 L34 |
| SF3 | F10 | **Fake repair policy unlocked.** CI Done requires Fake to exercise structured repair without network — today Fake never invents fills or intents. | Spec L13, L142; `fake.py` L21–37 |
| SF4 | F5 / F10 | **Soft-path abstain wording drift.** Spec L55 lists abstain → optional LLM; pipeline/contracts keep abstain offline. | Spec L55 vs `pipeline.py` L141–149; contracts L518 |
| SF5 | F6 | **Plan W5 not executable.** Need REQ/TASK/FILE/TEST + silent defaults before implement. | Implementation-Plan L95–99, L62 |
| SF6 | F10 | **`navigate_with_stops` in Done?** Only remaining open-place classify miss (W3). In or out of S6 / floors? | Open-Place-Progress W3 L53 |
| SF7 | F3 | **Acceptance artifact path unlocked.** Need 012 dual/open acceptance report name + verify writer; do not clobber INIT-011 Dual-Acceptance. | Dual-Acceptance-011 pattern; no `*012*Acceptance*` yet |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F4 | Units: parse/validate `{intent,args}`; reject unknown intent; re-extract schema; Fake scripted repair; no network | Spec L142; extend `test_llm_*` / `test_route_pipeline` |
| V2 | F3 / F8 | Live: `VERIFY_HF=0` Fake path; `verify_llm_openai_compat` skip-or-pass; optional scripted Fake acceptance on open-place soft fails | `tests/README.md`; Spec L13 |
| V3 | F3 | Regress: EN `verify_assistant_eval`, IN `verify_assistant_eval_in` (+ extract IN), open-place extract/classify verifies; wrong-tool on open-place suite | Spec L64–65; ADR L34 |
| V4 | F7 | Units assert repair JSON/schema branches; verify asserts suite floors / report — no duplicate journey asserts | testing-verify policy |
| V5 | F8 | Ground-spec close: INIT Done; AGENTS/profile/as-built; contracts §7 W5 live; tip SHA | S6; prior INIT close pattern |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | No intent-id update on `Prediction` / `RouteDecision` after repair | `pipeline.py` keeps original `prediction`; repair only swaps `args_result` |
| G2 | F11 | Prediction+args rebind after intent change (cara_action, capability display, TSV) | `RouteDecision.prediction` unchanged today |
| G3 | F11 | Cloud geocode still Fake-only — likely **out of W5 Done** (Spec: optional) | contracts L463 |
| G4 | F9 | Contracts W5 row Planned until repair + acceptance land | L443 |

## Impact surface (W5)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Repair contract | `llm/openai_compat.py`, `llm/repair.py`, `llm/types.py`, `llm/fake.py` | `test_llm_*`; Fake fixtures |
| Pipeline | `pipeline.py` — apply repaired intent to Prediction/ArgsResult before tool | `test_route_pipeline` |
| Validation | Intent ∈ bank; args vs `arg_schemas`; enum validators; PlaceResolve re-run? | unit |
| Acceptance | New report + verify writer (or extend open-place verifies) | EN/IN/open-place + wrong-tool |
| Docs | Spec S6 Met; contracts live; as-built Done; AGENTS; plan tip; ground-spec | trackers |
| **Out of W5** | Always-on LLM classify; Devanagari; GeoNames; encoder re-bake; `EXTRACT_ENGINE` flip; required live Cara/cloud geocode | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Intent rewrite without hard validate → silent wrong tool | Bank allowlist + arg schema + ready gate before ToolPort |
| A2 | Fake too weak → CI never proves structured repair | Scripted Fake responses keyed by utterance / missing / wrong-intent fixtures |
| A3 | Open floors set too high vs n=15 | Lock report-or-hold bars; exclude multi-stop if OOS |
| A4 | Clobber INIT-011 acceptance | Separate `Dual-Acceptance` / `Open-Acceptance` 012 path |
| A5 | Abstain→LLM expands cost/latency | Keep abstain offline unless PM flips Spec |
| A6 | PlaceResolve N-ask bypasses LLM (correct) | Document: ambiguity = ask, not llm repair |
| A7 | openai_compat live flaky | Skip-or-pass; Fake = Done bar |

## Recommended spec / plan edits

- Spec S6 / locked LLM repair: state JSON schema `{intent: <bank id>, args: {…}}` **or** explicitly keep args-only + separate “intent sticky” (if PM chooses B, amend Spec L42/L60).
- Spec soft path: align abstain (LLM or not) with contracts §8d.
- Spec L66: lock open-place floors + wrong-tool in Implementation Plan W5.
- Implementation Plan: expand W5 REQ/TASK/FILE/TEST + Fake policy + acceptance report path.
- Contracts: keep Planned until code; note Prediction update on intent repair if A chosen.

## Recommended silent defaults (if PM defers)

| Topic | Default |
|-------|---------|
| JSON shape (Q1→A) | `{intent, args}` — intent must be bank leaf id; args validated against that intent’s schema; unknown intent → ask (no tool) |
| When repair runs | Existing `route=llm` (and current ask→LLM fall-through); **not** always-on; **not** abstain (keep offline) |
| Ambiguous PlaceResolve N | Stay **ask** with candidates; LLM does not pick city silently |
| Fake (CI) | Scripted: (1) missing-arg fill for known probes; (2) wrong-intent→correct `{intent,args}` for ≥1 open-place fixture; else ask |
| openai_compat | Prompt for `{intent,args}`; parse JSON; validate; live-optional skip-or-pass |
| Prediction update | On successful repair, rebuild/replace intent_id + cara_action on decision path before tool |
| Open-place floors (Q2→A) | Classify intent ≥ **90%**; extract exact ≥ **95%** (n=16); wrong-tool rate ≤ **5%** on open-place suite (or 0 wrong `direct` on abstain/ask gold); **exclude** `navigate_with_stops` from floor denominator **or** mark out of INIT |
| EN / IN | Hard hold existing floors |
| Acceptance report | `Dual-Open-Acceptance-INIT-INTENTIFIER-012-W5.md` (EN+IN+open); leave 011 Dual-Acceptance untouched |
| Cloud geocode | **Out** of W5 Done |
| Scope | No encoder change; no `EXTRACT_ENGINE` flip; ground-spec INIT Done |

## PM questions

### Blocking

1. **Repair JSON shape:** Confirm W5 = **(A)** schema-validated `{intent, args}` with optional intent rewrite (recommended; matches Spec L42/L60), or **(B)** keep INIT-008 args-only fill and amend Spec to drop intent from the JSON contract?
2. **Open-place acceptance floors:** Accept silent defaults (intent ≥90%, extract ≥95%, wrong-tool ≤5%; exclude or OOS `navigate_with_stops`), or specify alternate numbers / include multi-stop?
3. **Fake CI policy:** Confirm scripted Fake structured repair for ≥1 wrong-intent + missing-arg cases (recommended), or Fake remains “pass-through only” with structured repair proven only under live `openai_compat`?

### Defer

1. Route abstain through LlmPort this INIT, or keep contracts “no LLM on abstain”?
2. Re-run PlaceResolve after LLM fills a place arg, or trust LLM canonical string?
3. Expand open-place fixture n beyond 15/16 in W5, or accept on current suites?
4. Select/TUI place-picker beyond English ask string — still deferred?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W4 tip; LlmPort slot-fill live; floors unlocked; plan stub |
| F2 Spec → service map | FAIL | `{intent,args}` / Prediction rebind gap; soft-path abstain drift |
| F3 Spec → verify map | FAIL | No 012 acceptance verify/report; open floors unset |
| F4 Spec → unit map | PASS | Extend llm/repair/route units; pattern known |
| F5 As-built drift | PASS | W5 Planned aligned; soft-path abstain is Spec vs code drift (SF4) |
| F6 Docs drift | FAIL | Plan W5 stub; Spec abstain wording |
| F7 Overlap risk | PASS | Unit schema vs verify floors |
| F8 CI vs live boundary | PASS | Fake Done; openai_compat skip-or-pass |
| F9 Cross-service / contracts | PASS | Contracts Planned W5; Cara/geocode optional |
| F10 Assumptions | FAIL | JSON shape, floors, Fake policy, navigate_with_stops unlocked |
| F11 Effort drivers | PASS | Intent rewrite + validate; Fake scripts; acceptance reports; pipeline Prediction update |
| F12 PM questions | PASS | 3 Blocking + 4 Defer |

**Merge / implement recommendation:** Proceed to **Implementation Plan W5 expansion** after Blocking Q1–Q3 (or apply silent defaults above). Do not start coding intent-rewrite prompts until JSON shape and Fake policy are locked. Prefer A + scripted Fake so CI proves soft-fail repair without live cloud.
