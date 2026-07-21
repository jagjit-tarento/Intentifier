# Feasibility report — INIT-INTENTIFIER-001 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-001 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-21 |
| Branch | `feature/INIT-INTENTIFIER-001-w4-cli-logging` (W4 code present, **uncommitted**; `main` HEAD W3 `@e11d872`) |
| Review scope | **W5 only** — batch benchmark over sentence bank + optional gold + summary TSV |
| Canon | contracts §2 gold + §5 summary; INIT S6/S7; plan Phase W5 (outline) |

## Summary

**W5 is buildable** once **W4 lands** (Typer CLI + `logging_tsv` + `classify`). Expected gaps: no `batch` command, no gold loader, no summary writer, no `verify_batch_benchmark_tsv`, no `data/sentences_gold.tsv`. Contracts already define optional gold (`sentence<TAB>intent_id`) and `results/summary_<run_id>.tsv` at a high level. **0 Critical** for planning. Process gap: Phase W5 is outline-only — expand with `/spec-implementation-plan` before coding. Design risks: underspecified summary columns; gold join rules; live batch over full bank is slow — reuse mini fixture + `VERIFY_HF=0` SKIP.

**Findings:** 7 total (0 Critical, 3 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 11 modules incl. CLI/TSV (`test_cli_args`, `test_logging_tsv`); no batch/summary/gold | `tests/unit/`; `pyproject.toml` `testpaths=["tests/unit"]` |
| Live verify | W1–W4 registered; `verify_batch_benchmark_tsv` **absent** | `tests/verify/verify_all.py` L8–13; `tests/README.md` L61 |
| As-built | W0–W4 **Done** (on this branch tree); W5 **Not started** | `implementation-status.md` L9–14, L25 |
| W4 prerequisite | CLI/TSV exist in working tree but **not committed** | `git status` untracked `cli.py` / `logging_tsv.py`; HEAD still W3 |
| Gold data | No `data/sentences_gold.tsv` | `data/` has only `intents.yaml`, `sentences.txt` |
| Reuse | `classify()`, `append_run(..., gold_intent=, correct=)`, SentenceBank | `src/intentifier/classify.py`, `logging_tsv.py`, `data/sentences.py` |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| INIT W5 / S6 | Batch mode + summary; accuracy when gold | none | planned accuracy math | `verify_batch_benchmark_tsv` planned | **gap** |
| contracts §2 | Optional `data/sentences_gold.tsv` | file absent; no loader | — | — | **gap** |
| contracts §5 | `input_mode=batch`; gold/correct columns; `summary_<run_id>.tsv` | TSV columns exist; gold always `""` in CLI; no summary file | `test_logging_tsv` (empty gold OK) | — | **partial** |
| INIT L115 | Unit: accuracy math; Verify: fixture bank → TSV + summary | none | none | none | **gap** |
| 00-service-profile | In-scope CLI lists type/select/random only | L18 omits batch | — | — | **drift** |
| As-built W5 | Not started | aligned | — | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W5 is outline-only** — need TASK/FILE/TEST before coding. | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-001.md) L115–117; DEP still “W4 (next)” L130 |
| SF2 | F5/F10 | **W4 not committed/merged** — W5 implementation blocked until W4 lands on base branch. As-built marks W4 Done on this working tree only. | `git status` untracked CLI; HEAD `e11d872` W3; as-built L13 |
| SF3 | F6 | `00-service-profile` in-scope CLI omits **batch** while INIT S6/W5 require it — docs drift. | [00-service-profile.md](../product/00-service-profile.md) L18 vs INIT L102, L160 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Unit: summary aggregation + gold accuracy math (no HF). Verify: mini fixture bank → `runs.tsv` batch rows + `summary_*.tsv` (or SKIP). Do not re-test cosine edges. | INIT L115, L124 overlap rule |
| V2 | F8 | Live batch embeds N probes — lock **PASS or SKIP** via `VERIFY_HF=0`; keep verify bank small (fixture sentences, not full 40). | W2–W4 precedent; as-built skip-or-pass |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No batch CLI / gold loader / summary module — correct pre-W5. | `src/intentifier/cli.py` commands type/select/random only |
| G2 | F10 | Summary schema underspecified: “per-intent counts and overall accuracy” — no column list / `run_id` format. | contracts §5 L136 |

