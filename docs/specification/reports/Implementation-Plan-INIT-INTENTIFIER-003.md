---
goal: INIT-INTENTIFIER-003 — W2 dual centroid precompute (schema_version 2)
initiative: INIT-INTENTIFIER-003
status: Planned
date_created: 2026-07-22
updated: 2026-07-22
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** On-disk intent bank v2 (W1 Done). **W2** writes **dual centroids** (capability + intent) into artifacts `schema_version: 2`. Two-stage **classify** remains **W3**.

**Active slice:** **W2** — precompute + artifact I/O.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `e45d46d` | Done — Spec/ADR Accepted |
| W1 | `e736f1b` | Done — IntentBank v2 + promoted corpus |

### W2 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Packaging | **Single** `artifacts/intent_centroids.npz` with both levels |
| Capability prototype | **(A)** Weighted mean of intent centroids by `example_counts` (≡ example-union mean); then L2-normalize |
| Intent prototype | Unchanged ADR-002 / existing `compute_centroids` |
| Intent matrix key | Write **`centroids`** (compat) **and** **`intent_centroids`** (alias, same array) |
| Map key | `intent_capability_ids` parallel to `intent_ids` |
| Capability order | `bank.capability_ids` (YAML insertion order) |
| Classify in W2 | Still **flat** on intent centroids; `assert_artifacts_match` **refuses** `schema_version != 2` |
| Schema 1 artifacts | Unsupported after W2 — re-precompute required |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-* / REQ-W1-* | — | Spec + v2 bank | — | **Done** |
| REQ-W2-01 | Contracts §4b / ADR-004 | Compute + store capability centroids + counts | SF2 A | W2 |
| REQ-W2-02 | Contracts §4b | Store intent centroids + `intent_capability_ids` + capability_ids | SF1 | W2 |
| REQ-W2-03 | Contracts §4b | `meta.schema_version: 2`, `capability_count`, `intent_count`, `example_count` | — | W2 |
| REQ-W2-04 | S2 / SF3 | `load_artifacts` / `ArtifactBundle` expose both levels; `.centroids` remains intent matrix for classify | SF3 | W2 |
| REQ-W2-05 | S2 | `assert_artifacts_match` refuses schema ≠ 2 | Blocking Q3 default | W2 |
| REQ-W2-06 | INIT W2 | Precompute script writes schema 2; prints capability_count | — | W2 |
| REQ-W2-07 | Docs | As-built dual centroids Done; README re-precompute; contracts §4a historical | G2 | W2 |
| REQ-W3-01 | ADR-004 / S3 | Two-stage classify | — | W3 |
| REQ-W4-01 | S4–S5 | TSV + TUI capability | — | W4 |
| REQ-W5-01 | S7 | Close | — | W5 |

---

## 2. Implementation phases

### Phase W0 / W1 — **DONE**

Not re-executed. W1 provides `Intent.capability_id` and flat `bank.intents`.

---

### Phase W2 — Dual centroid precompute (ACTIVE)

**GOAL-W2:** Precompute emits schema_version 2 artifacts with capability + intent centroids and maps; flat classify still works against intent matrix; stale schema 1 refused.

**Branch:** `feature/INIT-INTENTIFIER-003-w2-dual-centroids` (from W1 tip / `main` after W0+W1 merge).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Add `compute_capability_centroids(intent_ids, intent_centroids, example_counts, intent_capability_ids, capability_ids)` → capability centroids + capability_example_counts (weighted mean + L2) | Unit FakeEmbedder: known vectors → expected capability mean | w2 |
| TASK-W2-02 | Keep/extend `compute_centroids(bank)` for intents; build `intent_capability_ids` from `bank.intents[id].capability_id` | Lists aligned length N | w2 |
| TASK-W2-03 | Rewrite `save_artifacts` / `load_artifacts` / `ArtifactBundle` for §4b keys; meta schema 2 | Roundtrip unit green; `bundle.centroids` == intent matrix | w2 |
| TASK-W2-04 | Update `scripts/precompute_intent_embeddings.py` to compute both levels and save | Script exit 0; prints capabilities=… intents=… | w2 |
| TASK-W2-05 | `assert_artifacts_match`: require `meta["schema_version"] == 2` | Unit: schema 1 → ClassifyError | w2 |
| TASK-W2-06 | Migrate **all** `save_artifacts` call sites to schema 2 kwargs | `rg save_artifacts` callers compile/pass | w2 |
| TASK-W2-07 | Update `verify_precompute_hf_fixture` schema 2 asserts | PASS or SKIP (`VERIFY_HF=0`) | w2 |
| TASK-W2-08 | Docs: as-built, README, contracts note §4b live / §4a historical | Rows accurate | w2 |
| TASK-W2-09 | Gate | Commands below green | w2 |

#### Normative npz keys (single file)

| Key | Shape | Notes |
|-----|-------|-------|
| `capability_ids` | `(C,)` | YAML order |
| `capability_centroids` | `(C, D)` float32 | L2-normalized |
| `capability_example_counts` | `(C,)` int32 | Sum of child intent example_counts |
| `intent_ids` | `(N,)` | |
| `centroids` | `(N, D)` | Intent matrix (**required** for classify compat) |
| `intent_centroids` | `(N, D)` | Duplicate of `centroids` |
| `example_counts` | `(N,)` | Per intent |
| `intent_capability_ids` | `(N,)` | Parallel to `intent_ids` |

#### Capability math (TASK-W2-01)

For capability \(c\) with child intents \(i \in c\):

\[
\bar{e}_c = \frac{\sum_i n_i \bar{e}_i}{\sum_i n_i}
\quad\text{then L2-normalize }\bar{e}_c
\]

