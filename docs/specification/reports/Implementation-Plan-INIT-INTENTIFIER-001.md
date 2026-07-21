---
goal: INIT-INTENTIFIER-001 — implementation plan
initiative: INIT-INTENTIFIER-001
status: Planned
date_created: 2026-07-21
source_spec: docs/specification/product/INIT-INTENTIFIER-001.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-001.md
supersedes: Spec-PR draft Implementation-Plan (same path) — executable post-feasibility plan
---

# Implementation plan — INIT-INTENTIFIER-001

**Base branch:** `main` (until `develop` exists).  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

## Locked decisions (feasibility + eng)

| Topic | Decision |
|-------|----------|
| GitHub Actions | **Not required** — local gate only: `make check && make test` |
| `make check` | **Ruff** (`ruff check` + `ruff format --check`) |
| Seed corpus | W0 **commits** `data/intents.yaml` + `data/sentences.txt` (Downloads path = authoring source only) |
| W0 deps | Packaging + pytest + ruff only — **no** `torch` / `sentence-transformers` until W2 |
| Fixtures | Create `tests/fixtures/` (`.gitkeep`) in W0 |
| CLI framework | Typer (W4) |
| Default embedder | `hf` + `sentence-transformers/all-MiniLM-L6-v2` (W2+) |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT § W0 scope | Poetry shell, Makefile, committed data seed, smoke unit, as-built/docs; no GHA | SF1–SF3 resolved; V1–V2 |
| REQ-W1 | INIT wave table W1; 03-data-contracts §1–3 | Load/validate intents + sentences; env config | — |
| REQ-W2 | INIT W2; ADR-001; contracts §4 | Embedder protocol, HF + openai_compat, centroid precompute + meta | V2 ML deps |
| REQ-W3 | INIT W3; ADR-002 | Cosine-distance classify + mismatch guard + top-k | — |
| REQ-W4 | INIT W4; 00-service-profile | CLI type/select/random; Rich; runs.tsv | — |
| REQ-W5 | INIT W5; contracts §2 gold + §5; S1–S7 | Batch benchmark + summary; model-swap docs | — |

---

## 2. Implementation phases

### Phase W0 — Scaffold (structure)

**GOAL-W0:** Runnable Poetry package + local quality gate + in-repo intent/sentence seed. No embedders, classify, or CLI behavior.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W0-01 | Poetry project: Python ≥3.11, package `intentifier` under `src/`, `__version__` | `poetry install` works; import `intentifier` succeeds | `feature/INIT-INTENTIFIER-001-w0-scaffold` |
| TASK-W0-02 | Dev deps: pytest, ruff; `tool.pytest.ini_options.testpaths = ["tests/unit"]` | `poetry run pytest` collects only `tests/unit` | same |
| TASK-W0-03 | Makefile: `check` = ruff check + format --check; `test` = pytest unit | `make check && make test` green locally | same |
| TASK-W0-04 | Convert `/home/vigil/Downloads/intent_definitions.txt` → commit `data/intents.yaml` (schema v1); seed `data/sentences.txt` (~30–50 lines from examples) | Files present in repo; YAML has ~45 intents | same |
| TASK-W0-05 | Optional one-shot converter script (not required at runtime) under `scripts/convert_intent_definitions.py` | Script documented in README or omitted if conversion done once | same |
| TASK-W0-06 | `tests/fixtures/.gitkeep`; smoke unit `test_smoke_import.py` | Smoke asserts package import + version string | same |
| TASK-W0-07 | Refresh as-built W0 rows; feature map scaffold row; README install stubs; note **no CI** | As-built Poetry/Makefile = Done; matrix unit-tested=yes for smoke | same |
| TASK-W0-08 | Confirm `.gitignore` covers `.env`, `artifacts/`, `results/`, caches; add `poetry.lock` policy (commit lock) | Lockfile committed; ignores unchanged or tightened | same |

**Explicitly out of W0:** `.github/workflows/**`, embedders, classify, Typer CLI, torch.

#### Files (W0)

