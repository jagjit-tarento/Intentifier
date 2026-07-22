---
goal: INIT-INTENTIFIER-002 — implementation plan (W5 Done; initiative closed)
initiative: INIT-INTENTIFIER-002
status: Done
date_created: 2026-07-21
updated: 2026-07-22
active_wave: closed
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md
---

# Implementation plan — INIT-INTENTIFIER-002

**Product lock:** **TUI only — no Typer CLI** — **closed** (W5).

**Active slice:** none — initiative **Done**.

## Locked decisions (W5) — applied

| Topic | Decision |
|-------|----------|
| Typer CLI | Deleted `cli.py`; dropped `typer` dep |
| Batch verify | Library `run_batch` (no CliRunner) |
| Classify CLI verify | Deleted |
| Observability | `#home-status` embedder + model |
| Status | INIT-002 **Done** |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 … REQ-W5 | INIT-002 | Full initiative | **Done** |

---

## 2. Implementation phases

### Phase W0–W5 — **DONE**

| Wave | Branch tip (approx) |
|------|---------------------|
| W0 | `…-w0-tui-spec` @ `77f505d` |
| W1 | `…-w1-tui-scaffold` @ `0ec47df` |
| W2 | `…-w2-tui-type` @ `29a652a` |
| W3 | `…-w3-tui-select-random` @ `60b9d1d` |
| W4 | `…-w4-tui-batch` @ `346e13b` |
| W5 | `…-w5-tui-polish` (this) |

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-002
delivery_model: waves
codebase: Intentifier
status: done
work:
  - id: W0
    status: done
  - id: W1
    status: done
  - id: W2
    status: done
  - id: W3
    status: done
  - id: W4
    status: done
    branch: feature/INIT-INTENTIFIER-002-w4-tui-batch
  - id: W5
    status: done
    title: "[W5] Remove Typer CLI; migrate verify; polish"
    branch: feature/INIT-INTENTIFIER-002-w5-tui-polish
    verify: "make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1–P10 (W5) | PASS at plan time; implementation closes initiative |

**Next action:** none — INIT-INTENTIFIER-002 closed. Optional: merge wave branches to `main`.
