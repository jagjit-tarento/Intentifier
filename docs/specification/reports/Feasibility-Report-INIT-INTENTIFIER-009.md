# Feasibility — INIT-INTENTIFIER-009 (W0)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-009 |
| Review scope | W0 Spec — optional spaCy extract backend |
| Date | 2026-07-29 |
| Verdict | **Buildable** |

## Summary

spaCy can slot into existing type fillers behind `EXTRACT_ENGINE` without touching classify. Main risks: optional dep/model install, Pi RAM/latency, NER false positives. Mitigations: default `regex`, `en_core_web_sm` only, regex fallback, bake-off before promote.

## Locks

| ID | Lock |
|----|------|
| L1 | Default engine remains `regex` |
| L2 | Model `en_core_web_sm` only this INIT |
| L3 | Strong rules unchanged in W1 |
| L4 | CI must not require spaCy download |

## Risks

| Risk | Mitigation |
|------|------------|
| Model missing at runtime | Clear ConfigError / skip; fallback regex if configured soft-fail in fillers |
| Latency regression | Measure `extract_ms` in W2; preload in W3 |
| NER wrong span | Fallback + gold compare; do not auto-promote |

## Out of W0–W4

Classify changes; larger spaCy models; replacing navigate/distance/reminder rules; requiring spaCy for Done.
