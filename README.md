# Intentifier

CLI tool to **benchmark intent identification** via embedding centroids and pluggable comparison metrics.

**Initiative:** [INIT-INTENTIFIER-001](docs/specification/product/INIT-INTENTIFIER-001.md) — W0–W5 landed (INIT closed for v1 cosine path).

## Setup

```bash
poetry install
cp .env.example .env   # required
```

## Local gate (no GitHub Actions)

```bash
make check
make test
```

## Precompute

```bash
poetry run python scripts/precompute_intent_embeddings.py
# writes artifacts/intent_centroids.npz + artifacts/meta.json (gitignored)
```

Uses `EMBEDDER` / `EMBEDDING_MODEL` from `.env`. Default: Hugging Face MiniLM (`EMBEDDER=hf`).  
`OPENAI_API_KEY` is only required when `EMBEDDER=openai_compat`.  
Changing embedder/model requires **re-precompute** before classify/batch (mismatch refused).

## CLI

```bash
poetry run intentifier type "How far is Mysore from here?"
poetry run intentifier select --index 0
poetry run intentifier random --seed 42
poetry run intentifier batch
poetry run intentifier batch --gold tests/fixtures/sentences_gold_mini.tsv \
  --sentences tests/fixtures/sentences_mini.txt
```

Single-probe modes print a Rich table and append `results/runs.tsv`.  
`batch` classifies the sentence bank, optionally scores against gold (`sentence<TAB>intent_id`), and writes `results/summary_<run_id>.tsv`. Default gold path `data/sentences_gold.tsv` is used when present.

## Verify

```bash
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture
VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent
VERIFY_HF=0 poetry run python -m tests.verify.verify_cli_classify_paths
VERIFY_HF=0 poetry run python -m tests.verify.verify_batch_benchmark_tsv
VERIFY_HF=1 poetry run python -m tests.verify.verify_batch_benchmark_tsv
poetry run python -m tests.verify.verify_all
```

## Data

- `data/intents.yaml` — known intents + examples (45 intents)
- `data/sentences.txt` — probe bank for select/random/batch
- `data/sentences_gold.tsv` — optional gold labels for batch (not required in repo)
- `tests/fixtures/` — mini intents / sentences / gold for HF verify

```bash
python3 scripts/convert_intent_definitions.py /path/to/intent_definitions.txt
```

## Spec

See [docs/specification/README.md](docs/specification/README.md).
