---
goal: INIT-INTENTIFIER-010 W1 extract bake-off
initiative: INIT-INTENTIFIER-010
date: 2026-07-30
host: vigil
suites: tests/fixtures/args_gold.tsv; tests/fixtures/args_gold_asr.tsv
engines: regex, spacy
---

# Extract bake-off — INIT-INTENTIFIER-010 W1

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** clean `args_gold.tsv` + ASR `args_gold_asr.tsv`
**Engines run:** regex, spacy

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
| regex | 95 | 100.0% | 100.0% (n=68) | 0.0% (n=68) | 0.08 | 0.03 | 0.36 |
| spacy | 95 | 98.9% | 98.5% (n=68) | 0.0% (n=68) | 0.94 | 0.03 | 7.98 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 69 | 100.0% | 100.0% (n=53) | 0.0% (n=53) | 0.09 | 0.05 | 0.44 |
| spacy | 69 | 98.6% | 98.1% (n=53) | 0.0% (n=53) | 0.79 | 0.04 | 5.27 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 60 | 100.0% | 100.0% (n=45) | 0.0% (n=45) | 0.09 | 0.05 | 0.47 |
| spacy | 60 | 100.0% | 100.0% (n=45) | 0.0% (n=45) | 0.04 | 0.04 | 0.07 |

### Suite: `asr`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 33 | 78.8% | 74.1% (n=27) | 0.0% (n=27) | 0.04 | 0.04 | 0.08 |
| spacy | 33 | 78.8% | 74.1% (n=27) | 0.0% (n=27) | 1.06 | 0.04 | 8.48 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 21 | 76.2% | 75.0% (n=20) | 0.0% (n=20) | 0.04 | 0.04 | 0.08 |
| spacy | 21 | 76.2% | 75.0% (n=20) | 0.0% (n=20) | 0.88 | 0.05 | 8.89 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 18 | 72.2% | 70.6% (n=17) | 0.0% (n=17) | 0.04 | 0.05 | 0.08 |
| spacy | 18 | 72.2% | 70.6% (n=17) | 0.0% (n=17) | 0.04 | 0.04 | 0.06 |

## Decision

**Default extract engine:** `regex` (unchanged — W1 measurement only)

False-complete is report-only. Hybrid promote gate remains INIT-010 W6.

INIT-009 bake-off report left untouched.
