---
goal: INIT-INTENTIFIER-011 W5 dual EN/IN acceptance + INIT Done
initiative: INIT-INTENTIFIER-011
date: 2026-08-03
host: vigil
suites: assistant_eval.tsv (EN); assistant_eval_in.tsv (IN); args_gold_in.tsv; args_gold_asr_in.tsv
engines: MiniLM classify; regex extract
decision: dual_acceptance_init_done
---

# Dual acceptance — INIT-INTENTIFIER-011 W5

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Default extract engine:** `regex` (unchanged)

## Locks

- EN classify floors: intent ≥90% / capability ≥92% (`verify_assistant_eval`)
- IN classify floors: intent ≥80% / capability ≥85% (`assistant_eval_in`)
- IN extract floors: overall exact ≥90% on clean_in + asr_in; strong-rule exact 100%
- False-complete report-only
- W1–W3 IN progress reports + EN bake-off left untouched

## EN classify (remeasure)

| Suite | Intent top-1 | Capability top-1 | Floors | Gate |
|-------|-------------:|-----------------:|--------|------|
| `assistant_eval.tsv` (n=57) | 96.5% | 98.2% | ≥90.0% / ≥92.0% | `VERIFY_HF=1` `verify_assistant_eval` PASS |

## IN classify

**Suite:** `tests/fixtures/assistant_eval_in.tsv` (n=25)

| Metric | Rate | Floor |
|--------|-----:|------:|
| intent top-1 | 100.0% | 80.0% |
| capability top-1 | 100.0% | 85.0% |

## IN extract

**Suites:** clean_in (n=22) + asr_in (n=14); engine `regex`

### Suite: `clean_in`

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 22 | 100.0% | 100.0% (n=22) | 0.0% (n=22) | 0.15 | 0.03 | 0.32 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 10 | 100.0% | 100.0% (n=10) | 0.0% (n=10) | 0.24 | 0.04 | 0.91 |

### Suite: `asr_in`

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 14 | 100.0% | 100.0% (n=14) | 0.0% (n=14) | 0.03 | 0.02 | 0.04 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 7 | 100.0% | 100.0% (n=7) | 0.0% (n=7) | 0.02 | 0.02 | 0.03 |

## Decision

**Decision:** `dual_acceptance_init_done`

IN classify intent 100.0% / capability 100.0% (floors 80.0% / 85.0%). IN extract overall clean 100.0% / asr 100.0%; strong-rule 100.0% / 100.0%. Default extract remains `regex`. INIT-011 Done.
