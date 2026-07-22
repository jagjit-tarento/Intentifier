---
goal: INIT-INTENTIFIER-003 — W1 IntentBank v2 + promote corpus
initiative: INIT-INTENTIFIER-003
status: Planned
date_created: 2026-07-22
updated: 2026-07-22
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
draft_corpus: docs/specification/product/drafts/intents-v2-capabilities.yaml
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** On-disk schema **v2** (`capabilities → intents`). Hard hierarchy classify lands W2–W3. **W1** = loader + promote only.

**Active slice:** W1 **landing** — IntentBank v2 + promote.

**W0:** Done (`e45d46d`).

### W1 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Merge policy | **W1 alone OK on `main`** — flat classify remains until W2/W3 |
| TASK-W1-04 | **(A)** Preserve flat `bank.intents` index so `compute_centroids` / precompute / classify keep working |
| On-disk | `version: 2` only — **reject v1** (no dual-read) |
| In-memory | `IntentBank.capabilities` + flat `intents: dict[str, Intent]` with `Intent.capability_id` |
| Verify counts | Load succeeds; print counts — **no** hard-assert 63/17 in verify (units own validation) |
| Settings stubs | Convert to minimal v2 if touched; otherwise leave if never `IntentBank.load`’d — prefer convert when editing those tests |
| Draft promote | Copy to `data/intents.yaml`; **strip** “DRAFT — not loaded” banner; keep schema content |
| Legacy converter | **Defer** updating `convert_intent_definitions.py` (Gap G2) |

---

## Locked decisions (initiative-wide)

| Topic | Decision |
|-------|----------|
| Schema | `version: 2` nested capabilities |
| Hierarchy classify | W2–W3 (not W1) |
| Capability prototype | Mean of all child examples (W2) |
| Artifact map key | `intent_capability_ids` |
| Draft canon | `product/drafts/intents-v2-capabilities.yaml` |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref | Wave |
|----|---------------|---------|-----------------|------|
| REQ-W0-* | INIT W0 | Spec/ADR Accepted | — | **Done** |
| REQ-W1-01 | Contracts §1a / INIT W1 | `IntentBank` loads v2; validates caps/intents; **reject v1** | SF2 | W1 |
| REQ-W1-02 | INIT S1 | Promote draft → `data/intents.yaml` (17 caps / all listed intents) | — | W1 |
| REQ-W1-03 | INIT W1 | Mini fixture + unit tests v2 | SF3 | W1 |
| REQ-W1-04 | Plan / SF1 | Flat `intents` index preserved; centroid/precompute/classify still callable | SF1 A | W1 |
| REQ-W1-05 | Contracts lead-in | Docs say runtime loads **v2 only** | SF4 | W1 |
| REQ-W1-06 | As-built / tests README | v2 bank load row; hierarchy still Planned (not Done) | G3 | W1 |
| REQ-W1-07 | V3 | README/PR note: re-precompute after promote (hash change) | V3 | W1 |
| REQ-W2-01 | Contracts §4b | Dual centroids + map | — | W2 |
| REQ-W3-01 | ADR-004 / S3 | Two-stage classify | — | W3 |
| REQ-W3-02 | S6 | Settings probe fixture | — | W3 |
| REQ-W4-01 | S4–S5 | TSV + TUI capability | — | W4 |
| REQ-W5-01 | S7 | Close initiative | — | W5 |

---

## 2. Implementation phases

### Phase W0 — Spec acceptance — **DONE**

See git `e45d46d`. Not re-executed.

---

### Phase W1 — IntentBank v2 + promote (ACTIVE)

**GOAL-W1:** On-disk and loader are v2; S1 satisfied for bank shape; flat classify still works via preserved `bank.intents`; units + `verify_data_load_counts` green; docs/as-built note re-precompute.

