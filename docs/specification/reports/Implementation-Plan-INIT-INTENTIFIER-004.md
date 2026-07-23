---
goal: INIT-INTENTIFIER-004 — W1 Prediction + classify timing fields
initiative: INIT-INTENTIFIER-004
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-004.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-004.md
---

# Implementation plan — INIT-INTENTIFIER-004

**Product lock:** W0 **Done**. **W1 Done** (Prediction timings). TSV columns (W2), TUI display (W3), batch/verify close (W4–W5) stay **out of W1**.

**Active slice:** **W1 complete** — next expand W2 when coding.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `9321de7` | Done — Spec + contracts §5c + as-built Planned |
| W1 | (this PR) | **Done** — Prediction timings |
| W2–W5 | — | Not expanded here |

### W1 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| `embed_ms` | `time.perf_counter()` around probe `embed_texts([text])` only; ms = elapsed `* 1000` |
| `classify_ms` | **(A)** one timer from start of capability `rank` through end of intent `rank`, **including** intervening mask / centroid slice (ranking stage) |
| `total_ms` | **Derived:** `embed_ms + classify_ms` (not independently measured) |
| Float / S2 | Unit: `math.isclose(total_ms, embed_ms + classify_ms, abs_tol=1e-9)` **or** exact equality if assigned as sum |
| FakeEmbedder | Allow `0.0`; assert **`>= 0` only** — never assert `> 0` or absolute budgets |
| Fixtures | **Yes** — every `Prediction(...)` in tests gets `embed_ms` / `classify_ms` / `total_ms` (dummy `0.0` OK) in the **same** PR |
| TSV / TUI / `append_run` | **Out of W1** — leave for W2–W3 |
| Verify | **None new**; optional `VERIFY_HF=0 verify_all` smoke only (no latency asserts) |
| Branch | `feature/INIT-INTENTIFIER-004-w1-timing-prediction` (do **not** commit W1 on INIT-003 close branch) |
| Gate | `make check && make test` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0 | INIT W0 | Spec Accepted; contracts §5c; as-built Planned | — | **Done** |
| REQ-W1-01 | S1 / W1 row | Extend `Prediction` with `embed_ms`, `classify_ms`, `total_ms` (`float`) | SF2 | W1 |
| REQ-W1-02 | S1 / locked scopes | `classify()` fills timings on success per locked windows | SF1 A | W1 |
| REQ-W1-03 | S2 / G3 | `total_ms` derived as sum; unit proves invariant | G3 | W1 |
| REQ-W1-04 | W1 unit focus | FakeEmbedder units: fields present, `>= 0`, sum invariant | G4 | W1 |
| REQ-W1-05 | SF2 | Update all existing `Prediction(...)` test constructors | SF2 | W1 |
| REQ-W1-06 | G2 / P9 | As-built W1 → **Done**; matrix `unit-tested=yes` for Prediction latency | G2 | W1 |
| REQ-W1-07 | Gate | `make check && make test` green | V1 | W1 |

---

## 2. Implementation phases

### Phase W0 — **DONE**

Not re-executed. Tip `9321de7` provides INIT-004 Accepted, contracts §5c, as-built Planned rows, AGENTS / README Active INIT.

---

### Phase W1 — Timing on `Prediction` / `classify()` (**DONE**)

**GOAL-W1:** Every successful `classify()` returns `Prediction` with non-negative `embed_ms`, `classify_ms`, and derived `total_ms`; units prove presence + sum invariant; as-built W1 Done. **No** TSV schema or TUI label work.

