# Tests

Feature map and verify inventory for Intentifier. Must stay aligned with [as-built](../docs/specification/as-built/implementation-status.md).

**Initiative:** [INIT-INTENTIFIER-001](../docs/specification/product/INIT-INTENTIFIER-001.md)

## Layout

| Path | Role |
|------|------|
| `tests/unit/` | Mocked unit tests — collected by `make test` |
| `tests/verify/` | Live / scripted verify — **not** pytest-collected |
| `tests/fixtures/` | Mini intent banks / sentences / gold (e.g. `intents_mini.yaml`) |

## Prerequisites

```bash
cp -n .env.example .env
poetry install
```

## Commands

```bash
make check
make test
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture
VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent
VERIFY_HF=0 poetry run python -m tests.verify.verify_cli_classify_paths
VERIFY_HF=0 poetry run python -m tests.verify.verify_batch_benchmark_tsv
VERIFY_HF=1 poetry run python -m tests.verify.verify_batch_benchmark_tsv
poetry run python -m tests.verify.verify_all
```

**CI:** none — local Makefile gate only.

## Feature map

| Capability | Unit | Verify | Skip policy |
|------------|------|--------|-------------|
| Scaffold / local make gate | `test_smoke_import.py` | none | none |
| Intents + sentences load | `test_intents.py`, `test_sentences.py` | `verify_data_load_counts` | none |
| Env config | `test_config.py` | via Settings in verify | none |
| Centroid math | `test_centroid.py` | — | — |
| Artifacts IO | `test_artifacts.py` | part of HF verifies | — |
| HF embedder | — | `verify_precompute_hf_fixture` | `VERIFY_HF=0` SKIP |
| OpenAI-compat embedder | `test_embedders.py` mocked | none | — |
| Cosine classify | `test_cosine.py`, `test_classify.py` | `verify_classify_fixture_intent` | `VERIFY_HF=0` SKIP |
| CLI + TSV logging | `test_logging_tsv.py`, `test_cli_args.py` | `verify_cli_classify_paths` | `VERIFY_HF=0` SKIP |
| Batch + gold + summary | `test_gold.py`, `test_batch_summary.py`, `test_cli_args.py` | `verify_batch_benchmark_tsv` | `VERIFY_HF=0` SKIP |

## Verify inventory

| Script | Wave | Status |
|--------|------|--------|
| `verify_data_load_counts` | W1 | **live** |
| `verify_precompute_hf_fixture` | W2 | **live** (PASS or SKIP) |
| `verify_classify_fixture_intent` | W3 | **live** (PASS or SKIP) |
| `verify_cli_classify_paths` | W4 | **live** (PASS or SKIP) |
| `verify_batch_benchmark_tsv` | W5 | **live** (PASS or SKIP) |
| `verify_all` aggregator | W1+ | **live** |
