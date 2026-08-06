# Intentifier

Local **Textual TUI** (and library) for benchmarking hierarchical intent identification: probe embeddings vs precomputed capability → intent centroids, constrained arg extract (incl. Latin Hinglish / open-place frames), PlaceResolve, and confidence-gated tool invoke vs soft-fail structured LLM repair.

Requires **Python 3.11+** and [Poetry](https://python-poetry.org/).

## Setup

```bash
git clone git@github.com:anshita-tarento/Intentifier.git
cd Intentifier
poetry install
cp -n .env.example .env
poetry run python scripts/precompute_intent_embeddings.py
```

Precompute writes `artifacts/intent_centroids.npz` + `artifacts/meta.json` (gitignored). Artifacts must be **schema_version 2**. Re-run after changing `EMBEDDER` / `EMBEDDING_MODEL` or `data/intents.yaml`, then restart the TUI (no hot-reload).

## Run

```bash
poetry run intentifier
# or: poetry run python -m intentifier
```

Keys: **Type** `t` · **Select** `s` · **Random** `r` · **Batch** `b` · quit `q`.

With `TUI_PRELOAD=1` (default), the embedder and artifacts warm-load before the app starts. Home shows `ready` when warm; probes are gated until then. Set `TUI_PRELOAD=0` to skip. Type / Select / Random / Batch share that session and append `results/runs.tsv` (plus batch `summary_*`). On **Type**, `route=ask` prompts for one follow-up that merges into sticky-intent slots (INIT-010 W5); Select stays single-shot.

## Config

Copy `.env.example` → `.env`. Important knobs:

| Variable | Role |
|----------|------|
| `EMBEDDER` / `EMBEDDING_MODEL` | `hf` (default MiniLM) or `openai_compat` |
| `TUI_PRELOAD` | Warm-load session at startup (`1` / `0`) |
| `EXTRACT_ENGINE` | `regex` (default), `hybrid` (regex-first / spaCy-on-miss), or `spacy` |
| `ROUTE_*` | Confidence gate, margins, boost, abstain |
| `TOOL_PORT` | Tool invoke (`fake` by default) |
| `PLACE_RESOLVE_PORT` | Place alias resolve (`fake` local gazetteer; cloud later) |
| `LLM_PORT` / `LLM_MODEL` | Structured LLM repair / knowledge (`fake` or `openai_compat`) |
| `VERIFY_HF` | Live HF verify (`0` skips download/encode) |

Optional spaCy extract (INIT-009 trial):

```bash
poetry install --with spacy
poetry run python -m spacy download en_core_web_sm
# then set EXTRACT_ENGINE=spacy in .env
```

Full contract: [docs/specification/product/03-data-contracts.md](docs/specification/product/03-data-contracts.md).

## Verify

```bash
make check
make test
VERIFY_HF=0 poetry run python -m tests.verify.verify_all
# Full live (needs HF / optional LLM):
poetry run python -m tests.verify.verify_all
```

Feature map: [tests/README.md](tests/README.md).

## Data

| Path | Purpose |
|------|---------|
| `data/intents.yaml` | Schema v2 capabilities → intents + examples |
| `data/arg_schemas.yaml` | Per-intent arg schemas (SSOT for extract) |
| `data/sentences.txt` | Probe bank |
| `tests/fixtures/` | Mini fixtures for unit / live verify |

`artifacts/` and `results/` are local-only (gitignored). After upgrading past capability columns, delete or rename an old `results/runs.tsv` so the new header is written cleanly.

## Library

Domain APIs (`classify`, `classify_and_extract`, `run_batch`, loaders, route / tool / LLM ports) are for the TUI and tests. There is **no** Typer/Click CLI.

## Spec

Product truth: [docs/specification/README.md](docs/specification/README.md).  
As-built: [docs/specification/as-built/implementation-status.md](docs/specification/as-built/implementation-status.md).

Initiatives **INIT-INTENTIFIER-001** through **012** are Done (India production NLU closed). No active INIT.
