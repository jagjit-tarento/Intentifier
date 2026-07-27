---
goal: INIT-INTENTIFIER-006 — Arg schemas + extract + missing-required (W0 Accepted; W1 next)
initiative: INIT-INTENTIFIER-006
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-006.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-006.md
adr: docs/specification/adr/ADR-005-constrained-arg-extract.md
---

# Implementation plan — INIT-INTENTIFIER-006

**Product lock:** W0 **Done** (Spec Accepted, contracts §7, ADR-005, draft SSOT, router docs). Runtime **W1–W5 Planned** — loaders → extract/gold → pipeline/TSV → TUI → ground-spec. Cara execute / LLM slots / full-bank schemas **out of INIT**.

**Active slice:** **W1** — schema promote + loaders + `ArgsResult` types.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | (this PR) | **Done** — Spec Accepted |
| W1 | — | **Next** — schema load |
| W2 | — | Planned — extract + gold |
| W3 | — | Planned — pipeline + TSV |
| W4 | — | Planned — TUI display |
| W5 | — | Planned — close / ground-spec |

### Initiative locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Slice | `navigate_direct`, `distance`, `set_reminder` only |
| Engine | Rules/patterns; **no** LLM |
| Gold bar | **All** fixture rows (S2) |
| Gold mode | Extract-oracle — given `intent_id` |
| XOR | neither/both → `missing_required` = `time` + `delay` |
| Cara execute | **Out of scope** |
| `unused_spans` | May be empty; not required for S-criteria |
| Module home | `intentifier/args/` (`schema.py`, `extract.py`, `types.py` or equivalent) |
| Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-01 | Spec | INIT Accepted; contracts §7; ADR-005; drafts; router Planned | — | **Done** |
| REQ-W1-01 | S1 | Promote `data/arg_schemas.yaml`; load + validate 3 intents | SF1 | W1 |
| REQ-W1-02 | S1 | `ArgsResult` dataclass + `cara_action` on schema | — | W1 |
| REQ-W1-03 | S1 | Units: load happy path; reject bad version / missing cara_action / bad XOR | — | W1 |
| REQ-W2-01 | S2 | `extract_args(text, intent_id, schema) -> ArgsResult` | G1 | W2 |
| REQ-W2-02 | S2 | Promote `tests/fixtures/args_gold.tsv`; all rows pass | SF1/SF2 | W2 |
| REQ-W2-03 | S2 | Per-intent rule extractors + XOR / omit behavior | SF2 | W2 |
| REQ-W3-01 | S3 | `classify_and_extract` (or pipeline) = classify then extract | — | W3 |
| REQ-W3-02 | S4 | `runs.tsv` columns `args_json`, `missing_required` | — | W3 |
| REQ-W3-03 | S3 | Units: FakeEmbedder / inject; no cosine re-assert | G4 | W3 |
| REQ-W4-01 | S5 | Type / Select / Random show args + missing | — | W4 |
| REQ-W4-02 | S5 | Pilot + mocked extract | — | W4 |
| REQ-W5-01 | S6 | INIT Done; as-built Done; S1–S6 Met; AGENTS → none | — | W5 |
| REQ-W5-02 | S6 | Gate green; `/ground-spec` | V1 | W5 |

---

## 2. Implementation phases

### Phase W0 — Spec Accept (**DONE**)

Docs-only. Deliverables: INIT-006, contracts §7/§5d, ADR-005, drafts, as-built Planned, AGENTS/README/profile/tests README.

---

### Phase W1 — Schema loaders + ArgsResult (**ACTIVE**)

**GOAL-W1:** Promote schema SSOT; load/validate; expose `ArgsResult` + cara map; units green. **No** extract rules yet.

**Branch:** `feature/INIT-INTENTIFIER-006-w1-arg-schema` (from W0 tip after merge).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Cut branch from W0 tip | branch exists | w1 |
| TASK-W1-02 | Copy draft → `data/arg_schemas.yaml` | file present | w1 |
| TASK-W1-03 | Implement schema load + validation (`version==1`, 3 slice intents, cara_action, args, constraints) | loader API | w1 |
| TASK-W1-04 | Add `ArgsResult` frozen dataclass | importable | w1 |
| TASK-W1-05 | Units: happy load; reject bad schema cases | `make test` | w1 |
| TASK-W1-06 | As-built W1 row → Done (schema load); INIT W1 Done; feature map | docs | w1 |
| TASK-W1-07 | Gate | commands below | w1 |

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `data/arg_schemas.yaml` | add — promote from draft |
| FILE-W1-02 | `src/intentifier/args/__init__.py` | add |
| FILE-W1-03 | `src/intentifier/args/types.py` | add — `ArgsResult` |
| FILE-W1-04 | `src/intentifier/args/schema.py` | add — load/validate |
| FILE-W1-05 | `tests/unit/test_arg_schema.py` | add |
| FILE-W1-06 | `docs/specification/product/INIT-INTENTIFIER-006.md` | edit — W1 Done |
| FILE-W1-07 | `docs/specification/as-built/implementation-status.md` | edit — schema load Done |
| FILE-W1-08 | `tests/README.md` | edit — schema load unit |

**Out of W1:** `extract_args` rules; TSV columns; TUI; Cara calls.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U | unit | `poetry run pytest tests/unit/test_arg_schema.py` | S1 load/validate |
| TEST-W1-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W1-07 |

---

### Phase W2 — Rule extract + gold (**PLANNED**)

**GOAL-W2:** `extract_args` for three intents; promote gold; **all** rows pass.