where \(\bar{e}_i\) are **already** L2-normalized intent centroids and \(n_i\) = example_counts. (Document: equivalent to mean of raw example embeddings when intent means are arithmetic means of those examples.)

#### `ArtifactBundle` (target)

```text
capability_ids: list[str]
capability_centroids: np.ndarray  # (C, D)
capability_example_counts: np.ndarray
intent_ids: list[str]
centroids: np.ndarray             # intent (N, D) — classify uses this
intent_capability_ids: list[str]
example_counts: np.ndarray
meta: dict  # schema_version == 2
```

#### `save_artifacts` signature change

Accept capability arrays + `intent_capability_ids`; always write schema_version 2. Update every caller:

| Caller | Path |
|--------|------|
| Precompute | `scripts/precompute_intent_embeddings.py` |
| Units | `tests/unit/test_artifacts.py`, `test_classify.py`, `test_batch_summary.py` |
| Verify | `verify_precompute_hf_fixture.py`, `verify_classify_fixture_intent.py`, `verify_tui_type_classify.py`, `verify_tui_select_random.py`, `verify_tui_batch_summary.py`, `verify_batch_benchmark_tsv.py` |

Helper OK: `save_artifacts_from_bank(artifacts_dir, bank, embedder, …)` used by script + verifies to avoid duplication.

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/centroid.py` | add capability aggregation |
| FILE-W2-02 | `src/intentifier/artifacts.py` | schema 2 save/load/bundle |
| FILE-W2-03 | `src/intentifier/classify.py` | schema_version == 2 guard |
| FILE-W2-04 | `scripts/precompute_intent_embeddings.py` | dual write |
| FILE-W2-05 | `tests/unit/test_centroid.py` | capability weighted-mean cases |
| FILE-W2-06 | `tests/unit/test_artifacts.py` | schema 2 roundtrip + map alignment |
| FILE-W2-07 | `tests/unit/test_classify.py` | schema 1 refuse; save_artifacts kwargs |
| FILE-W2-08 | `tests/unit/test_batch_summary.py` | save_artifacts kwargs |
| FILE-W2-09 | `tests/verify/verify_precompute_hf_fixture.py` | schema 2 asserts |
| FILE-W2-10 | Other verify `save_artifacts` sites | migrate |
| FILE-W2-11 | `docs/specification/as-built/implementation-status.md` | dual centroids Done |
| FILE-W2-12 | `README.md` | re-precompute / schema 2 note |
| FILE-W2-13 | `docs/specification/product/03-data-contracts.md` | §4b = live; §4a historical |
| FILE-W2-14 | `tests/README.md` | feature map precompute schema 2 |
| FILE-W2-15 | `docs/specification/product/INIT-INTENTIFIER-003.md` | W2 Done row / revision |

**Out of W2:** two-stage `Prediction`, TSV capability columns, TUI capability widgets.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `pytest tests/unit/test_centroid.py tests/unit/test_artifacts.py -v` | weighted capability; roundtrip keys |
| TEST-W2-U2 | unit | `pytest tests/unit/test_classify.py -v` | flat classify + schema refuse |
| TEST-W2-U3 | unit | `make test` | all callers migrated |
| TEST-W2-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture` | SKIP or PASS schema 2 |
| TEST-W2-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture` | W2 gate |

**Overlap:** Units own math/map; HF verify only shapes + meta + hash.

**PR checklist:** Initiative `INIT-INTENTIFIER-003`; Spec path `docs/specification/product/INIT-INTENTIFIER-003.md`; Verify `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture`.

---

### Phase W3 — Hierarchical classify (PENDING)

Use `capability_centroids` then intent subset; extend `Prediction`.

---

### Phase W4 — TSV + TUI (PENDING)

---

### Phase W5 — Close (PENDING)

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W1 | IntentBank v2 + `capability_id` (`e736f1b`) | W2 |
| DEP-W2 | Schema 2 artifacts | W3 |
| DEP-merge | Prefer W0+W1 on `main` before W2 merge | clean history |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Dropping `centroids` key breaks classify | Dual-write `centroids` + `intent_centroids` |
| RISK-02 | Missed `save_artifacts` caller leaves schema 1 | TASK-W2-06 checklist + full `make test` |
| RISK-03 | Weighted mean vs re-embed confusion | Document A in as-built / ADR note if needed |
| RISK-04 | Schema refuse breaks local old artifacts | README re-precompute (expected) |

---

## 5. Out of scope (W2)

- Two-stage classify / `Prediction.capability_*` (W3)
- TSV `predicted_capability` / TUI display (W4)
- Soft re-rank, ML heads
- Split artifact files
- Re-embedding all examples for capability centroids (option B)

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W2
work:
  - id: W0
    status: done
    tip: e45d46d
  - id: W1
    status: done
    tip: e736f1b
    branch: feature/INIT-INTENTIFIER-003-w1-intent-bank-v2
  - id: W2
    status: done
    title: "[W2] Dual centroid precompute schema_version 2"
    branch: feature/INIT-INTENTIFIER-003-w2-dual-centroids
    verify: "make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture"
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
| P1 | PASS | REQs for W2 + later waves |
| P2 | PASS | TASK-W2-01…09 |
| P3 | PASS | FILE-W2-* |
| P4 | PASS | Done when set |
| P5 | PASS | unit + verify_precompute named |
| P6 | PASS | No W3 classify scope creep |
| P7 | PASS | SF1–SF3 locked as defaults |
| P8 | PASS | DEP-W1 → W2 → W3 |
| P9 | PASS | as-built/README/contracts/tests README |
| P10 | PASS | Fresh agent can execute Phase W2 |

**Next action:** `/pre-implement W2` then implement on `feature/INIT-INTENTIFIER-003-w2-dual-centroids`.
