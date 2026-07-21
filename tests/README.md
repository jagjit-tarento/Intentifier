# Tests

Feature map and verify inventory for Intentifier. Must stay aligned with [as-built](../docs/specification/as-built/implementation-status.md).

**Initiative:** [INIT-INTENTIFIER-001](../docs/specification/product/INIT-INTENTIFIER-001.md)

## Layout

| Path | Role |
|------|------|
| `tests/unit/` | Mocked unit tests — collected by `make test` |
| `tests/verify/` | Live / scripted verify — **not** pytest-collected |
| `tests/fixtures/` | Mini intent banks (e.g. `intents_mini.yaml`) |

## Prerequisites

```bash
cp -n .env.example .env   # required
poetry install
```

## Commands

```bash
make check
make test
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture   # skip OK for merge
VERIFY_HF=1 poetry run python -m tests.verify.verify_precompute_hf_fixture   # live MiniLM
poetry run python -m tests.verify.verify_all
```

**CI:** none — local Makefile gate only.

## Feature map

| Capability | Unit | Verify | Skip policy |
|------------|------|--------|-------------|
| Scaffold / local make gate | `test_smoke_import.py` | none | none |
| Intents + sentences load | `test_intents.py`, `test_sentences.py` | `verify_data_load_counts` | none |
| Env config | `test_config.py` | via Settings in verify | none |
| Centroid math | `test_centroid.py` (fake embedder) | — | — |
| Artifacts IO | `test_artifacts.py` | part of HF verify | — |
| HF embedder | import path via factory (live in verify) | `verify_precompute_hf_fixture` | `VERIFY_HF=0` → SKIP exit 0 |
| OpenAI-compat embedder | `test_embedders.py` mocked HTTP | none in W2 | — |
| Cosine classify | planned W3 | planned W3 | — |
| CLI / TSV / batch | planned W4–W5 | planned W4–W5 | — |

## Verify inventory

| Script | Wave | Status |
|--------|------|--------|
| `verify_data_load_counts` | W1 | **live** |
| `verify_precompute_hf_fixture` | W2 | **live** (PASS or SKIP) |
| `verify_all` aggregator | W1+ | **live** |
| `verify_classify_fixture_intent` | W3 | planned |
| `verify_cli_classify_paths` | W4 | planned |
| `verify_batch_benchmark_tsv` | W5 | planned |
