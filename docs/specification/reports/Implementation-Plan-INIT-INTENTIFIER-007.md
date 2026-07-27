---
goal: INIT-INTENTIFIER-007 — W6 close-out (stub after W5 Done)
initiative: INIT-INTENTIFIER-007
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W6
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock (W5 Done):** `LlmPort` + `FakeLlmPort`; `route=llm` → repair_or_decide → tool or `ask`; response templates / phrase; TSV `llm_used` + `response_text`; Type/Select/Random show confidence, route, outcome, response. Feasibility **Q1A** / **Q2A** / **Q3A**. **S5 + S6 Met.**

**Active slice:** **W6** — close-out / ground-spec after W5 tip.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `453e440` | **Done** |
| W1 | `0714e10` | **Done** |
| W2 | `9e7e243` | **Done** |
| W3 | `d1b8e54` | **Done** |
| W4 | `3476a09` | **Done** — ToolPort direct |
| W5 | `feature/INIT-INTENTIFIER-007-w5-llm-tui` | **Done** — LlmPort + response + TUI |
| W6 | — | **Next** — close-out / ground-spec |

### W5 locked decisions (from feasibility + defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w5-llm-tui` from `3476a09` |
| FakeLlmPort policy (Q1) | **A** — incomplete → `ready=False`, `ask_message` listing missing names; complete-but-`route=llm` → `ready=True`, **same** `args_result` (no invented fills) → then ToolPort |
| Direct response (Q2) | **A** — deterministic template from cara_action + args (no `LlmPort` call on direct) |
| TUI data (Q3) | **A** — `classify_and_log` returns `RouteDecision`; update Type/Select/Random + units |
| `ask` emission | Only after LlmPort when `ready=False`; scorer still emits `llm` first |
| Phrase | After tool on llm-ready path: `FakeLlmPort.phrase` → short deterministic string; ask path uses `ask_message` as `response_text` |
| Template (direct) | `Invoked {cara_action} with {compact_args_json}` (lock constant in `response.py`) |
| Ask message | `Missing required: {name;name}` (or `(none)` never — only when missing non-empty) |
| Module layout | `intentifier.llm` (`base`, `types.RepairDecision`, `fake`, `factory`); `intentifier.response` templates |
| Injection | `classify_and_route(..., llm_port=None, tool_port=None)` |
| Settings | `LLM_PORT=fake` (+ reject unknown) |
| TSV §5e | Add `llm_used`, `response_text` after `tool_action` |
| Batch | Log new cols; **no** Batch rich UI widgets (Spec) |
| TUI widgets | `#result-confidence`, `#result-route`, `#result-outcome`, `#result-response` on Type/Select/Random |
| Outcome label | `tool` if `tool_result`; `ask` if `route=ask`; else `none` (or `llm` if llm_used and no tool — prefer `ask`/`tool`/`none`) |
| Verify | skip-or-pass Type may assert new label prefixes; live LLM OOS; gate `make check && make test`; optional `VERIFY_HF=0 verify_all` |
| Out of W5 | Live LLM/Cara HTTP; multi-turn ask-merge; W6 ground-spec / Active INIT clear |

### Orchestration (normative)

```text
score → initial_route ∈ {direct, llm}   # unchanged scorer (never ask here)

if initial_route == direct:
  tool_result = ToolPort.invoke(...)
  response_text = template(cara_action, args)
  llm_used = False
  route = direct

elif initial_route == llm:
  llm_used = True
  decision = LlmPort.repair_or_decide(text, prediction, args_result)
  if not decision.ready:
    route = ask
    args_result = decision.args_result  # unchanged
    tool_result = None
    response_text = decision.ask_message
  else:
    args_result = decision.args_result
    tool_result = ToolPort.invoke(cara_action, args)
    route = llm   # stayed llm path but tool fired after repair
    response_text = LlmPort.phrase(cara_action, args, tool_result)
```

