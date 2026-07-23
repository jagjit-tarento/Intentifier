---
goal: INIT-INTENTIFIER-004 — W2 runs.tsv timing columns
initiative: INIT-INTENTIFIER-004
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-004.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-004.md
---

# Implementation plan — INIT-INTENTIFIER-004

**Product lock:** W0–W2 **Done** (Spec; Prediction timings; `runs.tsv` timing columns). TUI timing widgets (W3) and verify scrub (W4) remain next.

**Active slice:** **W2 complete** — next expand W3 when coding.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `9321de7` | Done — Spec + contracts §5c |
| W1 | `31de4d7` | Done — Prediction timings |
| W2 | (this PR) | **Done** — TSV timing columns |
| W3–W5 | — | Stub |

### W2 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Columns | Append `embed_ms`, `classify_ms`, `total_ms` to `TSV_COLUMNS` **after** `correct` |
| Serialization | **(A)** `f"{ms}"` — same pattern as `distance` / `capability_distance` |
| `append_run` API | **Required** kwargs `embed_ms`, `classify_ms`, `total_ms` (`float`) — no silent defaults |
| Source of values | **Pass-through** from `Prediction` (do not recompute `total_ms` in the writer) |
| Pipeline | `classify_and_log` passes `prediction.embed_ms` / `.classify_ms` / `.total_ms` |
| Batch | `run_batch` `append_run` passes the same three from `prediction` → satisfies **S5** early |
| Call sites | Grep `append_run(` — update every site (incl. TUI unit fakes) |
| Verify | **Unit-first**; **no** new verify script; **no** timing header asserts in `verify_*` this wave (defer to W4) |
| Contracts §5c | Flip timing cols to **live** in same PR |
| As-built | W2 capability **Done**; matrix unit-tested=yes (live still no / skip until W4) |
| Feature map | Add latency TSV row in `tests/README.md` in this PR |
| Upgrade | Document recreate/rename old `results/runs.tsv` (contracts note); no auto-migrate |
| Branch | `feature/INIT-INTENTIFIER-004-w2-tsv-timing` from W1 tip `31de4d7` |
| Gate | `make check && make test` |
| Out of W2 | TUI timing Static widgets; summary latency aggregates; absolute ms asserts |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0 | INIT W0 | Spec Accepted | — | **Done** |
| REQ-W1-* | S1–S2 | Prediction timings | — | **Done** |
| REQ-W2-01 | S4 / §5c | `TSV_COLUMNS` + header include three timing cols after `correct` | SF1 | W2 |
| REQ-W2-02 | W2 row | `append_run` accepts and writes required timing kwargs | SF2 | W2 |
| REQ-W2-03 | W2 row / S4 | `classify_and_log` passes Prediction timings | — | W2 |
| REQ-W2-04 | W2 row / S5 | Batch `append_run` passes Prediction timings | A2 | W2 |
| REQ-W2-05 | SF2 | All `append_run(` call sites (units + fakes) updated | SF2 | W2 |
| REQ-W2-06 | Units | Header + row roundtrip asserts timing cols + order | V1 | W2 |
| REQ-W2-07 | Docs | Contracts §5c live; as-built W2 Done; INIT revision; feature map row | G2/G3 | W2 |
| REQ-W2-08 | Gate | `make check && make test` green | — | W2 |

---

## 2. Implementation phases

### Phase W0–W1 — **DONE**

Not re-executed. W1 tip `31de4d7`: `Prediction.embed_ms` / `classify_ms` / `total_ms` filled by `classify()`.

---

### Phase W2 — `runs.tsv` timing columns (**DONE**)

**GOAL-W2:** Every appended `runs.tsv` row includes `embed_ms`, `classify_ms`, `total_ms` (after `correct`); pipeline and batch pass through Prediction values; units prove header + cells; contracts/as-built mark TSV latency live/Done. **No** TUI timing display.

