# Feasibility report — INIT-INTENTIFIER-004 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-004 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-004.md](../product/INIT-INTENTIFIER-004.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-004-w3-tui-timing` @ `e3f06b6` |
| Review scope | **W4 only** — Batch / `verify_all` scrub: live or SKIP verifies green; confirm batch rows carry timings; land deferred live asserts for TSV headers / TUI timing labels. **Not** initiative Done / ground-spec (W5) |
| Canon | INIT W4 row; S4–S5 (already coded); overlap rule (fields present, no ms budgets); as-built matrix live=no for latency rows |
| Prior | W0–W3 Done — Prediction, `runs.tsv`, TUI display; live timing asserts explicitly deferred to W4 |

## Summary

**W4 is buildable** and mostly a **verify + as-built scrub**: product paths for batch timing columns and TUI labels already ship (W2–W3). Remaining work is extending existing `verify_*` scripts with **presence-only** checks (`embed_ms` in TSV header; `embed_ms:` / `classify_ms:` on Type/Select/Random), proving `verify_all` green under SKIP (and optionally HF), and flipping as-built live-verified columns to skip-or-pass. **0 Critical.** Main locks: (1) which verifies must gain asserts this wave; (2) whether HF live run is required or `VERIFY_HF=0` scrub suffices for W4 Done; (3) expand Implementation-Plan Phase W4 before coding.