**Branch:** `feature/INIT-INTENTIFIER-004-w1-timing-prediction`  
**Base:** Prefer tip that contains W0 docs (`9321de7` lineage) or `main` once INIT-003 + W0 docs are merged — do not land W1 commits on `feature/INIT-INTENTIFIER-003-w5-close` as the long-lived branch name.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Add `embed_ms: float`, `classify_ms: float`, `total_ms: float` to frozen `Prediction` | Dataclass has three fields; type-check / import OK | w1 |
| TASK-W1-02 | Instrument `classify()`: timer A around `embed_texts`; timer B (A) around capability `rank` → intent `rank` inclusive of mask/slice; set `total_ms = embed_ms + classify_ms`; leave artifact load / `assert_artifacts_match` / `build_embedder` / TSV outside timers | Success path returns filled timings; failure paths unchanged (no invented zeros) | w1 |
| TASK-W1-03 | Unit(s) on FakeEmbedder success path: fields exist; all `>= 0`; `math.isclose(total, embed+classify, abs_tol=1e-9)` (or exact if sum-assigned) | New asserts green in `test_classify.py` | w1 |
| TASK-W1-04 | Grep `Prediction(`; update every constructor in unit tests with dummy timings (`0.0` OK) | `rg 'Prediction\('` shows all call sites include three fields; `make test` green | w1 |
| TASK-W1-05 | As-built: capability row W1 **Done**; verification matrix latency Prediction `unit-tested=yes` (live still no until later waves) | Rows match code | w1 |
| TASK-W1-06 | Optional: INIT revision line “W1 Done — Prediction timings”; do **not** flip contracts §5c to live (still Planned until W2) | Docs accurate | w1 |
| TASK-W1-07 | Gate | Commands below green | w1 |

#### Instrumentation sketch (TASK-W1-02)

```text
# After assert_artifacts_match / engine / active_embedder ready:

t0 = perf_counter()
probe = active_embedder.embed_texts([text.strip()])
embed_ms = (perf_counter() - t0) * 1000.0
# shape check …

t1 = perf_counter()
cap_ranking = engine.rank(...)          # capability
# mask + subset centroids (INCLUDED in classify_ms — lock A)
intent_ranking = engine.rank(...)       # intent within capability
classify_ms = (perf_counter() - t1) * 1000.0

total_ms = embed_ms + classify_ms
return Prediction(..., embed_ms=embed_ms, classify_ms=classify_ms, total_ms=total_ms)
```

**Do not** time: `load_artifacts`, `assert_artifacts_match`, `build_comparison_engine`, `build_embedder`, TSV, TUI.

#### Fixture sites (TASK-W1-04)

| Module | Action |
|--------|--------|
| `tests/unit/test_pipeline.py` | Add timing kwargs to `Prediction(...)` |
| `tests/unit/test_tui_type.py` | same |
| `tests/unit/test_tui_select_random.py` | same |
| `tests/unit/test_tui_batch.py` | same |
| `tests/unit/test_batch_summary.py` | same |
| `src/intentifier/classify.py` | Real values from timers (TASK-W1-02) |

Dummy values in TUI/pipeline mocks need **not** drive display yet (W3).

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `src/intentifier/classify.py` | edit — `Prediction` fields + `perf_counter` instrumentation |
| FILE-W1-02 | `tests/unit/test_classify.py` | edit — timing asserts on success path |
| FILE-W1-03 | `tests/unit/test_pipeline.py` | edit — Prediction kwargs |
| FILE-W1-04 | `tests/unit/test_tui_type.py` | edit — Prediction kwargs |
| FILE-W1-05 | `tests/unit/test_tui_select_random.py` | edit — Prediction kwargs |
| FILE-W1-06 | `tests/unit/test_tui_batch.py` | edit — Prediction kwargs |
| FILE-W1-07 | `tests/unit/test_batch_summary.py` | edit — Prediction kwargs |
| FILE-W1-08 | `docs/specification/as-built/implementation-status.md` | edit — W1 Done + matrix |
| FILE-W1-09 | `docs/specification/product/INIT-INTENTIFIER-004.md` | optional revision / W1 Done note |
| FILE-W1-10 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-004.md` | this plan; WorkManifest after merge |

**Out of W1:** `logging_tsv.py` / `pipeline.append_run` / batch TSV columns; TUI Static widgets for timings; summary latency aggregates; new verify scripts; absolute ms thresholds; contracts §5c “live” flip.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_classify.py -v` | timings present, `>= 0`, sum invariant |
| TEST-W1-U2 | unit | `make test` | all Prediction fixtures compile; no regressions |
| TEST-W1-G | gate | `make check && make test` | REQ-W1-07 |
| TEST-W1-V | verify (optional smoke) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | no break from dataclass change; **no** latency column asserts |