**Branch:** `feature/INIT-INTENTIFIER-004-w2-tsv-timing` (from `31de4d7`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Extend `TSV_COLUMNS` / `HEADER` with `embed_ms`, `classify_ms`, `total_ms` after `correct` | Header string matches contracts order | w2 |
| TASK-W2-02 | Add required kwargs to `append_run`; serialize with `f"{ms}"`; write three cells | Row length == `len(TSV_COLUMNS)` | w2 |
| TASK-W2-03 | `classify_and_log`: pass `prediction.embed_ms` / `.classify_ms` / `.total_ms` | Pipeline unit sees cols populated | w2 |
| TASK-W2-04 | `run_batch` `append_run`: same three from `prediction` | Batch unit / runs row has cols | w2 |
| TASK-W2-05 | Grep `append_run(`; update `test_logging_tsv.py`, TUI fakes (`test_tui_type`, `test_tui_select_random`), any other site | `make test` green; no missing kwargs | w2 |
| TASK-W2-06 | Units: assert columns in `TSV_COLUMNS`; header index after `correct`; roundtrip cell values | TEST-W2-U* green | w2 |
| TASK-W2-07 | Docs: §5c **live**; as-built W2 Done + matrix unit-tested; INIT W2 Done revision; `tests/README.md` feature-map row for latency TSV | Grep Planned→Done for W2 TSV | w2 |
| TASK-W2-08 | Gate | Commands below green | w2 |

#### Writer sketch (TASK-W2-01/02)

```text
TSV_COLUMNS = (..., "gold_intent", "correct", "embed_ms", "classify_ms", "total_ms")

def append_run(..., gold_intent="", correct="", *, embed_ms: float, classify_ms: float, total_ms: float, ...):
    row = "\t".join([
        ...,
        escape_field(gold_intent),
        escape_field(correct),
        escape_field(f"{embed_ms}"),
        escape_field(f"{classify_ms}"),
        escape_field(f"{total_ms}"),
    ])
```

#### Call sites (TASK-W2-05)

| Path | Action |
|------|--------|
| `src/intentifier/pipeline.py` | Pass from `prediction` |
| `src/intentifier/batch.py` | Pass from `prediction` |
| `tests/unit/test_logging_tsv.py` | Pass explicit floats in all `append_run` calls |
| `tests/unit/test_tui_type.py` | Fake `append_run` kwargs from Prediction |
| `tests/unit/test_tui_select_random.py` | Same |
| `tests/unit/test_pipeline.py` | Assert header contains timing cols (uses real `append_run` via `classify_and_log`) |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/logging_tsv.py` | edit — columns + kwargs + serialize |
| FILE-W2-02 | `src/intentifier/pipeline.py` | edit — pass timings |
| FILE-W2-03 | `src/intentifier/batch.py` | edit — pass timings |
| FILE-W2-04 | `tests/unit/test_logging_tsv.py` | edit — kwargs + asserts |
| FILE-W2-05 | `tests/unit/test_pipeline.py` | edit — header/col asserts |
| FILE-W2-06 | `tests/unit/test_tui_type.py` | edit — fake append_run kwargs |
| FILE-W2-07 | `tests/unit/test_tui_select_random.py` | edit — fake append_run kwargs |
| FILE-W2-08 | `tests/unit/test_batch_summary.py` | edit if batch test reads `runs.tsv` header |
| FILE-W2-09 | `docs/specification/product/03-data-contracts.md` | §5c → **live** |
| FILE-W2-10 | `docs/specification/as-built/implementation-status.md` | W2 Done + matrix |
| FILE-W2-11 | `docs/specification/product/INIT-INTENTIFIER-004.md` | W2 Done + revision |
| FILE-W2-12 | `tests/README.md` | feature map latency TSV row |
| FILE-W2-13 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-004.md` | WorkManifest W2 |

**Out of W2:** TUI Static timing labels (W3); new verify scripts; `verify_*` timing header asserts (W4); summary `*.tsv` latency aggregates; auto-migrate old `runs.tsv`.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_logging_tsv.py -v` | header order + cells |
| TEST-W2-U2 | unit | `poetry run pytest tests/unit/test_pipeline.py tests/unit/test_batch_summary.py -v` | pipeline/batch wire |
| TEST-W2-U3 | unit | `make test` | fakes + no regressions |
| TEST-W2-G | gate | `make check && make test` | REQ-W2-08 |
| TEST-W2-V | verify (optional smoke) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | no break; **no** latency col asserts |

**Overlap:** Assert column **presence** / order / pass-through values only. Do not re-assert cosine, hierarchy, or absolute ms.

**PR checklist:** Initiative `INIT-INTENTIFIER-004`; Spec `docs/specification/product/INIT-INTENTIFIER-004.md`; Verify: `make check && make test`.

---

### Phase W3–W5 — STUB

| Wave | Goal |
|------|------|
| W3 | Type / Select / Random show embed + classify timings |
| W4 | `verify_all` scrub; optional timing header asserts in existing verifies |
| W5 | Close-out / ground-spec |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W1 | Prediction timings @ `31de4d7` | Pass-through to TSV |
| DEP-branch | `feature/INIT-INTENTIFIER-004-w2-tsv-timing` | Clean W2 PR |
| DEP-W3 | W2 TSV cols live | TUI can later show same numbers already logged |
| DEP-W4 | W2 (+ W3) | Verify header asserts optional |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Missed `append_run(` → TypeError | TASK-W2-05 grep checklist |
| RISK-02 | Scope creep into TUI widgets | Explicit out-of-W2 |
| RISK-03 | Stale local `runs.tsv` old header | Contracts upgrade note; recreate file |
| RISK-04 | Recomputing `total_ms` in writer drifts from Prediction | Pass-through only |

---

## 5. Out of scope (W2)

- TUI Type / Select / Random timing labels (W3)
- New verify modules; timing asserts inside existing `verify_*` (W4)
- Latency rows in `summary_*.tsv`
- Separate timing log / OTel
- Auto-migration of existing `runs.tsv` headers
- Absolute latency SLOs

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-004
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W3
waves:
  - id: W0
    title: "Accept INIT + contracts §5c"
    tip: "9321de7"
    status: done
  - id: W1
    title: "[W1] Prediction timings"
    branch: feature/INIT-INTENTIFIER-004-w1-timing-prediction
    tip: "31de4d7"
    status: done
    depends_on: [W0]
  - id: W2
    title: "[W2] runs.tsv timing columns"
    branch: feature/INIT-INTENTIFIER-004-w2-tsv-timing
    status: done
    depends_on: [W1]
  - id: W3
    title: "[W3] TUI timing display"
    branch: feature/INIT-INTENTIFIER-004-w3-tui-timing
    status: stub
    depends_on: [W2]
  - id: W4
    title: "[W4] Batch / verify_all scrub"
    branch: feature/INIT-INTENTIFIER-004-w4-batch-verify
    status: stub
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-004-w5-close
    status: stub
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 Every wave/section ≥1 REQ | PASS | REQ-W2-01…08; W0–W1 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W2-01…08 |
| P3 Every TASK has FILE paths | PASS | FILE-W2-01…13 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W2-U1/U2/U3/G (+ optional V) |
| P6 No scope beyond INIT | PASS | TUI/verify asserts deferred |
| P7 Feasibility blockers addressed | PASS | SF1→A; SF2 required kwargs; SF3 branch; V1 unit-first |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W2-07 |
| P10 Self-contained for fresh agent | PASS | Sketch + call-site table + gate |
