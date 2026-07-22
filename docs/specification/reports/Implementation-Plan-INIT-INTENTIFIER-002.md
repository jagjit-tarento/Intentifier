---
goal: INIT-INTENTIFIER-002 — implementation plan (W1 Done; next W2)
initiative: INIT-INTENTIFIER-002
status: Planned
date_created: 2026-07-21
updated: 2026-07-22
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md
---

# Implementation plan — INIT-INTENTIFIER-002

**Product lock:** **TUI only — no Typer CLI** at initiative closure (W5).

**Base for W1:** Prefer `main` after INIT-001 W4/W5 + INIT-002 W0 merge. **If `main` lagging:** branch from `feature/INIT-INTENTIFIER-002-w0-tui-spec` tip (stacked) — locked by feasibility defer Q4.  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

**Active slice:** **W2** (next). **W1 Done** — Textual scaffold + entrypoint.

## Locked decisions (W1)

| Topic | Decision |
|-------|----------|
| Framework | **Textual** (+ existing Rich); pin compatible versions |
| Entrypoint (W1) | `intentifier` / `python -m intentifier` → `IntentifierApp().run()` |
| Typer in W1 | **Keep** `cli.py` module for existing `verify_cli_*` imports; **do not** wire it as the Poetry console script |
| Console script | `[tool.poetry.scripts] intentifier = "intentifier.__main__:main"` (or `intentifier.tui.app:run`) — **not** `intentifier.cli:app` |
| Async tests | Add **`pytest-asyncio`**; `asyncio_mode = auto` in pytest config |
| W1 verify | Headless Pilot boot only — **no HF** |
| CLI verifies | Remain registered until W5 (import `intentifier.cli.app` directly) |
| Out of W1 | Type/select/random/batch screens; deleting Typer; retiring CLI verifies |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT-002 W0 | Spec + ADR + profile TUI-only | **Done** |
| REQ-W1 | INIT-002 W1; S1 | Textual scaffold; entrypoint → App; boot verify | **Done** |
| REQ-W2 | INIT-002 W2; S2 | Type screen + TSV | **Active** |
| REQ-W3 | INIT-002 W3; S2 | Select + Random screens | Planned |
| REQ-W4 | INIT-002 W4; S3 | Batch progress + summary | Planned |
| REQ-W5 | INIT-002 W5; S4–S6 | Remove Typer; migrate verify; polish | Planned |

---

## 2. Implementation phases

### Phase W0 — **DONE** (2026-07-22)

Spec Accepted; ADR-003 Accepted; service profile TUI-only. Branch: `feature/INIT-INTENTIFIER-002-w0-tui-spec` @ `77f505d`.

---

### Phase W1 — Textual scaffold — **DONE**

**GOAL-W1:** Install Textual; `IntentifierApp` + Home screen; console/`-m` entry launches TUI; headless boot verify PASS. **Completed on `feature/INIT-INTENTIFIER-002-w1-tui-scaffold`.**

See TASK-W1-01…11 in git history / prior plan revision for the executable checklist.

### Phase W2 — Type screen (outline)

Type → `classify` → result widgets → TSV; Pilot; `VERIFY_HF=0` SKIP.

### Phase W3 — Select + Random (outline)

ListView + seed; Pilot verify.

### Phase W4 — Batch screen (outline)

Progress + `run_batch` worker; summary; Pilot verify.

### Phase W5 — Remove CLI + closure (outline)

Delete Typer/`cli.py` commands; drop `typer` if unused; replace CLI verifies with TUI Pilot; README TUI-only; `/ground-spec`.

---

## 3. Dependencies (DEP)

```text
W0 Done → W1 (this) → W2 → W3 → W4 → W5
Base: W0 tip and/or main after INIT-001 W4/W5 + W0
```

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0 Spec/ADR | W1 |
| DEP-02 | Textual + pytest-asyncio install | Pilot tests |
| DEP-03 | Keep `cli.py` until W5 | INIT-001 CLI verifies mid-initiative |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Rich/Textual pin conflict | Lock in TASK-W1-01; smoke import |
| RISK-02 | Console script breaks CLI verify | Verifies import `cli.app` directly (locked) |
| RISK-03 | Async pytest misconfig | TASK-W1-02 + one green async test |
| RISK-04 | Stale `main` | Stack from W0 tip (Q4) |

---

## 5. Out of scope (W1)

- Classify / select / random / batch UI
- Removing Typer or CLI verify scripts
- HF / Settings in boot verify
- Web UI / GitHub Actions

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-002
delivery_model: waves
codebase: Intentifier
work:
  - id: W0
    status: done
    branch: feature/INIT-INTENTIFIER-002-w0-tui-spec
  - id: W1
    status: done
    title: "[W1] Textual app scaffold; intentifier launches TUI"
    branch: feature/INIT-INTENTIFIER-002-w1-tui-scaffold
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_app_boots"
  - id: W2
    title: "[W2] TUI type classify screen"
    branch: feature/INIT-INTENTIFIER-002-w2-tui-type
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_type_classify"
  - id: W3
    title: "[W3] TUI select and random screens"
    branch: feature/INIT-INTENTIFIER-002-w3-tui-select-random
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_select_random"
  - id: W4
    title: "[W4] TUI batch progress and summary"
    branch: feature/INIT-INTENTIFIER-002-w4-tui-batch
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_batch_summary"
  - id: W5
    title: "[W5] Remove Typer CLI; migrate verify; polish"
    branch: feature/INIT-INTENTIFIER-002-w5-tui-polish
    verify: "make check && make test && poetry run python -m tests.verify.verify_all"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS (W1 detailed) |
| P3 Every TASK has FILE paths | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS |
| P6 Scope = W1 scaffold only | PASS |
| P7 Feasibility addressed | PASS — SF1–SF3 → tasks; Q2 entrypoint; Q3 asyncio; Q4 stack base |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W1-11) |
| P10 Self-contained for W1 | PASS |

**Next action:** `/pre-implement` W2 → Type screen.
