# Implementation status (as-built)

**Ground truth** for what is live in this repo. Update in the **same PR** as code/test changes.

## Product capabilities

| Capability | Status | Wave |
|------------|--------|------|
| Poetry project + local Makefile gate | **Done** | W0 |
| Intent / sentence loaders + env config | **Done** | W1 |
| Pluggable embedders + precompute centroids | **Done** | W2 |
| Cosine-distance classify pipeline | Not started | W3 |
| CLI type / select / random + Rich + TSV log | Not started | W4 |
| Batch benchmark + run comparison summary | Not started | W5 |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / local make gate | yes | n/a | W0 — **no GitHub Actions** |
| data + config load | yes | yes | W1 |
| embedders + precompute | yes | skip-or-pass | W2 — units mocked; `verify_precompute_hf_fixture` PASS or `VERIFY_HF=0` SKIP |
| classify cosine | — | — | W3 |
| CLI + results TSV | — | — | W4 |
| batch benchmark | — | — | W5 |

## Testing harness

Initiative: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md). Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/`; `testpaths = ["tests/unit"]` |
| Local gate | `make check` + `make test` — **no GitHub Actions** |
| Live verify | `poetry run python -m tests.verify.verify_all` — requires `.env` |
| Overlap policy | Unit: fake embedder / mocked HTTP; verify: real HF on mini fixture or SKIP |
| HF stack | `sentence-transformers` + MiniLM (installed); CUDA torch wheels may pull on resolve — runtime CPU OK |
| Duplicate examples | Dedupe + warn (W1) |
| `.env` | Required; not committed |
| Artifacts | Local `artifacts/` gitignored; `scripts/precompute_intent_embeddings.py` |

## Deferred

| Item | Reason |
|------|--------|
| GitHub Actions CI | Eng decision |
| Cosine classify | W3 |
| Live OpenAI verify | W2 = unit-mock only |
| Additional comparison metrics | v1 non-goal |
| Description in centroid | ADR-002 |
