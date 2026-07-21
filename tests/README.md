# Tests

Feature map and verify inventory for Intentifier. Must stay aligned with [as-built](../docs/specification/as-built/implementation-status.md).

**Initiative:** [INIT-INTENTIFIER-001](../docs/specification/product/INIT-INTENTIFIER-001.md)

## Layout

| Path | Role |
|------|------|
| `tests/unit/` | Mocked unit tests — collected by `make test` |
| `tests/verify/` | Live / scripted verify — **not** pytest-collected |
| `tests/fixtures/` | Small intent/sentence fixtures (populated W2+) |

## Commands

```bash
make check    # ruff check + ruff format --check
make test     # pytest tests/unit/ only
poetry run python -m tests.verify.verify_all   # after W1+
```

**CI:** none — local Makefile gate only.

## Feature map

| Capability | Unit | Verify | Skip policy |
|------------|------|--------|-------------|
| Scaffold / local make gate | `test_smoke_import.py` (W0) | none — `make check && make test` | none |
| Intents + sentences load | schema validation | print counts | none |
| Env config | invalid env errors | load `.env.example` defaults | none |
| Centroid math | fake embedder | — | — |
| HF embedder | mocked encode | precompute MiniLM on fixture | `VERIFY_HF=0` → skip exit 0 |
| OpenAI-compat embedder | mocked HTTP | optional live | skip if no `OPENAI_API_KEY` |
| Cosine classify | known vectors | fixture string → intent | none |
| CLI type/select/random | arg parsing | scripted CLI | none |
| Results TSV | row schema | append + readback | none |
| Batch benchmark | summary aggregation | fixture bank | none |

## Verify inventory (planned)

| Script | Wave |
|--------|------|
| `verify_data_load_counts` | W1 |
| `verify_precompute_hf_fixture` | W2 |
| `verify_classify_fixture_intent` | W3 |
| `verify_cli_classify_paths` | W4 |
| `verify_batch_benchmark_tsv` | W5 |
| `verify_all` aggregator | W1+ |

Update this table when scripts land.
