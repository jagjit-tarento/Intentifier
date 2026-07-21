---
goal: INIT-INTENTIFIER-001 — implementation plan (W5 executable slice)
initiative: INIT-INTENTIFIER-001
status: Planned
date_created: 2026-07-21
updated: 2026-07-21
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-001.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-001.md
---

# Implementation plan — INIT-INTENTIFIER-001

**Base branch:** `main` (after **W4 merge**).  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

**Active slice:** **W5** (W0–W4 **Done** on `feature/INIT-INTENTIFIER-001-w4-cli-logging` working tree; land W4 before opening W5).

## Locked decisions

| Topic | Decision |
|-------|----------|
| GitHub Actions | Not required |
| Prerequisite | **W4 committed/merged** (CLI + `logging_tsv` + Typer entry) |
| CLI | Typer `batch` command; optional `--gold PATH` |
| Default gold path | `data/sentences_gold.tsv` — use if file exists and `--gold` omitted; else predictions-only |
| Gold join | Exact match after `strip()` on sentence text |
| Gold seed | **Fixture-only** for verify (`tests/fixtures/`); no required committed `data/sentences_gold.tsv` |
| Runs TSV | Each probe → `append_run(..., input_mode="batch", gold_intent=…, correct=true\|false\|"")` |
| Summary file | `results/summary_<run_id>.tsv` |
| `run_id` | UTC slug `YYYYMMDDTHHMMSSZ` (filesystem-safe) |
| Summary columns | `intent_id`, `count`, `correct_count`, `accuracy` — one row per predicted intent; final row `intent_id=__overall__` with totals (accuracy empty if no gold) |
| Accuracy | Only when gold present for that probe; overall = correct/labeled; unlabeled probes excluded from accuracy denom |
| Rich | Print batch summary table (counts + overall accuracy if any gold) |
| W5 verify | Mini fixture bank + optional gold → runs + summary; **PASS or SKIP** (`VERIFY_HF=0`) |
| W5 units | Gold parse/join; summary/accuracy math; CLI `batch` with mocked `classify` — **no network** |
| Docs | Fix `00-service-profile` in-scope to include batch |
| Out of W5 | New metrics; OpenAI live verify; GitHub Actions; interactive UX |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 … W4 | INIT | Scaffold → CLI/TSV | **Done** (land W4 first) |
| REQ-W5 | INIT W5; S6/S7; contracts §2 gold + §5 | Batch + optional gold + summary | **Active** |

---

## 2. Implementation phases

### Phases W0–W4 — **DONE** (prerequisite)

Reuse: `classify()`, `logging_tsv.append_run`, Typer `cli.py`, SentenceBank, Settings.

---

### Phase W5 — Batch benchmark — **EXECUTE NEXT**

**GOAL-W5:** `intentifier batch` over sentence bank; optional gold labels; append `runs.tsv` with gold/correct; write `summary_<run_id>.tsv`; Rich summary.

**Branch:** `feature/INIT-INTENTIFIER-001-w5-batch-benchmark` (from `main` **after W4 merge**)

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W5-01 | `data/gold.py` — load TSV `sentence<TAB>intent_id`; skip blank/`#`; reject duplicate sentences; map `dict[str, str]` keyed by stripped sentence | Unit roundtrip + error cases |
| TASK-W5-02 | `batch.py` — `run_batch(sentences, settings, gold_map\|None, run_id)` → for each sentence call `classify`, resolve gold via exact stripped key, set `correct` to `true`/`false`/``; `append_run` with `input_mode=batch`; aggregate summary rows; write `summary_<run_id>.tsv` | Units prove accuracy math without HF |
| TASK-W5-03 | Summary writer — header `intent_id\tcount\tcorrect_count\taccuracy`; per predicted intent; `__overall__` row | Fixture assertions |
| TASK-W5-04 | Typer `batch`: `--gold` optional Path; default path if exists else None; `--sentences` optional override else Settings; generate `run_id`; Rich table of summary | `poetry run intentifier batch --help` |
| TASK-W5-05 | Units: `test_gold.py`, `test_batch_summary.py`, extend `test_cli_args.py` (batch + mock classify) | `make test` green, no network |
| TASK-W5-06 | Fixture: `tests/fixtures/sentences_mini.txt` + `sentences_gold_mini.tsv` aligned to `intents_mini.yaml` examples | Files committed |
| TASK-W5-07 | `verify_batch_benchmark_tsv.py`: if `VERIFY_HF=0` SKIP; else precompute mini intents, batch over mini sentences **with gold**, assert exit 0, ≥N runs rows with `input_mode=batch`, summary file exists with `__overall__` and accuracy in (0,1] | PASS or SKIP |
| TASK-W5-08 | Register in `verify_all` | Aggregator includes W5 |
| TASK-W5-09 | As-built W5 Done; tests README; README batch examples; `00-service-profile` add batch to in-scope CLI | Docs updated |

