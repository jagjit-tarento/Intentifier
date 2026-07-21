---
goal: INIT-INTENTIFIER-001 — implementation plan (W3 executable slice)
initiative: INIT-INTENTIFIER-001
status: Planned
date_created: 2026-07-21
updated: 2026-07-21
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-001.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-001.md
---

# Implementation plan — INIT-INTENTIFIER-001

**Base branch:** `main`.  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

**Active slice:** **W3** (W0–W2 **Done** on `main`; W2 @ `37b519e`).

## Locked decisions

| Topic | Decision |
|-------|----------|
| GitHub Actions | Not required |
| `.env` | Required |
| Duplicate examples | Dedupe + warn |
| `verify_all` | Registered scripts only |
| `OPENAI_API_KEY` | Only for `openai_compat` |
| W2 HF verify | PASS or SKIP (`VERIFY_HF=0`) |
| Centroids | Examples only; L2-normalized at write (W2) |
| **W3 top-k** | **3** (matches `top3_intents` contract) |
| **W3 probe vectors** | **L2-normalize** before cosine (ADR-002) |
| **W3 distance** | \(d = 1 - \cos\); predicted = argmin |
| **W3 mismatch guard** | Refuse if Settings `embedder` / `embedding_model` ≠ meta, or current intents file hash ≠ `meta.intents_hash`, or `COMPARISON_METHOD` ≠ `cosine_distance` / ≠ meta `comparison_method_default` when present |
| **W3 verify** | **Live HF**: precompute `tests/fixtures/intents_mini.yaml` → classify a known example string → expect that intent; honor `VERIFY_HF=0` → SKIP exit 0 (same pragmatism as W2) |
| **W3 units** | Synthetic vectors / FakeEmbedder — **no network** |
| Out of W3 | CLI, TSV logging, batch (W4–W5) |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT § W0 | Scaffold | **Done** |
| REQ-W1 | INIT W1 | Loaders + Settings | **Done** |
| REQ-W2 | INIT W2; ADR-001 | Embedders + precompute | **Done** |
| REQ-W3 | INIT W3; ADR-002; contracts §4 S5 | Cosine classify + mismatch | **Active** |
| REQ-W4 | INIT W4 | CLI + TSV | Planned |
| REQ-W5 | INIT W5 | Batch | Planned |

---

## 2. Implementation phases

### Phases W0–W2 — **DONE**

W2 delivered: embedders, `compute_centroids`, artifacts npz/meta, `precompute_intent_embeddings.py`, `verify_precompute_hf_fixture`.

---

### Phase W3 — Cosine classify — **EXECUTE NEXT**

**GOAL-W3:** Load centroids; guard env/artifact mismatch; embed probe; cosine-distance top-3 prediction.

**Branch:** `feature/INIT-INTENTIFIER-001-w3-classify`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W3-01 | `ComparisonEngine` protocol: `rank(probe, centroids, intent_ids) -> list[(intent_id, distance)]` sorted ascending by distance | `compare/base.py` |
| TASK-W3-02 | `CosineDistanceEngine`: L2-normalize probe if needed; \(d_i = 1 - q\cdot c_i\) for unit centroids; return full ranking | Pure NumPy; unit with known vectors |
| TASK-W3-03 | `build_comparison_engine(settings)` — only `cosine_distance`; else error | Factory |
| TASK-W3-04 | `assert_artifacts_match(settings, meta, intents_path)` — check embedder, embedding_model, intents_hash, comparison_method | Raises clear `ClassifyError` / `ValueError` |
| TASK-W3-05 | `classify(text, *, settings, artifacts_dir) -> Prediction` — load artifacts, mismatch guard, `build_embedder`, embed+normalize probe, cosine rank, top_k=3 | Dataclass: `intent_id`, `distance`, `top_k: list[tuple[str,float]]` |
| TASK-W3-06 | Units: `test_cosine.py`, `test_classify.py` (fake embedder + temp artifacts; mismatch cases) | `make test` green, no network |
| TASK-W3-07 | `verify_classify_fixture_intent.py`: if `VERIFY_HF=0` SKIP exit 0; else Settings+`.env`, HfEmbedder, precompute mini fixture to temp dir, classify `"How far is Mysore from here?"` (or first `distance` example) → expect `distance` | PASS or SKIP |
| TASK-W3-08 | Register in `verify_all.REGISTERED` | Aggregator runs W3 script |
| TASK-W3-09 | As-built W3 Done; tests README; README one-liner that classify API exists (CLI still W4) | Docs updated |

