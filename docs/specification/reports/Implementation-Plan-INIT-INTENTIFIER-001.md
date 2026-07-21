---
goal: INIT-INTENTIFIER-001 — implementation plan (W2 executable slice)
initiative: INIT-INTENTIFIER-001
status: Planned
date_created: 2026-07-21
updated: 2026-07-21
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-001.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-001.md
---

# Implementation plan — INIT-INTENTIFIER-001

**Base branch:** `main`.  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

**Active slice:** **W2** (W0 @ `4fa4661`, W1 @ `033975c` **Done**).

## Locked decisions

| Topic | Decision |
|-------|----------|
| GitHub Actions | **Not required** |
| `.env` | **Required** |
| Duplicate examples | Dedupe + warn |
| `verify_all` | Registered scripts only |
| `OPENAI_API_KEY` | Required only for `openai_compat` |
| **W2 merge gate** | `make check && make test` green **and** `verify_precompute_hf_fixture` **PASS or SKIP** (`VERIFY_HF=0`) — live HF **not** required to merge |
| **HF stack** | Prefer **`sentence-transformers`** + MiniLM; if install blocked on py3.13/aarch64, document in as-built and keep skip path |
| **OpenAI in W2** | **Unit-mock only** (no live openai verify script) |
| **Precompute inputs** | Manual/script default: full `data/intents.yaml`; verify: `tests/fixtures/intents_mini.yaml` |
| Default model | `sentence-transformers/all-MiniLM-L6-v2` |
| Centroids | Mean of **examples only**; **L2-normalize** before save (ADR-002) |
| Cosine classify | **W3** — W2 only writes artifacts |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT § W0 | Scaffold | **Done** |
| REQ-W1 | INIT W1; contracts §1–3 | Loaders + Settings | **Done** |
| REQ-W2 | INIT W2; ADR-001; contracts §4/§6 | Embedders + centroid precompute + meta | **Active** |
| REQ-W3 | INIT W3; ADR-002 | Cosine classify | Planned |
| REQ-W4 | INIT W4 | CLI + TSV | Planned |
| REQ-W5 | INIT W5 | Batch benchmark | Planned |

---

## 2. Implementation phases

### Phase W0 — **DONE** / Phase W1 — **DONE**

W1 delivered: `IntentBank`, `SentenceBank`, `Settings` (`.env` required), `verify_data_load_counts`, `verify_all`.

---

### Phase W2 — Embedders + precompute — **EXECUTE NEXT**

**GOAL-W2:** Pluggable `hf` / `openai_compat` embedders; precompute L2-normalized intent centroids + `meta.json`; HF fixture verify with skip.

**Branch:** `feature/INIT-INTENTIFIER-001-w2-embed-precompute`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W2-01 | Add deps: `numpy`, `sentence-transformers` (pulls torch); `httpx` for openai_compat. Pin versions that install on this host when possible; if ST/torch fail on aarch64/py3.13, stop and record as-built note + keep verify skip — do not block units | `poetry install` succeeds **or** failure documented and units still land with mocked embedder tests only after deps present for imports… **Normative:** attempt ST install first; if blocked, use thin protocol + fake in units and skip live HF (as-built RISK note). Prefer succeeding install. |
| TASK-W2-02 | `Embedder` protocol: `name`, `model_id`, `dim`, `embed_texts(texts) -> np.ndarray[float32]` shape `(n, dim)` | Protocol in `embedders/base.py` |
| TASK-W2-03 | `HfEmbedder` via sentence-transformers `SentenceTransformer.encode` | Loads `Settings.embedding_model` |
| TASK-W2-04 | `OpenAICompatEmbedder` via `httpx` POST `{base}/embeddings`; uses API key from Settings | Unit-tested with mocked transport; construction assumes key present when selected |
| TASK-W2-05 | `build_embedder(settings) -> Embedder` factory | `hf` / `openai_compat` dispatch |
| TASK-W2-06 | `compute_centroids(intent_bank, embedder) -> (ids, centroids, counts)` — embed each intent’s examples, mean, L2-normalize rows; **never** embed description | Pure function; unit with `FakeEmbedder` |
| TASK-W2-07 | `save_artifacts` / `load_artifacts`: `intent_centroids.npz` keys per contracts §4; `meta.json` with `schema_version`, embedder, model, dim, `intents_hash` (sha256 of intents file bytes), paths, counts, `created_at` | Roundtrip unit test |
| TASK-W2-08 | `scripts/precompute_intent_embeddings.py`: load Settings (`.env`), IntentBank from `INTENTS_PATH`, embedder, write under `ARTIFACTS_DIR` | CLI exits 0; creates npz+meta |
| TASK-W2-09 | `tests/fixtures/intents_mini.yaml` — 2–3 intents, few examples | Fixture committed |
| TASK-W2-10 | Units: `test_centroid.py`, `test_embedders.py` (mocked HF/OpenAI), `test_artifacts.py` | `make test` green without network |
| TASK-W2-11 | `verify_precompute_hf_fixture.py`: if `VERIFY_HF=0` or `settings.verify_hf` false → print SKIP exit 0; else precompute mini fixture with HfEmbedder into temp/artifacts dir, assert npz+meta shape/hash fields | PASS or SKIP |
| TASK-W2-12 | Register script in `verify_all.REGISTERED` | `verify_all` runs it |
| TASK-W2-13 | As-built W2 Done; feature map; README precompute usage + install/skip notes | Docs updated |

