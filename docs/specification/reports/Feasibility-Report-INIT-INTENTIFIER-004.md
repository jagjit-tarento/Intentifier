# Feasibility report — INIT-INTENTIFIER-004 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-004 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-004.md](../product/INIT-INTENTIFIER-004.md) (wave **W1**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-003-w5-close` @ `9321de7` |
| Review scope | **W1 only** — `Prediction` + `classify()` fill `embed_ms` / `classify_ms` / `total_ms`; FakeEmbedder units (presence, non-negative, `total ≈ embed + classify`). **Not** TSV columns (W2), TUI display (W3), batch/verify close (W4–W5) |
| Canon | INIT W1 row; S1–S2; locked timing scopes; contracts §5c library note (Prediction W1+); as-built Planned W1 |
| Prior | W0 Accepted — INIT + contracts §5c + as-built Planned; no runtime timing yet |

## Summary

**W1 is buildable** in this repo: `classify()` already has a clean split between `embed_texts` and the two `engine.rank` stages, and `tests/unit/test_classify.py` already drives classify via FakeEmbedder. Work is a small library change plus unit assertions; **no new verify** is required for W1. **0 Critical.** Main locks before coding: (1) exact wall-clock window for `classify_ms` (rank-only vs include mask/subset prep); (2) W1 must update every `Prediction(...)` test fixture or tests break; (3) cut a dedicated `feature/INIT-INTENTIFIER-004-w1-*` branch rather than stacking on INIT-003 close. Expand an implementation-plan Phase W1 before coding (outline-only today).

