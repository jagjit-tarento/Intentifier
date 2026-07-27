# Feasibility report — INIT-INTENTIFIER-007 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-007-w3-route` @ `d1b8e54` (W4 not cut yet) |
| Review scope | **W4 only** — `ToolPort` + `FakeToolPort`; high-conf (`route=direct`) invoke; TSV tool fields; **S4 Met**. **Not** LlmPort, templates/phrase, TUI confidence/route/response, `ask` (W5) |
| Canon | INIT W4 L114; S4 L139; pipeline target L95; contracts §5e (`tool_action`) + §8a `TOOL_PORT` + §8c; ADR-006 §5–§7; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-007.md) Phase W4 **executable** (v0.8) |
| Prior | W3 Done — scorer + `RouteDecision` + `classify_and_route` (placeholders: `tool_result=None`, `llm_used=False`); TSV ends at `extract_confidence` / `route` |

## Summary

**W4 is buildable** on W3’s `classify_and_route` + `RouteDecision` and existing `ArgsResult.cara_action` / `args`. No `ToolPort` protocol, fake, `TOOL_PORT` setting, or `tool_action` TSV column exists yet — `classify_and_route` always returns `tool_result=None`. Spec scopes W4 to **FakeToolPort call counts + high-conf invoke + TSV tool fields**; live Cara is **entire Done bar** out; LlmPort/TUI/response remain W5. Implementation-Plan Phase W4 is **executable** (v0.8) with Q1A/Q2A locked. **0 Critical.** Blocking PM questions **answered by plan defaults** (1A, 2A).

