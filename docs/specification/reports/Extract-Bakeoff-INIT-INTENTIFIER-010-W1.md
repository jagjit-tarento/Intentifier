---
goal: INIT-INTENTIFIER-010 W1 extract bake-off
initiative: INIT-INTENTIFIER-010
date: 2026-07-30
host: vigil
suites: tests/fixtures/args_gold.tsv; tests/fixtures/args_gold_asr.tsv
engines: regex
---

# Extract bake-off — INIT-INTENTIFIER-010 W1

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** clean `args_gold.tsv` + ASR `args_gold_asr.tsv`
**Engines run:** regex

## Locks (W1)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold rows expecting no missing
- False-complete = wrong value on gold-complete nonempty args (report-only)
- Timing = harness `extract_ms` (spaCy warm once when present)
- Regex always; spaCy leg optional
- Default `EXTRACT_ENGINE` unchanged (`regex`)

## Results

### Suite: `clean`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 90 | 100.0% | 100.0% (n=63) | 0.0% (n=63) | 0.05 | 0.02 | 0.24 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 69 | 100.0% | 100.0% (n=53) | 0.0% (n=53) | 0.06 | 0.02 | 0.31 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 60 | 100.0% | 100.0% (n=45) | 0.0% (n=45) | 0.06 | 0.03 | 0.33 |

### Suite: `asr`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 32 | 75.0% | 69.2% (n=26) | 0.0% (n=26) | 0.02 | 0.02 | 0.04 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 21 | 76.2% | 75.0% (n=20) | 0.0% (n=20) | 0.03 | 0.02 | 0.04 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 18 | 72.2% | 70.6% (n=17) | 0.0% (n=17) | 0.03 | 0.03 | 0.04 |

## Decision

**Default extract engine:** `regex` (unchanged — W1 measurement only)

False-complete is report-only. Hybrid promote gate remains INIT-010 W6.

INIT-009 bake-off report left untouched.