| ID | Path | Action |
|----|------|--------|
| FILE-W0-01 | `pyproject.toml` | create |
| FILE-W0-02 | `poetry.lock` | create (via poetry lock) |
| FILE-W0-03 | `src/intentifier/__init__.py` | create (`__version__`) |
| FILE-W0-04 | `Makefile` | create |
| FILE-W0-05 | `data/intents.yaml` | create (committed) |
| FILE-W0-06 | `data/sentences.txt` | create (committed) |
| FILE-W0-07 | `tests/unit/test_smoke_import.py` | create |
| FILE-W0-08 | `tests/fixtures/.gitkeep` | create |
| FILE-W0-09 | `docs/specification/as-built/implementation-status.md` | edit |
| FILE-W0-10 | `tests/README.md` | edit |
| FILE-W0-11 | `README.md` | edit |
| FILE-W0-12 | `scripts/convert_intent_definitions.py` | create (optional) |

#### Tests (W0)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W0-U | unit | `make check && make test` | Ruff clean; smoke import |
| TEST-W0-V | verify | _(none)_ — layout + Makefile gate only | Matches INIT W0 verify focus |

---

### Phase W1 — Data + config

**GOAL-W1:** Validated loaders for intents/sentences and typed settings from `.env`.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | `IntentBank` load/validate per 03-data-contracts §1 | Bad YAML/empty examples raise clear errors | `feature/INIT-INTENTIFIER-001-w1-data-config` |
| TASK-W1-02 | `SentenceBank` load per §2 | Blank/`#` lines ignored | same |
| TASK-W1-03 | `Settings` from env / `.env` (python-dotenv); reject bad `EMBEDDER` / `COMPARISON_METHOD` | Defaults match `.env.example` | same |
| TASK-W1-04 | Unit tests for validation branches | `make test` covers happy + error paths | same |
| TASK-W1-05 | `tests/verify/verify_data_load_counts.py` + wire `verify_all` stub | Prints intent + sentence counts; exit 0 | same |
| TASK-W1-06 | As-built + feature map W1 | Rows unit-tested + live-verified | same |

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `src/intentifier/config.py` | create |
| FILE-W1-02 | `src/intentifier/data/intents.py` | create |
| FILE-W1-03 | `src/intentifier/data/sentences.py` | create |
| FILE-W1-04 | `tests/unit/test_intents.py` | create |
| FILE-W1-05 | `tests/unit/test_sentences.py` | create |
| FILE-W1-06 | `tests/unit/test_config.py` | create |
| FILE-W1-07 | `tests/verify/verify_data_load_counts.py` | create |
| FILE-W1-08 | `tests/verify/verify_all.py` | create |
| FILE-W1-09 | as-built + `tests/README.md` | edit |

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U | unit | `make check && make test` | Schema/config edges |
| TEST-W1-V | verify | `poetry run python -m tests.verify.verify_data_load_counts` | Counts from committed data |

---

### Phase W2 — Embedders + precompute

**GOAL-W2:** Pluggable embedders; write centroids artifact + meta; ML deps land here.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Add `numpy`, `sentence-transformers`, CPU torch (or lighter encode path), `httpx`/`openai` as needed | Poetry installs on target host | `feature/INIT-INTENTIFIER-001-w2-embed-precompute` |
| TASK-W2-02 | `Embedder` protocol + `HfEmbedder` + `OpenAICompatEmbedder` | Factory from `Settings.embedder` | same |
| TASK-W2-03 | Centroid mean + L2-normalize (description unused) | Pure function unit-tested with fake embedder | same |
| TASK-W2-04 | `scripts/precompute_intent_embeddings.py` → `intent_centroids.npz` + `meta.json` (`intents_hash`) | Artifacts written under `ARTIFACTS_DIR` | same |
| TASK-W2-05 | Tiny fixture intents under `tests/fixtures/` for HF verify | Fixture file exists | same |
| TASK-W2-06 | `verify_precompute_hf_fixture` with `VERIFY_HF=0` → skip exit 0 | Documented in tests README | same |
| TASK-W2-07 | As-built + feature map W2 | Updated | same |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/embedders/base.py` | create |
| FILE-W2-02 | `src/intentifier/embedders/hf.py` | create |
| FILE-W2-03 | `src/intentifier/embedders/openai_compat.py` | create |
| FILE-W2-04 | `src/intentifier/centroid.py` | create |
| FILE-W2-05 | `src/intentifier/artifacts.py` | create (load/save npz+meta) |
| FILE-W2-06 | `scripts/precompute_intent_embeddings.py` | create |
| FILE-W2-07 | `tests/unit/test_centroid.py` | create |
| FILE-W2-08 | `tests/unit/test_embedders.py` | create (mocked) |
| FILE-W2-09 | `tests/fixtures/intents_mini.yaml` | create |
| FILE-W2-10 | `tests/verify/verify_precompute_hf_fixture.py` | create |
| FILE-W2-11 | as-built + `tests/README.md` + `pyproject.toml` | edit |

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U | unit | `make check && make test` | Centroid math; mocked encode |
| TEST-W2-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture` (and `=1` when model cached) | Skip or precompute OK |

