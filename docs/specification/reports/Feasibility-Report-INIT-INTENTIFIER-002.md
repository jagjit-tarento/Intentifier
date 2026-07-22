# Feasibility report — INIT-INTENTIFIER-002 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-002 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-002.md](../product/INIT-INTENTIFIER-002.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-002-w2-tui-type` @ `29a652a` |
| Review scope | **W3 only** — Select + Random screens → classify → TSV; `verify_tui_select_random` |
| Canon | INIT-002 W3/S2; ADR-003; plan Phase W3 (outline) |
| Product lock | TUI-only; reuse `classify_and_log` with `input_mode` select\|random |

## Summary

**W3 is buildable** on W2 (`TypeScreen` + `pipeline.classify_and_log` + worker) plus INIT-001 `SentenceBank` and CLI select/random semantics (index / seeded choice). Expected gaps: no `SelectScreen` / `RandomScreen`, no Home nav for them, no `verify_tui_select_random`, Phase W3 outline-only. Domain pick logic already proven in `cli.py` and unit CLI tests — TUI should load the bank, pick text, then call the same pipeline (not Typer). **0 Critical.**

**Findings:** 7 total (0 Critical, 2 Should fix, 2 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| W2 Type | Done — TypeScreen, worker, pipeline, type verify | `tui/screens/type.py`, `pipeline.py`, `verify_tui_type_classify` |
| Select / Random UI | Absent | only `home.py`, `type.py` under `tui/screens/` |
| Domain pick | CLI `select --index` / `random --seed` | `cli.py` L94–129; `SentenceBank.load` |
| Shared log | `classify_and_log(..., input_mode=…)` | `pipeline.py` |
| Plan W3 | Outline one-liner | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-002.md) L64–65 |
| As-built | Type Done; select/random deferred | [implementation-status.md](../as-built/implementation-status.md) L15–16, L44, Deferred |
| Verify inventory | No `verify_tui_select_random` | `tests/verify/` |
| Units | CLI select/random mocked; no TUI select/random Pilot | `test_cli_args.py`; no `test_tui_select*` |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| INIT W3 / S2 | Select/random in TUI append `runs.tsv` | no screens | planned mock | planned / SKIP | **gap** |
| INIT L79 | List / seed helpers + verify | none in TUI | planned | — | **gap** |
| ADR-003 | Call domain APIs only | `SentenceBank` + `classify_and_log` | — | — | **aligned** (APIs) |
| Plan W3 | Expand TASK/FILE/TEST | outline only | — | — | **drift** |
| As-built | select/random not started | matches | — | — | **aligned** |
| Contracts §5 | `input_mode` select\|random | CLI + logging tests | — | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W3 is outline-only** — expand `/spec-implementation-plan` W3 before coding. | Plan L64–65 |
| SF2 | F10 | Select UX unspecified (ListView vs index Input) — lock widget model before implement. Spec says “List / seed helpers”. | INIT L79; CLI uses `--index` only |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Unit: Pilot select + random with **mocked** `classify_and_log`; assert widgets + TSV modes. Verify: one script covering both modes (or two flows in one), HF mini or **`VERIFY_HF=0` SKIP**. No cosine re-assert. | INIT L87–90 |
| V2 | F8 | Keep CLI verifies until W5; W3 only adds `verify_tui_select_random`. | `verify_all`; plan W5 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No Select/Random screens, Home `s`/`r` nav, or select/random Pilot units — expected pre-W3. | `tui/screens/`; `home.py` Type-only |
| G2 | F2 | Pick helpers live only in CLI — extract thin `pick_select` / `pick_random` (or inline bank load in screens) to avoid TUI→cli. | `cli.py` L94–129 |
| G3 | F11 | Large sentence banks may make ListView heavy — OK for v1 bank size (~40); document if OptionList vs OptionList+filter deferred. | `data/sentences.txt` ~40 lines (verify_data_load) |

## Impact surface (W3 implementation)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Select UI | `tui/screens/select.py` — list or index + Classify | Pilot units |
| Random UI | `tui/screens/random.py` — seed Input + Classify / Pick | Pilot units |
| Nav | `home.py` — `#btn-select` / `#btn-random` + `s` / `r` | unit |
| Domain | `SentenceBank.load` + `classify_and_log(..., "select"\|"random")` + worker | mock |
| Optional helper | `pipeline.py` or `intentifier/select_probe.py` — index/seed pick | unit |
| Results | Reuse Type widget id pattern (`#result-*`, `#*-status`) | unit |
| Verify | `verify_tui_select_random.py` + `verify_all` | HF SKIP |
| Docs | as-built; tests README; README | same PR |

**Not in W3:** batch screen; removing Typer; retiring CLI verifies; Type redesign.

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | HF blocks UI | Reuse Type `@work(thread=True)` pattern |
| A2 | Empty / missing sentence bank | Status/notify like CLI empty-bank error |
| A3 | Seed not entered / invalid | Validate int; clear error |
| A4 | Select without highlight | Require selection before classify |
| A5 | Pilot hard to drive ListView | Document OptionList/ListView id + press Enter / Button |
| A6 | Duplicating CLI pick logic | Extract helpers or copy minimal bank+index/seed (defer Q3) |

## Recommended plan edits

- Expand Phase W3 TASK/FILE/TEST.
- Lock Select: **ListView/OptionList** of bank sentences (keyboard) — not CLI-only `--index` (better TUI; index still OK as secondary).
- Lock Random: **seed Input** (required for reproducibility / verify) + classify selected pick.
- Lock Home: buttons + `s` / `r` bindings (mirror Type `t`).
- Reuse worker + result widget pattern from Type.

## PM questions

### Blocking

_None for W3 planning under defer assumptions._

### Defer

1. Expand W3 implementation plan before code? *(Assumption: **yes**.)*
2. Select UI: **OptionList/ListView** of sentences (classify highlighted), vs numeric index Input only? *(Assumption: **ListView/OptionList** — matches INIT “List”.)*
3. Extract shared `pick_by_index` / `pick_random(seed)` helpers out of CLI, or inline in screens? *(Assumption: **small helpers in `pipeline.py` or `probes.py`** — CLI can call later in W5 cleanup.)*
4. Random: seed **required** (Input) before classify? *(Assumption: **yes** — parity with CLI `--seed` and verify reproducibility.)*
5. Home nav: `s` / `r` + Buttons “Select” / “Random”? *(Assumption: **both**.)*
6. W3 merge OK with `VERIFY_HF=0` SKIP on select/random verify? *(Assumption: **yes**.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | W2 + SentenceBank + CLI pick semantics |
| F2 Spec → service map | FAIL (gap) | G1/G2 screens & helpers absent |
| F3 Spec → verify map | FAIL (gap) | no `verify_tui_select_random` |
| F4 Spec → unit map | FAIL (gap) | no TUI select/random units |
| F5 As-built | PASS | Type Done; select deferred |
| F6 Docs drift | FAIL | SF1 thin W3 plan |
| F7 Overlap | PASS (guidance) | V1 |
| F8 CI vs live | PASS | V2; HF SKIP |
| F9 Cross-service | SKIPPED | N/A single-repo |
| F10 Assumptions | FAIL | SF2 Select UX; A3–A5 |
| F11 Effort drivers | PASS | List UI; seed; two screens; worker reuse; G3 bank size |
| F12 PM questions | PASS | Defer Q1–Q6 |

**W3 start recommendation:** **Go** after `/spec-implementation-plan` W3, under defer Q1–Q6.