**Explicitly out of W5:** new comparison engines; committing full `data/sentences_gold.tsv`; GitHub Actions.

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/data/gold.py` | create |
| FILE-W5-02 | `src/intentifier/batch.py` | create |
| FILE-W5-03 | `src/intentifier/cli.py` | edit — `batch` command |
| FILE-W5-04 | `tests/unit/test_gold.py` | create |
| FILE-W5-05 | `tests/unit/test_batch_summary.py` | create |
| FILE-W5-06 | `tests/unit/test_cli_args.py` | edit — batch cases |
| FILE-W5-07 | `tests/fixtures/sentences_mini.txt` | create |
| FILE-W5-08 | `tests/fixtures/sentences_gold_mini.tsv` | create |
| FILE-W5-09 | `tests/verify/verify_batch_benchmark_tsv.py` | create |
| FILE-W5-10 | `tests/verify/verify_all.py` | edit |
| FILE-W5-11 | as-built + `tests/README.md` + `README.md` + `00-service-profile.md` | edit |

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U | unit | `make check && make test` | Gold parse/join; summary/accuracy; CLI batch dispatch |
| TEST-W5-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_batch_benchmark_tsv` | SKIP exit 0 |
| TEST-W5-V-live | verify | `VERIFY_HF=1 poetry run python -m tests.verify.verify_batch_benchmark_tsv` | Batch rows + summary + accuracy |
| TEST-W5-ALL | verify | `poetry run python -m tests.verify.verify_all` | W1–W5 |

#### Summary TSV (normative)

```text
intent_id	count	correct_count	accuracy
distance	2	2	1.0
music_play	1	0	0.0
__overall__	3	2	0.6666666666666666
```

- `count` = probes whose **predicted** intent is this id  
- `correct_count` / `accuracy` only count probes that had gold; if an intent row has zero gold-labeled probes, `correct_count=0` and `accuracy=` empty  
- `__overall__`: `count` = all probes; `correct_count` / `accuracy` over gold-labeled probes only (if zero gold, leave accuracy empty)

#### CLI UX (normative)

```bash
poetry run intentifier batch
poetry run intentifier batch --gold tests/fixtures/sentences_gold_mini.tsv
poetry run intentifier batch --sentences data/sentences.txt --gold data/sentences_gold.tsv
```

Errors: missing `.env`, missing/mismatch artifacts, bad gold file → non-zero + clear message.

#### Model-swap note (S5 already live)

README one-liner: changing `EMBEDDER`/`EMBEDDING_MODEL` requires re-precompute before batch (mismatch refused) — document under batch section; no new code.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0–W4 **Done and merged** | W5 branch |
| DEP-02 | `.env` + artifacts (live verify) | W5 live verify |

```text
W0 → W1 → W2 → W3 → W4 (done; merge) → W5 (next) → closure
```

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | HF slow on full bank | Verify uses mini fixture only; `VERIFY_HF=0` SKIP |
| RISK-02 | Gold join surprises | Exact strip match; unit tests for miss → empty gold/`correct` |
| RISK-03 | W4 not on main | Do not open W5 PR until W4 merged |
| RISK-04 | Summary accuracy denom ambiguity | Locked: unlabeled excluded from accuracy |

---

## 5. Out of scope (W5)

- New comparison metrics / OpenAI live verify
- Required committed `data/sentences_gold.tsv`
- GitHub Actions
- Changing cosine / centroid math

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-001
delivery_model: waves
codebase: Intentifier
work:
  - id: W0
    status: done
  - id: W1
    status: done
  - id: W2
    status: done
  - id: W3
    status: done
  - id: W4
    status: done   # land on main before W5
    branch: feature/INIT-INTENTIFIER-001-w4-cli-logging
  - id: W5
    title: "[W5] Batch benchmark and run comparison summary"
    branch: feature/INIT-INTENTIFIER-001-w5-batch-benchmark
    verify: "make check && make test && poetry run python -m tests.verify.verify_batch_benchmark_tsv"
    merge_gate: "units green; verify PASS or SKIP (VERIFY_HF=0)"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS (W5 detailed) |
| P3 Every TASK has FILE paths | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS |
| P6 No scope beyond INIT | PASS |
| P7 Feasibility addressed | PASS — batch CLI; gold join; summary schema; HF skip; fixture-only gold; W4 merge first |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W5-09) |
| P10 Self-contained for W5 | PASS |

**Next action:** Commit/merge W4 → `/pre-implement` W5 → implement TASK-W5-01…09 on `feature/INIT-INTENTIFIER-001-w5-batch-benchmark`.
