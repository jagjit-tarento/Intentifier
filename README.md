# Intentifier

CLI tool to **benchmark intent identification** via embedding centroids and pluggable comparison metrics.

**Status:** Spec for [INIT-INTENTIFIER-001](docs/specification/product/INIT-INTENTIFIER-001.md) — application code lands in waves W0–W5 after Spec acceptance.

## Spec (start here)

| Doc | Purpose |
|-----|---------|
| [docs/specification/README.md](docs/specification/README.md) | Spec index |
| [INIT-INTENTIFIER-001](docs/specification/product/INIT-INTENTIFIER-001.md) | Waves W0–W5 |
| [03-data-contracts](docs/specification/product/03-data-contracts.md) | File / env / artifact schemas |
| [Feasibility](docs/specification/reports/Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md) | Buildability |
| [Implementation plan](docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-001.md) | Tasks + §9 WorkManifest |
| [AGENTS.md](AGENTS.md) | Agent router |

## Planned usage (after W4)

```bash
cp .env.example .env
poetry install
poetry run python scripts/precompute_intent_embeddings.py
poetry run intentifier type "How far is Mysore from here?"
```

Default embedder: Hugging Face `sentence-transformers/all-MiniLM-L6-v2` (`EMBEDDER=hf`).

## License

TBD
