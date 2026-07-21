# Implementation Plan — INIT-INTENTIFIER-001

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-001` |
| **Date** | 2026-07-21 |
| **delivery_model** | `waves` |
| **Spec** | [INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) |
| **Feasibility** | [Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md](Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md) |

This plan is authored on the Spec branch **before** Spec PR merge. Implementation starts only after merge + board seed.

---

## 1. Approach

Build a modular Poetry package `intentifier` with:

- Config loader (`.env`)
- Intent/sentence IO
- `Embedder` protocol → `HfEmbedder` + `OpenAICompatEmbedder`
- Precompute script → centroids artifact
- `ComparisonEngine` → `CosineDistanceEngine`
- Classify pipeline + CLI + TSV logger
- Batch benchmark (W5)

One PR per wave; update as-built + feature map in the same PR.

---

## 2. Suggested package layout (W0+)

```text
src/intentifier/
  __init__.py
  config.py
  data/
    intents.py
    sentences.py
  embedders/
    base.py
    hf.py
    openai_compat.py
  compare/
    base.py
    cosine.py
  centroid.py
  classify.py
  logging_tsv.py
  cli.py
scripts/
  precompute_intent_embeddings.py
```

---

## 3–8. Wave task breakdown

### W0 — Scaffold

- [ ] `poetry init` / `pyproject.toml` with package `intentifier`
- [ ] Makefile `check` / `test`; pytest `testpaths = ["tests/unit"]`
- [ ] `.gitignore` for `.env`, `artifacts/`, `results/`, caches
- [ ] Convert Downloads intents → `data/intents.yaml`; seed `data/sentences.txt`
- [ ] Smoke unit test; as-built W0 rows; optional CI workflow
- [ ] Minimal `README.md` (install, precompute, classify — stubs OK until W4)

### W1 — Data + config

- [ ] Load/validate intents YAML + sentences TXT per contracts
- [ ] Env settings object; reject unknown `EMBEDDER` / `COMPARISON_METHOD`
- [ ] Units for validation errors; `verify_data_load_counts`

### W2 — Embedders + precompute

- [ ] Protocol + HF + openai_compat
- [ ] Centroid aggregation + L2 normalize
- [ ] `precompute_intent_embeddings` writes `npz` + `meta.json` with `intents_hash`
- [ ] Fake-embedder units; HF fixture verify (skippable)

### W3 — Cosine classify

- [ ] Load artifacts; mismatch guard
- [ ] Cosine distance engine; top-k
- [ ] `classify(text) -> Prediction`
- [ ] Vector units; fixture verify

### W4 — CLI + tabular logs

- [ ] Typer CLI: `type`, `select`, `random`
- [ ] Rich result table
- [ ] Append `results/runs.tsv`
- [ ] Scripted CLI verify

### W5 — Batch benchmark

- [ ] Batch over sentences (+ optional gold TSV)
- [ ] Summary table / `summary_*.tsv`
- [ ] Docs: swap model → re-precompute → compare runs
- [ ] Batch verify

---

## 9. WorkManifest YAML

Board seed **after Spec PR merge**: one `gh issue create` per `work` item. Task `id` must match wave IDs.

```yaml
initiative: INIT-INTENTIFIER-001
delivery_model: waves
codebase: Intentifier
spec: docs/specification/product/INIT-INTENTIFIER-001.md
work:
  - id: W0
    title: "[W0] Poetry scaffold, data seed, CI unit gate"
    branch: feature/INIT-INTENTIFIER-001-w0-scaffold
    verify: "make check && make test"
    acceptance:
      - "pyproject.toml + src/intentifier package shell"
      - "data/intents.yaml and data/sentences.txt present"
      - "tests/unit smoke green; as-built W0 updated"

  - id: W1
    title: "[W1] Intents/sentences loaders and env config"
    branch: feature/INIT-INTENTIFIER-001-w1-data-config
    verify: "make check && make test && poetry run python -m tests.verify.verify_data_load_counts"
    acceptance:
      - "Schema validation rejects bad intents"
      - "Config loads .env defaults from .env.example"
      - "Feature map + as-built W1 rows"

  - id: W2
    title: "[W2] Pluggable embedders and centroid precompute"
    branch: feature/INIT-INTENTIFIER-001-w2-embed-precompute
    verify: "make check && make test && poetry run python -m tests.verify.verify_precompute_hf_fixture"
    acceptance:
      - "HfEmbedder + OpenAICompatEmbedder behind Embedder protocol"
      - "precompute writes intent_centroids.npz + meta.json"
      - "VERIFY_HF=0 yields documented skip"

  - id: W3
    title: "[W3] Cosine-distance classify pipeline"
    branch: feature/INIT-INTENTIFIER-001-w3-classify
    verify: "make check && make test && poetry run python -m tests.verify.verify_classify_fixture_intent"
    acceptance:
      - "Artifact/env mismatch refused"
      - "Fixture probe maps to expected intent"
      - "Top-k distances returned"

  - id: W4
    title: "[W4] CLI type/select/random and TSV logging"
    branch: feature/INIT-INTENTIFIER-001-w4-cli-logging
    verify: "make check && make test && poetry run python -m tests.verify.verify_cli_classify_paths"
    acceptance:
      - "Three input modes work"
      - "Rich table printed; runs.tsv row schema valid"
      - "As-built W4 updated"

  - id: W5
    title: "[W5] Batch benchmark and run comparison summary"
    branch: feature/INIT-INTENTIFIER-001-w5-batch-benchmark
    verify: "make check && make test && poetry run python -m tests.verify.verify_batch_benchmark_tsv"
    acceptance:
      - "Batch writes TSV + summary"
      - "Accuracy when gold TSV present"
      - "README documents model swap + re-precompute"
      - "INIT success criteria S1–S7 checkable"
```

### Board seed commands (after Spec merge)

```bash
# Example — adjust repo/owner when GitHub remote exists
gh issue create --title "[W0] Poetry scaffold, data seed, CI unit gate" \
  --body "Initiative: INIT-INTENTIFIER-001\nSpec: docs/specification/product/INIT-INTENTIFIER-001.md\nVerify: make check && make test"
# Repeat for W1–W5 from §9 titles/bodies
```

---

## 10. Dependencies between waves

```text
W0 → W1 → W2 → W3 → W4 → W5
```

No parallel waves. W3 requires W2 artifacts API; W4/W5 require W3 classify.

---

## 11. Out of scope (do not schedule)

- Additional comparison metrics
- Web/TUI
- Meta PRD / full launchpad harness enrollment (optional follow-up)
- Committing embedding artifacts

---

## Changelog

| Version | Date | Notes |
|---------|------|-------|
| 0.1 | 2026-07-21 | Spec PR plan + §9 WorkManifest |