**Branch:** `feature/INIT-INTENTIFIER-003-w1-intent-bank-v2` (from updated `main` after W0 merge, or from W0 tip if W0 not yet on `main`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Rewrite `Intent` / `IntentBank` for v2: parse `capabilities`, build flat `intents`, set `capability_id`, reject v1 + invalid graphs | Unit matrix below green | w1 branch |
| TASK-W1-02 | Promote draft → `data/intents.yaml` (strip draft-only banner) | `version: 2`; `IntentBank.load` succeeds; ≥17 capabilities | same |
| TASK-W1-03 | Rewrite `tests/fixtures/intents_mini.yaml` to v2 with at least `distance`, `music_play`, `locale_time` under correct caps (`navigation`/`places`? — **distance→navigation**, music→`media`, time→`time`) | Mini loads; existing mini-based verifies still find those intent ids | same |
| TASK-W1-04 | Keep `compute_centroids(bank, …)` working without API break (flat `.intents`) | `test_centroid.py` + classify units PASS without centroid rewrite (or minimal touch) | same |
| TASK-W1-05 | Expand `test_intents.py` validation cases | All cases in Tests (W1) PASS | same |
| TASK-W1-06 | Update contracts lead-in to **v2 only** runtime | `03-data-contracts.md` L3 no longer says v1-only until W1 | same |
| TASK-W1-07 | As-built: add/adjust “v2 intent bank load” verification; hierarchy capability stays **Planned**; note interim flat classify | Rows accurate | same |
| TASK-W1-08 | `tests/README.md` feature map: v2 bank load unit + verify_data_load_counts | Map lists W1 | same |
| TASK-W1-09 | Short README or as-built note: **re-run precompute** after pull (intents_hash) | Documented | same |
| TASK-W1-10 | Gate | `make check && make test`; `poetry run python -m tests.verify.verify_data_load_counts` | same |

#### Target in-memory shape (normative for TASK-W1-01)

```text
Intent(intent_id, capability_id, description, examples)
IntentBank(
  version=2,
  capabilities: dict[str, Capability],  # id, description, intent_ids
  intents: dict[str, Intent],             # flat, globally unique
  source_path,
)
# helpers: capability_of(intent_id) -> str
```

#### Mini fixture sketch (TASK-W1-03)

```yaml
version: 2
capabilities:
  navigation:
    description: "…"
    intents:
      distance:
        description: "…"
        examples: ["How far is Mysore from here?", "…"]
  media:
    description: "…"
    intents:
      music_play: { … }
  time:
    description: "…"
    intents:
      locale_time: { … }
```

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `src/intentifier/data/intents.py` | rewrite load/validate + dataclasses |
| FILE-W1-02 | `src/intentifier/data/__init__.py` | export any new types if needed |
| FILE-W1-03 | `data/intents.yaml` | replace with promoted v2 |
| FILE-W1-04 | `tests/fixtures/intents_mini.yaml` | rewrite v2 |
| FILE-W1-05 | `tests/unit/test_intents.py` | rewrite for v2 matrix |
| FILE-W1-06 | `docs/specification/product/03-data-contracts.md` | edit lead-in (SF4) |
| FILE-W1-07 | `docs/specification/as-built/implementation-status.md` | v2 load row; Planned hierarchy |
| FILE-W1-08 | `tests/README.md` | feature map row |
| FILE-W1-09 | `README.md` (root) | one-line re-precompute if intents section exists; else as-built only |
| FILE-W1-10 | `src/intentifier/centroid.py` | **prefer no change** |
| FILE-W1-11 | Settings stubs in `tests/unit/test_tui_*.py` etc. | optional v2 stub if edited; not required if unused by IntentBank |

**Out of W1 files:** `classify.py` hierarchy, `artifacts.py` dual centroids, TUI capability widgets, `convert_intent_definitions.py`.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `pytest tests/unit/test_intents.py -v` | v2 happy path; reject v1; empty capabilities; dup intent across caps; bad capability/intent id; missing descriptions; duplicate examples warn |
| TEST-W1-U2 | unit | `make test` | centroid/classify/TUI still green with flat intents |
| TEST-W1-V | verify | `poetry run python -m tests.verify.verify_data_load_counts` | committed bank loads; prints intents/sentences counts |
| TEST-W1-G | gate | `make check && make test` | full unit gate |

**Optional unit:** load promoted `data/intents.yaml` from repo root in one test (or tmp copy) asserting `len(bank.intents) >= 63` and `len(bank.capabilities) == 17` — prefer fixture path to avoid cwd fragility; can load via Path relative to repo.

**Overlap:** Do not put full validation matrix in `verify_data_load_counts`.

**PR checklist:** Initiative `INIT-INTENTIFIER-003`; Spec `docs/specification/product/INIT-INTENTIFIER-003.md`; Verify `make check && make test && poetry run python -m tests.verify.verify_data_load_counts`.

---

### Phase W2 — Dual centroid precompute (PENDING)

**GOAL-W2:** schema_version 2 artifacts with capability + intent centroids + `intent_capability_ids`.

| Task | Done when |
|------|-----------|
| TASK-W2-01…03 | See prior plan; npz/meta match contracts §4b; FakeEmbedder units; HF verify SKIP/PASS |

Depends on **W1** bank shape (`capability_id` on each intent).

---

### Phase W3 — Hierarchical classify (PENDING)

Two-stage `classify`; `Prediction` gains capability fields; S6 settings fixture.

---

### Phase W4 — TSV + TUI (PENDING)

`predicted_capability` in TSV; TUI shows capability + intent.

---

### Phase W5 — Close (PENDING)

as-built Done; `verify_all`; ground-spec.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0 Spec Accepted | W1 |
| DEP-02 | INIT-002 on `main` | W1 merge |
| DEP-03 | W0 on `main` (or W1 branched from W0 tip then rebase) | clean W1 PR |
| DEP-04 | W1 bank + `capability_id` | W2 |
| DEP-05 | W2 artifacts | W3 |
| DEP-06 | W3 Prediction | W4 |
| DEP-07 | W1–W4 | W5 |

**Wave order:** W0 ✓ → **W1** → W2 → W3 → W4 → W5.

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Promote without loader → load FAIL | Same commit: FILE-W1-01 + FILE-W1-03 |
| RISK-02 | Flat classify after W1 confuses “hierarchy Done” | As-built stays Planned; PR notes interim |
| RISK-03 | Artifact hash mismatch after promote | TASK-W1-09 re-precompute note; existing ClassifyError |
| RISK-04 | Mini fixture drops intent ids used by gold/verifies | Keep distance / music_play / locale_time |
| RISK-05 | Accidentally implement two-stage classify in W1 | Out of scope — reject in review |

---

## 5. Out of scope (W1)

- Capability/intent dual centroid precompute (W2)
- Two-stage classify / Prediction.capability_* (W3)
- TSV/TUI capability columns (W4)
- Soft re-rank, ML heads, abstain thresholds
- Updating `scripts/convert_intent_definitions.py` to v2
- Hard-assert exact 63/17 in live verify

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W1
work:
  - id: W0
    status: done
    title: "[W0] Accept Spec + ADR-004"
    branch: feature/INIT-INTENTIFIER-003-w0-capability-spec
    tip: e45d46d
  - id: W1
    status: done
    title: "[W1] IntentBank v2 + promote intents.yaml"
    branch: feature/INIT-INTENTIFIER-003-w1-intent-bank-v2
    verify: "make check && make test && poetry run python -m tests.verify.verify_data_load_counts"
  - id: W2
    status: pending
    title: "[W2] Dual centroid precompute"
  - id: W3
    status: pending
    title: "[W3] Hierarchical classify + Prediction"
  - id: W4
    status: pending
    title: "[W4] TSV + TUI capability display"
  - id: W5
    status: pending
    title: "[W5] Verify scrub + ground-spec Done"
```

---

## 7. Plan check summary (P1–P10)

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | W0–W5 REQs present |
| P2 | PASS | W1 REQs → TASK-W1-01…10 |
| P3 | PASS | FILE-W1-* listed |
| P4 | PASS | Done when on each TASK |
| P5 | PASS | test_intents + make test + verify_data_load_counts |
| P6 | PASS | No hierarchy classify in W1 |
| P7 | PASS | SF1–SF4 addressed via locked decisions + tasks |
| P8 | PASS | DEP + wave order |
| P9 | PASS | as-built + tests/README + contracts in FILE list |
| P10 | PASS | Fresh agent can execute Phase W1 alone |

**Next action:** Commit/push W1; merge W0 then W1 to `main` (or stack). Then `/pre-implement W2` for dual centroids. Re-precompute after pull.
