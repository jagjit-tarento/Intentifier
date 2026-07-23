---
goal: INIT-INTENTIFIER-003 — W4 TSV + TUI capability display
initiative: INIT-INTENTIFIER-003
status: Planned
date_created: 2026-07-22
updated: 2026-07-22
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** W1–W3 **Done** (v2 bank, dual centroids, hierarchical `Prediction`). **W4** wires capability into `runs.tsv` and Type/Select/Random TUI. Soft re-rank / live S6 / initiative close remain **W5**.

**Active slice:** **W4** — TSV columns + TUI capability display.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `e45d46d` | Done — Spec/ADR Accepted |
| W1 | `e736f1b` | Done — IntentBank v2 |
| W2 | `940d311` | Done — dual centroids schema 2 |
| W3 | `69ac034` | Done — hierarchical classify + Prediction dual fields |

### W4 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| TSV columns | **Require** `predicted_capability`, `capability_distance`, `top3_capabilities` |
| Column order | After `input_text`, before intent fields: … → `input_text` → **capability trio** → `predicted_intent` → `distance` → `top3_intents` → `gold_intent` → `correct` |
| `top3_capabilities` format | Same as intents: `id:dist;id:dist;…` via existing `format_top3` |
| Batch S4 | **TSV only** — no new Batch screen result widgets; `run_batch` writes capability columns |
| TUI display | Type / Select / Random: show **capability id** + existing intent/distance/top3; also show **capability_distance** (cheap; uses Prediction). Skip capability top-k on screen (still logged) |
| Old `runs.tsv` | **Document delete/recreate** — no auto-rotate in W4 |
| Classify / artifacts | **No changes** — consume W3 `Prediction` only |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-* … REQ-W3-* | — | Spec through hierarchical classify | — | **Done** |
| REQ-W4-01 | S5 / contracts §5b | Extend `TSV_COLUMNS` + `append_run` with capability trio | SF1 | W4 |
| REQ-W4-02 | S5 | `pipeline.classify_and_log` + `batch.run_batch` pass Prediction capability fields | — | W4 |
| REQ-W4-03 | S4 | Type / Select / Random show selected capability (+ distance) and intent | SF3 / Defer Q3 | W4 |
| REQ-W4-04 | INIT W4 | Units for TSV header/row + Pilot capability Static; update `append_run` fakes | V3 | W4 |
| REQ-W4-05 | INIT overlap | TUI/batch verifies assert capability present — no MiniLM re-assert | V1–V2 | W4 |
| REQ-W4-06 | G2 / SF2 | Docs: as-built Done; README recreate `runs.tsv`; contracts §5b live; feature map | G2 | W4 |
| REQ-W5-01 | S6 live / S7 | Close initiative | — | W5 |

---

## 2. Implementation phases

### Phase W0–W3 — **DONE**

Not re-executed. W3 tip `69ac034` provides `Prediction.capability_*` and hierarchical ranking.

---

### Phase W4 — TSV + TUI capability (ACTIVE)

**GOAL-W4:** Every classify path logs capability + intent to `runs.tsv`; Type/Select/Random panes show capability + intent; Batch logs via `run_batch` only.