**Explicitly out of W3:** Typer CLI, Rich tables, `results/runs.tsv`, batch benchmark.

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/compare/__init__.py` | create |
| FILE-W3-02 | `src/intentifier/compare/base.py` | create |
| FILE-W3-03 | `src/intentifier/compare/cosine.py` | create |
| FILE-W3-04 | `src/intentifier/compare/factory.py` | create |
| FILE-W3-05 | `src/intentifier/classify.py` | create |
| FILE-W3-06 | `tests/unit/test_cosine.py` | create |
| FILE-W3-07 | `tests/unit/test_classify.py` | create |
| FILE-W3-08 | `tests/verify/verify_classify_fixture_intent.py` | create |
| FILE-W3-09 | `tests/verify/verify_all.py` | edit |
| FILE-W3-10 | as-built + `tests/README.md` + `README.md` | edit |

Reuse (no rewrite): `artifacts.load_artifacts`, `hash_intents_file`, `centroid.l2_normalize`, `embedders.build_embedder`, `config.Settings`, `data.IntentBank`.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U | unit | `make check && make test` | Cosine argmin/top-3; mismatch refuse; FakeEmbedder classify |
| TEST-W3-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent` | SKIP exit 0 |
| TEST-W3-V-live | verify | `VERIFY_HF=1 poetry run python -m tests.verify.verify_classify_fixture_intent` | Expected intent on fixture probe |
| TEST-W3-ALL | verify | `poetry run python -m tests.verify.verify_all` | W1–W3 registered |

#### Prediction shape (normative)

```text
Prediction(
  intent_id: str,
  distance: float,
  top_k: list[tuple[str, float]]  # length <= 3, ascending distance
)
```

#### Mismatch matrix (normative)

| Condition | Result |
|-----------|--------|
| meta.embedder ≠ settings.embedder | refuse |
| meta.embedding_model ≠ settings.embedding_model | refuse |
| hash(intents file) ≠ meta.intents_hash | refuse |
| settings.comparison_method ≠ cosine_distance | refuse |
| meta.comparison_method_default present and ≠ settings.comparison_method | refuse |
| artifacts missing | refuse / FileNotFoundError |

---

### Phase W4 — CLI + TSV (outline)

Typer `type` / `select` / `random`; Rich table; append `results/runs.tsv`; call `classify()`.

### Phase W5 — Batch (outline)

Batch over sentences + optional gold; summary TSV.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0–W2 **Done** | — |
| DEP-02 | W3 `classify()` | W4 CLI / W5 batch |
| DEP-03 | `.env` + (for live verify) HF model | W3 live verify |

```text
W0 → W1 → W2 (done) → W3 (next) → W4 → W5
```

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Live classify verify needs HF | `VERIFY_HF=0` SKIP; units always green |
| RISK-02 | Fixture probe ambiguous across intents | Use exact example from mini `distance` intent |
| RISK-03 | Forgetting probe L2-norm | Unit asserts distance formula on normalized vectors |

---

## 5. Out of scope (W3)

- CLI / Rich / TSV (W4)
- Batch / gold accuracy (W5)
- New comparison metrics
- Live OpenAI classify verify
- GitHub Actions

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-001
delivery_model: waves
codebase: Intentifier
work:
  - id: W0
    status: done
  - id: W1
    status: done
  - id: W2
    status: done
  - id: W3
    title: "[W3] Cosine-distance classify pipeline"
    branch: feature/INIT-INTENTIFIER-001-w3-classify
    verify: "make check && make test && poetry run python -m tests.verify.verify_classify_fixture_intent"
    merge_gate: "units green; verify PASS or SKIP (VERIFY_HF=0)"
  - id: W4
    title: "[W4] CLI type/select/random and TSV logging"
    branch: feature/INIT-INTENTIFIER-001-w4-cli-logging
    verify: "make check && make test && poetry run python -m tests.verify.verify_cli_classify_paths"
  - id: W5
    title: "[W5] Batch benchmark and run comparison summary"
    branch: feature/INIT-INTENTIFIER-001-w5-batch-benchmark
    verify: "make check && make test && poetry run python -m tests.verify.verify_batch_benchmark_tsv"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS (W3 detailed) |
| P3 Every TASK has FILE paths | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS |
| P6 No scope beyond INIT | PASS |
| P7 Feasibility addressed | PASS — SF1 plan expanded; SF2 HF+skip; top-k=3; probe L2 |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W3-09) |
| P10 Self-contained for W3 | PASS |

**Next action:** `/pre-implement` W3 → implement TASK-W3-01…09 on `feature/INIT-INTENTIFIER-001-w3-classify`.
