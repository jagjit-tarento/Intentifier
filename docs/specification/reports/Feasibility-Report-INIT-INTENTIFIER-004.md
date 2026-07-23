# Feasibility report — INIT-INTENTIFIER-004 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-004 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-004.md](../product/INIT-INTENTIFIER-004.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-004-w1-timing-prediction` @ `31de4d7` |
| Review scope | **W2 only** — `runs.tsv` header + row include `embed_ms` / `classify_ms` / `total_ms`; wire `classify_and_log` + batch `append_run`. **Not** TUI timing widgets (W3), batch/verify close (W4), initiative Done (W5) |
| Canon | INIT W2 row; S4 (+ early S5 via shared append); contracts §5c; as-built Planned W2 |
| Prior | W0 Accepted; **W1 Done** — `Prediction` timings live (`classify.py`) |

## Summary

**W2 is buildable** on top of W1: `Prediction` already exposes the three floats; remaining work is extending `TSV_COLUMNS` / `append_run`, passing timings from `pipeline.classify_and_log` and `batch.run_batch`, and updating unit call sites (including TUI test fakes that call `append_run` directly). **0 Critical.** Main locks: (1) float → string serialization for ms columns; (2) whether existing HF verifies assert timing headers in W2 or stay unit-only until W4; (3) cut `feature/INIT-INTENTIFIER-004-w2-*` and expand Implementation-Plan Phase W2 before coding.

