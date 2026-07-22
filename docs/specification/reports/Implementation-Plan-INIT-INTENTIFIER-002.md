---
goal: INIT-INTENTIFIER-002 — implementation plan (W2 expanded; W1 Done)
initiative: INIT-INTENTIFIER-002
status: Planned
date_created: 2026-07-21
updated: 2026-07-22
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md
---

# Implementation plan — INIT-INTENTIFIER-002

**Product lock:** **TUI only — no Typer CLI** at initiative closure (W5).

**Active slice:** **W3** (next). **W2 Done** — Type screen + TSV.

## Locked decisions (W2) — from feasibility defer Q1–Q5

| Topic | Decision |
|-------|----------|
| Shared classify+log | Extract thin **`classify_and_log`** (no Rich print) to `src/intentifier/pipeline.py`; CLI `run_classify_and_log` calls it then prints; TUI calls it only |
| Live classify | Textual **`@work` / worker** (thread) — never block UI thread on HF encode |
| Home → Type | **Both** — Button `#btn-type` (“Type probe”) **and** binding **`t`** |
| Units | Pilot + **mocked** `classify` / `classify_and_log`; assert widgets + TSV `input_mode=type` |
| Live verify | Mini fixture + HF when available; **`VERIFY_HF=0` → SKIP** (exit 0) |
| Overlap | Do **not** re-assert cosine/mismatch math in TUI tests |
| Typer / CLI verifies | **Keep** until W5; W2 only **adds** TUI type verify |
| Out of W2 | Select / random / batch screens; deleting Typer; status-bar polish beyond what’s needed for type |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT-002 W0 | Spec + ADR + profile TUI-only | **Done** |
| REQ-W1 | INIT-002 W1; S1 | Textual scaffold; entrypoint → App; boot verify | **Done** |
| REQ-W2 | INIT-002 W2; S2 | Type screen + TSV (`input_mode=type`) | **Done** |
| REQ-W3 | INIT-002 W3; S2 | Select + Random screens | **Active** |
| REQ-W4 | INIT-002 W4; S3 | Batch progress + summary | Planned |
| REQ-W5 | INIT-002 W5; S4–S6 | Remove Typer; migrate verify; polish | Planned |

---

## 2. Implementation phases

### Phase W0 — **DONE** (2026-07-22)

Spec Accepted; ADR-003 Accepted; service profile TUI-only. Branch: `feature/INIT-INTENTIFIER-002-w0-tui-spec` @ `77f505d`.

### Phase W1 — Textual scaffold — **DONE**

**GOAL-W1:** Textual app + Home; `intentifier` → TUI; `verify_tui_app_boots`. Branch: `feature/INIT-INTENTIFIER-002-w1-tui-scaffold` @ `0ec47df`.

---

### Phase W2 — Type screen — **DONE**

**GOAL-W2:** Type → classify → widgets → TSV; Pilot; VERIFY_HF SKIP. Branch: `feature/INIT-INTENTIFIER-002-w2-tui-type`.

See TASK-W2-01…14 for the executable checklist (completed this wave).

### Phase W3 — Select + Random (outline)

ListView + seed; `verify_tui_select_random`; reuse `classify_and_log` with `input_mode` select|random.

### Phase W4 — Batch screen (outline)

Progress + `run_batch` worker; summary; `verify_tui_batch_summary`.

### Phase W5 — Remove CLI + closure (outline)

Delete Typer/`cli.py` commands; drop `typer` if unused; replace CLI verifies with TUI Pilot; README TUI-only; `/ground-spec`.

---

## 3. Dependencies (DEP)

```text
W0 Done → W1 Done → W2 (this) → W3 → W4 → W5
Base: W1 tip (or main after W1 merge)
```

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W2-01 | W1 scaffold (`IntentifierApp`, Home, pytest-asyncio) | Type screen / Pilot |
| DEP-W2-02 | INIT-001 `classify` + `append_run` + Settings | pipeline + live verify |
| DEP-W2-03 | Mini fixtures + VERIFY_HF skip pattern | `verify_tui_type_classify` |
| DEP-W2-04 | Keep `cli.py` until W5 | CLI verifies mid-initiative |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W2-01 | HF freezes TUI | TASK-W2-05 worker (feasibility SF2) |
| RISK-W2-02 | TUI imports Typer `cli` | TASK-W2-02 pipeline extract (G2) |
| RISK-W2-03 | `t` binding steals keys while typing | Screen-local Home binding only; Type focuses Input |
| RISK-W2-04 | Pilot hard to submit Input | Document Button id + Enter; pause after press |
| RISK-W2-05 | CLI refactor breaks verifies | TASK-W2-03 + full `make test` |
| RISK-W2-06 | Missing artifacts in verify | Reuse verify_cli pattern: precompute mini or SKIP |

---

## 5. Out of scope (W2)

- Select / random / batch screens
- Removing Typer or retiring `verify_cli_*`
- Web UI / GitHub Actions
- Changing contracts §5 / `input_mode` vocabulary
- Re-testing cosine / mismatch math in TUI verify
- Full observability status bar (embedder health) — defer unless trivial stub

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
    status: done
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
| P2 Every REQ has ≥1 TASK | PASS (W2 TASK-W2-01…14) |
| P3 Every TASK has FILE paths | PASS (FILE-W2-*) |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS (TEST-W2-*) |
| P6 Scope = W2 type only | PASS |
| P7 Feasibility addressed | PASS — SF1 plan expand; SF2 worker; G2 pipeline; Q1–Q5 locked |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W2-13) |
| P10 Self-contained for W2 | PASS |

**Next action:** `/pre-implement` W3 → Select + Random screens.
