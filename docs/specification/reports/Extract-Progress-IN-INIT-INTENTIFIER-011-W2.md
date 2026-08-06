---
goal: INIT-INTENTIFIER-011 W2 IN extract progress
initiative: INIT-INTENTIFIER-011
date: 2026-08-03
host: vigil
suites: tests/fixtures/args_gold_in.tsv; tests/fixtures/args_gold_asr_in.tsv
engines: regex
decision: w2_progress
---

# Extract progress IN — INIT-INTENTIFIER-011 W2

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** clean_in `args_gold_in.tsv` (n=22) + ASR_in `args_gold_asr_in.tsv` (n=14)
**Engines run:** regex

## Locks (W2)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold rows expecting no missing
- False-complete = wrong value on gold-complete nonempty args (report-only)
- Gold uses **canonical** city forms where gazetteer applies (Bangalore/Mysore/… aligned with EN gold)
- Honorific strip on contact (`ji`/`sir`/`madam`)
- Filler Hinglish frames live; strong-rule synonym frames still W3
- W1 baseline clean_in exact was 36.4%; asr_in 14.3%
- W1 baseline file left untouched
- EN `args_gold` / bake-off / INIT-010 W6 report untouched
- Default `EXTRACT_ENGINE` unchanged (`regex`)

## Results

### Suite: `clean_in`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 22 | 63.6% | 63.6% (n=22) | 0.0% (n=22) | 0.05 | 0.04 | 0.09 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 17 | 58.8% | 58.8% (n=17) | 0.0% (n=17) | 0.05 | 0.04 | 0.09 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 10 | 30.0% | 30.0% (n=10) | 0.0% (n=10) | 0.06 | 0.06 | 0.09 |

### Suite: `asr_in`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 14 | 42.9% | 42.9% (n=14) | 0.0% (n=14) | 0.05 | 0.04 | 0.08 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 9 | 22.2% | 22.2% (n=9) | 0.0% (n=9) | 0.05 | 0.05 | 0.08 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 7 | 0.0% | 0.0% (n=7) | 0.0% (n=7) | 0.04 | 0.03 | 0.08 |

## Decision

**Decision:** `w2_progress`

**Default extract engine:** `regex` (unchanged)

Overall exact clean_in 63.6% (W1 36.4%); asr_in 42.9% (W1 14.3%). Improved vs W1 baseline (S3 progress Met).

EN `Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md` and W1 baseline left untouched.