---

### Phase W3 — Cosine classify

**GOAL-W3:** Probe → embed → nearest centroid by cosine distance; refuse env/artifact mismatch.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | `ComparisonEngine` + `CosineDistanceEngine` | Distance `1 - cos_sim` on L2-normalized vectors | `feature/INIT-INTENTIFIER-001-w3-classify` |
| TASK-W3-02 | Artifact/env/`intents_hash` mismatch guard | Clear error; no silent classify | same |
| TASK-W3-03 | `classify(text) -> Prediction` (intent, distance, top-k) | Unit: known vectors → expected intent | same |
| TASK-W3-04 | `verify_classify_fixture_intent` | Fixture string → expected intent | same |
| TASK-W3-05 | As-built + feature map W3 | Updated | same |

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/compare/base.py` | create |
| FILE-W3-02 | `src/intentifier/compare/cosine.py` | create |
| FILE-W3-03 | `src/intentifier/classify.py` | create |
| FILE-W3-04 | `tests/unit/test_cosine.py` | create |
| FILE-W3-05 | `tests/unit/test_classify.py` | create |
| FILE-W3-06 | `tests/verify/verify_classify_fixture_intent.py` | create |
| FILE-W3-07 | as-built + `tests/README.md` | edit |

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U | unit | `make check && make test` | Argmin + mismatch |
| TEST-W3-V | verify | `poetry run python -m tests.verify.verify_classify_fixture_intent` | End-to-end on fixture (needs W2 artifacts or inline precompute in script) |

---

### Phase W4 — CLI + TSV logging

**GOAL-W4:** Interactive input modes + Rich table + append-only results TSV.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Typer CLI: `type`, `select`, `random` | All three modes invoke classify | `feature/INIT-INTENTIFIER-001-w4-cli-logging` |
| TASK-W4-02 | Rich result table (intent, distance, top-3) | Printed to stdout | same |
| TASK-W4-03 | Append `results/runs.tsv` per contracts §5 | Header once; schema columns present | same |
| TASK-W4-04 | `verify_cli_classify_paths` (non-interactive args) | Scripted exit 0 | same |
| TASK-W4-05 | As-built + feature map + README usage | Updated | same |

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/cli.py` | create |
| FILE-W4-02 | `src/intentifier/logging_tsv.py` | create |
| FILE-W4-03 | `pyproject.toml` scripts entry `intentifier` | edit |
| FILE-W4-04 | `tests/unit/test_cli_args.py` | create |
| FILE-W4-05 | `tests/unit/test_logging_tsv.py` | create |
| FILE-W4-06 | `tests/verify/verify_cli_classify_paths.py` | create |
| FILE-W4-07 | as-built + README + `tests/README.md` | edit |

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U | unit | `make check && make test` | Arg parse; TSV row |
| TEST-W4-V | verify | `poetry run python -m tests.verify.verify_cli_classify_paths` | CLI modes |

---

### Phase W5 — Batch benchmark