**Branch:** `feature/INIT-INTENTIFIER-006-w2-extract-gold`

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Promote `tests/fixtures/args_gold.tsv` | fixture present | w2 |
| TASK-W2-02 | Implement `extract_args` + per-intent rule modules | API returns `ArgsResult` | w2 |
| TASK-W2-03 | Omit `origin` on `navigate_direct`; XOR on `set_reminder` | units + gold | w2 |
| TASK-W2-04 | Parametrized gold suite — all rows | green | w2 |
| TASK-W2-05 | Docs: as-built extract Done; INIT W2; feature map | docs | w2 |
| TASK-W2-06 | Gate | green | w2 |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `tests/fixtures/args_gold.tsv` | add — promote |
| FILE-W2-02 | `src/intentifier/args/extract.py` | add — `extract_args` |
| FILE-W2-03 | `src/intentifier/args/rules_navigate.py` (or single module) | add |
| FILE-W2-04 | `src/intentifier/args/rules_distance.py` | add |
| FILE-W2-05 | `src/intentifier/args/rules_reminder.py` | add |
| FILE-W2-06 | `tests/unit/test_extract_args.py` | add — gold parametrize |
| FILE-W2-07 | INIT / as-built / tests README | edit |

**Out of W2:** pipeline/TSV wiring; TUI; classify accuracy tests.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U | unit | `poetry run pytest tests/unit/test_extract_args.py` | S2 all gold |
| TEST-W2-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | regression |

---

### Phase W3 — Pipeline + TSV (**PLANNED**)

**GOAL-W3:** Orchestrate classify → extract; log `args_json` + `missing_required`.

**Branch:** `feature/INIT-INTENTIFIER-006-w3-pipeline-tsv`

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | `classify_and_extract` (or extend `classify_and_log`) | returns Prediction + ArgsResult | w3 |
| TASK-W3-02 | `append_run` / header: `args_json`, `missing_required` after `total_ms` | TSV units | w3 |
| TASK-W3-03 | Batch path logs new cols when extract wired | unit or shared append | w3 |
| TASK-W3-04 | Docs contracts §5d → live; as-built W3 Done | docs | w3 |
| TASK-W3-05 | Gate | green | w3 |

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/pipeline.py` | edit |
| FILE-W3-02 | `src/intentifier/logging_tsv.py` (or equivalent) | edit |
| FILE-W3-03 | `tests/unit/test_pipeline.py` / `test_logging_tsv.py` | edit |
| FILE-W3-04 | contracts / INIT / as-built / tests README | edit |

**Out of W3:** TUI result pane UI (W4); Cara execute.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U | unit | pipeline + TSV tests | S3/S4 |
| TEST-W3-G | gate | full gate | regression |

---

### Phase W4 — TUI display (**PLANNED**)

**GOAL-W4:** Type / Select / Random show filled args + missing required.

**Branch:** `feature/INIT-INTENTIFIER-006-w4-tui-args`

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Wire screens to classify_and_extract / session | screens call extract | w4 |
| TASK-W4-02 | Result pane labels for args + missing | visible | w4 |
| TASK-W4-03 | Pilot tests mocked extract | green | w4 |
| TASK-W4-04 | Docs as-built TUI Done; optional live Type assert | docs | w4 |
| TASK-W4-05 | Gate | green | w4 |

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/tui/screens/type.py` | edit |
| FILE-W4-02 | `src/intentifier/tui/screens/select.py` | edit |
| FILE-W4-03 | `src/intentifier/tui/screens/random.py` | edit |
| FILE-W4-04 | `tests/unit/test_tui_type.py` / select_random | edit |
| FILE-W4-05 | INIT / as-built / tests README | edit |

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U | unit | Pilot TUI tests | S5 |
| TEST-W4-G | gate | full gate | regression |

---

### Phase W5 — Close-out / ground-spec (**PLANNED** stub — expand at W5 `/pre-implement`)

**GOAL-W5:** S1–S6 Met; INIT Status **Done**; as-built Done; AGENTS Active → none; Deferred rows confirm Cara/LLM/ask-merge stay out.

**Branch:** `feature/INIT-INTENTIFIER-006-w5-close`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W5-01 | INIT Status Done; S1–S6 Met table; Ground-spec note | docs |
| TASK-W5-02 | As-built all INIT-006 rows Done | docs |
| TASK-W5-03 | Flip AGENTS / spec README / profile | pointer only |
| TASK-W5-04 | Gate | green |
| TASK-W5-05 | WorkManifest W5 Done; `active_wave` none | plan |

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-006
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W1
waves:
  - id: W0
    title: "[W0] Spec Accept — arg schemas + extract INIT"
    branch: feature/INIT-INTENTIFIER-006-w0-spec
    status: done
  - id: W1
    title: "[W1] Arg schema loaders + ArgsResult"
    branch: feature/INIT-INTENTIFIER-006-w1-arg-schema
    status: next
    depends_on: [W0]
  - id: W2
    title: "[W2] Rule extract + gold suite"
    branch: feature/INIT-INTENTIFIER-006-w2-extract-gold
    status: planned
    depends_on: [W1]
  - id: W3
    title: "[W3] classify_and_extract + runs.tsv args"
    branch: feature/INIT-INTENTIFIER-006-w3-pipeline-tsv
    status: planned
    depends_on: [W2]
  - id: W4
    title: "[W4] TUI args + missing display"
    branch: feature/INIT-INTENTIFIER-006-w4-tui-args
    status: planned
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-006-w5-close
    status: planned
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| Spec Accepted | PASS | INIT 0.1 W0 |
| Feasibility | PASS | Buildable; 0 Critical |
| W1 TASK/FILE/TEST | PASS | ready for `/pre-implement` |
| W2–W5 | OUTLINED | expand TASK detail at wave start if needed |
| Cara execute | EXCLUDED | Deferred |
