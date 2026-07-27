# Feasibility report — INIT-INTENTIFIER-006 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-006 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-006.md](../product/INIT-INTENTIFIER-006.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-006-w3-pipeline-tsv` @ `6e29af5` (W4 not cut yet) |
| Review scope | **W4 only** — TUI Type / Select / Random show filled args + missing-required (S5); deferred live TSV header presence for `args_json` / `missing_required`. **Not** Batch rich arg UI, Cara execute, extract-rule/gold changes, W5 ground-spec |
| Canon | INIT W4 row L100; S5 L125; locked TUI L57; unit/verify table L110; contracts §7 “TUI Planned W4+”; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-006.md) Phase W4 **stub** L172–174 |
| Prior | W3 Done — `classify_and_extract` + TSV args @ `6e29af5`; prior report was W3-scoped |

## Summary

**W4 is buildable** as a presentation wave on top of live library extract + TSV logging. Type / Select / Random already render capability, intent, and latency via `Static` widgets after `classify_and_log`; they do **not** yet receive or display `ArgsResult`. **0 Critical.** Main locks before coding: (1) expand Phase W4 TASK/FILE/TEST; (2) how screens obtain `ArgsResult` without double-extract / double-log (`classify_and_log` currently returns `Prediction` only); (3) display format + widget ids; (4) non-slice empty presentation; (5) live verify label + deferred header asserts vs unit Pilot ownership.