**GOAL-W5:** Batch over sentence bank; optional gold accuracy; summary for model comparison; INIT S1–S7 checkable.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Batch classify loop + `summary_*.tsv` | File written; Rich summary printed | `feature/INIT-INTENTIFIER-001-w5-batch-benchmark` |
| TASK-W5-02 | Optional `data/sentences_gold.tsv` support | Accuracy when gold present; predictions-only when absent | same |
| TASK-W5-03 | README: swap `EMBEDDER`/`EMBEDDING_MODEL` → re-precompute → compare runs | Doc section exists | same |
| TASK-W5-04 | `verify_batch_benchmark_tsv` | Fixture bank → TSV + summary | same |
| TASK-W5-05 | Close as-built W0–W5; feature map complete; note S1–S7 | As-built shows Done / verified | same |

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/benchmark.py` | create |
| FILE-W5-02 | `src/intentifier/cli.py` | edit (batch command) |
| FILE-W5-03 | `data/sentences_gold.tsv` | create (small optional sample) |
| FILE-W5-04 | `tests/unit/test_benchmark.py` | create |
| FILE-W5-05 | `tests/verify/verify_batch_benchmark_tsv.py` | create |
| FILE-W5-06 | README + as-built + `tests/README.md` | edit |

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U | unit | `make check && make test` | Accuracy aggregation |
| TEST-W5-V | verify | `poetry run python -m tests.verify.verify_batch_benchmark_tsv` | Batch artifacts |
| TEST-W5-ALL | verify | `poetry run python -m tests.verify.verify_all` | Full inventory green (HF skip OK) |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0 complete | W1 |
| DEP-02 | W1 loaders + settings | W2 precompute |
| DEP-03 | W2 artifacts API + embedders | W3 classify |
| DEP-04 | W3 classify | W4 CLI / W5 batch |
| DEP-05 | Seed file on author machine **or** pre-built YAML | W0-04 data commit |

```text
W0 → W1 → W2 → W3 → W4 → W5
```

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | No GHA — regressions only caught locally | Always run `make check && make test` before push; PR checklist |
| RISK-02 | Torch/HF heavy on RPi in W2 | CPU wheels; MiniLM; `VERIFY_HF=0` skip |
| RISK-03 | Downloads seed missing on another machine | W0 commits `data/`; converter optional |
| RISK-04 | Centroid blurs multi-modal intents | Accepted v1; nearest-example later INIT |

---

## 5. Out of scope

- GitHub Actions / CI workflows
- Metrics beyond `cosine_distance`
- Embedding intent `description` into centroids
- Web/TUI
- Fine-tuning
- Committing `artifacts/` or `results/`
- Initiative blocks in `AGENTS.md`

---

## 6. WorkManifest (§9 — board seed)

```yaml
initiative: INIT-INTENTIFIER-001
delivery_model: waves
codebase: Intentifier
spec: docs/specification/product/INIT-INTENTIFIER-001.md
work:
  - id: W0
    title: "[W0] Poetry scaffold, data seed, local make gate (no GHA)"
    branch: feature/INIT-INTENTIFIER-001-w0-scaffold
    verify: "make check && make test"
  - id: W1
    title: "[W1] Intents/sentences loaders and env config"
    branch: feature/INIT-INTENTIFIER-001-w1-data-config
    verify: "make check && make test && poetry run python -m tests.verify.verify_data_load_counts"
  - id: W2
    title: "[W2] Pluggable embedders and centroid precompute"
    branch: feature/INIT-INTENTIFIER-001-w2-embed-precompute
    verify: "make check && make test && poetry run python -m tests.verify.verify_precompute_hf_fixture"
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
| P2 Every REQ has ≥1 TASK | PASS |
| P3 Every TASK has FILE paths or docs | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS (W0 verify = Makefile only by Spec) |
| P6 No scope beyond INIT | PASS (no GHA locked) |
| P7 Feasibility blockers addressed | PASS (SF1 data commit; SF2 ruff; SF3 no GHA) |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (per-wave TASK-*-docs) |
| P10 Self-contained for fresh agent | PASS |

**Next action:** Open `feature/INIT-INTENTIFIER-001-w0-scaffold` and execute TASK-W0-01…08 (`/pre-implement` then implement).
