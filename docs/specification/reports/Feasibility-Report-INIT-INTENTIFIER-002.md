# Feasibility report — INIT-INTENTIFIER-002 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-002 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-002.md](../product/INIT-INTENTIFIER-002.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-002-w1-tui-scaffold` @ `0ec47df` |
| Review scope | **W2 only** — Type screen → classify → result widgets → TSV; `verify_tui_type_classify` |
| Canon | INIT-002 W2/S2; ADR-003; plan Phase W2 (outline) |
| Product lock | TUI-only; domain via `classify` / `append_run` |

## Summary

**W2 is buildable** on the W1 Textual scaffold (`IntentifierApp` + `HomeScreen`) plus INIT-001 `classify` / `logging_tsv` / `Settings`. Expected gaps: no `TypeScreen`, no navigation from Home, no `verify_tui_type_classify`, Phase W2 still outline-only. Textual `Input`/`Button`/`Static` (or DataTable) are available; Pilot + mocked `classify` covers units; live HF path should reuse `VERIFY_HF=0` SKIP. Design risk: blocking HF encode on the UI thread — use a Textual worker / thread. **0 Critical.**

**Findings:** 6 total (0 Critical, 2 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| W1 scaffold | Done — App, Home, entrypoint, Pilot boot | `src/intentifier/tui/app.py`, `screens/home.py`; `verify_tui_app_boots` |
| Type UI | Absent | only Home under `tui/screens/` |
| Domain | `classify`, `append_run`, `run_classify_and_log` in CLI | `classify.py`, `logging_tsv.py`, `cli.py` L56–90 |
| Plan W2 | Outline one-liner | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-002.md) L63–65 |
| As-built | TUI W1 scaffold Done; type screen not listed | [implementation-status.md](../as-built/implementation-status.md) L15, L27 |
| Async test | pytest-asyncio present | `pyproject.toml` |
| Verify inventory | No `verify_tui_type_classify` | `tests/verify/` |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| INIT W2 / S2 | Type in TUI appends `runs.tsv` | no TypeScreen | planned mock | planned / SKIP | **gap** |
| INIT L78 | Screen + mocked classify | none | planned | — | **gap** |
| ADR-003 | Call domain APIs only | reusable `classify`/`append_run` | — | — | **aligned** (APIs) |
| Plan W2 | Expand TASK/FILE/TEST | outline only | — | — | **drift** |
| As-built | Type not started | matches | — | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W2 is outline-only** — expand `/spec-implementation-plan` W2 before coding. | Plan L63–65 |
| SF2 | F10 | Live classify on UI thread will freeze TUI under HF — lock **worker/thread** for embed+classify. | INIT RISK pattern; Textual `@work` / `run_worker` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Unit: Pilot type submit with **mocked** `classify` + assert widgets + TSV row (`input_mode=type`). Verify: mini fixture HF or **`VERIFY_HF=0` SKIP**. Do not re-test cosine edges. | INIT L87–90 overlap |
| V2 | F8 | Keep INIT-001 CLI verifies registered; W2 only adds `verify_tui_type_classify`. | `verify_all` + plan W5 retirement |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No TypeScreen / Home→Type navigation / type verify — expected pre-W2. | `tui/screens/` |
| G2 | F2 | Shared `run_classify_and_log` lives in `cli.py` — TUI should call library APIs (or extract shared helper) to avoid importing Typer UI. | `cli.py` L56–90 |

## Impact surface (W2 implementation)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Screen | `src/intentifier/tui/screens/type.py` | Pilot units |
| Nav | `home.py` + `app.py` bindings / buttons → push Type | unit |
| Domain wire | Settings + `classify` + `append_run` (prefer extract `intentifier/actions.py` or call APIs directly) | mock classify |
| Results UI | Static/Labels for intent, distance, top-3 | unit |
| Errors | ClassifyError / ConfigError → notification | unit |
| Verify | `verify_tui_type_classify.py` + `verify_all` | HF SKIP |
| Docs | as-built; tests README; README type flow | same PR |

**Not in W2:** select/random/batch screens; removing Typer; retiring CLI verifies.

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | HF blocks event loop | `@work` / thread; show “Classifying…” |
| A2 | `.env` / artifacts missing | Clear error toast; verify precomputes mini fixture when HF on |
| A3 | Duplicating CLI logging logic | Extract thin shared helper **or** inline classify+append_run in TUI (defer Q3) |
| A4 | Pilot hard to drive Input | Document submit binding (Enter / Button id) |

## Recommended plan edits

- Expand Phase W2 TASK/FILE/TEST.
- Lock worker for live classify; mock path sync OK in units.
- Lock navigation: Home key/`t` or Button “Type”.
- State extract-vs-inline for `run_classify_and_log`.

## PM questions

### Blocking

_None for W2 planning under defer assumptions._

### Defer

1. Expand W2 implementation plan before code? *(Assumption: **yes**.)*
2. Live classify via Textual **worker** (not sync on UI thread)? *(Assumption: **yes**.)*
3. Extract shared `classify_and_log(...)` out of `cli.py` for TUI reuse, or call `classify`+`append_run` directly in the screen? *(Assumption: **extract thin helper** to `intentifier/pipeline.py` or similar — avoids TUI→cli import.)*
4. Home navigation: press **`t`** / Button “Type probe”? *(Assumption: **both** — Button + `t` binding.)*
5. W2 merge with `VERIFY_HF=0` SKIP on type verify? *(Assumption: **yes**.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | W1 scaffold + domain APIs |
| F2 Spec → service map | FAIL (gap) | G1 TypeScreen absent |
| F3 Spec → verify map | FAIL (gap) | no `verify_tui_type_classify` |
| F4 Spec → unit map | FAIL (gap) | no type Pilot units |
| F5 As-built | PASS | W1 Done; type not claimed |
| F6 Docs drift | FAIL | SF1 thin W2 plan |
| F7 Overlap | PASS (guidance) | V1 |
| F8 CI vs live | PASS | V2; HF SKIP |
| F9 Cross-service | SKIPPED | N/A |
| F10 Assumptions | FAIL | SF2 worker; G2 extract helper |
| F11 Effort drivers | PASS | Input form; worker; TSV; Pilot |
| F12 PM questions | PASS | Defer Q1–Q5 |

**W2 start recommendation:** **Go** after `/spec-implementation-plan` W2, under defer Q1–Q5.
