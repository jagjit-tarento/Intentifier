---
goal: INIT-INTENTIFIER-012 W1 open-place baseline
initiative: INIT-INTENTIFIER-012
date: 2026-08-04
host: vigil
suites: tests/fixtures/args_gold_open_place.tsv; tests/fixtures/assistant_eval_open_place.tsv
engines: MiniLM classify; regex extract
decision: measurement_baseline
---

# Open-place baseline — INIT-INTENTIFIER-012 W1

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suites:** open-place extract `args_gold_open_place.tsv` (n=16) + `assistant_eval_open_place.tsv`
**Engines:** regex extract; MiniLM classify (when HF on)

## Locks (W1)

- Exact = `args` + `missing_required` match gold
- Completeness = exact on gold rows expecting no missing
- False-complete = wrong value on gold-complete nonempty args (report-only)
- Gold `args_json` = **utterance surface** desired fills (PlaceResolve W2+)
- `where is <locality>?` → `places_search_text` + `query` surface span
- No open-place acceptance floors this wave (measure only)
- EN + INIT-011 IN suites / reports untouched
- Default `EXTRACT_ENGINE` unchanged (`regex`)

## Extract (regex)

### Overall

| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |
|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|
| regex | 16 | 75.0% | 75.0% (n=16) | 0.0% (n=16) | 0.10 | 0.05 | 0.40 |

### Extract misses (non-exact)

| Utterance | Gold intent | Pred args | Pred missing |
|-----------|-------------|-----------|--------------|
| `Gandhi Nagar kahan hai` | `places_search_text` | `{}` | `query` |
| `Koramangala kahan hai` | `places_search_text` | `{}` | `query` |
| `Indiranagar kahan hai` | `places_search_text` | `{}` | `query` |
| `Whitefield kahan hai` | `places_search_text` | `{}` | `query` |

## Classify (MiniLM)

**Suite:** `tests/fixtures/assistant_eval_open_place.tsv` (n=15)

| Metric | Rate | Floor |
|--------|-----:|------:|
| intent top-1 | 33.3% | _(none — W1 measure)_ |
| capability top-1 | 46.7% | _(none — W1 measure)_ |

### Intent misses

| Utterance | Expected intent | Pred intent | Pred capability |
|-----------|-----------------|-------------|-----------------|
| `where is Gandhi Nagar?` | `places_search_text` | `distance` | `navigation` |
| `Where is Koramangala?` | `places_search_text` | `navigate_direct` | `navigation` |
| `where's Indiranagar` | `places_search_text` | `navigate_direct` | `navigation` |
| `where is HSR Layout?` | `places_search_text` | `user_location` | `location` |
| `where is Cubbon Park?` | `places_search_text` | `navigate_direct` | `navigation` |
| `Gandhi Nagar kahan hai` | `places_search_text` | `navigate_direct` | `navigation` |
| `Koramangala kahan hai` | `places_search_text` | `navigate_direct` | `navigation` |
| `Where can I find a petrol pump?` | `places_search_type` | `on_route_places` | `places` |
| `nazdeek hospital kahan hai` | `places_search_type` | `navigate_direct` | `navigation` |
| `navigate to Gandhi Nagar with a stop at Indiranagar` | `navigate_with_stops` | `navigate_direct` | `navigation` |

## Decision

**Decision:** `measurement_baseline`

**Default extract engine:** `regex` (unchanged — W1 measurement only)

Open-place Hinglish `kahan hai` frames and classify cascade on open localities are the primary miss classes before W2 PlaceResolve / W3 hygiene. No promote gate. Canonical place resolve deferred to W2.

INIT-011 Dual-Acceptance / IN baseline reports left untouched.
