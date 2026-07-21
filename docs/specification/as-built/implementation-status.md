# Implementation status (as-built)

**Ground truth** for what is live in this repo. Update in the **same PR** as code/test changes.

*Greenfield — Spec PR only. No application code yet.*

## Product capabilities

| Capability | Status | Wave |
|------------|--------|------|
| Poetry project + Makefile CI gate | Not started | W0 |
| Intent / sentence loaders + env config | Not started | W1 |
| Pluggable embedders + precompute centroids | Not started | W2 |
| Cosine-distance classify pipeline | Not started | W3 |
| CLI type / select / random + Rich + TSV log | Not started | W4 |
| Batch benchmark + run comparison summary | Not started | W5 |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / CI | — | — | W0 |
| data + config load | — | — | W1 |
| embedders + precompute | — | — | W2; HF verify may skip via `VERIFY_HF=0` |
| classify cosine | — | — | W3 |
| CLI + results TSV | — | — | W4 |
| batch benchmark | — | — | W5 |

## Testing harness

Initiative: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md) — Spec. Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/` (planned `testpaths = ["tests/unit"]` in W0) |
| CI gate | `make check` + `make test` (W0) |
| Local gate | Same as CI — no live network required for unit tests |
| Live verify | `poetry run python -m tests.verify.verify_all` (W1+) — not CI |
| Overlap policy | Pure math / parsing / config branches in unit; live embedder + CLI happy paths in verify |

## Deferred

| Item | Reason |
|------|--------|
| Additional comparison metrics | Explicit non-goal for v1; plugin seam only |
| Description text in centroid | ADR-002 |
| Full launchpad harness submodules | Optional; local profile may land in W0 |
