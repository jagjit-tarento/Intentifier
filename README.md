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

When `TUI_PRELOAD=1`, the embedder + artifacts warm-load **before** the Textual app starts (Mac-safe HF init; avoids `fds_to_keep` under the TUI). Home shows `ready · …` when warm; probes are gated until ready. Set `TUI_PRELOAD=0` to skip the warm load (per-probe construct; Home shows `(preload off)`). HF construct also disables hub/tqdm progress bars by default. **Type** (`t`) / **Select** (`s`) / **Random** (`r`) / **Batch** (`b`) reuse that session when preloaded — classify/batch writes `results/runs.tsv` (+ `summary_*` for batch) including **predicted_capability**, **predicted_intent**, and **embed_ms** / **classify_ms** / **total_ms**. Type/Select/Random result panes show capability, intent, and embed/classify timings (steady-state after preload; construction is outside those clocks). Select uses the sentence bank list; Random requires an integer seed; Batch shows `i/n` progress and overall accuracy when gold is present. Precompute artifacts first. Press `q` to quit.

## Precompute

```bash
poetry run python scripts/precompute_intent_embeddings.py
# writes artifacts/intent_centroids.npz + artifacts/meta.json (gitignored)
```

Uses `EMBEDDER` / `EMBEDDING_MODEL` from `.env`. Default: Hugging Face MiniLM (`EMBEDDER=hf`).  
Changing embedder/model **or** `data/intents.yaml` requires **re-precompute** (mismatch refused via `intents_hash`), then **restart the TUI** so startup reloads a new RuntimeSession (no hot-reload). Artifacts must be **schema_version 2** (capability + intent centroids).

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