**Findings:** 8 total (0 Critical, 3 Should fix, 1 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 70 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED`; header checks for `predicted_capability` only | `verify_all.py`; `verify_batch_benchmark_tsv.py` L99; TUI verifies |
| As-built | Prediction latency **Done** W1; `runs.tsv` timing **Planned** W2 | `implementation-status.md` L24–25, L48–49 |
| Prediction timings | Live: `embed_ms` / `classify_ms` / `total_ms` | `src/intentifier/classify.py` L29–31, L127–169 |
| TSV schema | No timing columns | `logging_tsv.py` `TSV_COLUMNS` L8–23 |
| `append_run` | No timing kwargs | `logging_tsv.py` L48–65 |
| Pipeline | Logs capability/intent; **drops** timings | `pipeline.py` L49–64 |
| Batch | Same — `append_run` without timings | `batch.py` L185–200 |
| TUI unit fakes | Call `append_run` without timings | `test_tui_type.py` L77–90; `test_tui_select_random.py` L47–60 |
| Logging units | Header/row roundtrip for capability cols only | `test_logging_tsv.py` |
| Contracts §5c | Timing cols **Planned** (runtime from W2); after `correct` | `03-data-contracts.md` L206–220 |
| Plan W2 | Stub only (“NOT EXPANDED”) | `Implementation-Plan-INIT-INTENTIFIER-004.md` Phase W2–W5 |
| Branch tip | W1 branch; W2 branch not cut | `feature/INIT-INTENTIFIER-004-w1-timing-prediction` |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 / S1–S2 | Prediction timings | Live on `Prediction` / `classify()` | `test_classify.py` | — | **Done** |
| W2 / S4 | `runs.tsv` includes three timing cols | Columns absent | planned `test_logging_tsv.py` | optional smoke | **gap** |
| W2 row | `classify_and_log` wired | `pipeline.py` omits timings | planned `test_pipeline.py` | — | **gap** |
| W2 row | batch `append_run` wired | `batch.py` L185–200 omits | planned batch unit / inherit | W4 scrub | **gap** (early S5) |
| Contracts §5c | After `correct`; decimal strings | Placement locked; format not coded | assert header order | — | **partial** |
| As-built | Latency TSV Planned W2 | L25, L49 | — | — | **aligned** |
| W3 | TUI show timings | Screens show capability/intent only | — | — | **out of W2** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock ms serialization.** Contracts: “non-negative floats serialized as decimal strings.” Code today uses `f"{capability_distance}"` for floats. Recommend **(A)** `f"{ms}"` (same as distance — simplest), or **(B)** fixed precision e.g. `f"{ms:.6f}"` for stable TSV diffs. Lock in plan so units assert exact cell text. | contracts §5c L214; `logging_tsv.py` L91 |
| SF2 | F4 | **All `append_run` call sites must pass timings** (or kwargs with defaults — prefer **required** kwargs matching other prediction fields). Sites: `pipeline.py`, `batch.py`, `test_logging_tsv.py` (×3), `test_tui_type.py` fake, `test_tui_select_random.py` fake. Grep `append_run(` in W2 PR. | call sites listed in baseline |
| SF3 | F2 | **Cut `feature/INIT-INTENTIFIER-004-w2-tsv-timing`** from W1 tip (`31de4d7`). Do not implement on W1 branch name. Expand Implementation-Plan Phase W2 TASK/FILE/TEST before coding. | INIT L77; plan stub W2–W5 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Spec W2 verify focus: “Domain TSV smoke **(or unit)**.” Prefer **unit-first**: extend `test_logging_tsv.py` + `test_pipeline.py` (and batch path via existing `test_run_batch_writes_runs_and_summary` if it reads header). Optional: add `embed_ms` to header asserts in `verify_batch_benchmark_tsv` / TUI verifies under `VERIFY_HF` — **or** defer header asserts to W4. Lock choice so W2 does not invent a new verify script unless needed. | INIT W2 L83; overlap rule L97 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Implementation-Plan Phase W2 still stub — expand before coding | plan “NOT EXPANDED” |
| G2 | F5 | As-built W2 stays Planned until PR flips Done + matrix unit-tested (and live if verifies updated) | as-built L25, L49 |
| G3 | F6 | `tests/README.md` feature map has no latency TSV row yet — add in W2 or W4 | feature map ends at capability TSV |
| G4 | F10 | Append-only upgrade: existing local `results/runs.tsv` keeps old header — document recreate (contracts already note); no auto-migrate in W2 | contracts L218 |

## Impact surface (W2)

| Area | Likely files | Test touch |
|------|--------------|------------|
| TSV schema + writer | `src/intentifier/logging_tsv.py` | `tests/unit/test_logging_tsv.py` |
| Pipeline wire | `src/intentifier/pipeline.py` | `tests/unit/test_pipeline.py` |
| Batch wire | `src/intentifier/batch.py` | `tests/unit/test_batch_summary.py` (header/cols if asserted) |
| TUI fakes | — | `test_tui_type.py`, `test_tui_select_random.py` pass timing kwargs into `append_run` |
| Contracts / as-built | §5c → live; as-built W2 Done | same PR |
| Optional verify | existing `verify_*` header checks | only if V1 chooses live |
| TUI screens | **Out of W2** | W3 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Missed `append_run(` site → TypeError or silent empty cols | SF2 grep checklist; required kwargs |
| R2 | Scope creep into TUI timing labels | Spec W3; out of W2 |
| R3 | Stale `runs.tsv` confuses local smoke | Upgrade note; delete/rename file |
| A1 | W1 Prediction fields always populated on success | W1 Done @ `31de4d7` |
| A2 | Wiring batch `append_run` in W2 satisfies S5 early; W4 is verify scrub | Spec W2 explicitly lists batch wire |
| A3 | `total_ms` logged as Prediction field (not recomputed in append_run) | Prefer pass-through from Prediction for consistency |

## Recommended spec / plan edits (flag only)

1. Expand Phase W2 in Implementation Plan: TASK for columns, `append_run` kwargs, pipeline + batch wire, all call-site updates, as-built + contracts §5c live flip.
2. Lock SF1 default: **(A)** `f"{ms}"` matching existing distance serialization.
3. Lock V1 default: **unit-first**; optional verify header asserts deferred to W4 unless cheap one-liner in existing scripts.
4. Branch: `feature/INIT-INTENTIFIER-004-w2-tsv-timing` off W1 tip.

## PM questions

### Blocking

1. **Ms cell format:** (A) `f"{ms}"` like distances, or (B) fixed precision (e.g. 6 decimals)?
2. **Verify in W2:** unit-only for timing columns, or also assert `embed_ms` in existing `verify_*` TSV headers this wave?

### Defer

1. Confirm batch `append_run` wiring in W2 fully covers S5 (W4 = scrub only)?
2. Is Implementation-Plan Phase W2 expansion required before coding?
3. Feature-map row for latency TSV in `tests/README.md` in W2 vs W4/W5?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Snapshot table |
| F2 Spec → service map | PASS | `logging_tsv` / `pipeline` / `batch`; SF3 branch |
| F3 Spec → verify map | PASS | V1 unit-or-smoke lock |
| F4 Spec → unit map | FAIL | SF2 call sites; G1 plan stub |
| F5 As-built drift | PASS | Planned W2 aligned; G2 Done in PR |
| F6 Docs drift | PASS | G3 feature map optional |
| F7 Overlap risk | PASS | Units own column presence; no duplicate cosine |
| F8 CI vs live boundary | PASS | Local Makefile; HF SKIP |
| F9 Cross-service touch | SKIPPED | N/A — local TUI/library |
| F10 Assumptions | FAIL | SF1 serialization; G4 upgrade note |
| F11 Effort drivers | PASS | Small writer + wire-up; fixture churn |
| F12 PM questions | PASS | 2 blocking + 3 defer |
