---
goal: INIT-INTENTIFIER-007 — W4 ToolPort direct path (executable)
initiative: INIT-INTENTIFIER-007
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock (W4):** `ToolPort` + `FakeToolPort`; invoke only when `route=direct`; fill `RouteDecision.tool_result`; TSV `tool_action`. Feasibility **Q1A** / **Q2A**: fire inside `classify_and_route`; add `tool_action` only (`llm_used` / `response_text` deferred to W5). **No** LlmPort / templates / TUI route UI. **S4 Met.**

**Active slice:** **W5** next — W4 **Done** on this branch.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `453e440` | **Done** |
| W1 | `0714e10` | **Done** |
| W2 | `9e7e243` | **Done** |
| W3 | `d1b8e54` | **Done** — scorer + route TSV |
| W4 | (this branch) | **Done** — ToolPort direct path |
| W5–W6 | — | Planned |

### W4 locked decisions (from feasibility + defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w4-toolport` from `d1b8e54` |
| Invoke placement (Q1) | **A** — inside `classify_and_route`: if `route=direct`, `ToolPort.invoke(cara_action, args)` → `tool_result`; if `route=llm`, skip invoke (`tool_result=None`) |
| TSV §5e W4 (Q2) | **A** — add **`tool_action` only** (cara_action when invoked, else `""`); defer `llm_used` / `response_text` cols to W5 |
| `llm_used` / `response_text` fields | Stay `False` / `""` on `RouteDecision` (placeholders until W5) |
| FakeToolPort payload (Defer) | `{ "ok": True, "cara_action": <str>, "args": <dict> }` — deterministic for units |
| Module layout | `intentifier.tools` package (`base.py` Protocol, `fake.py`, `factory.py`) — mirror embedders |
| Injection | `classify_and_route(..., tool_port=None)` — default `build_tool_port(settings)`; units inject FakeToolPort |
| Settings | `TOOL_PORT=fake` on Settings / `.env.example`; reject unknown values |
| Logging return | Keep `classify_and_log` → `(Prediction, ArgsResult)`; write `tool_action` from decision |
| Batch | Same invoke path (via shared route helper or `classify_and_route`) so TSV cols consistent |
| Verify | No new verify; live Cara OOS; gate `make check && make test`; optional `VERIFY_HF=0 verify_all` |
| Out of W4 | LlmPort, `ask`, response templates/phrase, TUI confidence/route/response, Cara HTTP adapter, pipe-delimited Cara formatter |

### Direct-path behavior (normative)

```text
decision = score + choose_route(...)   # unchanged W3
if decision.route == "direct":
  tool_result = tool_port.invoke(args_result.cara_action, args_result.args)
  tool_action = args_result.cara_action
else:
  tool_result = None
  tool_action = ""
# llm_used stays False; response_text stays ""
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0–W3 | Prior waves | Spec / schemas / extract / route | Done through `d1b8e54` |
| REQ-W4-01 | S4; §8c | `ToolPort` Protocol + `FakeToolPort`; call counts | SF1 |
| REQ-W4-02 | W4; L95; S4 | `route=direct` invokes tool; `route=llm` does not; no LlmPort | SF2 |
| REQ-W4-03 | §5e; §8a | TSV `tool_action` + `TOOL_PORT` Settings | SF3 |
| REQ-W4-04 | INIT unit table | FakeToolPort fixtures (high → 1 call; low/incomplete → 0) | F4 |
| REQ-W4-05 | Docs | S4 Met; as-built Done; Plan → W5; INIT header Status scrub | G1, G4 |
| REQ-W5+ | W5–W6 | LlmPort / TUI / close | deferred |

---

## 2. Implementation phases

### Phase W0–W3 — **Done**

W0 Spec; W1 schemas; W2 extract; W3 confidence + route @ `d1b8e54`.

### Phase W4 — ToolPort direct path — **Done**

**GOAL-W4:** S4 Met — high-conf path invokes `ToolPort` without `LlmPort`; FakeToolPort call counts; `tool_action` on TSV.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Cut branch from W3 tip | `feature/INIT-INTENTIFIER-007-w4-toolport` from `d1b8e54` | W4 |
| TASK-W4-02 | `ToolPort` + `FakeToolPort` + factory | Protocol importable; fake records calls + returns locked dict | W4 |
| TASK-W4-03 | Settings `TOOL_PORT` + `.env.example` | Default `fake`; unknown rejected | W4 |
| TASK-W4-04 | Wire invoke in `classify_and_route` | Direct → `tool_result` set; llm → None; `tool_port=` injectable | W4 |
| TASK-W4-05 | TSV `tool_action` + pipeline/batch log | Header + cells; empty when no invoke | W4 |
| TASK-W4-06 | Call-count fixtures | High: 1 invoke; incomplete/low: 0; no LlmPort | W4 |
| TASK-W4-07 | Docs / trackers | INIT S4 Met + header Status; as-built; contracts §8c live; Plan → W5 | W4 |
| TASK-W4-08 | Gate | `make check && make test`; optional `VERIFY_HF=0 verify_all` | W4 |

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/tools/__init__.py` | create — exports |
| FILE-W4-02 | `src/intentifier/tools/base.py` | create — `ToolPort` Protocol |
| FILE-W4-03 | `src/intentifier/tools/fake.py` | create — `FakeToolPort` (calls list + invoke) |
| FILE-W4-04 | `src/intentifier/tools/factory.py` | create — `build_tool_port(settings)` |
| FILE-W4-05 | `src/intentifier/pipeline.py` | invoke on direct; `tool_port=` kwarg; log `tool_action` |
| FILE-W4-06 | `src/intentifier/batch.py` | pass `tool_action` (via route/invoke helper) |
| FILE-W4-07 | `src/intentifier/config.py` | `tool_port: str` + allowlist |
| FILE-W4-08 | `.env.example` | `TOOL_PORT=fake` |
| FILE-W4-09 | `src/intentifier/logging_tsv.py` | column `tool_action` after `route` |
| FILE-W4-10 | `tests/unit/test_tool_port.py` | create — fake call counts + payload |
| FILE-W4-11 | `tests/unit/test_route_pipeline.py` / new invoke tests | direct vs llm call counts |
| FILE-W4-12 | `tests/unit/test_logging_tsv.py` / `test_pipeline.py` / `test_batch_summary.py` | header + cell |
| FILE-W4-13 | `tests/unit/test_config.py` | TOOL_PORT default / bad value |
| FILE-W4-14 | INIT / as-built / contracts §5e§8c / README / AGENTS / profile / Plan | S4 Met; W4 Done |

