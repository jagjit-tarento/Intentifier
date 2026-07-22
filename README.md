# Intentifier

**Textual TUI** to benchmark intent identification via embedding centroids (INIT-INTENTIFIER-002). Domain library from INIT-INTENTIFIER-001.

## Setup

```bash
poetry install
cp .env.example .env   # required for classify/batch (later TUI screens)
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

Home → **Type** (`t`) / **Select** (`s`) / **Random** (`r`) / **Batch** (`b`): classify/batch writes `results/runs.tsv` (+ `summary_*` for batch). Select uses the sentence bank list; Random requires an integer seed; Batch shows `i/n` progress and overall accuracy when gold is present. Precompute artifacts first. Press `q` to quit.

## Precompute

```bash
poetry run python scripts/precompute_intent_embeddings.py
# writes artifacts/intent_centroids.npz + artifacts/meta.json (gitignored)
```

Uses `EMBEDDER` / `EMBEDDING_MODEL` from `.env`. Default: Hugging Face MiniLM (`EMBEDDER=hf`).  
Changing embedder/model requires **re-precompute** (mismatch refused).

## Library / legacy CLI module

Typer commands remain in `intentifier.cli` for INIT-001 verify scripts until INIT-002 W5 removes them. The **console entrypoint** launches the TUI only.

## Verify

```bash
poetry run python -m tests.verify.verify_tui_app_boots
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_all
poetry run python -m tests.verify.verify_all
```

## Data

- `data/intents.yaml` — known intents + examples
- `data/sentences.txt` — probe bank
- `tests/fixtures/` — mini fixtures for HF / TUI verify

## Spec

See [docs/specification/README.md](docs/specification/README.md).
