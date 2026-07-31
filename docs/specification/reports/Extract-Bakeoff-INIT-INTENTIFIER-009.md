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
| regex | 90 | 100.0% | 100.0% | 0.07 | 0.02 | 0.36 |
| spacy | 90 | 98.9% | 98.4% | 0.82 | 0.03 | 8.34 |

### Place / clock-bearing

| Engine | n | Exact | Completeness (n=53) | extract_ms mean | p50 | p95 |
|--------|--:|------:|-----------------------------:|---------------:|----:|----:|
| regex | 69 | 100.0% | 100.0% | 0.09 | 0.03 | 0.44 |
| spacy | 69 | 98.6% | 98.1% | 0.81 | 0.05 | 5.42 |

### Strong-rule

| Engine | n | Exact | Completeness (n=45) | extract_ms mean | p50 | p95 |
|--------|--:|------:|-----------------------------:|---------------:|----:|----:|
| regex | 60 | 100.0% | 100.0% | 0.09 | 0.04 | 0.47 |
| spacy | 60 | 100.0% | 100.0% | 0.04 | 0.04 | 0.06 |

## Decision

**Default extract engine:** `regex` (**remain opt-in** — INIT-009 W4)

**Reason:** Promote-default gate requires place/clock-bearing completeness↑ vs regex. Measured Δ = **−1.89 pp** (spaCy 98.1% vs regex 100.0%). Strong-rule exact match **100%** under both engines (no regress). Spec p95 `extract_ms` / RSS budgets were never locked; RSS not measured — unused because completeness already fails promote.

**Caveat:** `args_gold.tsv` is regex-aligned; ASR-ish gold remains out of this INIT. Contact gold is thin; do not gate on contact-only delta.

**Operator path:** set `EXTRACT_ENGINE=spacy` after `poetry install --with spacy` and `python -m spacy download en_core_web_sm`.