**Do not touch (W4):** LlmPort, TUI result widgets for route/response, extract rules, classify ranking, response templates.

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U1 | unit | `poetry run pytest tests/unit/test_tool_port.py -q` | Fake payload + call recording |
| TEST-W4-U2 | unit | `poetry run pytest tests/unit/test_route_pipeline.py -q` | Direct 1 call; llm/incomplete 0 |
| TEST-W4-U3 | unit | `poetry run pytest tests/unit/test_logging_tsv.py tests/unit/test_pipeline.py tests/unit/test_batch_summary.py -q` | `tool_action` col |
| TEST-W4-U4 | unit | `make test` | Full regression |
| TEST-W4-C | check | `make check` | Lint/format |
| TEST-W4-V | verify (optional) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Aggregator |

#### Fixture matrix (TASK-W4-06)

| Case | Setup | Expect |
|------|--------|--------|
| High direct | complete + strong margins → `route=direct` | `FakeToolPort` called **1×** with `(cara_action, args)`; `tool_result` non-None; TSV `tool_action` = cara_action |
| Incomplete llm | `missing_required` non-empty | **0** invokes; `tool_result is None`; `tool_action` empty |
| Low llm | complete but score &lt; τ | **0** invokes |
| No LlmPort | any case | No `LlmPort` module/import required for W4 Done |

### Phase W5–W6 — **Stub**

LlmPort + response + TUI → close-out.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W3 tip `d1b8e54` (`classify_and_route`, route enum) | W4 — **satisfied** |
| DEP-02 | Feasibility Q1A/Q2A locked | Scope |
| DEP-03 | TASK-W4-02/03 before pipeline wire | Injectable port + settings |
| DEP-04 | W4 Done | W5 LlmPort uses `route=llm` then maybe ToolPort |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Scope creep to LlmPort/TUI/templates | Explicit OOS; Q1A/Q2A |
| RISK-02 | Side-effect invoke surprises TUI | Document; keep log return shape; FakeToolPort default is in-process only |
| RISK-03 | Stale `runs.tsv` headers | Contracts upgrade note; recreate file |
| RISK-04 | Batch skips invoke → empty `tool_action` | Share helper used by pipeline + batch |

---

## 5. Out of scope (W4)

- `LlmPort` / `FakeLlmPort` / `ask` / phrase / templates (W5)
- TUI confidence / route / response widgets (W5)
- Live `cara_http` ToolPort adapter
- Pipe-delimited Cara formatter (deferred)
- Changing route formula or extract `rule_strength`
- Requiring live HF/Cara for Done

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-007
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W5
waves:
  - id: W0
    tip: "453e440"
    status: done
  - id: W1
    tip: "0714e10"
    status: done
  - id: W2
    tip: "9e7e243"
    status: done
  - id: W3
    tip: "d1b8e54"
    status: done
  - id: W4
    title: "[W4] ToolPort direct path"
    branch: feature/INIT-INTENTIFIER-007-w4-toolport
    status: done
    depends_on: [W3]
    base: "d1b8e54"
  - id: W5
    title: "[W5] LlmPort + response + TUI"
    status: next
    depends_on: [W4]
  - id: W6
    title: "[W6] Close-out / ground-spec"
    status: planned
    depends_on: [W5]
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W0–W3, REQ-W4-01…05, REQ-W5+ |
| P2 Every REQ ≥1 TASK | PASS — TASK-W4-01…08 |
| P3 Every TASK has FILE or docs | PASS — FILE-W4-01…14 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name module + command | PASS — TEST-W4-U1…V |
| P6 No scope beyond Spec W4/S4 | PASS — LlmPort/TUI OOS |
| P7 Feasibility blockers addressed | PASS — Q1A/Q2A locked; SF1–SF4 tasked |
| P8 Wave order / deps | PASS |
| P9 As-built / README in same PR | PASS — TASK-W4-07 |
| P10 Fresh agent can execute W4 | PASS — invoke rules + fixture matrix |

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1–0.7 | 2026-07-27 | W0–W3 Done |
| 0.8 | 2026-07-27 | **W4 executable plan** — ToolPort + direct invoke + `tool_action`; Q1A/Q2A locked |
| 0.9 | 2026-07-27 | **W4 Done** — S4 Met; active_wave → W5 |
