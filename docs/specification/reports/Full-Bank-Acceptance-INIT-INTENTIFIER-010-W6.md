---
goal: INIT-INTENTIFIER-010 W6 full-bank acceptance
initiative: INIT-INTENTIFIER-010
date: 2026-07-31
host: vigil
classify: PASS
---

# Full-bank acceptance — INIT-INTENTIFIER-010 W6

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Shape (plan lock A):** MiniLM `assistant_eval` per-capability classify + extract bake-off rollup. Floors intent ≥90% / capability ≥92% (no raise).

## Classify (assistant_eval)

**n:** 57
**Intent top-1:** 100.0% (floor ≥90.0%)
**Capability top-1:** 100.0% (floor ≥92.0%)
**Floors:** Met

### Per-capability

| Capability | n | Cap top-1 | Intent top-1 |
|------------|--:|----------:|-------------:|
| assistant | 2 | 100.0% | 100.0% |
| climate | 2 | 100.0% | 100.0% |
| communication | 2 | 100.0% | 100.0% |
| entertainment | 2 | 100.0% | 100.0% |
| knowledge | 3 | 100.0% | 100.0% |
| location | 2 | 100.0% | 100.0% |
| media | 6 | 100.0% | 100.0% |
| navigation | 5 | 100.0% | 100.0% |
| places | 6 | 100.0% | 100.0% |
| profile | 4 | 100.0% | 100.0% |
| reminders | 4 | 100.0% | 100.0% |
| time | 2 | 100.0% | 100.0% |
| travel | 2 | 100.0% | 100.0% |
| unsupported | 3 | 100.0% | 100.0% |
| vehicle_control | 4 | 100.0% | 100.0% |
| vehicle_settings | 3 | 100.0% | 100.0% |
| weather | 5 | 100.0% | 100.0% |

## Extract rollup (W6 bake-off)

**Engines:** regex, hybrid, spacy

### Suite: `clean`

#### Overall

| Engine | Exact | Completeness | False-complete | extract_ms p95 |
|--------|------:|-------------:|---------------:|---------------:|
| regex | 100.0% | 100.0% | 0.0% | 0.34 |
| hybrid | 98.9% | 98.5% | 0.0% | 0.10 |
| spacy | 98.9% | 98.5% | 0.0% | 9.48 |

#### Place / clock-bearing

| Engine | Exact | Completeness | False-complete | extract_ms p95 |
|--------|------:|-------------:|---------------:|---------------:|
| regex | 100.0% | 100.0% | 0.0% | 0.47 |
| hybrid | 98.6% | 98.1% | 0.0% | 0.11 |
| spacy | 98.6% | 98.1% | 0.0% | 6.11 |

#### Strong-rule

| Engine | Exact | Completeness | False-complete | extract_ms p95 |
|--------|------:|-------------:|---------------:|---------------:|
| regex | 100.0% | 100.0% | 0.0% | 0.50 |
| hybrid | 100.0% | 100.0% | 0.0% | 0.10 |
| spacy | 100.0% | 100.0% | 0.0% | 0.09 |

### Suite: `asr`

#### Overall

| Engine | Exact | Completeness | False-complete | extract_ms p95 |
|--------|------:|-------------:|---------------:|---------------:|
| regex | 78.8% | 74.1% | 0.0% | 0.14 |
| hybrid | 78.8% | 74.1% | 0.0% | 3.71 |
| spacy | 78.8% | 74.1% | 0.0% | 11.15 |

#### Place / clock-bearing

| Engine | Exact | Completeness | False-complete | extract_ms p95 |
|--------|------:|-------------:|---------------:|---------------:|
| regex | 76.2% | 75.0% | 0.0% | 0.14 |
| hybrid | 76.2% | 75.0% | 0.0% | 0.06 |
| spacy | 76.2% | 75.0% | 0.0% | 11.92 |

#### Strong-rule

| Engine | Exact | Completeness | False-complete | extract_ms p95 |
|--------|------:|-------------:|---------------:|---------------:|
| regex | 72.2% | 70.6% | 0.0% | 0.14 |
| hybrid | 72.2% | 70.6% | 0.0% | 0.06 |
| spacy | 72.2% | 70.6% | 0.0% | 0.07 |


## Default engine decision

**Decision:** `remain`

**Default extract engine:** `regex`

**Reason:** quality+p95 ok but peak RSS=607.0 MiB > budget 512 MiB

Bake-off report: `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md`
