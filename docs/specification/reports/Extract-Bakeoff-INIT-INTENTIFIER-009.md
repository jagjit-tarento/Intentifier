---
goal: INIT-INTENTIFIER-009 W2 extract bake-off
initiative: INIT-INTENTIFIER-009
date: 2026-07-30
host: vigil
suite: tests/fixtures/args_gold.tsv
---

# Extract bake-off — INIT-INTENTIFIER-009 W2

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suite:** `tests/fixtures/args_gold.tsv`
**Model:** `en_core_web_sm` (spaCy leg; warm-loaded once)

## Locks (W2)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold-with-slots rows that expect no missing (S4-equivalent)
- Timing = harness `extract_ms` after one NLP warm; report-only (no promote gate)
- RSS = out of W2 (W4)
- Default `EXTRACT_ENGINE` unchanged (`regex`)

## Results

### Overall

| Engine | n | Exact | Completeness (n=63) | extract_ms mean | p50 | p95 |
|--------|--:|------:|-----------------------------:|---------------:|----:|----:|
| regex | 90 | 100.0% | 100.0% | 0.08 | 0.02 | 0.27 |
| spacy | 90 | 98.9% | 98.4% | 2.23 | 0.02 | 9.43 |

### Place / clock-bearing

| Engine | n | Exact | Completeness (n=53) | extract_ms mean | p50 | p95 |
|--------|--:|------:|-----------------------------:|---------------:|----:|----:|
| regex | 69 | 100.0% | 100.0% | 0.09 | 0.03 | 0.49 |
| spacy | 69 | 98.6% | 98.1% | 2.53 | 0.03 | 6.04 |

### Strong-rule

| Engine | n | Exact | Completeness (n=45) | extract_ms mean | p50 | p95 |
|--------|--:|------:|-----------------------------:|---------------:|----:|----:|
| regex | 60 | 100.0% | 100.0% | 0.10 | 0.03 | 0.61 |
| spacy | 60 | 100.0% | 100.0% | 0.03 | 0.03 | 0.05 |

## Decision

**Default extract engine:** `regex` (unchanged)

**Notes:** place/clock completeness Δ = **-1.89 pp** (spacy 98.1% vs regex 100.0%); strong-rule exact regex 100.0% / spacy 100.0%. Promote-or-opt-in deferred to INIT-009 W4.

Contact gold is thin; do not gate on contact-only delta.
