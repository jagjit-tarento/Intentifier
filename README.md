# Intentifier

CLI tool to **benchmark intent identification** via embedding centroids and pluggable comparison metrics.

**Initiative:** [INIT-INTENTIFIER-001](docs/specification/product/INIT-INTENTIFIER-001.md) — W0 scaffold landed; classify/CLI in later waves.

## Setup

```bash
poetry install
cp .env.example .env   # optional until W1+
```

## Local gate (no GitHub Actions)

```bash
make check   # ruff
make test    # pytest tests/unit/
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

## Spec

See [docs/specification/README.md](docs/specification/README.md).
