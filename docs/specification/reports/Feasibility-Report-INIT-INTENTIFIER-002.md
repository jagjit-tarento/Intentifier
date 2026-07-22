# Feasibility report — INIT-INTENTIFIER-002 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-002 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-002.md](../product/INIT-INTENTIFIER-002.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-002-w3-tui-select-random` @ `60b9d1d` |
| Review scope | **W4 only** — Batch progress + summary UI; `verify_tui_batch_summary` |
| Canon | INIT-002 W4/S3; ADR-003; plan Phase W4 (outline) |
| Product lock | TUI-only; reuse `run_batch` / gold / summary TSV |

## Summary

**W4 is buildable** on W3 TUI patterns (Home nav, `@work` workers, Pilot) plus INIT-001 `run_batch`, `GoldMap`, `make_run_id`, and existing `test_batch_summary` / CLI batch verify. Expected gaps: no `BatchScreen`, no Home `b` nav, no `verify_tui_batch_summary`, Phase W4 outline-only. **Main design gap:** spec unit focus is “Progress callbacks” but `run_batch` today has **no** progress hook — must add an optional callback (preferred) or accept coarse Done-only progress. **0 Critical** if callback (or documented no mid-run progress) is locked before coding.

**Findings:** 8 total (0 Critical, 3 Should fix, 2 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| W3 TUI | Home + Type/Select/Random Done | `tui/screens/{home,type,select,random}.py` |
| Batch domain | `run_batch` writes runs + `summary_<run_id>.tsv` | `src/intentifier/batch.py` L130+; `test_run_batch_writes_runs_and_summary` |
| Progress API | **Absent** — sync loop, no callback | `batch.py` `run_batch` signature L130–139 |
| Gold | Optional `GoldMap.load` | `data/gold.py`; CLI `--gold` |
| Plan W4 | Outline one-liner | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-002.md) L71–73 |
| As-built | Batch TUI deferred | [implementation-status.md](../as-built/implementation-status.md) L15–17, L47, Deferred “TUI batch” |
| Verify | CLI `verify_batch_benchmark_tsv`; no TUI batch verify | `tests/verify/` |
| Units | Domain batch summary + CLI batch; no TUI batch Pilot | `test_batch_summary.py`, `test_cli_args.py` |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| INIT W4 / S3 | Batch TUI writes summary + shows overall accuracy when gold | no BatchScreen | planned mock | planned / SKIP | **gap** |
| INIT L80 | Progress callbacks | `run_batch` has no callback | — | — | **gap / drift** |
| ADR-003 | Call `run_batch` only | library exists | — | — | **aligned** (API) |
| Plan W4 | Expand TASK/FILE/TEST | outline only | — | — | **drift** |
| As-built | TUI batch not started | matches | — | — | **aligned** |
| Contracts | `input_mode=batch` + summary schema | `batch.py` / logging | yes | CLI verify | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W4 is outline-only** — expand `/spec-implementation-plan` W4 before coding. | Plan L71–73 |
| SF2 | F10 / F2 | Spec requires **progress callbacks**; `run_batch` has none — lock **optional `on_progress(i, n, text)`** (or similar) in `batch.py` for W4, keep CLI unchanged. | INIT L80; `batch.py` L130–182 |
| SF3 | F10 | Gold UX unspecified — default path `data/sentences_gold.tsv` if present (CLI parity) vs optional path Input? | `cli.py` `_default_gold_path`; INIT S3 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Unit: Pilot batch with **mocked** `run_batch` (fast); assert progress widget updates if callback wired, summary/`__overall__` display, files written under tmp. Verify: live mini bank + gold fixture HF or **`VERIFY_HF=0` SKIP**. Do not re-assert summary math (covered by `test_batch_summary`). | INIT L87–90; overlap |
| V2 | F8 | Keep `verify_batch_benchmark_tsv` (CLI) until W5; W4 **adds** `verify_tui_batch_summary`. | `verify_all`; plan W5 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No BatchScreen / Home batch nav / TUI batch Pilot — expected pre-W4. | `tui/screens/`; `home.py` “batch later” |
| G2 | F11 | Long HF batch on worker thread will take minutes on Pi — need cancel? Spec silent; defer cancel unless easy. | RISK pattern |
| G3 | F2 | Summary display: DataTable vs Static lines for `summary_rows` — unspecified. | CLI Rich table in `cli.py` L132–145 |