Note: Spec allows post-repair tool while telemetry `route` may remain `llm` or show outcome=`tool`. TUI shows both `route` and `outcome`.

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0–W4 | Prior waves | Spec through ToolPort | Done @ `3476a09` |
| REQ-W5-01 | S5; §8c | LlmPort + FakeLlmPort + LLM_PORT | SF1 |
| REQ-W5-02 | S5; L96–98 | llm → ask or tool; response text; llm_used | SF2 |
| REQ-W5-03 | §5e | TSV `llm_used`, `response_text` | SF3 |
| REQ-W5-04 | S6 | TUI confidence / route / outcome / response | SF4 |
| REQ-W5-05 | Q3A | `classify_and_log` → `RouteDecision` | G4 |
| REQ-W5-06 | Docs | S5–S6 Met; as-built; Plan → W6 | G1 |
| REQ-W6 | W6 | Close-out / ground-spec | deferred |

---

## 2. Implementation phases

### Phase W0–W4 — **Done**

Through ToolPort @ `3476a09`.

### Phase W5 — LlmPort + response + TUI — **Done**

**GOAL-W5:** S5 Met + S6 Met — low-conf uses LlmPort before tool or ask; TUI shows confidence, route, outcome, response.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Cut branch from W4 tip | `feature/INIT-INTENTIFIER-007-w5-llm-tui` from `3476a09` | W5 |
| TASK-W5-02 | `RepairDecision` + `LlmPort` + `FakeLlmPort` + factory | Policy Q1A unit-tested; phrase deterministic | W5 |
| TASK-W5-03 | Settings `LLM_PORT` + `.env.example` | Default `fake`; bad value rejected | W5 |
| TASK-W5-04 | Response templates | Direct template helper; ask message helper | W5 |
| TASK-W5-05 | Wire `classify_and_route` llm/ask branch | Inject ports; llm_used/response/tool/ask paths | W5 |
| TASK-W5-06 | `classify_and_log` → `RouteDecision` + TSV cols | Header + cells; callers updated | W5 |
| TASK-W5-07 | Batch log new cols | `llm_used` / `response_text` written | W5 |
| TASK-W5-08 | TUI Type/Select/Random widgets | Labels present; Pilot asserts | W5 |
| TASK-W5-09 | Update unit/verify callers of log return | Pipeline/TUI tests green | W5 |
| TASK-W5-10 | Docs / trackers | S5–S6 Met; as-built; contracts; Plan → W6 | W5 |
| TASK-W5-11 | Gate | `make check && make test`; optional verify_all | W5 |

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/llm/__init__.py` | create — exports |
| FILE-W5-02 | `src/intentifier/llm/types.py` | create — `RepairDecision` |
| FILE-W5-03 | `src/intentifier/llm/base.py` | create — `LlmPort` Protocol |
| FILE-W5-04 | `src/intentifier/llm/fake.py` | create — FakeLlmPort (Q1A) |
| FILE-W5-05 | `src/intentifier/llm/factory.py` | create — `build_llm_port` |
| FILE-W5-06 | `src/intentifier/response.py` | create — direct template + ask message |
| FILE-W5-07 | `src/intentifier/pipeline.py` | llm branch; log returns `RouteDecision`; TSV cols |
| FILE-W5-08 | `src/intentifier/batch.py` | log `llm_used` / `response_text` |
| FILE-W5-09 | `src/intentifier/config.py` | `llm_port` field |
| FILE-W5-10 | `.env.example` | `LLM_PORT=fake` |
| FILE-W5-11 | `src/intentifier/logging_tsv.py` | columns after `tool_action` |
| FILE-W5-12 | `src/intentifier/tui/format_route.py` | create — display lines for conf/route/outcome/response |
| FILE-W5-13 | `src/intentifier/tui/screens/type.py` | widgets + consume `RouteDecision` |
| FILE-W5-14 | `src/intentifier/tui/screens/select.py` | same |
| FILE-W5-15 | `src/intentifier/tui/screens/random.py` | same |
| FILE-W5-16 | `tests/unit/test_llm_port.py` | create |
| FILE-W5-17 | `tests/unit/test_response.py` | create |
| FILE-W5-18 | `tests/unit/test_route_pipeline.py` | llm ask / llm→tool / direct template |
| FILE-W5-19 | `tests/unit/test_pipeline.py` / logging / batch / config | return shape + TSV |
| FILE-W5-20 | `tests/unit/test_tui_type.py` / `test_tui_select_random.py` | fake returns RouteDecision; new labels |
| FILE-W5-21 | `tests/verify/verify_tui_type_classify.py` (optional) | label prefixes if easy |
| FILE-W5-22 | INIT / as-built / contracts / README / AGENTS / profile / Plan | S5–S6 Met; W5 Done |

**Do not touch (W5):** Classify ranking; extract rule_strength bands; live HTTP adapters; Batch rich UI; multi-turn dialogue.

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U1 | unit | `poetry run pytest tests/unit/test_llm_port.py tests/unit/test_response.py -q` | Fake policy + templates |
| TEST-W5-U2 | unit | `poetry run pytest tests/unit/test_route_pipeline.py -q` | ask / llm→tool / direct no LlmPort |
| TEST-W5-U3 | unit | `poetry run pytest tests/unit/test_pipeline.py tests/unit/test_logging_tsv.py tests/unit/test_batch_summary.py tests/unit/test_config.py -q` | RouteDecision return + TSV |
| TEST-W5-U4 | unit | `poetry run pytest tests/unit/test_tui_type.py tests/unit/test_tui_select_random.py -q` | S6 labels |
| TEST-W5-U5 | unit | `make test` | Full regression |
| TEST-W5-C | check | `make check` | Lint/format |
| TEST-W5-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Aggregator (Type SKIP ok) |

#### Fixture matrix (TASK-W5-05 / 08)

| Case | Setup | Expect |
|------|--------|--------|
| Direct | high conf complete | ToolPort 1×; LlmPort 0×; `llm_used=false`; template response; TUI route=direct outcome=tool |
| Incomplete ask | missing_required | LlmPort 1×; ToolPort 0×; `route=ask`; ask_message; `llm_used=true` |
| Low-conf tool | complete weak score | LlmPort 1× ready; ToolPort 1×; phrase response; `llm_used=true` |
| TUI | mocked RouteDecision | labels: confidence / route / outcome / response prefixes |

### Phase W6 — **Next**

Close-out / ground-spec; Active INIT → none; S7.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W4 tip `3476a09` | W5 — **satisfied** |
| DEP-02 | Feasibility Q1A/Q2A/Q3A locked | Scope |
| DEP-03 | TASK-W5-02…04 before orchestrate | Ports + templates ready |
| DEP-04 | TASK-W5-06 before TUI | Return shape for screens |
| DEP-05 | W5 Done | W6 close-out |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Invented Fake fills | Q1A — never invent args |
| RISK-02 | Break TUI/tests on return type | Same-PR updates; search all `classify_and_log` call sites |
| RISK-03 | Scope into multi-turn | Explicit OOS |
| RISK-04 | Stale runs.tsv | Upgrade note; recreate |
| RISK-05 | Wave size | Ordered TASKs; Fake deterministic |

---

## 5. Out of scope (W5)

- Live `openai_compat` LlmPort / Cara HTTP
- Multi-turn ask → merge → re-check
- Batch screen rich confidence UI
- Changing scorer formula / extract bands
- W6 `/ground-spec` and clearing Active INIT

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
    tip: "3476a09"
    status: done
  - id: W5
    title: "[W5] LlmPort + response + TUI"
    branch: feature/INIT-INTENTIFIER-007-w5-llm-tui
    status: next
    depends_on: [W4]
    base: "3476a09"
  - id: W6
    title: "[W6] Close-out / ground-spec"
    status: planned
    depends_on: [W5]
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W0–W4, REQ-W5-01…06, REQ-W6 |
| P2 Every REQ ≥1 TASK | PASS — TASK-W5-01…11 |
| P3 Every TASK has FILE or docs | PASS — FILE-W5-01…22 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name module + command | PASS — TEST-W5-U1…V |
| P6 No scope beyond Spec W5/S5–S6 | PASS — live LLM / multi-turn OOS |
| P7 Feasibility blockers addressed | PASS — Q1A/Q2A/Q3A locked; SF1–SF5 tasked |
| P8 Wave order / deps | PASS |
| P9 As-built / README in same PR | PASS — TASK-W5-10 |
| P10 Fresh agent can execute W5 | PASS — orchestration + fixture matrix |

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1–0.9 | 2026-07-27 | W0–W4 Done |
| 1.0 | 2026-07-27 | **W5 executable plan** — LlmPort + response + TUI; Q1A/Q2A/Q3A locked |
| 1.1 | 2026-07-27 | **W5 Done** — active_wave → W6 |
