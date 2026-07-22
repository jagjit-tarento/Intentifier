# Implementation status (as-built)

**Ground truth** for what is live in this repo. Update in the **same PR** as code/test changes.

## Product capabilities

| Capability | Status | Wave |
|------------|--------|------|
| Poetry project + local Makefile gate | **Done** | W0 |
| Intent / sentence loaders + env config | **Done** | W1 |
| Pluggable embedders + precompute centroids | **Done** | W2 |
| Cosine-distance classify pipeline | **Done** | W3 |
| CLI type / select / random + Rich + TSV log | **Done** | W4 |
| Batch benchmark + run comparison summary | **Done** | W5 |
| Textual TUI replaces Typer CLI | Planned (W0 Spec **Accepted**) | W1–W5 (INIT-002) |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / local make gate | yes | n/a | W0 INIT-001 — **no GitHub Actions** |
| data + config load | yes | yes | W1 |
| embedders + precompute | yes | skip-or-pass | W2 |
| classify cosine | yes | skip-or-pass | W3 — `test_cosine` / `test_classify`; `verify_classify_fixture_intent` PASS or `VERIFY_HF=0` SKIP |
| CLI + results TSV | yes | skip-or-pass | W4 — Typer CLI (removed at INIT-002 W5) |
| batch benchmark | yes | skip-or-pass | W5 — library + CLI today; TUI batch in INIT-002 W4 |
| TUI (Textual) replaces CLI | — | — | INIT-002 W0 Spec Accepted; code not started; Pilot verify; Typer removed at W5 |

## Testing harness

Initiative: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md) (domain). Active surface INIT: [`INIT-INTENTIFIER-002`](../product/INIT-INTENTIFIER-002.md) (TUI-only; W0 Spec Accepted). Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/` |
| Local gate | `make check` + `make test` — **no GitHub Actions** |
| Live verify | `poetry run python -m tests.verify.verify_all` — requires `.env` |
| Overlap policy | Unit: synthetic vectors / FakeEmbedder / mocked `classify` for CLI; gold/summary math; verify: HF mini fixture or SKIP |
| Classify | `intentifier.classify.classify` — top-k=3; mismatch refuse (embedder/model/hash/method) |
| CLI | Typer `type` / `select --index` / `random --seed` / `batch`; Rich table; append `results/runs.tsv` |
| Batch | Optional gold (`sentence<TAB>intent_id`); `summary_<run_id>.tsv`; fixture gold for verify |
| HF stack | sentence-transformers + MiniLM |
| `.env` | Required; not committed |
| Artifacts | gitignored; precompute script W2 |
| Results | gitignored; `runs.tsv` + `summary_*.tsv` (W4–W5) |

## Deferred

| Item | Reason |
|------|--------|
| GitHub Actions CI | Eng decision |
| Live OpenAI verify | deferred |
| Additional comparison metrics | v1 non-goal |
| Description in centroid | ADR-002 |
| Interactive select without `--index` | verify needs non-interactive flags |
| Committed `data/sentences_gold.tsv` | optional; fixture gold used in verify |
