---
goal: INIT-INTENTIFIER-010 W6 extract bake-off
initiative: INIT-INTENTIFIER-010
date: 2026-07-31
host: vigil
suites: tests/fixtures/args_gold.tsv; tests/fixtures/args_gold_asr.tsv
engines: regex, hybrid, spacy
decision: remain
---

# Extract bake-off — INIT-INTENTIFIER-010 W6

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** clean `args_gold.tsv` + ASR `args_gold_asr.tsv`
**Engines run:** regex, hybrid, spacy

## Locks (W6)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold rows expecting no missing
- False-complete = wrong value on gold-complete nonempty args
- Timing = harness `extract_ms` (spaCy warm once when present)
- Promote engines: `regex` + `hybrid` when spaCy available; legacy `spacy` optional
- Hybrid leg requires warm `nlp` (soft-fallback must not count as hybrid)
- p95 budget (promote only after quality): ≤ 100.0 ms ASR overall hybrid
- RSS budget if measured: ≤ 512 MiB; else unused
- W1 report left untouched

## Results

### Suite: `clean`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 95 | 100.0% | 100.0% (n=68) | 0.0% (n=68) | 0.08 | 0.03 | 0.34 |
| hybrid | 95 | 98.9% | 98.5% (n=68) | 0.0% (n=68) | 0.28 | 0.04 | 0.10 |
| spacy | 95 | 98.9% | 98.5% (n=68) | 0.0% (n=68) | 1.07 | 0.04 | 9.48 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 69 | 100.0% | 100.0% (n=53) | 0.0% (n=53) | 0.10 | 0.04 | 0.47 |
| hybrid | 69 | 98.6% | 98.1% (n=53) | 0.0% (n=53) | 0.38 | 0.05 | 0.11 |
| spacy | 69 | 98.6% | 98.1% (n=53) | 0.0% (n=53) | 0.93 | 0.05 | 6.11 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 60 | 100.0% | 100.0% (n=45) | 0.0% (n=45) | 0.10 | 0.05 | 0.50 |
| hybrid | 60 | 100.0% | 100.0% (n=45) | 0.0% (n=45) | 0.05 | 0.05 | 0.10 |
| spacy | 60 | 100.0% | 100.0% (n=45) | 0.0% (n=45) | 0.04 | 0.05 | 0.09 |

### Suite: `asr`

#### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 33 | 78.8% | 74.1% (n=27) | 0.0% (n=27) | 0.06 | 0.04 | 0.14 |
| hybrid | 33 | 78.8% | 74.1% (n=27) | 0.0% (n=27) | 0.62 | 0.04 | 3.71 |
| spacy | 33 | 78.8% | 74.1% (n=27) | 0.0% (n=27) | 1.46 | 0.03 | 11.15 |

#### Place / clock-bearing

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 21 | 76.2% | 75.0% (n=20) | 0.0% (n=20) | 0.06 | 0.05 | 0.14 |
| hybrid | 21 | 76.2% | 75.0% (n=20) | 0.0% (n=20) | 0.04 | 0.04 | 0.06 |
| spacy | 21 | 76.2% | 75.0% (n=20) | 0.0% (n=20) | 1.32 | 0.04 | 11.92 |

#### Strong-rule

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 18 | 72.2% | 70.6% (n=17) | 0.0% (n=17) | 0.06 | 0.05 | 0.14 |
| hybrid | 18 | 72.2% | 70.6% (n=17) | 0.0% (n=17) | 0.04 | 0.04 | 0.06 |
| spacy | 18 | 72.2% | 70.6% (n=17) | 0.0% (n=17) | 0.04 | 0.04 | 0.07 |

## Decision

**Decision:** `remain`

**Default extract engine:** `regex`

**Reason:** quality+p95 ok but peak RSS=607.0 MiB > budget 512 MiB

**Peak RSS (appendix):** 607.0 MiB

W1 bake-off report left untouched.
