---
goal: INIT-INTENTIFIER-003 — W5 close / ground-spec Done
initiative: INIT-INTENTIFIER-003
status: Done
date_created: 2026-07-23
updated: 2026-07-23
active_wave: closed
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** W1–W4 **Done** (v2 bank, dual centroids, hierarchical classify, TSV/TUI capability). **W5** closes the initiative: S6 evidence, light gold→capability helper, `verify_all` scrub, as-built **Done**, `/ground-spec`. Soft re-rank / ML heads / abstain runtime remain **out of INIT**.

**Active slice:** **W5** — close-out (docs + thin helper + gate).

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `e45d46d` | Done — Spec/ADR Accepted |
| W1 | `e736f1b` | Done — IntentBank v2 |
| W2 | `940d311` | Done — dual centroids schema 2 |
| W3 | `69ac034` | Done — hierarchical classify + Prediction |
| W4 | `f647e6e` | Done — TSV + TUI capability |

### W5 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| S6 | **(A)** Document existing evidence: `test_hierarchy_cascade_differs_from_flat` + `data/intents.yaml` `open_drive_settings` examples. **No** new live full-bank HF paraphrase verify |
| Gold capability | Thin helper wrapping `IntentBank.capability_of(gold_intent)` + unit; **no** per-capability `summary_*.tsv` rows |
| Polish | **Docs-only** — Status/Done flips, weak-margin / cascade note in contracts or as-built; **no** abstain-threshold runtime |
| Soft re-rank / ML heads | Stay Deferred past INIT-003 |
| Classify / TSV schema | **No changes** |
| Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-* … REQ-W4-* | — | Spec through TSV/TUI capability | — | **Done** |
| REQ-W5-01 | S6 / SF1 A | Document S6 gold fixture (cascade unit + bank examples); clear Deferred live-S6 | SF1 A | W5 |
| REQ-W5-02 | W5 row / SF2 | `expected_capability(bank, gold_intent)` helper + unit | SF2 | W5 |
| REQ-W5-03 | S7 | `verify_all` scrub green under `VERIFY_HF=0` | V1 | W5 |
| REQ-W5-04 | S7 / SF3 | As-built hierarchy **Done**; INIT Status **Done**; feature map / AGENTS | SF3 | W5 |
| REQ-W5-05 | W5 | Optional weak-margin / hard-hierarchy limit note (docs) | polish | W5 |
| REQ-W5-06 | W5 | `/ground-spec` checklist — Spec ↔ as-built ↔ tests aligned | — | W5 |

---

## 2. Implementation phases

### Phase W0–W4 — **DONE**

Not re-executed. W4 tip `f647e6e` provides capability in Prediction, TSV, and Type/Select/Random UI.

---

### Phase W5 — Close initiative (ACTIVE)

**GOAL-W5:** Mark INIT-003 Done with S6 documented, gold→capability helper, green `verify_all`, ground-spec alignment.

