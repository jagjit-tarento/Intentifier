# Intentifier

CLI tool to **benchmark intent identification** via embedding centroids and pluggable comparison metrics.

**Initiative:** [INIT-INTENTIFIER-001](docs/specification/product/INIT-INTENTIFIER-001.md) — W0–W1 landed; embed/classify/CLI in later waves.

## Setup

```bash
poetry install
cp .env.example .env   # required — app and verify refuse to run without .env
```

## Local gate (no GitHub Actions)

```bash
make check   # ruff
make test    # pytest tests/unit/
```

## Verify (W1+)

```bash
poetry run python -m tests.verify.verify_data_load_counts
poetry run python -m tests.verify.verify_all
```

## Data

- `data/intents.yaml` — known intents + examples (45 intents)
- `data/sentences.txt` — probe bank for select/random (W4)
- Re-generate from a legacy dict file:

```bash
python3 scripts/convert_intent_definitions.py /path/to/intent_definitions.txt
```

## Planned usage (after W2–W4)

```bash
poetry run python scripts/precompute_intent_embeddings.py
poetry run intentifier type "How far is Mysore from here?"
```

Default embedder (W2+): Hugging Face `sentence-transformers/all-MiniLM-L6-v2` (`EMBEDDER=hf`).  
`OPENAI_API_KEY` is only required when `EMBEDDER=openai_compat`.

## Spec

See [docs/specification/README.md](docs/specification/README.md).
