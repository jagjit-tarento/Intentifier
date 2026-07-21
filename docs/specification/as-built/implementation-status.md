# Implementation status (as-built)

**Ground truth** for what is live in this repo. Update in the **same PR** as code/test changes.

## Product capabilities

| Capability | Status | Wave |
|------------|--------|------|
| Poetry project + local Makefile gate | **Done** | W0 |
| Intent / sentence loaders + env config | **Done** | W1 |
| Pluggable embedders + precompute centroids | Not started | W2 |
| Cosine-distance classify pipeline | Not started | W3 |
| CLI type / select / random + Rich + TSV log | Not started | W4 |
| Batch benchmark + run comparison summary | Not started | W5 |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / local make gate | yes | n/a | W0 — smoke import; **no GitHub Actions** |
| data + config load | yes | yes | W1 — `test_intents` / `test_sentences` / `test_config`; `verify_data_load_counts` |
| embedders + precompute | — | — | W2; HF verify may skip via `VERIFY_HF=0` |
| classify cosine | — | — | W3 |
| CLI + results TSV | — | — | W4 |
| batch benchmark | — | — | W5 |

## Testing harness

Initiative: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md). Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/`; `testpaths = ["tests/unit"]` in `pyproject.toml` |
| Local gate | `make check` (ruff) + `make test` (pytest unit) — **no GitHub Actions** |
| Live verify | `poetry run python -m tests.verify.verify_all` — requires repo-root `.env` (`cp .env.example .env`) |
| Overlap policy | Unit: schema/config edges; verify: counts on committed `data/` only |
| Data seed | `data/intents.yaml` (45 intents), `data/sentences.txt` (40 probes) |
| Duplicate examples | **Dedupe + warn** (keep first) — W1 |
| `.env` | **Required** for Settings / verify; not committed |

## Deferred

| Item | Reason |
|------|--------|
| GitHub Actions CI | Eng decision — local Makefile gate only |
| Additional comparison metrics | Explicit non-goal for v1; plugin seam only |
| Description text in centroid | ADR-002 |
| Full launchpad harness submodules | Optional |
| torch / sentence-transformers | Start W2 |
| `OPENAI_API_KEY` when `EMBEDDER=hf` | Not required (W1+) |
