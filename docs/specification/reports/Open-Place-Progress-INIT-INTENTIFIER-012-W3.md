---
goal: INIT-INTENTIFIER-012 W3 open-place progress
initiative: INIT-INTENTIFIER-012
date: 2026-08-04
host: vigil
suites: tests/fixtures/args_gold_open_place.tsv; tests/fixtures/assistant_eval_open_place.tsv
engines: MiniLM classify; regex extract
decision: w3_progress
---

# Open-place progress — INIT-INTENTIFIER-012 W3

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** open-place extract `args_gold_open_place.tsv` (n=16) + `assistant_eval_open_place.tsv`
**Engines:** regex extract; MiniLM classify (when HF on)

## Locks (W3)

- Exact = `args` + `missing_required` match gold
- Ambiguous (Gandhi Nagar) → missing required + PlaceResolve ask candidates
- Unique locality `kahan hai` / where-is → filled `query`
- Report-only vs W1 baseline (75% extract / 33.3% intent); no open-place floors
- W1 baseline file left untouched
- EN + INIT-011 IN floors held separately

## Extract (regex)

### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 16 | 100.0% | 100.0% (n=11) | 0.0% (n=11) | 0.38 | 0.06 | 1.64 |

### Extract misses (non-exact)

| Utterance | Gold intent | Pred args | Pred missing |
|-----------|-------------|-----------|--------------|
| _(none)_ | — | — | — |

## Classify (MiniLM)

**Suite:** `tests/fixtures/assistant_eval_open_place.tsv` (n=15)

| Metric | Rate | Floor |
|--------|-----:|------:|
| intent top-1 | 93.3% | _(none — W3 progress)_ |
| capability top-1 | 100.0% | _(none — W3 progress)_ |

### Intent misses

| Utterance | Expected intent | Pred intent | Pred capability |
|-----------|-----------------|-------------|-----------------|
| `navigate to Gandhi Nagar with a stop at Indiranagar` | `navigate_with_stops` | `navigate_direct` | `navigation` |

## Decision

**Decision:** `w3_progress`

**Default extract engine:** `regex`

W3 bank/cues/`kahan hai` frames + ask-gold for ambiguous places. Compare to [Open-Place-Baseline W1](Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md). Numeric open-place acceptance floors remain W5.

INIT-011 Dual-Acceptance / IN baseline reports left untouched.
