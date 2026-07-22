# Feasibility report — INIT-INTENTIFIER-002 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-002 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-002.md](../product/INIT-INTENTIFIER-002.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-002-w4-tui-batch` @ `346e13b` |
| Review scope | **W5 only** — Remove Typer CLI; migrate verifies; polish; S4–S6; `/ground-spec` |
| Canon | INIT-002 W5; ADR-003; plan Phase W5 (outline) |
| Product lock | TUI-only; no CliRunner; domain library APIs remain |

## Summary

**W5 is buildable** on W1–W4 TUI screens + Pilot verifies. Remaining work is **deletion/migration**, not new product flows: remove `cli.py` / Typer dependency, retire `verify_cli_classify_paths` + CLI-driven `verify_batch_benchmark_tsv` (or rewrite batch verify to call `run_batch` directly), delete `test_cli_args.py`, scrub README/as-built/feature map to TUI-only, mark INIT-002 Done, `/ground-spec`. TUI verifies already cover type/select/random/batch. **0 Critical.** Design choices: how to replace CLI batch verify (library-direct vs drop if TUI batch verify is enough); whether Goal “Observability status bar” is in W5 polish or deferred.

**Findings:** 8 total (0 Critical, 3 Should fix, 2 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| TUI W1–W4 | Done — Home/Type/Select/Random/Batch | `tui/screens/*`; as-built L15–19 |
| Entrypoint | Already TUI (`__main__:main`) | `pyproject.toml` L25–26 |
| Typer surface | Still present | `src/intentifier/cli.py`; dep `typer` in `pyproject.toml` L16 |
| CLI units | `test_cli_args.py` via CliRunner | `tests/unit/test_cli_args.py` |
| CLI verifies | `verify_cli_classify_paths`, `verify_batch_benchmark_tsv` use CliRunner | `tests/verify/` |
| TUI verifies | boots + type + select/random + batch | `verify_tui_*` registered in `verify_all` |
| Domain verifies | data/precompute/classify — library, no Typer | keep |
| Plan W5 | Outline | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-002.md) L70–72 |
| As-built | INIT-002 **In progress** (W1–W4) | implementation-status L15 |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W5 / S4 | No Typer CLI; docs TUI-only | `cli.py` + README CLI note remain | `test_cli_args` | CLI verifies | **gap** |
| W5 / S5 | `verify_all` without CliRunner | two verifies import CliRunner | — | FAIL until migrate | **gap** |
| W5 / S6 | INIT-002 Done in as-built + feature map | In progress | — | — | **gap** |
| INIT L81 | Entrypoint smoke | `__main__` + `verify_tui_app_boots` | yes | yes | **partial** (exists; keep) |
| INIT Goals Observability | Status bar embedder/model/artifacts | not implemented | — | — | **gap / polish?** |
| ADR-003 | Remove Typer by closure | deferred to W5 | — | — | **aligned** (intent) |
| Plan W5 | Expand TASK/FILE/TEST | outline only | — | — | **drift** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W5 is outline-only** — expand `/spec-implementation-plan` W5 before coding. | Plan L70–72 |
| SF2 | F3 / F8 | **Migrate or delete** `verify_cli_classify_paths` and CLI CliRunner path in `verify_batch_benchmark_tsv` — TUI Pilot already covers classify modes + batch; batch domain can call `run_batch` directly if a library verify is kept. | INIT L90, S5; verify scripts |
| SF3 | F10 | Spec Goal **Observability** (status bar) never waved — lock: **minimal Footer/Header polish in W5** vs **defer** post-INIT. | INIT Goals L25; no status widgets beyond Footer |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | After CLI removal: units for pipeline/probes/batch/TUI remain; **delete** `test_cli_args` (or rewrite to library helpers only — prefer delete). No new cosine asserts. | overlap; ADR-003 |
| V2 | F8 | `verify_all` must unregister CLI scripts; gate = `make check && make test && VERIFY_HF=0 verify_all` (+ optional live HF). Entrypoint smoke already covered by `verify_tui_app_boots`. | INIT W5 verify focus |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | `cli.py` + `typer` dep + README “legacy CLI” — expected pre-W5. | `cli.py`; `pyproject.toml`; README L40 |
| G2 | F5 | As-built still lists CLI capability Done (INIT-001) and INIT-002 In progress — W5 must flip INIT-002 to **Done** and note CLI **Removed**. | as-built L13–15 |
| G3 | F11 | Rich may remain (Textual/tables); confirm Typer-only removal — do not remove `rich` unless unused. | Textual depends on Rich |