**Branch:** `feature/INIT-INTENTIFIER-003-w5-close` (from W4 tip `f647e6e`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Add `expected_capability(bank: IntentBank, gold_intent: str) -> str` (or module-level helper) using `capability_of`; raise/clear error on unknown gold | Unit green | w5 |
| TASK-W5-02 | Unit: known gold intent → capability; unknown → error/empty per chosen API | `pytest tests/unit/…` | w5 |
| TASK-W5-03 | Docs S6: as-built + INIT Success S6 note pointing at cascade test + `open_drive_settings` examples; remove/rewrite Deferred “live full-bank S6” | Rows accurate | w5 |
| TASK-W5-04 | Close-out docs: INIT Status **Done**; hierarchy capability **Done**; `tests/README.md` INIT-003 Done; `AGENTS.md` Active INIT note (**Done** or next); contracts optional weak-margin sentence | Grep Planned→Done | w5 |
| TASK-W5-05 | Ground-spec pass: S1–S7 checklist vs as-built + feature map (record in INIT revision or plan) | Checklist complete | w5 |
| TASK-W5-06 | Gate | Commands below green | w5 |

#### Helper sketch (TASK-W5-01)

Prefer place next to gold/batch usage — e.g. `intentifier.batch.expected_capability` or `intentifier.data.intents` method already as `capability_of`:

```text
# Minimal: document + unit existing IntentBank.capability_of
# Or thin alias:
def expected_capability(bank: IntentBank, gold_intent: str) -> str:
    return bank.capability_of(gold_intent)
```

If `capability_of` already raises on missing id, unit that behavior — **do not** change summary TSV schema.

#### S6 documentation pointer (TASK-W5-03)

| Evidence | Path |
|----------|------|
| Cascade unit | `tests/unit/test_classify.py::test_hierarchy_cascade_differs_from_flat` |
| Bank examples | `data/intents.yaml` → `vehicle_settings.open_drive_settings` (“Take me to the page where I can refine drive settings”) |
| As-built note | S6 Satisfied by documented FakeEmbedder gold fixture (W3); live MiniLM paraphrase not required for INIT-003 |

#### Ground-spec checklist (TASK-W5-05)

| ID | Criterion | Evidence to confirm |
|----|-----------|---------------------|
| S1 | v2 bank ≥ taxonomy | `data/intents.yaml`; `verify_data_load_counts` |
| S2 | Dual centroids + schema refuse | W2 artifacts; classify refuse |
| S3 | Prediction capability + intent | W3 `classify.py` |
| S4 | TUI shows both | W4 Type/Select/Random |
| S5 | `runs.tsv` capability cols | W4 `logging_tsv.py` |
| S6 | Settings paraphrase spirit | TASK-W5-03 pointers |
| S7 | Gate + as-built Done | TASK-W5-04/06 |

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/batch.py` **or** `data/intents.py` | thin helper / export if needed |
| FILE-W5-02 | `tests/unit/test_batch_summary.py` **or** `test_intents.py` | capability_of / expected_capability unit |
| FILE-W5-03 | `docs/specification/as-built/implementation-status.md` | hierarchy Done; Deferred S6 resolved |
| FILE-W5-04 | `docs/specification/product/INIT-INTENTIFIER-003.md` | Status Done; W5 Done; S6 note; revision |
| FILE-W5-05 | `tests/README.md` | INIT-003 **Done** |
| FILE-W5-06 | `AGENTS.md` | Active INIT → Done (or point next); no initiative block bloat |
| FILE-W5-07 | `docs/specification/product/03-data-contracts.md` | optional weak-margin / hard-hierarchy limit note |
| FILE-W5-08 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-003.md` | WorkManifest W5 done |
| FILE-W5-09 | `docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md` | already W5-scoped (carry if uncommitted) |

**Out of W5:** live full-bank HF S6; per-capability summary rows; abstain thresholds; soft re-rank; classify/TSV schema edits; new verify scripts unless gate fails.

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U1 | unit | `pytest tests/unit/test_intents.py tests/unit/test_batch_summary.py -v` (or new module) | gold→capability |
| TEST-W5-U2 | unit | `make test` | no regressions |
| TEST-W5-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | all SKIP/PASS |
| TEST-W5-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | S7 |

**Overlap:** No new MiniLM quality asserts; S6 evidence is documented unit + bank, not a duplicate live cosine prove.

**PR checklist:** Initiative `INIT-INTENTIFIER-003`; Spec path `docs/specification/product/INIT-INTENTIFIER-003.md`; Verify gate command above.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W4 | TSV + TUI capability (`f647e6e`) | W5 close |
| DEP-W3-S6 | Cascade unit already landed | S6 docs (A) |
| DEP-merge | Prefer W0–W4 on `main` before/with W5 | clean history (stack OK) |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | PM later wants live MiniLM S6 | Document A; defer B to follow-up INIT |
| RISK-02 | Helper churn vs existing `capability_of` | Prefer unit existing API; alias only if clearer |
| RISK-03 | Docs drift (Planned left behind) | TASK-W5-04 grep checklist |
| RISK-04 | Scope creep into summary schema / abstain | Explicit out-of-W5 |

---

## 5. Out of scope (W5)

- Live full-bank “refine drive settings” HF verify
- Per-capability rows in `summary_*.tsv`
- Abstain / confidence-threshold runtime
- Soft capability re-rank / ML classifier heads
- Artifact or `runs.tsv` schema changes
- Typer CLI / initiative blocks in `AGENTS.md` beyond Active INIT line

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: closed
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
  - id: W4
    status: done
    tip: f647e6e
    title: "[W4] TSV + TUI capability display"
    branch: feature/INIT-INTENTIFIER-003-w4-tsv-tui-capability
  - id: W5
    status: done
    title: "[W5] Verify scrub + ground-spec Done"
    branch: feature/INIT-INTENTIFIER-003-w5-close
    verify: "make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all"
```

---

## 7. Plan check summary (P1–P10)

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | REQ-W5-01…06 (+ Done priors) |
| P2 | PASS | TASK-W5-01…06 |
| P3 | PASS | FILE-W5-01…09 |
| P4 | PASS | Done when set |
| P5 | PASS | unit helper + `verify_all` gate |
| P6 | PASS | No live S6 / summary schema / abstain creep |
| P7 | PASS | Feasibility SF1–SF3 locked as A / helper / docs-only |
| P8 | PASS | DEP-W4 → W5 |
| P9 | PASS | as-built / INIT / tests README / AGENTS |
| P10 | PASS | Fresh agent can execute Phase W5 |

**Initiative closed** on `feature/INIT-INTENTIFIER-003-w5-close` after gate green.
