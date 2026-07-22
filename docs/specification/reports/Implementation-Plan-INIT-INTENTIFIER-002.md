---
goal: INIT-INTENTIFIER-002 — implementation plan (W4 expanded; W3 Done)
initiative: INIT-INTENTIFIER-002
status: Planned
date_created: 2026-07-21
updated: 2026-07-22
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md
---

# Implementation plan — INIT-INTENTIFIER-002

**Product lock:** **TUI only — no Typer CLI** at initiative closure (W5).

**Active slice:** **W5** (next). **W4 Done** — Batch progress + summary.

## Locked decisions (W4) — from feasibility defer Q1–Q7

| Topic | Decision |
|-------|----------|
| Progress API | Extend `run_batch(..., on_progress: Callable[[int, int, str], None] \| None = None)` — call **after each probe** with `(i, n, text)` where `i` is 1-based completed count, `n=len(sentences)`; CLI omits callback (unchanged) |
| Progress UI | `#batch-progress` **Static** text `i/n` (Pilot-friendly); optional ProgressBar OK but not required |
| Cancel | **Out of W4** — no abort mid-batch |
| Gold | Auto-load `data/sentences_gold.tsv` (or cwd-relative) if present — CLI `_default_gold_path` parity; optional `#gold-path` Input override (empty = default/none) |
| Run path | Worker `@work(thread=True)` → load `SentenceBank` + optional `GoldMap` → `run_batch`; `call_from_thread` for progress + final summary |
| Summary UI | Show `#batch-summary` with rows (at least `__overall__` accuracy when labeled); Static multiline OK (no mandatory DataTable) |
| Status | `#batch-status` Idle / Running… / Done / Error; show `summary_path` on success |
| Home → Batch | **Both** — Button `#btn-batch` (“Batch”) **and** binding **`b`** (Home-local) |
| Units | Domain: callback invoked N times; Pilot: mock `run_batch` / or FakeEmbedder path; assert progress text + overall display + files under tmp |
| Live verify | Mini sentences + gold fixture + HF or **`VERIFY_HF=0` → SKIP**; assert `input_mode=batch` rows + `summary_*.tsv` with `__overall__`; **no** re-assert summary math |
| Overlap | Keep `test_batch_summary` as math SSOT; TUI verify does not duplicate accuracy formulas |
| Typer / CLI verifies | **Keep** until W5; W4 only **adds** `verify_tui_batch_summary` |
| Out of W4 | Removing Typer; retiring CLI verifies; cancel; Type/Select/Random redesign |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT-002 W0 | Spec + ADR + profile TUI-only | **Done** |
| REQ-W1 | INIT-002 W1; S1 | Textual scaffold; entrypoint → App; boot verify | **Done** |
| REQ-W2 | INIT-002 W2; S2 | Type screen + TSV (`input_mode=type`) | **Done** |
| REQ-W3 | INIT-002 W3; S2 | Select + Random screens + TSV | **Done** |
| REQ-W4 | INIT-002 W4; S3 | Batch progress + summary | **Done** |
| REQ-W5 | INIT-002 W5; S4–S6 | Remove Typer; migrate verify; polish | **Active** |

---

## 2. Implementation phases

### Phase W0–W3 — **DONE**

| Wave | Branch tip (approx) |
|------|---------------------|
| W0 | `feature/INIT-INTENTIFIER-002-w0-tui-spec` @ `77f505d` |
| W1 | `…-w1-tui-scaffold` @ `0ec47df` |
| W2 | `…-w2-tui-type` @ `29a652a` |
| W3 | `…-w3-tui-select-random` @ `60b9d1d` |

---

### Phase W4 — Batch screen — **DONE**

**GOAL-W4:** Batch → `run_batch` + progress + summary; Pilot; VERIFY_HF SKIP. Branch: `feature/INIT-INTENTIFIER-002-w4-tui-batch`.

See TASK-W4-01…14 (completed this wave).

### Phase W5 — Remove CLI + closure (outline)

Delete Typer/`cli.py` commands; drop `typer` if unused; replace CLI verifies with TUI Pilot; README TUI-only; `/ground-spec`.

---

## 3. Dependencies (DEP)

```text
W0 → W1 → W2 → W3 Done → W4 (this) → W5
Base: W3 tip (or main after W3 merge)
```

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W4-01 | W3 Home/nav + worker patterns | BatchScreen |
| DEP-W4-02 | `run_batch` / `GoldMap` / `SentenceBank` | domain wire |
| DEP-W4-03 | `on_progress` API change | live progress UI |
| DEP-W4-04 | Mini fixtures + gold fixture + VERIFY_HF skip | `verify_tui_batch_summary` |
| DEP-W4-05 | Keep `cli.py` until W5 | CLI batch verify mid-initiative |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W4-01 | HF batch long on Pi | Worker only; no cancel in W4 (locked) |
| RISK-W4-02 | Progress updates from wrong thread | `call_from_thread` only |
| RISK-W4-03 | Callback breaks CLI | Default `None`; CLI unchanged |
| RISK-W4-04 | Gold path wrong in verify | Temp gold fixture + env overrides |
| RISK-W4-05 | Pilot race on progress | Mock `run_batch` that fires callback then returns; `wait_for_complete` |
| RISK-W4-06 | Duplicate summary math in TUI tests | Assert presence of `__overall__` / file only |

---

## 5. Out of scope (W4)

- Cancel / abort mid-batch
- Removing Typer or retiring `verify_cli_*` / CLI batch verify
- Web UI / GitHub Actions
- Changing contracts §5 vocabulary
- Re-testing cosine or summary accuracy formulas in TUI verify
- Redesigning Type/Select/Random screens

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
    branch: feature/INIT-INTENTIFIER-002-w1-tui-scaffold
  - id: W2
    status: done
    branch: feature/INIT-INTENTIFIER-002-w2-tui-type
  - id: W3
    status: done
    title: "[W3] TUI select and random screens"
    branch: feature/INIT-INTENTIFIER-002-w3-tui-select-random
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_select_random"
  - id: W4
    status: done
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
| P2 Every REQ has ≥1 TASK | PASS (W4 TASK-W4-01…14) |
| P3 Every TASK has FILE paths | PASS (FILE-W4-*) |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS (TEST-W4-*) |
| P6 Scope = W4 batch only | PASS |
| P7 Feasibility addressed | PASS — SF1 expand; SF2 on_progress; SF3 gold; Q1–Q7 locked |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W4-13) |
| P10 Self-contained for W4 | PASS |

**Next action:** `/pre-implement` W5 → Remove Typer CLI; migrate verify; polish.