## Impact surface (W4 implementation)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Domain | `batch.py` — optional progress callback | unit: callback invoked N times |
| Screen | `tui/screens/batch.py` — Run button, ProgressBar/Static `#batch-progress`, summary widgets, status | Pilot mock |
| Nav | `home.py` — `#btn-batch` + binding **`b`** | unit |
| Gold | Load default gold if file exists; optional Input path | mock / verify fixture |
| Worker | `@work(thread=True)` around `run_batch` | Pilot wait_for_complete |
| Verify | `verify_tui_batch_summary.py` + `verify_all` | HF SKIP |
| Docs | as-built; tests README; README | same PR |

**Not in W4:** Removing Typer; retiring CLI verifies; Type/Select/Random redesign.

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | No mid-run progress without API change | SF2 — add optional callback; CLI ignores |
| A2 | HF batch freezes UI | Worker thread (W2/W3 pattern) |
| A3 | Empty bank / missing artifacts | Status/notify like other screens |
| A4 | Gold missing → accuracy blank | S3: show overall only when labeled; still write summary |
| A5 | Pilot hard to assert ProgressBar | Prefer `#batch-progress` Static text `i/n` for Pilot |
| A6 | Cancel mid-batch | Out of W4 unless trivial (defer Q5) |

## Recommended plan edits

- Expand Phase W4 TASK/FILE/TEST.
- Lock: extend `run_batch(..., on_progress: Callable | None = None)` called once per probe.
- Lock: Home `b` + Button “Batch”; Progress as Static `current/total`; show `__overall__` accuracy when gold present.
- Lock: default gold path parity with CLI; optional path override Input OK.
- Units mock `run_batch`; verify uses mini sentences + gold fixture.

## PM questions

### Blocking

_None for W4 planning under defer assumptions (SF2 locked as optional callback)._

### Defer

1. Expand W4 implementation plan before code? *(Assumption: **yes**.)*
2. Add optional **`on_progress`** to `run_batch` for TUI? *(Assumption: **yes** — matches INIT “Progress callbacks”.)*
3. Gold: auto-load `data/sentences_gold.tsv` if present + optional path Input? *(Assumption: **yes** — CLI parity.)*
4. Progress UI: `#batch-progress` Static `i/n` (Pilot-friendly) vs ProgressBar only? *(Assumption: **Static `i/n`** ± ProgressBar optional.)*
5. Cancel / abort mid-batch in W4? *(Assumption: **no** — defer to polish/W5.)*
6. Home nav: `b` + Button “Batch”? *(Assumption: **both**.)*
7. W4 merge OK with `VERIFY_HF=0` SKIP on batch TUI verify? *(Assumption: **yes**.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | W3 TUI + `run_batch` + gold |
| F2 Spec → service map | FAIL (gap) | G1 BatchScreen; SF2 no progress API |
| F3 Spec → verify map | FAIL (gap) | no `verify_tui_batch_summary` |
| F4 Spec → unit map | FAIL (gap) | no TUI batch Pilot |
| F5 As-built | PASS | batch TUI deferred |
| F6 Docs drift | FAIL | SF1 thin W4 plan |
| F7 Overlap | PASS (guidance) | V1 — reuse domain batch units |
| F8 CI vs live | PASS | V2; HF SKIP |
| F9 Cross-service | SKIPPED | N/A |
| F10 Assumptions | FAIL | SF2 progress; SF3 gold UX; A5–A6 |
| F11 Effort drivers | PASS | callback API; worker; summary UI; G2 runtime |
| F12 PM questions | PASS | Defer Q1–Q7 |

**W4 start recommendation:** **Go** after `/spec-implementation-plan` W4, under defer Q1–Q7 (especially Q2 progress callback).
