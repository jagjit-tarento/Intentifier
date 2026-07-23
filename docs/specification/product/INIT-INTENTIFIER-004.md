# INIT-INTENTIFIER-004 — Embed / classify latency observability

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-004` |
| **Status** | **Done** — W0–W5 landed; embed / classify latency live (`Prediction`, `runs.tsv`, TUI, verify presence) |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-003`](INIT-INTENTIFIER-003.md) (**Done** — hierarchy live) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** Measure and surface **wall-clock latency** for (1) probe **embedding** and (2) **classification ranking**, show both in the Textual TUI result panes, and **persist** them on every run for later analysis.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Amend [03-data-contracts](03-data-contracts.md) in the same wave PRs that land schema changes. Keep Textual as the only user surface. **No** change to ranking math, hierarchy, or embedder plug-ins.

---

## Problem

Engineers comparing embedders (`hf` vs `openai_compat`) and models cannot see how long each stage takes. Today `Prediction` and `runs.tsv` expose accuracy-oriented fields only (capability / intent / distances). Latency is invisible in the TUI and not logged, so embedder swaps and cold-start effects cannot be compared from historical runs.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Split timing** | Every successful classify exposes `embed_ms` and `classify_ms` (wall-clock, milliseconds) |
| **TUI visibility** | Type / Select / Random result panes show both timings |
| **Durable log** | Every `runs.tsv` row includes the same timing columns for offline analysis |
| **Batch parity** | Batch probes write the same per-probe timing columns (via shared classify / append path) |
| **Traceability** | As-built + feature map + verifies for latency fields |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Clock | `time.perf_counter()` (monotonic); convert elapsed → **milliseconds** (`* 1000`) |
| `embed_ms` | Wall time of the **probe** `embed_texts([text])` call only |
| `classify_ms` | Wall time of **ranking only**: capability `rank` + within-capability intent `rank` (both stages) |
| Not included in either | Artifact load, `assert_artifacts_match`, embedder **construction** / factory, TSV append, TUI render |
| Derived total | Log `total_ms` = `embed_ms + classify_ms` (same row; convenience for analysis) |
| Precision | Persist as decimal milliseconds (enough for sub-ms local rank); display in TUI with **1** fractional digit (e.g. `12.3 ms`) unless a value is `< 0.1` then show **3** |
| Library API | Extend `Prediction` with `embed_ms`, `classify_ms`, `total_ms` (`float`); `classify()` always fills them on success |
| Failure path | On `ClassifyError` / embed failure: **no** timing row required; do not invent zeros |
| Log file | **Extend** existing append-only `results/runs.tsv` (no separate timing file) |
| Column names | `embed_ms`, `classify_ms`, `total_ms` (contracts §5c) |
| Column placement | After `correct` (end of row) — minimizes mid-schema churn |
| Upgrade note | Delete or rename existing `results/runs.tsv` so the new header is written (same rule as INIT-003 capability cols) |
| Cold start | Wall clock includes model warm-up when it occurs inside `embed_texts`; document in TUI/help or README one-liner — **do not** special-case “exclude first call” in v1 of this INIT |
| Batch summary | **No** latency aggregates in `summary_*.tsv` this INIT — **confirmed skip** in W5 (Deferred) |
| Gold / accuracy | Unchanged |
| ADR | **None** — contracts + this INIT suffice |

Contracts: [03-data-contracts](03-data-contracts.md) §5c. Profile: [00-service-profile](00-service-profile.md).

---

## Pipeline (after cutover)

```text
[probe]     text
[time A]    embed_texts → probe vector          → embed_ms
[time B]    capability rank + intent rank       → classify_ms
[derive]    total_ms = embed_ms + classify_ms
[present]   Prediction (+ timings) → TUI
[log]       results/runs.tsv row includes embed_ms, classify_ms, total_ms
```