**Branch:** `feature/INIT-INTENTIFIER-003-w4-tsv-tui-capability` (from W3 tip `69ac034`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Extend `TSV_COLUMNS` / `HEADER` / `append_run` kwargs for capability trio; write in locked order | Unit header == new columns | w4 |
| TASK-W4-02 | Update `pipeline.classify_and_log` to pass capability fields from `Prediction` | Pipeline unit asserts TSV cells | w4 |
| TASK-W4-03 | Update `batch.run_batch` `append_run` call similarly | Batch unit / verify sees columns | w4 |
| TASK-W4-04 | Type / Select / Random: add `#result-capability` (+ optional `#result-capability-distance`); update `_show_prediction` | Pilot asserts capability text | w4 |
| TASK-W4-05 | Update all unit `append_run(` fakes (`test_tui_type`, `test_tui_select_random`) with new kwargs | `make test` green | w4 |
| TASK-W4-06 | Extend verifies: TUI type (+ select/random) UI + TSV capability; batch TSV columns | PASS or SKIP (`VERIFY_HF=0`) | w4 |
| TASK-W4-07 | Docs: as-built, contracts §5b, INIT W4 Done, `tests/README.md`, README recreate-runs note | Rows accurate | w4 |
| TASK-W4-08 | Gate | Commands below green | w4 |

#### Normative `TSV_COLUMNS` (TASK-W4-01)

```text
timestamp
embedder
embedding_model
comparison_method
input_mode
input_text
predicted_capability      # NEW
capability_distance       # NEW
top3_capabilities         # NEW
predicted_intent
distance
top3_intents
gold_intent
correct
```

#### `append_run` signature (add)

```text
predicted_capability: str
capability_distance: float
top3_capabilities: str | list[tuple[str, float]]
```

Reuse `format_top3` for capability top-k lists.

#### `append_run(` call sites (TASK-W4-02/03/05)

| Path | Role |
|------|------|
| `src/intentifier/pipeline.py` | production type/select/random via `classify_and_log` |
| `src/intentifier/batch.py` | production batch |
| `tests/unit/test_logging_tsv.py` | direct unit |
| `tests/unit/test_tui_type.py` | fake `classify_and_log` → `append_run` |
| `tests/unit/test_tui_select_random.py` | `_fake_classify` → `append_run` |

#### TUI compose (TASK-W4-04)

Per Type / Select / Random:

```text
Static("", id="result-capability")
Static("", id="result-capability-distance")   # recommended
Static("", id="result-intent")                # existing
Static("", id="result-distance")
Static("", id="result-top3")
```

`_show_prediction`:

```text
predicted_capability: {prediction.capability_id}
capability_distance: {prediction.capability_distance:.6f}
predicted_intent: {prediction.intent_id}
…
```

**Out of W4:** Batch screen capability widgets; classify/artifact changes; summary per-capability accuracy; live S6; header auto-migrate.

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/logging_tsv.py` | columns + append_run |
| FILE-W4-02 | `src/intentifier/pipeline.py` | pass capability fields |
| FILE-W4-03 | `src/intentifier/batch.py` | pass capability fields |
| FILE-W4-04 | `src/intentifier/tui/screens/type.py` | capability Static + show |
| FILE-W4-05 | `src/intentifier/tui/screens/select.py` | same |
| FILE-W4-06 | `src/intentifier/tui/screens/random.py` | same |
| FILE-W4-07 | `tests/unit/test_logging_tsv.py` | new column asserts |
| FILE-W4-08 | `tests/unit/test_pipeline.py` | TSV capability cells |
| FILE-W4-09 | `tests/unit/test_batch_summary.py` | if asserts TSV shape |
| FILE-W4-10 | `tests/unit/test_tui_type.py` | append_run kwargs + UI assert |
| FILE-W4-11 | `tests/unit/test_tui_select_random.py` | same |
| FILE-W4-12 | `tests/verify/verify_tui_type_classify.py` | capability UI + TSV |
| FILE-W4-13 | `tests/verify/verify_tui_select_random.py` | capability present |
| FILE-W4-14 | `tests/verify/verify_batch_benchmark_tsv.py` | header/columns |
| FILE-W4-15 | `tests/verify/verify_tui_batch_summary.py` | optional TSV column smoke |
| FILE-W4-16 | `docs/specification/as-built/implementation-status.md` | TSV/TUI capability Done |
| FILE-W4-17 | `docs/specification/product/03-data-contracts.md` | §5b live; note old TSV |
| FILE-W4-18 | `docs/specification/product/INIT-INTENTIFIER-003.md` | W4 Done / revision |
| FILE-W4-19 | `tests/README.md` | feature map W4 |
| FILE-W4-20 | `README.md` | recreate `results/runs.tsv` after upgrade |

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U1 | unit | `pytest tests/unit/test_logging_tsv.py tests/unit/test_pipeline.py -v` | TSV schema + pipeline write |
| TEST-W4-U2 | unit | `pytest tests/unit/test_tui_type.py tests/unit/test_tui_select_random.py -v` | Pilot capability display |
| TEST-W4-U3 | unit | `make test` | all callers migrated |
| TEST-W4-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_tui_type_classify` | SKIP or PASS capability |
| TEST-W4-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_tui_type_classify && VERIFY_HF=0 poetry run python -m tests.verify.verify_tui_select_random && VERIFY_HF=0 poetry run python -m tests.verify.verify_batch_benchmark_tsv` | W4 gate |

**Overlap:** Units own column math/formatting and mocked UI; verifies only assert capability **present** / TSV header contains `predicted_capability` — no cosine quality.

**PR checklist:** Initiative `INIT-INTENTIFIER-003`; Spec path `docs/specification/product/INIT-INTENTIFIER-003.md`; Verify gate command above.

---

### Phase W5 — Close (PENDING)

Live full-bank S6 optional; gold capability derivation; `verify_all` scrub; as-built INIT-003 Done; `/ground-spec`.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W3 | Hierarchical `Prediction` (`69ac034`) | W4 |
| DEP-W4 | TSV + TUI capability fields | W5 close / S4–S5 |
| DEP-merge | Prefer W0–W3 on `main` before W4 merge | clean history (stack OK) |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Old `runs.tsv` header + new row width | README delete/recreate (TASK-W4-07) |
| RISK-02 | Missed `append_run` caller | Call-site table + `make test` |
| RISK-03 | Hardcoded column indices in tests | Rewrite asserts to name columns / `TSV_COLUMNS.index` |
| RISK-04 | Scope creep into batch summary UI / classify | Explicit out-of-W4 list |

---

## 5. Out of scope (W4)

- Classify / centroid / artifact schema changes
- Batch screen per-probe capability widgets
- Per-capability accuracy in summary TSV (W5 nice-to-have)
- Soft re-rank / ML heads
- Live full-bank S6 paraphrase (W5)
- Automatic `runs.tsv` header migration/refuse
- Typer CLI / `AGENTS.md` initiative blocks

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W5
work:
  - id: W0
    status: done
    tip: e45d46d
  - id: W1
    status: done
    tip: e736f1b
  - id: W2
    status: done
    tip: 940d311
  - id: W3
    status: done
    tip: 69ac034
    title: "[W3] Hierarchical classify + Prediction"
    branch: feature/INIT-INTENTIFIER-003-w3-hierarchical-classify
  - id: W4
    status: done
    title: "[W4] TSV + TUI capability display"
    branch: feature/INIT-INTENTIFIER-003-w4-tsv-tui-capability
    verify: "make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_tui_type_classify && VERIFY_HF=0 poetry run python -m tests.verify.verify_tui_select_random && VERIFY_HF=0 poetry run python -m tests.verify.verify_batch_benchmark_tsv"
  - id: W5
    status: pending
    title: "[W5] Verify scrub + ground-spec Done"
```

---

## 7. Plan check summary (P1–P10)

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | REQ-W4-01…06 (+ Done priors, W5 stub) |
| P2 | PASS | TASK-W4-01…08 |
| P3 | PASS | FILE-W4-01…20 |
| P4 | PASS | Done when set |
| P5 | PASS | logging/TUI units + named verifies + gate |
| P6 | PASS | No classify / S6 / batch-UI creep |
| P7 | PASS | Feasibility SF1–SF3 locked as defaults |
| P8 | PASS | DEP-W3 → W4 → W5 |
| P9 | PASS | as-built / contracts / README / feature map |
| P10 | PASS | Fresh agent can execute Phase W4 |

**Next action:** `/pre-implement W5` then close initiative on `feature/INIT-INTENTIFIER-003-w5-…`.
