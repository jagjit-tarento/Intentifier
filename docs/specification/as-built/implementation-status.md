# Implementation status (as-built)

**Ground truth** for what is live in this repo. Update in the **same PR** as code/test changes.

## Product capabilities

| Capability | Status | Wave |
|------------|--------|------|
| Poetry project + local Makefile gate | **Done** | W0 |
| Intent / sentence loaders + env config | **Done** | W1 |
| Pluggable embedders + precompute centroids | **Done** | W2 |
| Cosine-distance classify pipeline | **Done** | W3 |
| CLI type / select / random + Rich + TSV log | Not started | W4 |
| Batch benchmark + run comparison summary | Not started | W5 |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / local make gate | yes | n/a | W0 — **no GitHub Actions** |
| data + config load | yes | yes | W1 |
| embedders + precompute | yes | skip-or-pass | W2 |
| classify cosine | yes | skip-or-pass | W3 — `test_cosine` / `test_classify`; `verify_classify_fixture_intent` PASS or `VERIFY_HF=0` SKIP |
| CLI + results TSV | — | — | W4 |
| batch benchmark | — | — | W5 |

## Testing harness

Initiative: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md). Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/` |
| Local gate | `make check` + `make test` — **no GitHub Actions** |
| Live verify | `poetry run python -m tests.verify.verify_all` — requires `.env` |
| Overlap policy | Unit: synthetic vectors / FakeEmbedder; verify: HF mini fixture classify or SKIP |
| Classify | `intentifier.classify.classify` — top-k=3; mismatch refuse (embedder/model/hash/method) |
| HF stack | sentence-transformers + MiniLM |
| `.env` | Required; not committed |
| Artifacts | gitignored; precompute script W2 |

## Deferred

| Item | Reason |
|------|--------|
| GitHub Actions CI | Eng decision |
| CLI / Rich / TSV | W4 |
| Batch / gold | W5 |
| Live OpenAI verify | deferred |
| Additional comparison metrics | v1 non-goal |
| Description in centroid | ADR-002 |
