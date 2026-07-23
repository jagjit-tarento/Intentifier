# Intentifier

**Textual TUI** to benchmark intent identification via embedding centroids (INIT-INTENTIFIER-002). Domain library from INIT-INTENTIFIER-001.

## Setup

```bash
poetry install
cp -n .env.example .env   # required for classify/batch
```

## Local gate (no GitHub Actions)

```bash
make check
make test
```

## Launch TUI

```bash
poetry run intentifier
# or: poetry run python -m intentifier
```

Home shows embedder/model status. **Type** (`t`) / **Select** (`s`) / **Random** (`r`) / **Batch** (`b`): classify/batch writes `results/runs.tsv` (+ `summary_*` for batch) including **predicted_capability**, **predicted_intent**, and **embed_ms** / **classify_ms** / **total_ms**. Type/Select/Random result panes show capability, intent, and embed/classify timings. The first probe embed may include model warm-up inside `embed_ms` (no special-case exclusion). Select uses the sentence bank list; Random requires an integer seed; Batch shows `i/n` progress and overall accuracy when gold is present. Precompute artifacts first. Press `q` to quit.

## Precompute

```bash
poetry run python scripts/precompute_intent_embeddings.py
# writes artifacts/intent_centroids.npz + artifacts/meta.json (gitignored)
```

Uses `EMBEDDER` / `EMBEDDING_MODEL` from `.env`. Default: Hugging Face MiniLM (`EMBEDDER=hf`).  
Changing embedder/model **or** `data/intents.yaml` requires **re-precompute** (mismatch refused via `intents_hash`). Artifacts must be **schema_version 2** (capability + intent centroids).

`data/intents.yaml` is schema **v2** (capabilities → intents). Classify uses **hard hierarchy** (capability then intent). After upgrading past INIT-003 W4, **delete or rename** any old `results/runs.tsv` so the new header (with capability columns) is written cleanly.

## Library APIs

Domain APIs (`classify`, `run_batch`, `classify_and_log`, loaders) remain for the TUI and tests. There is **no** Typer/Click CLI.

## Verify

```bash
poetry run python -m tests.verify.verify_tui_app_boots
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_all
poetry run python -m tests.verify.verify_all
```

## Data

- `data/intents.yaml` — schema v2 capabilities + intents + examples
- `data/sentences.txt` — probe bank
- `tests/fixtures/` — mini fixtures for HF / TUI verify

## Spec

See [docs/specification/README.md](docs/specification/README.md).