**Findings:** 11 total (0 Critical, 5 Should fix, 2 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 167 collected | `pytest tests/unit/ --collect-only -q` |
| Live verify | 8 scripts in inventory; type/select/random assert intent + timing labels + TSV timing headers | `tests/README.md` L77–89; `verify_tui_type_classify.py` L107–144 |
| Pipeline | `classify_and_extract` → `(Prediction, ArgsResult)`; `classify_and_log` logs args cols, **returns Prediction only** | `pipeline.py` L50–122 |
| TSV | `args_json` / `missing_required` after `total_ms` **live** | `logging_tsv.py`; contracts §5d live |
| TUI Type/Select/Random | Result pane: capability, intent, distance, embed/classify ms, top3 — **no args widgets** | `tui/screens/type.py` L33–39, L90–107 (select/random mirrored) |
| TUI Batch | Summary accuracy only; no per-probe args UI | `tui/screens/batch.py`; INIT L57 “Batch may log… without rich arg UI” |
| Pilot units | Mock `classify_and_log` → `Prediction`; assert labels; no args asserts | `test_tui_type.py` L97–148 |
| As-built | TUI args + missing **Planned**; classify→extract unit yes / live header Planned W4 | `implementation-status.md` L32, L59–60 |
| Contracts | TSV live W3+; **TUI Planned W4+** | `03-data-contracts.md` L3, L262 |
| Plan W4 | Stub only (GOAL-W4 one line) | Implementation-Plan L172–174 |
| Branch tip | W3 Done; W4 branch not cut | `6e29af5`; WorkManifest W4 `status: next` |
| Docs drift | `tests/README.md` Initiatives line still “W2 Done; … Planned W3–W5” | `tests/README.md` L5 |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S5 / W4 | Type/Select/Random show filled args + missing required | Screens have no `#result-args` / missing widgets; `_show_prediction(Prediction)` only | Pilot + mocked extract/ArgsResult | skip-or-pass live Type (+ select/random parity) | **gap** |
| INIT L57 | Batch may log without rich arg UI | Batch already writes TSV args (W3); no Batch UI change required | — | — | **aligned** if W4 skips Batch pane |
| INIT L100 | Verify: skip-or-pass Type; Unit: Pilot + mocked extract | Pattern exists for timing (INIT-004) | extend Pilot | extend `verify_tui_*` | **partial** (infra exists; asserts missing) |
| W3 deferral | Live header `args_json` / `missing_required` deferred to W4 | Header loops stop at `total_ms` | units already cover columns | add to type/select/random/batch verifies | **gap** (intentional carry-in) |
| Non-slice | Skip extract → empty ArgsResult | Library live; TUI must show something coherent | Pilot non-slice case | optional | **assumption** (display lock needed) |
| Overlap | Do not re-assert cosine / extract gold / timing math | Spec L112–113 | mock pipeline; assert label strings | presence only | **aligned** if followed |
| Contracts §7 TUI | Planned W4+ → flip live in W4 PR | Intro + §7 header | — | — | **docs flip** |
| Cara / unused_spans | Out of scope / may be empty | Do not require TUI `cara_action` or unused for S5 | — | — | **aligned** unless PM expands S5 |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W4** before coding: TASK/FILE/TEST for display helper, screen widgets, `classify_and_log` return (or alternate API), Pilot asserts, live verify label + header cols, docs flips, WorkManifest. Stub today. | Implementation-Plan L172–174; WorkManifest W4 `status: next` |
| SF2 | F10 | **Lock how TUI obtains `ArgsResult`.** Today `classify_and_log` returns `Prediction` only (`pipeline.py` L81–122) while extract already ran inside. Options: **(A)** change return to `tuple[Prediction, ArgsResult]` and update Type/Select/Random + Pilot fakes; **(B)** screens call `classify_and_extract` then duplicate log (bad — double TSV); **(C)** re-call `extract_args(text, prediction.intent_id)` in `_show_prediction` (double extract; API unchanged). Prefer **(A)** — single extract, single log, W4-ready. | Screens L74–88 / L90; Pilot fakes return Prediction only |
| SF3 | F10 | **Lock display format + widget ids.** Spec S5 says “show filled args and missing required” but not layout. Recommend shared formatter (sibling to `format_latency_ms`) + widgets `#result-args`, `#result-missing` (and optional `#result-cara-action` **off** unless PM asks). Format sketch: `args: destination=Mysore; mode=drive` (stable key order) and `missing_required: time;delay` or `missing_required: (none)`. | INIT L125; `format_latency.py`; type compose L33–39 |
| SF4 | F10 | **Lock non-slice / empty presentation.** Empty `args={}` and `missing_required=()`: show `args: (none)` + `missing_required: (none)` vs hide widgets vs blank Static. Prefer always-visible labels with `(none)` for Pilot stability. | Non-slice skip W3; INIT L56 |
| SF5 | F3 / F8 | **Lock live verify scope.** Recommend: extend `verify_tui_type_classify` + `verify_tui_select_random` for (1) presence of args/missing labels when Done; (2) TSV header includes `args_json` + `missing_required` (W3 deferral). Do **not** assert gold extract values or cosine. Batch verify: header cols only (no Batch UI). `VERIFY_HF=0` SKIP unchanged. | INIT L100; `verify_tui_type_classify.py` L141–144; plan W3 deferral |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Unit Pilot should assert **mocked** ArgsResult text on widgets; live verify asserts **presence** / prefix only — same pattern as embed_ms. Avoid asserting identical destination strings in both layers for the same journey. | Spec overlap L112–113; `test_tui_type.py` vs `verify_tui_type_classify.py` |
| V2 | F5 | As-built rows already **Planned** for TUI args — correct pre-W4. Flip to Done + live-verified skip-or-pass in W4 PR; also flip contracts §7 TUI Planned → live. | `implementation-status.md` L32, L60; contracts L262 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F6 | `tests/README.md` Initiatives blurb still “W2 Done; runtime Planned W3–W5” while feature map has W3 Done / W4 Planned — fix in W4 (or tiny docs) PR. | `tests/README.md` L5 vs L74–75 |
| G2 | F6 | INIT revision table stops at 0.3 (W2); W3 Done not recorded — add 0.4/0.5 with W4. | INIT L168–174 |
| G3 | F11 | Three near-duplicate result panes (type/select/random) — W4 will touch all three; optional shared `_show_prediction` / compose helper reduces drift but is not required for S5. | `tui/screens/{type,select,random}.py` |
| G4 | F9 | Showing `cara_action` is **not** in S5 wording; keep out of W4 unless PM expands criterion. `unused_spans` empty in v1 — omit from UI. | INIT L125; ArgsResult fields contracts §7 |

## Impact surface (W4)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Pipeline API | `pipeline.py` — return type of `classify_and_log` (if SF2=A) | `test_pipeline.py`; all TUI Pilot fakes |
| Display helper | new `tui/format_args.py` (or extend format module) | small unit for formatter |
| Screens | `tui/screens/type.py`, `select.py`, `random.py` — widgets + `_show_*` | `test_tui_type.py`, `test_tui_select_random.py` |
| Live verify | `verify_tui_type_classify.py`, `verify_tui_select_random.py`; optionally `verify_batch_benchmark_tsv.py` header | label + header presence |
| Docs | INIT W4 Done / S5 Met; contracts §7 TUI live; as-built; tests README; plan WorkManifest → W5 | — |
| Out of W4 | Batch rich arg UI; Cara; extract rules/gold; hierarchy/timing math; W5 ground-spec | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Changing `classify_and_log` return type breaks Pilot mocks / typed call sites | Grep all callers; update fakes to return `(prediction, args_result)`; keep extract inside log path |
| A2 | Live Type probe may predict non-slice intent → empty args labels | Assert presence of labels / prefixes, not specific slot values; unit covers slice + non-slice |
| A3 | Stale local `runs.tsv` missing new header | Already documented upgrade note; header asserts fail closed until recreate |
| A4 | Shared formatter omitted → three screens drift | Prefer one `format_args_display(ArgsResult) -> (args_line, missing_line)` |

## Recommended spec / plan edits

- Expand Implementation-Plan **Phase W4** (TASK/FILE/TEST/REQ) before `/pre-implement`.
- Lock SF2=A (tuple return), SF3 widget ids + format, SF4 `(none)` empties, SF5 live label + header presence.
- Optionally add locked decision row on INIT: “TUI obtains ArgsResult via `classify_and_log` → `(Prediction, ArgsResult)`”.
- Flip contracts §7 / intro TUI Planned → **live** in W4 PR (not before).
- Refresh `tests/README.md` Initiatives line (W3 Done; W4 Planned).
- Add INIT revision 0.4 (W3) / 0.5 (W4) when delivering.

## Effort drivers (F11) — W4

- Triplicate screen edits + Pilot updates (highest churn)
- API return-type ripple through mocks
- Live verify HF skip-or-pass (env/model dependent; presence-only keeps it cheap)
- Docs/as-built/contracts alignment (mechanical)

## PM questions

### Blocking

1. **ArgsResult delivery (SF2):** Change `classify_and_log` to return `tuple[Prediction, ArgsResult]`, or keep Prediction-only and re-extract in the screen?
2. **Display format (SF3):** Confirm widget ids `#result-args` / `#result-missing` and string shape (`args: k=v; …` / `missing_required: a;b` with `(none)` when empty)? Show `cara_action` in W4 or not?
3. **Live verify (SF5):** Add args/missing **label presence** + TSV **header** cols to type/select/random (and batch header) in W4, or UI labels only and leave header asserts for polish?

### Defer

1. Shared result-pane helper across Type/Select/Random (G3) — nice-to-have vs copy-paste in W4?
2. Select/Random live label asserts vs Type-only (spec says “skip-or-pass Type”; select/random parity recommended)?
3. Any Batch summary line for “args completeness” (spec allows no rich Batch UI)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 167 units; W3 pipeline/TSV live; TUI args absent |
| F2 Spec → service map | PASS | TUI screens + pipeline; Batch UI N/A |
| F3 Spec → verify map | FAIL→SF5 | Existing verifies lack args labels/header; extend in W4 |
| F4 Spec → unit map | FAIL→SF1 | Pilot areas exist; plan Phase W4 stub |
| F5 As-built drift | PASS | Planned rows correct pre-W4 (V2 flip in PR) |
| F6 Docs drift | FAIL→G1/G2 | README Initiatives stale; INIT rev table lag |
| F7 Overlap risk | PASS | V1 guidance: mocked values in unit; presence in live |
| F8 CI vs live boundary | PASS | No GHA; `VERIFY_HF` skip-or-pass |
| F9 Cross-service / contracts | PASS | §7 TUI Planned; flip in W4; Cara out |
| F10 Assumptions | FAIL→SF2/SF3/SF4 | Return type, format, empty display unlocked |
| F11 Effort drivers | PASS | Triplicate screens + API ripple |
| F12 PM questions | PASS | 3 blocking + 3 defer |

**Buildable — proceed to `/spec-implementation-plan` W4.** Defaults if unanswered: **SF2=A** (tuple return), **SF3** `#result-args` / `#result-missing` with `args:` / `missing_required:` + `(none)`, **no cara_action**, **SF4** always show `(none)`, **SF5** label presence + TSV header cols on type/select/random (+ batch header), Batch UI unchanged.
