# Feasibility report — INIT-INTENTIFIER-003 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-003 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-003.md](../product/INIT-INTENTIFIER-003.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-003-w3-hierarchical-classify` @ `69ac034` |
| Review scope | **W4 only** — TSV `predicted_capability` (+ distance / top3 caps); TUI show capability + intent on type/select/random/batch; **not** soft re-rank, live S6, or initiative close (W5) |
| Canon | INIT W4 row; S4–S5; contracts §5b; ADR-004 outputs; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-003.md) Phase W4 stub |
| Prior | W3 Done — hierarchical `Prediction` already has `capability_id`, `capability_distance`, `capability_top_k` |

## Summary

**W4 is buildable** as a wiring wave: W3 already populated `Prediction` capability fields; remaining work is `logging_tsv.append_run` / `TSV_COLUMNS`, `pipeline.classify_and_log` + `batch.run_batch` callers, and TUI `_show_prediction` widgets on Type/Select/Random (Batch mainly via `runs.tsv`). **0 Critical.** Main locks: (1) whether `top3_capabilities` is required or optional; (2) column order / **existing `runs.tsv` header mismatch**; (3) what “batch” means for S4 (summary pane vs per-probe UI). Plan Phase W4 is outline-only — expand before coding.

**Findings:** 9 total (0 Critical, 3 Should fix, 3 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 69 collected; `test_logging_tsv`, `test_tui_*`, `test_pipeline` | `pytest --collect-only` |
| Live verify | TUI type/select/random/batch + classify verifies; HF SKIP on `VERIFY_HF=0` | `tests/verify/`; `verify_all.REGISTERED` |
| As-built | Hierarchical classify **Done**; TSV/TUI capability **Deferred W4** | `implementation-status.md` L18–21, L73 |
| Prediction | Full dual fields live | `classify.py` L20–27 |
| TSV | No capability columns | `logging_tsv.py` `TSV_COLUMNS` L8–20 |
| Pipeline / batch | Log intent only | `pipeline.py` L49–61; `batch.py` L175–184 |
| TUI Type/Select/Random | `#result-intent` / distance / top3 only | `type.py` L32–34, L70–74 (same pattern select/random) |
| TUI Batch | Progress + summary table — no per-probe result Static | `batch.py` screens L47–48, L121–129 |
| Contracts §5b | Adds `predicted_capability`, `capability_distance`, `top3_capabilities` (optional but recommended) | `03-data-contracts.md` L190–198 |
| Plan W4 | Stub only | Implementation-Plan L185–186 |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W4 / S5 | `runs.tsv` includes `predicted_capability` (+ distance or top-k) | Columns absent | `test_logging_tsv` | TUI/batch verifies read TSV | **gap** |
| W4 / S4 | TUI panes show capability + intent | Intent-only Static | `test_tui_type` / select/random | `verify_tui_type_classify` etc. | **gap** |
| W4 | type/select/random/**batch** | Batch has no result-capability widget | Batch TSV via `run_batch` | `verify_tui_batch_summary` / `verify_batch_benchmark_tsv` | **partial** — lock UI scope |
| W3→W4 | `Prediction` fields ready | Done | — | — | **exists** |
| W5 | Live S6 / close | Out of W4 | — | — | **deferred** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock column set + order.** Contracts §5b lists three columns; `top3_capabilities` is “optional but recommended.” Recommend **include all three**. Place them **immediately after `predicted_intent`** (before `distance`) or **before `gold_intent`** — either works if documented; prefer after `input_text`: `predicted_capability`, `capability_distance`, `top3_capabilities`, then existing intent fields — keeps related prediction fields together. Update every `append_run` caller and index-based unit asserts (`cols[6]` etc.). | contracts L190–196; `test_logging_tsv.py` L38–45 |
| SF2 | F10 | **Lock existing `runs.tsv` behavior.** `append_run` writes header only when file empty — appending new-width rows under an old header silently corrupts logs. Options: (A) document “delete/rename old `results/runs.tsv` after upgrade”; (B) detect header ≠ `HEADER` and refuse / rotate. Recommend **A** for W4 simplicity + README note. | `logging_tsv.py` L87–91 |
| SF3 | F2 | **Lock Batch S4 scope:** Batch screen has no per-probe result pane — capability appears in **`runs.tsv` via `run_batch`**. Type/Select/Random get `#result-capability` (and keep intent). Do not invent a batch per-row UI in W4 unless PM requires it. | INIT W4 “type/select/random/batch”; `tui/screens/batch.py` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Extend `verify_tui_type_classify` (and select/random): UI contains capability label; `runs.tsv` header/row includes `predicted_capability`. Keep HF SKIP. Do **not** re-assert MiniLM quality. | INIT overlap rule L119; verify scripts |
| V2 | F3 | Extend `verify_batch_benchmark_tsv` and/or `verify_tui_batch_summary` to assert new TSV columns present in batch `runs.tsv`. | INIT W4 batch; `batch.append_run` |
| V3 | F4 / F7 | Units: `test_logging_tsv` column/header; `test_pipeline` asserts capability written; Pilot asserts `#result-capability` text. Hierarchy math stays in `test_classify` only. | SF3; overlap policy |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Plan Phase W4 is **outline-only** — expand TASK/FILE/TEST (`/spec-implementation-plan W4`). | Implementation-Plan L185–186 |
| G2 | F5 / F6 | As-built Deferred “TSV/TUI predicted_capability”; feature map lacks W4 row — flip in W4 PR. | as-built L73; `tests/README.md` |
| G3 | F9 | W0–W3 not on `main`. W4 stacks on W3 tip `69ac034`. | `git log` |

## Impact surface (W4)

| Area | Likely files | Test touch |
|------|--------------|------------|
| TSV | `src/intentifier/logging_tsv.py` | `test_logging_tsv.py` |
| Pipeline | `src/intentifier/pipeline.py` | `test_pipeline.py` |
| Batch | `src/intentifier/batch.py` | `test_batch_summary.py`; verify batch |
| TUI | `tui/screens/type.py`, `select.py`, `random.py` (+ compose Static) | `test_tui_type.py`, `test_tui_select_random.py` |
| Verify | `verify_tui_type_classify.py`, `verify_tui_select_random.py`, `verify_batch_benchmark_tsv.py`, optionally batch TUI | capability present |
| Docs | contracts §5b live note; as-built; INIT W4 Done; feature map | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Old `runs.tsv` + new columns = misaligned cells | SF2 A — README delete/recreate |
| R2 | Hardcoded column indices in units/verifies break | Grep `cols[` / `split("\t")` |
| R3 | Scope creep into batch summary capability accuracy | Explicit W5 nice-to-have (contracts L200) |
| A1 | No `Prediction` / classify / artifact changes in W4 | W3 already sufficient |
| A2 | `format_top3` reusable for capability top-k | Same `id:dist;…` format |

## Recommended plan edits (flag only)

1. Expand Phase W4 with full TASK/FILE/TEST and locked column order.
2. Record SF1–SF3 in “W4 locked decisions”.
3. List every `append_run(` call site (pipeline, batch, TUI unit fakes that call `append_run` directly).

## PM questions

### Blocking

1. **`top3_capabilities`:** require in W4 header (recommended) or omit until needed?
2. **Column placement:** after `input_text` (capability block then intent block) vs append before `gold_intent`?
3. **Batch S4:** TSV-only for batch (recommended) vs add capability line to batch summary UI?

### Defer

1. Header-mismatch refuse/rotate vs document manual delete of old `runs.tsv`?
2. Merge W0–W3 to `main` before W4 PR, or continue stacked branches?
3. Show `capability_distance` / capability top-k on TUI, or capability id + intent id only (S4 minimum)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W3 Prediction ready; TSV/TUI lag |
| F2 Spec → service map | PASS | logging_tsv / pipeline / batch / TUI screens |
| F3 Spec → verify map | PASS / V1–V2 | Extend existing TUI + batch verifies |
| F4 Spec → unit map | PASS / G1 | Need plan expand + logging/TUI units |
| F5 As-built drift | PASS / G2 | Deferred W4 expected |
| F6 Docs drift | PASS / G2 | Feature map update in W4 |
| F7 Overlap risk | PASS / V3 | Capability presence only in TUI verify |
| F8 CI vs live | PASS | No CI; VERIFY_HF skip |
| F9 Cross-service | PASS / G3 | Stack merge |
| F10 Assumptions | FAIL→SF1–SF3 | Columns / old TSV / batch UI |
| F11 Effort drivers | PASS | See below |
| F12 PM questions | PASS | Numbered |

### F11 Effort drivers (W4)

| Driver | Why |
|--------|-----|
| TSV schema churn | All writers + index-based tests |
| Old runs.tsv compat | Silent corruption risk |
| Three TUI screens | Parallel compose + `_show_prediction` edits |
| Call-site sweep | pipeline, batch, unit fakes calling `append_run` |

---

**Merge recommendation:** **Buildable — proceed after Blocking Q1–Q3** (or adopt defaults: **require `top3_capabilities`**; **capability columns after `input_text` before intent fields**; **batch = TSV only**). Expand implementation plan before coding. Do not change classify math or artifact schema in W4.
