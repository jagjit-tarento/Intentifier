---
goal: INIT-INTENTIFIER-011 W1 IN extract baseline
initiative: INIT-INTENTIFIER-011
date: 2026-08-03
host: vigil
suites: tests/fixtures/args_gold_in.tsv; tests/fixtures/args_gold_asr_in.tsv
engines: regex
decision: measurement_baseline
---

# Extract baseline IN — INIT-INTENTIFIER-011 W1

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** clean_in `args_gold_in.tsv` (n=22) + ASR_in `args_gold_asr_in.tsv` (n=14)
**Engines run:** regex

## Locks (W1)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold rows expecting no missing
- False-complete = wrong value on gold-complete nonempty args (report-only)
- Gold `args_json` = **utterance surface** desired fills (not W2 canonical aliases)
- Hinglish rows that current regex cannot fill → expected low exact (baseline miss)
- EN `args_gold` / bake-off / INIT-010 W6 report untouched
- Default `EXTRACT_ENGINE` unchanged (`regex`)

## Results

### Suite: `clean_in`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 22 | 36.4% | 36.4% (n=22) | 0.0% (n=22) | 0.12 | 0.03 | 0.27 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 17 | 35.3% | 35.3% (n=17) | 0.0% (n=17) | 0.14 | 0.03 | 0.48 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 10 | 30.0% | 30.0% (n=10) | 0.0% (n=10) | 0.19 | 0.04 | 0.84 |

### Suite: `asr_in`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 14 | 14.3% | 14.3% (n=14) | 0.0% (n=14) | 0.02 | 0.02 | 0.05 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 9 | 0.0% | 0.0% (n=9) | 0.0% (n=9) | 0.03 | 0.02 | 0.05 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 7 | 0.0% | 0.0% (n=7) | 0.0% (n=7) | 0.03 | 0.03 | 0.05 |

## Decision

**Decision:** `measurement_baseline`

**Default extract engine:** `regex` (unchanged — W1 measurement only)

Low exact/completeness on Hinglish is expected before W2 gazetteer/frames. No promote gate. Canonical place aliases deferred to W2.

EN `Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md` left untouched.
