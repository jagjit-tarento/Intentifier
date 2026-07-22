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
| Textual TUI replaces Typer CLI | **In progress** (W1–W4 Done) | W1–W5 (INIT-002) |
| TUI Type probe → classify + TSV | **Done** | INIT-002 W2 |
| TUI Select + Random → classify + TSV | **Done** | INIT-002 W3 |
| TUI Batch progress + summary | **Done** | INIT-002 W4 |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / local make gate | yes | n/a | INIT-001 W0 — **no GitHub Actions** |
| data + config load | yes | yes | INIT-001 W1 |
| embedders + precompute | yes | skip-or-pass | INIT-001 W2 |
| classify cosine | yes | skip-or-pass | INIT-001 W3 |
| CLI + results TSV | yes | skip-or-pass | INIT-001 W4 — Typer module kept for verify until INIT-002 W5 |
| batch benchmark | yes | skip-or-pass | INIT-001 W5 |
| TUI scaffold (Textual Home) | yes | yes | INIT-002 W1 — `test_tui_app` / `verify_tui_app_boots` (no HF) |
| TUI Type classify + TSV | yes | skip-or-pass | INIT-002 W2 — `test_tui_type` / `verify_tui_type_classify` |
| TUI Select + Random + TSV | yes | skip-or-pass | INIT-002 W3 — `test_tui_select_random` / `verify_tui_select_random` |
| TUI Batch progress + summary | yes | skip-or-pass | INIT-002 W4 — `test_tui_batch` / `verify_tui_batch_summary` |

## Testing harness

Initiative: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md) (domain). Active surface INIT: [`INIT-INTENTIFIER-002`](../product/INIT-INTENTIFIER-002.md) (TUI-only; W4 Batch Done). Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/` (includes async Textual Pilot via pytest-asyncio) |
| Local gate | `make check` + `make test` — **no GitHub Actions** |
| Live verify | `poetry run python -m tests.verify.verify_all` — `.env` for HF; TUI boot no HF; type/select/random/batch TUI verifies HF-skippable |
| Overlap policy | Domain units: FakeEmbedder / gold / summary math; CLI verifies until W5; TUI: Pilot + mocked domain; no cosine/summary-formula re-assert in TUI verify |
| Classify | `intentifier.classify.classify` — top-k=3; mismatch refuse |
| Shared pipeline | `intentifier.pipeline.classify_and_log` — TUI + CLI |
| Batch | `run_batch` + optional `on_progress`; optional gold; `summary_<run_id>.tsv` |
| Probe helpers | `intentifier.probes.pick_by_index` / `pick_random` |
| Entrypoint | `intentifier` → Textual `IntentifierApp`; Typer `cli.py` not the console script |
| TUI | Home + Type + Select + Random + Batch |
| HF stack | sentence-transformers + MiniLM |
| `.env` | Required for classify/batch; not committed |
| Artifacts / results | gitignored |

## Deferred

| Item | Reason |
|------|--------|
| GitHub Actions CI | Eng decision |
| Live OpenAI verify | deferred |
| Additional comparison metrics | v1 non-goal |
| Description in centroid | ADR-002 |
| Interactive select without `--index` | verify needs non-interactive flags |
| Committed `data/sentences_gold.tsv` | optional; fixture gold used in verify |
| Mid-batch cancel | deferred polish |
| Remove Typer CLI | INIT-002 W5 |
