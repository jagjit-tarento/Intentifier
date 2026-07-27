---
goal: INIT-INTENTIFIER-007 — W0 Spec Accepted / confidence-gated tool workflow
initiative: INIT-INTENTIFIER-007
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock:** W0 **Done** (Spec Accepted). W1–W6 **Planned**. Ports = Fake ToolPort/LlmPort for Done (1A). Schemas = full bank 63 intents (2A). Live Cara/LLM not required for Done.

**Active slice:** next = **W1** full-bank schema promote + parity loaders.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | (this PR tip) | **Done** — Spec / ADR-006 / contracts / drafts / trackers |
| W1–W6 | — | **Planned** |

### W0 locked decisions (executed)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w0-spec` |
| Product `src/` | **No code changes** |
| Ports | 1A — FakeToolPort / FakeLlmPort for Done |
| Schemas | 2A — every `intents.yaml` leaf in draft `arg_schemas_v2.yaml` |
| Thresholds | `ROUTE_CONFIDENCE_TAU=0.75`; margin mins `0.05` |
| ADR | ADR-006 Accepted; ADR-005 execute OOS superseded for gated path |
| Active INIT | `AGENTS.md` → INIT-007 |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Wave |
|----|--------|---------|------|
| REQ-W0-01… | Spec W0 | Docs package Accepted | **Done** |
| REQ-W1-01 | S1 | Promote full-bank schemas; parity vs bank | Planned |
| REQ-W2-01 | S2 | Extract all intents; expand gold; remove skip | Planned |
| REQ-W3-01 | S3 | Confidence + `RouteDecision` + TSV route cols | Planned |
| REQ-W4-01 | S4 | ToolPort + FakeToolPort high-conf invoke | Planned |
| REQ-W5-01 | S5–S6 | LlmPort + response + TUI | Planned |
| REQ-W6-01 | S7 | Close-out / ground-spec | Planned |

---

## 2. Implementation phases

### Phase W0 — Spec Accepted — **Done**

**GOAL-W0:** INIT Accepted; ADR-006; contracts §7–§8; draft full-bank schemas; as-built Planned; Active INIT=007.

Executed: docs-only TASK pack (no `src/`).

### Phase W1 — Full-bank schemas — **Planned**

**GOAL-W1:** S1 Met — `data/arg_schemas.yaml` has all 63 intents; loaders reject missing/unknown ids vs bank.

| ID | Task | Files | Test |
|----|------|-------|------|
| TASK-W1-01 | Promote `drafts/arg_schemas_v2.yaml` → `data/arg_schemas.yaml` | `data/arg_schemas.yaml` | — |
| TASK-W1-02 | Parity validation in `load_arg_schemas` (or bank cross-check helper) | `intentifier/args/schema.py` | `test_arg_schema.py` |
| TASK-W1-03 | Update as-built W1 row → Done; INIT S1 Met | docs | — |

### Phase W2 — Extract coverage — **Planned**

**GOAL-W2:** S2 Met — extract for all intents; zero-arg `{}`; gold expanded; no non-slice skip; `rule_strength` on result.

| ID | Task | Files | Test |
|----|------|-------|------|
| TASK-W2-01 | Shared parsers + rules for non-empty schemas; default weak rule_strength | `intentifier/args/` | gold units |
| TASK-W2-02 | Remove skip path in pipeline | `pipeline.py` | units |
| TASK-W2-03 | Expand `args_gold.tsv` | `tests/fixtures/` | `test_extract_args.py` |

### Phase W3 — Confidence + route — **Planned**

**GOAL-W3:** S3 Met — scorer; incomplete never `direct`; TSV `extract_confidence` / `route`.

| ID | Task | Files | Test |
|----|------|-------|------|
| TASK-W3-01 | `RouteDecision` + score + `classify_and_route` | `intentifier/route/` or `pipeline.py` | FakeEmbedder fixtures |
| TASK-W3-02 | TSV §5e cols (confidence, route) | `logging_tsv.py` | header/unit |
| TASK-W3-03 | Env thresholds from contracts §8a | `config` / settings | units |

### Phase W4 — ToolPort direct — **Planned**

**GOAL-W4:** S4 Met — high-conf invokes FakeToolPort without LlmPort.

| ID | Task | Files | Test |
|----|------|-------|------|
| TASK-W4-01 | `ToolPort` protocol + `FakeToolPort` | `intentifier/ports/` | call-count units |
| TASK-W4-02 | Wire `direct` path; TSV `tool_action` / `llm_used` | pipeline | units |

### Phase W5 — LlmPort + response + TUI — **Planned**

**GOAL-W5:** S5–S6 Met — low-conf FakeLlmPort; templates/phrase; TUI shows confidence/route/response.

| ID | Task | Files | Test |
|----|------|-------|------|
| TASK-W5-01 | `LlmPort` + `FakeLlmPort` | `intentifier/ports/` | units |
| TASK-W5-02 | Response templates + phrase | `intentifier/response/` | units |
| TASK-W5-03 | TUI Type/Select/Random widgets | `tui/screens/` | Pilot + skip-or-pass |

### Phase W6 — Close-out — **Planned**

**GOAL-W6:** S7 Met — gate green; INIT Status **Done**; as-built Done; Active INIT → none; `/ground-spec`.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | INIT-006 Done (extract frame) | W1+ — **satisfied** |
| DEP-02 | W0 tip accepted | W1 |
| DEP-03 | W1 schemas | W2 extract |
| DEP-04 | W2 extract + rule_strength | W3 scorer |
| DEP-05 | W3 route | W4–W5 ports |
| DEP-06 | W5 Done | W6 close |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | τ mis-tuned | Defaults locked; route gold in W3 |
| RISK-02 | Weak full-bank rules | Low-conf → LLM; zero-arg high strength |
| RISK-03 | Scope creep to live Cara | Done bar = fakes only |
| RISK-04 | Stale non-slice skip left in | Explicit W2 TASK |

---

## 5. Out of scope

- Live Cara HTTP / production LLM required for Done
- Multi-turn ask→merge dialogue
- Replacing classify with LLM
- Soft re-rank / ML confidence heads

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-007
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W1
waves:
  - id: W0
    title: "[W0] Spec Accepted"
    branch: feature/INIT-INTENTIFIER-007-w0-spec
    status: done
    depends_on: []
  - id: W1
    title: "[W1] Full-bank arg schemas"
    branch: feature/INIT-INTENTIFIER-007-w1-full-schemas
    status: next
    depends_on: [W0]
  - id: W2
    title: "[W2] Extract coverage"
    branch: feature/INIT-INTENTIFIER-007-w2-extract
    status: planned
    depends_on: [W1]
  - id: W3
    title: "[W3] Confidence + route"
    branch: feature/INIT-INTENTIFIER-007-w3-route
    status: planned
    depends_on: [W2]
  - id: W4
    title: "[W4] ToolPort direct path"
    branch: feature/INIT-INTENTIFIER-007-w4-toolport
    status: planned
    depends_on: [W3]
  - id: W5
    title: "[W5] LlmPort + response + TUI"
    branch: feature/INIT-INTENTIFIER-007-w5-llm-tui
    status: planned
    depends_on: [W4]
  - id: W6
    title: "[W6] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-007-w6-close
    status: planned
    depends_on: [W5]
```

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-27 | W0 Done — Spec package; W1 next |