## Impact surface (W5 implementation)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Gold load | `src/intentifier/data/gold.py` (or extend sentences) | `test_gold.py` |
| Batch + summary | `src/intentifier/batch.py` or CLI-local helpers | `test_batch_summary.py` (accuracy math) |
| CLI | `src/intentifier/cli.py` — `batch` command | `test_cli_args.py` (mock classify) |
| TSV | reuse `logging_tsv.append_run` with gold/correct | extend `test_logging_tsv` |
| Optional seed | `data/sentences_gold.tsv` and/or `tests/fixtures/` | verify only |
| Verify | `tests/verify/verify_batch_benchmark_tsv.py` + `verify_all` | HF SKIP policy |
| Docs | as-built W5; tests README; README batch usage; optionally 00-service-profile | same PR |

**Not in W5:** new comparison metrics; OpenAI live verify; GitHub Actions; interactive UX.

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Full-bank HF batch too slow for verify | Mini sentence list + fixture intents; `VERIFY_HF=0` SKIP |
| A2 | Gold sentence join ambiguous (whitespace/case) | Lock exact match after strip; unit-test mismatches → empty gold |
| A3 | Summary columns undefined → flaky verify | Lock columns in plan (e.g. intent_id, n, n_correct, accuracy + overall row) |
| A4 | W4 unmerged | Commit/push/merge W4 before W5 branch from updated base |
| A5 | Optional gold absent | Spec already: predictions-only, no accuracy — verify both paths or gold-present path only |

## Recommended spec / plan edits

- Expand Phase W5 TASK/FILE/TEST (`/spec-implementation-plan` W5).
- Add **batch** to `00-service-profile` in-scope CLI (or explicitly “W5”).
- Normative summary TSV columns + `run_id` generation (ISO timestamp or UUID).
- Document gold match rule and optional `--gold` / default `data/sentences_gold.tsv`.
- Land W4 on `main` before opening W5 PR.

## PM questions

### Blocking

_None for starting W5 **planning** after W4 is committed, under defer assumptions below._

### Defer

1. **CLI shape:** `intentifier batch` with optional `--gold PATH` (default `data/sentences_gold.tsv` if present)? *(Assumption: **yes**.)*
2. **Summary schema:** lock columns e.g. `intent_id`, `count`, `correct_count`, `accuracy` + overall row; `run_id` = UTC timestamp slug? *(Assumption: **yes** — finalize in plan.)*
3. **Gold join:** exact string match after `strip()`? *(Assumption: **yes**.)*
4. **W5 merge with `VERIFY_HF=0` SKIP** on batch verify (units still green)? *(Assumption: **yes**.)*
5. Expand W5 implementation plan before code? *(Assumption: **yes**.)*
6. Commit a seed `data/sentences_gold.tsv`, or fixture-only for verify? *(Assumption: **fixture-only** OK; optional seed later.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W0–W4 present on branch tree; W5 absent |
| F2 Spec → service map | FAIL (gap) | No batch/gold/summary modules — expected |
| F3 Spec → verify map | FAIL (gap) | `verify_batch_benchmark_tsv` planned only |
| F4 Spec → unit map | FAIL (gap) | No batch/summary units — expected |
| F5 As-built drift | PASS / note | W5 Not started aligned; W4 Done only in uncommitted tree |
| F6 Docs drift | FAIL | SF1 thin W5 plan; SF3 service-profile omits batch |
| F7 Overlap risk | PASS (guidance) | V1 unit math vs verify happy path |
| F8 CI vs live boundary | FAIL (clarify) | V2 HF skip for batch verify |
| F9 Cross-service | SKIPPED | N/A — local CLI only |
| F10 Assumptions | FAIL | G2 summary schema; A2 gold join; SF2 W4 land |
| F11 Effort drivers | PASS | Loop N embeds; gold join; summary agg; fixture verify |
| F12 PM questions | PASS | Defer Q1–Q6; no blockers for planning |

**W5 start recommendation:** **Go** for `/spec-implementation-plan` W5 after **W4 commit/merge**, under defer assumptions Q1–Q5.