## Impact surface (W5 implementation)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Delete CLI | remove `src/intentifier/cli.py` | delete `test_cli_args.py` |
| Deps | `pyproject.toml` — drop `typer` | poetry lock |
| Verify migrate | delete `verify_cli_classify_paths.py`; rewrite `verify_batch_benchmark_tsv` → library `run_batch` **or** retire if `verify_tui_batch_summary` + `test_batch_summary` suffice | `verify_all` |
| Docs | README TUI-only; as-built Done; `tests/README` feature map; INIT status; plan | same PR |
| Polish | Optional status bar / Footer embedder+model; `/ground-spec` | light unit if status widgets |
| Smoke | Keep `verify_tui_app_boots`; optional import smoke without Typer | existing |

**Not in W5:** New classify modes; web UI; reopening domain contracts; mid-batch cancel (unless tiny polish).

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Dropping CLI batch verify loses library-only HF path | Prefer rewrite to `run_batch` (no CliRunner) **or** rely on TUI batch verify + domain units (lock Q3) |
| A2 | External users still call Typer | Product lock: no CLI; document in README |
| A3 | `poetry.lock` / CI local gate breaks | `poetry lock` + `make check` |
| A4 | Status bar scope creep | Defer or minimal one-line Footer |
| A5 | INIT-001 as-built CLI row confusion | Mark “Removed (INIT-002 W5)” not “Done” |

## Recommended plan edits

- Expand Phase W5 TASK/FILE/TEST.
- Lock: delete `cli.py`, `test_cli_args`, `verify_cli_classify_paths`; drop `typer` dep.
- Lock: rewrite `verify_batch_benchmark_tsv` to call `run_batch` directly **or** remove and keep TUI + unit coverage.
- Lock: Observability — **defer** full status bar **or** add minimal Header subtitle (embedder/model) in W5.
- Require `/ground-spec` + INIT-002 Done in as-built/feature map.

## PM questions

### Blocking

_None for W5 planning under defer assumptions._

### Defer

1. Expand W5 implementation plan before code? *(Assumption: **yes**.)*
2. Delete `cli.py` + drop `typer` dependency entirely? *(Assumption: **yes**.)*
3. CLI batch verify: **rewrite** to library `run_batch` (no CliRunner) vs **delete** and rely on `verify_tui_batch_summary` + `test_batch_summary`? *(Assumption: **rewrite library-direct** — keeps HF skippable domain batch verify without Typer.)*
4. Observability status bar in W5 polish? *(Assumption: **minimal** — show embedder/model in Header or Footer subtitle; not full artifacts health.)*
5. Delete `test_cli_args.py` wholesale? *(Assumption: **yes** — coverage lives in pipeline/probes/TUI/batch units.)*
6. Mark INIT-INTENTIFIER-002 product status Spec→**Done** in product doc? *(Assumption: **yes** with `/ground-spec`.)*
7. W5 merge OK with `VERIFY_HF=0 verify_all`? *(Assumption: **yes**.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | TUI complete; Typer still present |
| F2 Spec → service map | FAIL (gap) | G1 cli.py to remove |
| F3 Spec → verify map | FAIL | SF2 CliRunner verifies remain |
| F4 Spec → unit map | FAIL (gap) | `test_cli_args` to remove |
| F5 As-built | FAIL (gap) | G2 INIT-002 not Done yet |
| F6 Docs drift | FAIL | SF1 thin W5 plan; README legacy CLI |
| F7 Overlap | PASS (guidance) | V1 |
| F8 CI vs live | PASS | V2; HF SKIP |
| F9 Cross-service | SKIPPED | N/A |
| F10 Assumptions | FAIL | SF3 observability; A1 batch verify |
| F11 Effort drivers | PASS | delete/migrate; lock; docs; optional polish |
| F12 PM questions | PASS | Defer Q1–Q7 |

**W5 start recommendation:** **Go** after `/spec-implementation-plan` W5, under defer Q1–Q7.
