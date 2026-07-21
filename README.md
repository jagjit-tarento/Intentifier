# Intentifier

CLI tool to **benchmark intent identification** via embedding centroids and pluggable comparison metrics.

**Initiative:** [INIT-INTENTIFIER-001](docs/specification/product/INIT-INTENTIFIER-001.md) — W0–W3 landed; CLI in W4.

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

## Precompute + classify (W2–W3)

```bash
poetry run python scripts/precompute_intent_embeddings.py
# writes artifacts/intent_centroids.npz + artifacts/meta.json (gitignored)

poetry run python - <<'PY'
from pathlib import Path
from intentifier.config import Settings
from intentifier.classify import classify

settings = Settings.load(Path(".env"))
pred = classify(
    "How far is Mysore from here?",
    settings=settings,
    artifacts_dir=Path(settings.artifacts_dir),
)
print(pred.intent_id, pred.distance, pred.top_k)
PY
```

Uses `EMBEDDER` / `EMBEDDING_MODEL` from `.env`. Default: Hugging Face MiniLM (`EMBEDDER=hf`).  
`OPENAI_API_KEY` is only required when `EMBEDDER=openai_compat`.  
Classify refuses mismatched artifacts (re-precompute after model/intents changes).

## Verify

```bash
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture
VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent
VERIFY_HF=1 poetry run python -m tests.verify.verify_classify_fixture_intent
poetry run python -m tests.verify.verify_all
```

## Data

- `data/intents.yaml` — known intents + examples (45 intents)
- `data/sentences.txt` — probe bank for select/random (W4)
- `tests/fixtures/intents_mini.yaml` — tiny bank for HF verify

```bash
python3 scripts/convert_intent_definitions.py /path/to/intent_definitions.txt
```

## Planned CLI (W4)

```bash
poetry run intentifier type "How far is Mysore from here?"
```

## Spec

See [docs/specification/README.md](docs/specification/README.md).
