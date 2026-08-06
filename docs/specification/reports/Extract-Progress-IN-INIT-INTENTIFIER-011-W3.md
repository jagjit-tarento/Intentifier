---
goal: INIT-INTENTIFIER-011 W3 IN extract progress
initiative: INIT-INTENTIFIER-011
date: 2026-08-03
host: vigil
suites: tests/fixtures/args_gold_in.tsv; tests/fixtures/args_gold_asr_in.tsv
engines: regex
decision: w3_progress
---

# Extract progress IN — INIT-INTENTIFIER-011 W3

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** clean_in `args_gold_in.tsv` (n=22) + ASR_in `args_gold_asr_in.tsv` (n=14)
**Engines run:** regex

## Locks (W3)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold rows expecting no missing
- False-complete = wrong value on gold-complete nonempty args (report-only)
- Gold uses **canonical** city forms where gazetteer applies
- Strong-rule Hinglish synonym frames live (nav/distance/reminder)
- Reminder `time` = surface Hinglish (not clock EN map)
- Done bar: strong-rule slice exact **100%** on clean_in + asr_in
- W1 baseline + W2 progress files left untouched
- EN `args_gold` / bake-off / INIT-010 W6 report untouched
- Default `EXTRACT_ENGINE` unchanged (`regex`)

## Results

### Suite: `clean_in`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 22 | 95.5% | 95.5% (n=22) | 0.0% (n=22) | 0.09 | 0.06 | 0.13 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 17 | 100.0% | 100.0% (n=17) | 0.0% (n=17) | 0.09 | 0.07 | 0.17 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 10 | 100.0% | 100.0% (n=10) | 0.0% (n=10) | 0.10 | 0.06 | 0.25 |

### Suite: `asr_in`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 14 | 92.9% | 92.9% (n=14) | 0.0% (n=14) | 0.05 | 0.04 | 0.10 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 9 | 100.0% | 100.0% (n=9) | 0.0% (n=9) | 0.06 | 0.06 | 0.11 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 7 | 100.0% | 100.0% (n=7) | 0.0% (n=7) | 0.06 | 0.06 | 0.11 |

## Decision

**Decision:** `w3_progress`

**Default extract engine:** `regex` (unchanged)

Strong-rule exact clean_in 100.0%; asr_in 100.0% (S4 Done bar = 100%). Overall clean_in 95.5% (W2 63.6%); asr_in 92.9% (W2 42.9%).

EN bake-off and W1/W2 IN reports left untouched.