**Findings:** 8 total (0 Critical, 3 Should fix, 1 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 70 collected; `tests/unit/` pytest-only | `pytest --collect-only`; `pyproject.toml` `testpaths = ["tests/unit"]` |
| Live verify | 8 scripts in `verify_all.REGISTERED`; HF SKIP on `VERIFY_HF=0` | `tests/verify/verify_all.py` L8–16 |
| As-built | Latency `Prediction` **Planned** W1; TSV/TUI/batch Planned W2–W4 | `implementation-status.md` L24–27, L48–50 |
| Runtime | Hard hierarchy classify; `Prediction` **without** timing fields | `src/intentifier/classify.py` L20–27, L117–151 |
| FakeEmbedder | Exists in `test_classify.py`; deterministic vectors | `tests/unit/test_classify.py` L17–35 |
| TSV / pipeline | `append_run` / `classify_and_log` have **no** timing cols yet | `logging_tsv.py` `TSV_COLUMNS`; `pipeline.py` |
| Prediction call sites | 5 test modules construct `Prediction(...)` without timings | `test_pipeline.py`, `test_tui_type.py`, `test_tui_select_random.py`, `test_tui_batch.py`, `test_batch_summary.py` |
| Plan W1 | No INIT-004 implementation plan file | `docs/specification/reports/` — no `*004*` |
| Feature map | INIT-004 Accepted W0; runtime Planned | `tests/README.md` L5 |
| Local gate | `make check` + `make test`; **no** GitHub Actions | `Makefile`; as-built L59–60 |
| Spec W0 | Done on tip `9321de7` | INIT Revision 0.1; contracts §5c |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 / S1 | `Prediction` exposes `embed_ms`, `classify_ms`, `total_ms` | Fields absent on dataclass | planned `test_classify.py` | — (W1 says none) | **gap** (runtime) |
| W1 / S1 | `classify()` fills timings on success | No `perf_counter` around embed/rank | planned | — | **gap** |
| W1 / S2 | `total_ms ≈ embed_ms + classify_ms` | N/A until derived | assert in W1 units | — | **gap** |
| W1 locked | `embed_ms` = probe `embed_texts` only | Call at `classify.py` L117 — timer wrap feasible | FakeEmbedder | — | **exists** (hook point) |
| W1 locked | `classify_ms` = capability + intent ranking | Two `engine.rank` at L122 + L137; mask L130–135 between | lock window | — | **partial** — boundary unclear |
| W1 locked | Exclude artifact load / factory / TSV | Load L94; `build_embedder` L116 already outside embed call | — | — | **aligned** |
| W1 | No TSV / TUI / verify in this wave | Spec W1 verify focus `—` | — | none new | **aligned** |
| Contracts §5c | Prediction gains fields W1+; TSV cols Planned W2 | Contracts L206–220 | W1 lib / W2 TSV | — | **aligned** |
| As-built | Embed/classify latency Planned W1 | L24, L48 | — | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock `classify_ms` wall window.** Spec: “Wall time of **ranking only**: capability `rank` + within-capability intent `rank` (both stages).” Between the two `engine.rank` calls, classify builds a boolean mask and slices centroids (`classify.py` L130–135). Recommend **(A)** one timer from start of capability `rank` through end of intent `rank` (includes mask/slice — natural “stage-2 prep”), **or (B)** sum of two timers around each `engine.rank` only. Lock in INIT / plan before W1 PR so historical rows stay comparable. | INIT locked table L41; `classify.py` L122–137 |
| SF2 | F4 / F11 | **W1 breaks all `Prediction(...)` fixtures** unless updated in the same PR. Five unit modules construct `Prediction` without timing fields; adding required `float` fields will fail collection/instantiation. Spec W1 unit focus names FakeEmbedder timing asserts only — expand TASK list to “update all Prediction constructors with dummy timings (e.g. `0.0`)” so `make test` stays green without pulling TSV/TUI scope. | `Prediction(` in `test_pipeline.py` L41; `test_tui_type.py` L61; `test_tui_select_random.py` L66; `test_tui_batch.py` L66; `test_batch_summary.py` L173 |
| SF3 | F2 / F9 | **Cut `feature/INIT-INTENTIFIER-004-w1-<slug>`** for the W1 PR. Spec mandates `feature/INIT-INTENTIFIER-004-w<N>-<slug>`; tip today is still `feature/INIT-INTENTIFIER-003-w5-close` (W0 docs landed there). Do not implement W1 on the INIT-003 close branch. | INIT L77; `git branch` → `feature/INIT-INTENTIFIER-003-w5-close` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | W1 verify focus is explicitly `—`. Gate remains `make check && make test`; optional `VERIFY_HF=0 verify_all` smoke after W1 only to ensure dataclass change did not break live scripts that read `Prediction` attributes (they use `.capability_id` / `.intent_id` today — should still PASS). **Do not** add latency asserts to verify in W1. | INIT W1 row L82; `verify_classify_fixture_intent.py` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | No `Implementation-Plan-INIT-INTENTIFIER-004.md` — expand Phase W1 TASK/FILE/TEST before coding (same pattern as INIT-003). | `docs/specification/reports/` |
| G2 | F5 | As-built W1 row correctly **Planned**; flip to **Done** + verification matrix `unit-tested=yes` only in the W1 PR (not now). | as-built L24, L48 |
| G3 | F10 | S2 “normal float tolerance” is unspecified. If `total_ms` is assigned as `embed_ms + classify_ms`, assert equality (or `math.isclose(..., abs_tol=1e-9)`). Lock one line in plan/units. | INIT S2 L106; W1 unit focus L82 |
| G4 | F11 | FakeEmbedder is instant → `embed_ms` / `classify_ms` may be `0.0`. Spec allows non-negative; **do not** assert `> 0` in units (aligns with “no absolute HF latency”). | INIT L95; FakeEmbedder L22–35 |

## Impact surface (W1)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Timing instrumentation | `src/intentifier/classify.py` (`Prediction` fields + `perf_counter` wraps) | `tests/unit/test_classify.py` — new asserts on success path |
| Fixture churn (required) | — | `test_pipeline.py`, `test_tui_*.py`, `test_batch_summary.py` — add dummy timing kwargs |
| TSV / pipeline / TUI | **Out of W1** | Leave `append_run` / screens for W2–W3 |
| As-built | `implementation-status.md` W1 → Done + matrix unit-tested | same PR |
| Docs | INIT revision note optional | — |
| New verify | none | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Ambiguous `classify_ms` boundary → incomparable logs later | SF1 lock A or B before merge |
| R2 | Incomplete Prediction fixture updates → red `make test` | SF2 explicit TASK; grep `Prediction(` |
| R3 | Scope creep into TSV columns / TUI labels in W1 | Spec wave table; defer to W2–W3 |
| A1 | `total_ms` derived by addition in `classify()` (not measured independently) | Matches locked “Derived total”; unit becomes sum invariant |
| A2 | Injected `embedder=` path still times only `embed_texts` | Factory already outside timer when embedder passed |
| A3 | W0 contracts §5c remain Planned until W2 lands columns | Do not claim TSV Done in W1 |

## Recommended spec / plan edits (flag only — do not silent-fix)

1. Expand Phase W1 in a new Implementation Plan: TASK for `perf_counter` scopes, Prediction fields, FakeEmbedder asserts, **all** Prediction fixture updates, as-built flip.
2. Lock SF1 default: prefer **(A)** single timer spanning both ranks + intervening mask/slice (document as “ranking stage”).
3. One sentence on S2: `total_ms` is computed as `embed_ms + classify_ms`; unit uses `math.isclose` or exact equality.
4. Note branch: W1 PR from `feature/INIT-INTENTIFIER-004-w1-timing-prediction` (off `main` or off merged INIT-003 tip — PM choice).

## PM questions

### Blocking

1. **`classify_ms` window:** (A) one timer from capability `rank` start through intent `rank` end (includes mask/slice), or (B) sum of timers around each `engine.rank` only?
2. Confirm W1 **must** update all existing `Prediction(...)` test constructors with dummy timing floats so `make test` stays green, without implementing TSV/TUI yet?

### Defer

1. Branch base for W1: off `main` after INIT-003 merge, or stack on current tip until 003 lands?
2. Is an Implementation-Plan file required before W1 coding, or is INIT W1 row + this report enough?
3. Accept `embed_ms == 0.0` on FakeEmbedder as valid (non-negative only), with no lower bound?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Snapshot table above |
| F2 Spec → service map | PASS | `classify.py` / `Prediction`; SF3 branch naming |
| F3 Spec → verify map | PASS | W1 verify `—`; V1 optional smoke only |
| F4 Spec → unit map | FAIL | SF2 fixture churn; G1 missing plan; G4 zero-ms note |
| F5 As-built drift | PASS | Planned W1 aligned; G2 Done flip in W1 PR |
| F6 Docs drift | PASS | README / AGENTS / contracts point at INIT-004 W0 |
| F7 Overlap risk | PASS | No latency verify in W1; units own timing asserts |
| F8 CI vs live boundary | PASS | Local Makefile only; no CI latency SLO |
| F9 Cross-service touch | SKIPPED | N/A — local TUI/library; no peer service contracts |
| F10 Assumptions | FAIL | SF1 classify_ms boundary; G3 float tolerance |
| F11 Effort drivers | PASS | Small: classify + fixtures; risk is scope creep / boundary lock |
| F12 PM questions | PASS | 2 blocking + 3 defer |
