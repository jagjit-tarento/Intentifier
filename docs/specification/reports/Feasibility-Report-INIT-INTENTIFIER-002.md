# Feasibility report — INIT-INTENTIFIER-002 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-002 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-002.md](../product/INIT-INTENTIFIER-002.md) (wave **W1**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-002-w0-tui-spec` @ `77f505d` (`origin/main` still INIT-001 W3 `@e11d872`) |
| Review scope | **W1 only** — Textual scaffold; entrypoint → App; `verify_tui_app_boots` |
| Canon | INIT-002 W1/S1; ADR-003 Accepted; plan Phase W1 (outline) |
| Product lock | **TUI-only** — no Typer CLI at closure (W5); W1 may keep Typer temporarily unused |

## Summary

**W1 is buildable** once the implementation plan expands Phase W1 beyond outline and a branchable base exists (INIT-001 W4/W5 + W0 on `main`, or stacked feature branches). Expected gaps: no `textual` dependency, no `src/intentifier/tui/`, no `verify_tui_app_boots`, entrypoint still `intentifier.cli:app` (Typer). Textual’s `App.run_test()` / Pilot supports headless boot verify without HF. **0 Critical** for planning. Process gap: Phase W1 is outline-only. Process risk: `main` lacks INIT-001 W4/W5 and INIT-002 W0.

**Findings:** 7 total (0 Critical, 3 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Spec / ADR | W0 Spec Accepted; ADR-003 Accepted; TUI-only | INIT-002 Status Spec; ADR L5 |
| Plan | Active wave W1; Phase W1 **outline only** | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-002.md) L99–101 |
| As-built | TUI Planned (W0 Spec Accepted); code not started | [implementation-status.md](../as-built/implementation-status.md) L15, L27 |
| Dependencies | `rich` present; **no** `textual`; Typer entrypoint | `pyproject.toml` L16–24 |
| TUI package | Absent | `NO_TUI` |
| Verify | INIT-001 scripts only; no `verify_tui_*` | `tests/verify/` |
| Pytest async | No `pytest-asyncio` | `pyproject.toml` dev deps |
| `main` lag | W3 only | `origin/main` @ `e11d872` |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| INIT W1 / S1 | `intentifier` opens Textual app | Entrypoint → Typer `cli:app` | none | none | **gap** |
| INIT W1 | App mount / screen registry | no `tui/` | planned | planned | **gap** |
| INIT W1 | `verify_tui_app_boots` | absent | — | planned | **gap** |
| ADR-003 | Textual + Pilot; library domain | ADR Accepted; no code yet | — | — | **aligned** (docs) |
| As-built TUI | Not started | matches | — | — | **aligned** |
| Plan W1 | Expand TASK/FILE/TEST | outline only | — | — | **drift** |

## Findings by severity

### Critical

_None for starting W1 **planning**. Merging W1 to `main` without INIT-001 W4/W5 + W0 is blocked operationally (see SF2)._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W1 is outline-only** — need `/spec-implementation-plan` W1 with TASK/FILE/TEST before coding. | Plan L99–101 |
| SF2 | F10 | **`main` behind** INIT-001 W4/W5 and INIT-002 W0 — W1 should not target bare `main` until those land (or stack explicitly). | `origin/main` @ W3; plan L17, L34 |
| SF3 | F4/F8 | Pilot/`run_test` needs **async pytest** — `pytest-asyncio` (or equivalent) not in dev deps. | Textual testing guide; `pyproject.toml` L19–20 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Unit: mount app + assert Home screen id (Pilot). Verify: headless boot exit 0 — **no HF**, no classify. Do not retire CLI verifies in W1 (W5). | INIT L87–90; ADR L19 |
| V2 | F8 | W1 verify = toolchain + `verify_tui_app_boots` only; keep INIT-001 `verify_all` scripts registered until W5. | Plan WorkManifest W1 verify line |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F3 | No `textual`, `tui/`, `verify_tui_app_boots` — correct pre-W1. | Repo scan |
| G2 | F2 | Poetry script + `__main__` still Typer — W1 must retarget to Textual `App.run()` (thin launcher OK; full Typer removal is W5). | `pyproject.toml` L23–24; `__main__.py`; plan L101 |