**Overlap:** Do not re-assert cosine / hierarchy math in new timing tests. Do not assert HF absolute latency.

**PR checklist:** Initiative `INIT-INTENTIFIER-004`; Spec path `docs/specification/product/INIT-INTENTIFIER-004.md`; Verify / gate: `make check && make test`.

---

### Phase W2–W5 — NOT EXPANDED

Stub only (execute after W1 lands):

| Wave | Goal (from INIT) |
|------|------------------|
| W2 | `runs.tsv` + `append_run` / `classify_and_log` / batch timing columns |
| W3 | Type / Select / Random show timings |
| W4 | Batch / `verify_all` scrub |
| W5 | Close-out / ground-spec |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W0 | INIT-004 W0 docs (`9321de7` lineage) | W1 coding against locked contracts |
| DEP-INIT-003 | Hierarchy classify live (`Prediction` + two-stage rank) | Timing hooks in `classify.py` |
| DEP-branch | Dedicated `feature/INIT-INTENTIFIER-004-w1-timing-prediction` | Clean PR vs INIT-003 close branch |
| DEP-W2 | W1 Prediction fields live | TSV columns (next wave) |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Missed `Prediction(` fixture → red CI/local test | TASK-W1-04 grep checklist |
| RISK-02 | Scope creep into TSV/TUI | Explicit out-of-W1; contracts §5c stay Planned |
| RISK-03 | `classify_ms` boundary drift later | Lock A documented in this plan + INIT revision if needed |
| RISK-04 | Flaky absolute timing asserts | Never assert `> 0` or ms budgets (G4) |

---

## 5. Out of scope (W1)

- `runs.tsv` / `append_run` timing columns (W2)
- TUI Type / Select / Random timing labels (W3)
- Batch summary latency aggregates
- Separate timing log file / OpenTelemetry
- Soft re-rank / ML heads / abstain
- Precompute corpus embed latency
- Per-stage capability vs intent split of `classify_ms`
- Absolute latency SLOs in unit or verify

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-004
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W1
waves:
  - id: W0
    title: "Accept INIT + contracts §5c + as-built Planned"
    branch: feature/INIT-INTENTIFIER-003-w5-close  # docs landed here; prefer rename/cherry for history
    tip: "9321de7"
    status: done
  - id: W1
    title: "[W1] Prediction + classify embed/classify/total_ms"
    branch: feature/INIT-INTENTIFIER-004-w1-timing-prediction
    status: done
    depends_on: [W0]
  - id: W2
    title: "[W2] runs.tsv timing columns"
    branch: feature/INIT-INTENTIFIER-004-w2-tsv-timing
    status: stub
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
| P1 Every wave/section ≥1 REQ | PASS | REQ-W0 Done; REQ-W1-01…07; W2–W5 stubbed |
| P2 Every REQ ≥1 TASK | PASS | Mapped to TASK-W1-01…07 |
| P3 Every TASK has FILE paths | PASS | FILE-W1-01…10 |
| P4 Every TASK has done when | PASS | Observable criteria in table |
| P5 Test TASKs name commands | PASS | TEST-W1-U1/U2/G (+ optional V) |
| P6 No scope beyond INIT | PASS | TSV/TUI deferred |
| P7 Feasibility blockers addressed | PASS | SF1→A; SF2 fixtures; SF3 branch; G3/G4 locked |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W1-05 / FILE-W1-08 |
| P10 Self-contained for fresh agent | PASS | Sketch + fixture list + gate |
