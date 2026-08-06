---
goal: INIT-INTENTIFIER-012 W4 multilingual encoder bake-off
initiative: INIT-INTENTIFIER-012
date: 2026-08-04
host: vigil
suites: assistant_eval.tsv; assistant_eval_in.tsv; assistant_eval_open_place.tsv
decision: remain
---

# Embedder bake-off — INIT-INTENTIFIER-012 W4

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Baseline:** `sentence-transformers/all-MiniLM-L6-v2`
**Candidate:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

## Gates (locked)

- EN intent ≥ **90%** / capability ≥ **92%**
- IN intent ≥ **80%** / capability ≥ **85%**
- Open-place intent ≥ **min(93.3%, MiniLM same-run)** (this run floor = 93.3%)
- Mean / p95 `embed_ms` (EN suite) ≤ **1.5×** / **1.5×** MiniLM
- Peak RSS ≤ **512 MiB**
- Absolute p95 ≤ 150 ms: **report-only** (not sole disqualify)

## Results

### EN (`assistant_eval.tsv`)

| Model | Intent | Cap | embed_ms mean | p50 | p95 |
|-------|-------:|----:|--------------:|----:|----:|
| `sentence-transformers/all-MiniLM-L6-v2` | 94.7% | 98.2% | 72.3 | 41.9 | 219.4 |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 89.5% | 94.7% | 166.0 | 117.0 | 410.3 |

### IN (`assistant_eval_in.tsv`)

| Model | Intent | Cap | embed_ms mean | p95 |
|-------|-------:|----:|--------------:|----:|
| `sentence-transformers/all-MiniLM-L6-v2` | 96.0% | 100.0% | 79.1 | 222.5 |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 96.0% | 96.0% | 155.3 | 368.6 |

### Open-place (`assistant_eval_open_place.tsv`)

| Model | Intent | Cap | embed_ms mean | p95 |
|-------|-------:|----:|--------------:|----:|
| `sentence-transformers/all-MiniLM-L6-v2` | 93.3% | 100.0% | 76.3 | 198.9 |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | 93.3% | 100.0% | 150.4 | 349.1 |

## Latency / RSS

- Relative latency OK: **no** (candidate mean 166.0 / MiniLM 72.3; p95 410.3 / 219.4)
- MiniLM EN p95=219.4 ms; candidate p95=410.3 ms (absolute ≤150 ms is report-only).
- **Peak RSS:** 1591.3 MiB (budget ≤ 512 MiB)

## Decision

**Decision:** `remain`

**Default embedder:** `sentence-transformers/all-MiniLM-L6-v2`

**Reason:** EN floors failed: intent=89.5% cap=94.7% (need ≥90%/92%); latency/RSS unused for decision

`.env.example` / committed artifacts updated **only if** decision is promote.

INIT-008 Embedder-Bakeoff and INIT-011 Dual-Acceptance reports left untouched.