## Impact surface (W1 implementation)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Deps | `pyproject.toml` / `poetry.lock` — `textual`; optional `pytest-asyncio` | import smoke |
| TUI | `src/intentifier/tui/app.py`, `screens/home.py` | `test_tui_app.py` (async Pilot) |
| Entrypoint | `__main__.py` + `[tool.poetry.scripts]` → launch App; optionally slim `cli.py` to call `run()` only | unit + verify boots |
| Verify | `tests/verify/verify_tui_app_boots.py`; register in `verify_all` | headless |
| Docs | as-built TUI partial; `tests/README.md` | same PR |

**Not in W1:** type/select/random/batch screens; deleting Typer subcommands; migrating `verify_cli_*` (W2–W5).

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Rich↔Textual version conflict | Pin compatible pair in W1; smoke import |
| A2 | Entrypoint flip breaks INIT-001 CLI verify mid-initiative | W1: launcher runs TUI by default **or** keep Typer until W5 — **lock in plan** (defer Q2) |
| A3 | Stacking W1 on W0 branch without main merge | Document base branch in plan; merge order INIT-001 → W0 → W1 |
| A4 | Async test config forgotten | Add `pytest-asyncio` + `asyncio_mode = auto` in W1 |

## Recommended plan edits (before code)

- Expand Phase W1 TASK/FILE/TEST (`/spec-implementation-plan` W1).
- Lock entrypoint behavior for W1 vs W5 (TUI-default now vs dual until W5).
- Require `pytest-asyncio` in W1 FILE list.
- State base branch: `main` after merges **or** `feature/INIT-INTENTIFIER-002-w1-…` from W0 tip.

## PM questions

### Blocking

_None for W1 **planning**. Do not merge W1 to stale `main` without INIT-001 W4/W5 + W0._

### Defer

1. Expand W1 implementation plan before coding? *(Assumption: **yes**.)*
2. **W1 entrypoint:** (A) `intentifier` → Textual only (Typer subcommands unreachable until deleted in W5), or (B) keep Typer commands working until W5 and add separate launch path? *(Assumption: **A** — TUI-only product lock; temporary break of CLI UX OK if INIT-001 verifies still importable via library / existing scripts calling `cli.app` until migrated.)*  
   **Refined assumption:** W1 changes Poetry script + `__main__` to Textual; leave `cli.py` module for existing `verify_cli_*` imports until W5; those verifies continue to import `intentifier.cli:app` directly (not via `intentifier` console script).
3. Add `pytest-asyncio` in W1? *(Assumption: **yes**.)*
4. Base W1 branch from W0 tip now (stacked), merge to `main` later? *(Assumption: **yes** if INIT-001 not yet on `main`.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | W0 docs done; no TUI code |
| F2 Spec → service map | FAIL (gap) | G1/G2 expected |
| F3 Spec → verify map | FAIL (gap) | `verify_tui_app_boots` missing |
| F4 Spec → unit map | FAIL (gap) | no `test_tui_app`; SF3 async |
| F5 As-built drift | PASS | Planned / not started aligned |
| F6 Docs drift | FAIL | SF1 thin W1 plan |
| F7 Overlap | PASS (guidance) | V1 boot only |
| F8 CI vs live | PASS / note | V2; SF3 asyncio |
| F9 Cross-service | SKIPPED | N/A |
| F10 Assumptions | FAIL | SF2 main; A2 entrypoint |
| F11 Effort drivers | PASS | Dep pin; Pilot boot; entrypoint retarget |
| F12 PM questions | PASS | Defer Q1–Q4 |

**W1 start recommendation:** **Go** after `/spec-implementation-plan` W1, under defer Q1–Q4; branch from W0 tip (or `main` once caught up).