Stage scopes must match the locked table above so historical rows stay comparable across embedders.

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-004-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs gate | none (docs) | **Done (this wave)** — INIT Accepted; contracts §5c; as-built Planned; README / AGENTS Active INIT; profile note |
| **W1** | — | FakeEmbedder + timing fields | **Done (this wave)** — `Prediction` + `classify()` fill `embed_ms` / `classify_ms` / `total_ms`; units assert presence, non-negative, `total ≈ embed + classify` |
| **W2** | Domain TSV smoke (or unit) | `append_run` columns | **Done (this wave)** — `runs.tsv` header + row include timing cols; `classify_and_log` + batch `append_run` wired |
| **W3** | TUI type/select/random | Pilot + mocked Prediction | **Done (this wave)** — Type / Select / Random show embed + classify timings |
| **W4** | Batch / `verify_all` scrub | Batch path inherits W1–W2 | **Done (this wave)** — Live or SKIP verifies still green; presence asserts for timing cols/labels |
| **W5** | Close-out | optional polish | **Done (this wave)** — as-built **Done**; S1–S6 Met; `/ground-spec`; README cold-start note; summary latency skip confirmed |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| Timing math / fields on `Prediction` | FakeEmbedder; assert fields + sum invariant | — | — |
| TSV columns | Header + one append roundtrip | Optional live classify smoke | `VERIFY_HF=0` |
| TUI display | Pilot + mocked Prediction with timings | Type/select smoke shows labels | as today |
| Absolute HF latency | **Do not** assert ms thresholds | — | flaky |

**Overlap rule:** Do not re-assert cosine / hierarchy math in latency verifies. Assert **fields present** and TSV columns populated.

---

## Success criteria

| ID | Criterion | Status (W5) |
|----|-----------|-------------|
| S1 | `classify()` / `Prediction` expose `embed_ms`, `classify_ms`, `total_ms` on success | **Met** — `classify.py` + `tests/unit/test_classify.py` |
| S2 | `total_ms` equals `embed_ms + classify_ms` within normal float tolerance | **Met** — FakeEmbedder units |
| S3 | Type / Select / Random TUI show embed and classify timings after a successful classify | **Met** — widgets + Pilot + `verify_tui_type_classify` / `verify_tui_select_random` labels |
| S4 | `runs.tsv` includes `embed_ms`, `classify_ms`, `total_ms` on every appended row (type/select/random/batch) | **Met** — `append_run` + header asserts in batch/TUI verifies |
| S5 | Batch probe rows carry the same timing columns (shared append path) | **Met** — shared `append_run` + `verify_batch_benchmark_tsv` |
| S6 | `make check && make test && verify_all` green; as-built marks INIT-004 Done | **Met** in W5 close PR |

### Ground-spec (W5)

Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S6. Latency observability closed; summary aggregates / OTel / absolute SLOs remain deferred or out of scope.

---

## Constraints

- No initiative blocks in `AGENTS.md`
- No Typer CLI revival
- Artifacts / results / `.env` stay gitignored
- No change to hard hierarchy, centroids, or `COMPARISON_METHOD`
- No separate timing log file (extend `runs.tsv` only)
- No required latency SLOs or CI fail-on-slow thresholds

---

## Out of scope

- Precompute / corpus embedding latency instrumentation
- Per-stage split of capability vs intent rank times (single `classify_ms` covers both)
- Percentile dashboards, charts, or Home-screen latency history
- OpenTelemetry / structured JSON logging backends
- Soft re-rank / ML heads / abstain (still deferred from INIT-003)
- Asserting absolute millisecond budgets in unit or verify

---

## Dev read order

1. This INIT
2. [03-data-contracts](03-data-contracts.md) §5 / §5c
3. As-built + `tests/README.md`
4. `classify.py` / `logging_tsv.py` / TUI Type·Select·Random (implementation waves)

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-23 | **W0 Accepted** — latency observability INIT; contracts §5c locked; runtime Planned W1–W5 |
| 0.2 | 2026-07-23 | **W1 Done** — `Prediction` / `classify()` `embed_ms` / `classify_ms` / `total_ms`; FakeEmbedder units; classify_ms lock A (ranks + mask/slice) |
| 0.3 | 2026-07-23 | **W2 Done** — `runs.tsv` timing columns; pipeline + batch pass-through; unit-first |
| 0.4 | 2026-07-23 | **W3 Done** — Type/Select/Random show embed/classify via `format_latency_ms`; Pilot units |
| 0.5 | 2026-07-23 | **W4 Done** — verify presence asserts for timing header/labels; `verify_all` scrub |
| 0.6 | 2026-07-23 | **W5 Done** — Status Done; ground-spec S1–S6; README cold-start; summary latency skip confirmed |