**Findings:** 11 total (0 Critical, 4 Should fix, 2 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 206 collected | `pytest --collect-only` @ `d1b8e54` |
| Route | Live — score + route enum; no tool invoke | `intentifier.route`; `pipeline.classify_and_route` |
| ToolPort | **Absent** | no `tools/` / `ports/`; no `TOOL_PORT` in `config.py` / `.env.example` |
| TSV | Ends at `extract_confidence`, `route` | `logging_tsv.TSV_COLUMNS` |
| Protocol pattern | Exists for embedders / compare | `embedders/base.py`, `compare/base.py` (`typing.Protocol`) |
| As-built | ToolPort **Planned** INIT-007 W4 | `implementation-status.md` |
| Plan W4 | Executable TASK/FILE/TEST | Implementation-Plan Phase W4 |
| Active wave | W4 next | Plan `active_wave: W4` |
| Verify | No ToolPort verify required | INIT L114, L125 |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S4 / W4 L114 | `ToolPort` + fake; high-conf invoke; TSV tool fields | Nothing implemented | FakeToolPort call counts planned | — (live Cara OOS) | **gap** |
| Pipeline L95 | `direct → ToolPort.invoke(cara_action, args)` | `classify_and_route` sets `tool_result=None` always | must assert invoke once on direct | — | **gap** |
| contracts §8c | `ToolPort.invoke(...) -> dict` | — | Protocol + FakeToolPort | — | **gap** |
| contracts §8a | `TOOL_PORT=fake` | Settings absent | config unit | — | **gap** |
| contracts §5e | `tool_action` W4; `llm_used` W4–W5; `response_text` W5 | TSV lacks tool cols | logging units | optional header later | **gap** |
| S4 “without LlmPort” | Direct path never calls LLM | No LlmPort yet — satisfied if W4 does not add it | assert no LlmPort import/call | — | **aligned** if scoped |
| W5 | LlmPort + response + TUI | Out of W4 | — | — | **aligned** |
| ADR-006 §7 | May invoke via ToolPort when `route=direct` | Supersedes ADR-005 execute OOS | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None if W4 stays ToolPort + fake + TSV tool fields (no LlmPort/TUI/response) | INIT W4 vs W5 |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 | **Add `ToolPort` Protocol + `FakeToolPort`** (mirror embedder Protocol pattern). `invoke(cara_action, args) -> dict`. Default fake returns a deterministic dict (e.g. `{ok: true, cara_action, args}`) and records call count. | INIT §8c; ADR-006 §5; `embedders/base.py` |
| SF2 | F2 | **Invoke on `route=direct` only** inside orchestration (`classify_and_route` or thin helper). Fill `RouteDecision.tool_result`; leave `llm_used=False`; do **not** invoke when `route=llm`. | INIT L95, S4; `pipeline.py` L97–105 |
| SF3 | F2 / F10 | **Extend `runs.tsv` §5e** with at least `tool_action` (cara_action when invoked, else empty). Decide `llm_used` column now vs W5 (PM Q2). Recreate stale `runs.tsv`. | contracts §5e; `logging_tsv.py` |
| SF4 | F4 / F11 | **Expand Implementation-Plan Phase W4** (TASK/FILE/TEST) before coding — **done** in plan v0.8. | Implementation-Plan Phase W4 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Spec verify focus “—”; live Cara **entire Done bar**. Gate = `make check && make test`; optional `VERIFY_HF=0 verify_all`. No new verify script required. | INIT L114, L125 |
| V2 | F7 | Overlap OK: units assert FakeToolPort call counts / `tool_result`; verify must not re-assert route formula or require live Cara. | INIT overlap L128 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built ToolPort row **Planned** until Done + S4 Met in W4 PR. | as-built L37 |
| G2 | F10 | **FakeToolPort payload shape** unspecified beyond `dict` — lock a minimal fake contract for units (keys / echo args). | contracts §8c |
| G3 | F10 | Spec pipeline also shows `response = template(tool_result)` after tool — that is **W5** (S6 / LlmPort.phrase). W4 should leave `response_text=""` unless PM wants a trivial stub template. | INIT L98 vs W5 L115 |
| G4 | F6 | INIT header Status still “W0–W2 Done; W3–W6 Planned” while wave table marks W3 Done — docs drift (fix in W4 docs pass or small scrub). | INIT L6 vs L113 |
| G5 | F9 | As-built deferred note: “Pipe-delimited Cara formatter … May land with ToolPort formatter in W4” — optional; live Cara HTTP still OOS. Confirm defer. | as-built L120; INIT OOS |

## Impact surface (W4)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Port protocol | `intentifier/tools/` or `ports/tool.py` (`ToolPort`, `FakeToolPort`, factory) | `test_tool_port.py` call counts |
| Settings | `config.py` + `.env.example` `TOOL_PORT` | `test_config.py` |
| Orchestration | `pipeline.classify_and_route` (inject `tool_port=`) | `test_route_pipeline.py` / new `test_tool_invoke.py` |
| TSV | `logging_tsv.py` + `pipeline` / `batch` callers | `test_logging_tsv.py`, pipeline/batch |
| Docs | INIT S4 Met; as-built Done; contracts §8c live W4; Plan W4 Done → W5 | — |
| Leave alone | LlmPort, TUI confidence widgets, extract/classify math, response phrasing | W5 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Scope creep into LlmPort / TUI / templates in W4 | Lock W4 = ToolPort + TSV tool fields only (PM Q1–Q2) |
| A2 | Invoking tool from `classify_and_log` surprises TUI callers (side effect) | Document; keep return `(Prediction, ArgsResult)` until W5; inject FakeToolPort in units |
| A3 | Old `runs.tsv` header mismatch after `tool_action` | Upgrade note; recreate file |
| A4 | Batch path also needs invoke for consistent TSV | Wire same helper in `batch.py` or route through `classify_and_route` |

## Recommended spec / plan edits

- Expand Implementation-Plan Phase W4 with TASK/FILE/TEST (SF1–SF3).
- Clarify INIT W4 footnote: invoke only when `route=direct`; `route=llm` leaves `tool_result=None` until W5.
- Fix INIT header Status → W0–W3 Done; W4–W6 Planned (G4).
- Optionally lock FakeToolPort return dict shape in contracts §8c.
- Mark as-built “pipe-delimited Cara formatter” explicitly **Deferred** past W4 unless PM wants it (G5).

## PM questions

### Blocking

1. **Where does ToolPort fire in W4?**
   - **(A)** Inside `classify_and_route`: if `route=direct`, call `ToolPort.invoke` and set `tool_result` — **recommended** (matches S4 + §8b)
   - **(B)** Separate `execute_route(decision) -> RouteDecision` called from log/batch only (route API stays score-only)
   - **(C)** Require TUI to call ToolPort (reject — TUI tool UX is W5)

2. **Which §5e columns land in W4?**
   - **(A)** `tool_action` only; defer `llm_used` / `response_text` to W5 — **recommended** (matches contracts wave tags for response; `llm_used` unused until LlmPort)
   - **(B)** Also add `llm_used` column now (always `false` until W5)
   - **(C)** Also stub `response_text` empty column in W4

### Defer

1. FakeToolPort default payload shape (`{ok, cara_action, args}` vs empty `{}`)?
2. Keep `classify_and_log` return `(Prediction, ArgsResult)` in W4, or switch to `RouteDecision`?
3. Pipe-delimited Cara formatter — include in W4 or leave deferred (as-built L120)?
4. Inject `tool_port=` kwarg on pipeline (testability) vs Settings factory only?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 206 units; route live; no ToolPort |
| F2 Spec → service map | FAIL→actionable | SF1–SF3 ToolPort / invoke / TSV |
| F3 Spec → verify map | PASS | No new verify (V1) |
| F4 Spec → unit map | PASS (plan) | Plan v0.8 fixtures; implement in W4 |
| F5 As-built drift | PASS (expected) | Planned until W4 Done (G1) |
| F6 Docs drift | PASS (plan) | Header Status scrub tasked in W4 docs |
| F7 Overlap risk | PASS | Call counts unit-only (V2) |
| F8 CI vs live boundary | PASS | Local make gate; Cara OOS |
| F9 Cross-service touch | SKIPPED | N/A peer services; Cara formatter deferred |
| F10 Assumptions | PASS (locked) | Plan Q1A + Q2A |
| F11 Effort drivers | PASS | Modest — Protocol + fake + wire + TSV + settings |
| F12 PM questions | PASS | Blocking locked in plan; Defer locked (payload + inject) |

## Verdict

**Proceed.** Plan v0.8 locks **Q1A** / **Q2A**. Cut `feature/INIT-INTENTIFIER-007-w4-toolport` from `d1b8e54`; implement ToolPort + FakeToolPort + direct-path invoke + `tool_action` TSV without LlmPort/TUI/response.