**Explicitly out of W2:** cosine classify pipeline, CLI, batch benchmark, live OpenAI verify, committing `artifacts/`.

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `pyproject.toml` / `poetry.lock` | edit — numpy, sentence-transformers, httpx |
| FILE-W2-02 | `src/intentifier/embedders/__init__.py` | create |
| FILE-W2-03 | `src/intentifier/embedders/base.py` | create |
| FILE-W2-04 | `src/intentifier/embedders/hf.py` | create |
| FILE-W2-05 | `src/intentifier/embedders/openai_compat.py` | create |
| FILE-W2-06 | `src/intentifier/embedders/factory.py` | create |
| FILE-W2-07 | `src/intentifier/centroid.py` | create |
| FILE-W2-08 | `src/intentifier/artifacts.py` | create |
| FILE-W2-09 | `scripts/precompute_intent_embeddings.py` | create |
| FILE-W2-10 | `tests/fixtures/intents_mini.yaml` | create |
| FILE-W2-11 | `tests/unit/test_centroid.py` | create |
| FILE-W2-12 | `tests/unit/test_embedders.py` | create |
| FILE-W2-13 | `tests/unit/test_artifacts.py` | create |
| FILE-W2-14 | `tests/verify/verify_precompute_hf_fixture.py` | create |
| FILE-W2-15 | `tests/verify/verify_all.py` | edit — register W2 script |
| FILE-W2-16 | as-built + `tests/README.md` + `README.md` | edit |

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U | unit | `make check && make test` | Centroid mean+L2; mocked embedders; artifact roundtrip; **no network** |
| TEST-W2-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture` | SKIP exit 0 |
| TEST-W2-V-live | verify | `VERIFY_HF=1 poetry run python -m tests.verify.verify_precompute_hf_fixture` | PASS when model available (optional for merge) |
| TEST-W2-ALL | verify | `poetry run python -m tests.verify.verify_all` | W1 + W2 scripts |

#### Artifact meta schema (normative write)

```json
{
  "schema_version": 1,
  "embedder": "hf",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "embedding_dim": 384,
  "comparison_method_default": "cosine_distance",
  "intents_path": "...",
  "intents_hash": "<sha256 hex>",
  "created_at": "<ISO-8601>",
  "intent_count": <int>,
  "example_count": <int>
}
```

---

### Phase W3 — Cosine classify (outline)

Load artifacts; refuse embedder/model/`intents_hash` mismatch; cosine distance top-k; `verify_classify_fixture_intent`.

### Phase W4 — CLI + TSV (outline)

Typer type/select/random; Rich; `results/runs.tsv`.

### Phase W5 — Batch benchmark (outline)

Batch + optional gold; summary TSV.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0–W1 **Done** | — |
| DEP-02 | W2 artifacts + embedders | W3 classify |
| DEP-03 | W3 classify | W4 / W5 |
| DEP-04 | `.env` present | precompute + verify |
| DEP-05 | Network + disk (optional) | live HF verify only |

```text
W0 (done) → W1 (done) → W2 (next) → W3 → W4 → W5
```

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | torch/ST install fails on py3.13 aarch64 | Skip live HF; document; units with FakeEmbedder always green |
| RISK-02 | Full 215-example precompute slow on Pi | Mini fixture for verify; full bank is manual |
| RISK-03 | Mixing models/artifacts | meta.json fields; W3 mismatch guard |
| RISK-04 | No GHA | Local make + verify before push |

---

## 5. Out of scope (W2)

- Cosine classify / CLI / batch
- Live OpenAI verify
- GitHub Actions
- Committing embedding artifacts
- Embedding intent `description`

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
    title: "[W2] Pluggable embedders and centroid precompute"
    branch: feature/INIT-INTENTIFIER-001-w2-embed-precompute
    verify: "make check && make test && poetry run python -m tests.verify.verify_precompute_hf_fixture"
    merge_gate: "units green; verify PASS or SKIP (VERIFY_HF=0)"
  - id: W3
    title: "[W3] Cosine-distance classify pipeline"
    branch: feature/INIT-INTENTIFIER-001-w3-classify
    verify: "make check && make test && poetry run python -m tests.verify.verify_classify_fixture_intent"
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
| P2 Every REQ has ≥1 TASK | PASS (W2 fully detailed) |
| P3 Every TASK has FILE paths | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS |
| P6 No scope beyond INIT | PASS |
| P7 Feasibility addressed | PASS — SF1–SF3 locked (skip merge, ST first, plan expanded) |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W2-13) |
| P10 Self-contained for W2 | PASS |

**Next action:** `/pre-implement` W2 → implement TASK-W2-01…13 on `feature/INIT-INTENTIFIER-001-w2-embed-precompute`.