**Findings:** 7 total (0 Critical, 3 Should fix, 1 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 72 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED`; timing **not** asserted | `verify_all.py`; TUI/batch verifies check `predicted_capability` only |
| As-built product | Batch timing cols **Done** (W2); TUI timings **Done** (W3) | `implementation-status.md` L25–27 |
| As-built matrix | Latency TSV / TUI `live-verified=no` — deferred W4 | L49–50 |
| Runtime batch | `run_batch` → `append_run` with timings | `batch.py` |
| Runtime TUI | `#result-embed-ms` / `#result-classify-ms` | `type.py` / `select.py` / `random.py` |
| Feature map | TSV + TUI timing rows say “deferred to W4” | `tests/README.md` |
| Plan W4 | Stub only | Implementation-Plan “Phase W4–W5 — STUB” |
| Branch tip | W3 branch; W4 not cut | `feature/INIT-INTENTIFIER-004-w3-tui-timing` @ `e3f06b6` |
| S5 / S4 product | Already satisfied by W2 shared append | units `test_batch_summary` / `test_logging_tsv` |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W2 / S4–S5 | Batch + all modes write timing cols | Live append path | yes | header not checked live | **partial** — live gap |
| W3 / S3 | TUI shows embed/classify | Live widgets | Pilot yes | labels not checked live | **partial** — live gap |
| W4 row | Live or SKIP verifies green | Scripts exist; no timing asserts yet | — | scrub + optional asserts | **gap** |
| W4 / overlap | Fields present; no ms thresholds | Spec L95–97 | — | presence-only | **aligned** (if locked) |
| W5 / S6 | INIT Done + ground-spec | — | — | — | **out of W4** |
| Batch TUI widgets | Not in W4 target | Batch screen summary-only | — | — | **out of scope** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock live assert set.** Recommend presence-only updates: (1) `embed_ms` (and preferably `classify_ms` / `total_ms`) in TSV header for `verify_batch_benchmark_tsv`, `verify_tui_type_classify`, `verify_tui_select_random` (and batch TUI if it reads `runs.tsv` header); (2) `embed_ms:` / `classify_ms:` substrings on Type/Select/Random result widgets in `verify_tui_type_classify` / `verify_tui_select_random`. **Do not** assert numeric ms budgets. | INIT overlap L97; deferred notes as-built L49–50; verifies today only `predicted_capability` |
| SF2 | F3 / F8 | **Lock W4 Done bar for HF.** Spec: “Live or SKIP verifies still green.” Recommend **(A)** `VERIFY_HF=0 verify_all` + `make check && make test` as required gate; optional **(B)** also run with HF when available — do not block W4 on flaky MiniLM absolute latency. | INIT W4 L85; no CI |
| SF3 | F2 | **Cut `feature/INIT-INTENTIFIER-004-w4-batch-verify`** from W3 tip `e3f06b6`. Expand Implementation-Plan Phase W4 TASK/FILE/TEST before coding. | INIT L77; plan stub |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | No new verify module required — extend existing scripts. `verify_tui_batch_summary` may only need TSV header timing cols if it inspects `runs.tsv`; confirm during plan. Gate command: `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all`. | `tests/verify/`; INIT W4 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Implementation-Plan Phase W4 stub — expand | plan L147–151 |
| G2 | F5 | As-built matrix live columns + feature-map “deferred to W4” rows need flip in W4 PR | as-built L49–50; `tests/README.md` |
| G3 | F6 | INIT Status still “verify Planned W4–W5” — W4 Done note only; **Done** initiative remains W5 | INIT Status L6 |

## Impact surface (W4)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Batch TSV verify | `tests/verify/verify_batch_benchmark_tsv.py` | header timing cols |
| TUI type verify | `tests/verify/verify_tui_type_classify.py` | widget labels + TSV header |
| TUI select/random verify | `tests/verify/verify_tui_select_random.py` | same |
| TUI batch verify | `tests/verify/verify_tui_batch_summary.py` | header if applicable |
| Product `src/` | **None expected** (unless verify finds a bug) | — |
| As-built / feature map / INIT | docs | live=skip-or-pass; W4 Done revision |
| W5 close | **Out of W4** | ground-spec later |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Scope creep into Batch TUI timing widgets or INIT Done | Spec W4 = scrub; Done = W5 |
| R2 | Absolute ms asserts creep into verify | SF1 presence-only |
| R3 | Stale local `runs.tsv` breaks live verify header | Recreate results dir in verify fixtures (already tmp-style) |
| A1 | S4/S5 product already live via W2 | Units prove; W4 adds live evidence |
| A2 | `VERIFY_HF=0` SKIP counts as green for HF scripts | Existing verify_all behavior |
| A3 | No new unit tests required unless format/helper changes | W4 verify-focused |

## Recommended spec / plan edits (flag only)

1. Expand Phase W4: TASK list for each verify script assert, as-built matrix flips, feature-map “live (PASS or SKIP)”, INIT W4 Done revision — **not** Status Done.
2. Lock SF1 assert set (header three cols + TUI two labels).
3. Lock SF2 gate: required `VERIFY_HF=0 verify_all`; HF optional.
4. Branch: `feature/INIT-INTENTIFIER-004-w4-batch-verify` off `e3f06b6`.

## PM questions

### Blocking

1. Confirm W4 **must** add presence-only timing asserts to existing `verify_*` (not scrub-only without new asserts)?
2. Required gate: **`VERIFY_HF=0 verify_all` only**, or also require a live HF pass when available?

### Defer

1. Include `verify_tui_batch_summary` timing header assert if it reads `runs.tsv`?
2. Assert all three TSV cols (`embed_ms`/`classify_ms`/`total_ms`) or only `embed_ms` as smoke?
3. Is Implementation-Plan Phase W4 expansion required before coding?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Snapshot table |
| F2 Spec → service map | PASS | Verify scripts; SF3 branch; no src change expected |
| F3 Spec → verify map | PASS | V1 extend existing; SF2 gate |
| F4 Spec → unit map | PASS | No new units required (A3); G1 plan stub |
| F5 As-built drift | PASS | Live=no aligned until W4; G2 flip in PR |
| F6 Docs drift | PASS | Feature map deferred notes; G3 INIT Done = W5 |
| F7 Overlap risk | PASS | Presence-only; units already own format/math |
| F8 CI vs live boundary | PASS | Local Makefile; HF SKIP |
| F9 Cross-service touch | SKIPPED | N/A — local TUI/library |
| F10 Assumptions | FAIL | SF1 assert set; SF2 HF bar |
| F11 Effort drivers | PASS | Small verify edits + docs |
| F12 PM questions | PASS | 2 blocking + 3 defer |
