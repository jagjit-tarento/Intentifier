---
goal: INIT-INTENTIFIER-005 — W5 Close-out / ground-spec
initiative: INIT-INTENTIFIER-005
status: Done
date_created: 2026-07-23
updated: 2026-07-23
active_wave: none
source_spec: docs/specification/product/INIT-INTENTIFIER-005.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-005.md
---

# Implementation plan — INIT-INTENTIFIER-005

**Product lock:** W0–W5 **Done**. Initiative closed — RuntimeSession preload live; ground-spec S1–S6 Met.

**Active slice:** none (initiative complete).

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `510bb5a` | Done — Spec Accepted |
| W1 | `6478c89` | Done — RuntimeSession + `bundle=` |
| W2 | `c3c0155` | Done — App/Home preload UX |
| W3 | `9fef100` | Done — screens pass session |
| W4 | `70cd24b` | Done — verify inject |
| W5 | (this PR) | **Done** — close-out / ground-spec |

### W5 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Product `src/` | **No changes** |
| S5 documentation | README — preload once; `.env` change → re-precompute → **restart TUI** |
| Problem section | Historical “Before INIT-005…” |
| S1–S6 table | **Met** with evidence |
| INIT / as-built | **Done** |
| AGENTS Active INIT | `none` — latest closed INIT-005 |
| Branch | `feature/INIT-INTENTIFIER-005-w5-close` from `70cd24b` |

---

## 1. Requirements (REQ)

| ID | Summary | Wave |
|----|---------|------|
| REQ-W0–W4 | Spec + library + Home + screens + live inject | **Done** |
| REQ-W5-01…07 | S Met; README; as-built Done; ground-spec; gates | **Done** |

---

## 2. Implementation phases

### Phase W0–W4 — **DONE**

W4 tip `70cd24b`.

### Phase W5 — Close-out / ground-spec (**DONE**)

**GOAL-W5:** Initiative closed. Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S6.

| Task | Status |
|------|--------|
| TASK-W5-01…09 | Done in this PR |

#### Files (W5)

| Path | Action |
|------|--------|
| `docs/specification/product/INIT-INTENTIFIER-005.md` | Done |
| `docs/specification/as-built/implementation-status.md` | Done |
| `tests/README.md` | Done |
| `README.md` | Done |
| `AGENTS.md` | Done |
| `docs/specification/README.md` | Done |
| `docs/specification/product/00-service-profile.md` | Done |
| `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-005.md` | Done |

#### Tests (W5)

| Command | Proves |
|---------|--------|
| `make check && make test` | Gate |
| `poetry run python -m tests.verify.verify_tui_app_boots` | Boot no HF |
| `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | SKIP path |

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-005
delivery_model: waves
codebase: Intentifier
status: done
active_wave: none
waves:
  - id: W0
    tip: "510bb5a"
    status: done
  - id: W1
    tip: "6478c89"
    status: done
  - id: W2
    tip: "c3c0155"
    status: done
  - id: W3
    tip: "9fef100"
    status: done
  - id: W4
    tip: "70cd24b"
    status: done
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-005-w5-close
    status: done
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1–P10 | PASS | W5 docs close-out executed |
