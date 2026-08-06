---
goal: INIT-INTENTIFIER-012 W5 dual/open acceptance + INIT Done
initiative: INIT-INTENTIFIER-012
date: 2026-08-04
host: vigil
suites: assistant_eval; assistant_eval_in; args_gold_open_place; assistant_eval_open_place
engines: MiniLM classify; regex extract; Fake structured LLM repair
decision: dual_open_acceptance_init_done
---

# Dual/open acceptance — INIT-INTENTIFIER-012 W5

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Default extract engine:** `regex`
**Default embedder:** `sentence-transformers/all-MiniLM-L6-v2` (W4 remain)

## Locks

- EN classify ≥ 90.0% / 92.0%
- IN classify ≥ 80.0% / 85.0%
- IN extract overall ≥90%; strong-rule 100%
- Open-place extract exact ≥ 95.0%
- Open-place classify intent ≥ 90.0% (excl. `navigate_with_stops`)
- Open-place wrong-tool ≤ 5.0%
- INIT-011 Dual-Acceptance + W1–W4 012 reports left untouched

## Open-place extract (regex)

| n | Exact | Floor | Gate |
|--:|------:|------:|------|
| 16 | 100.0% | ≥95.0% | PASS |

## EN classify

| Intent | Cap | Floors | Gate |
|-------:|----:|--------|------|
| 94.7% | 98.2% | ≥90.0% / ≥92.0% | PASS |

## IN classify

| Intent | Cap | Floors | Gate |
|-------:|----:|--------|------|
| 96.0% | 100.0% | ≥80.0% / ≥85.0% | PASS |

## IN extract

- clean overall exact 100.0%; asr overall exact 100.0%
- strong-rule exact clean 100.0%; asr 100.0%

## Open-place classify

| Intent (excl multi-stop) | Cap | Wrong-tool | Floors | Gate |
|-------------------------:|----:|-----------:|--------|------|
| 100.0% (n=14) | 100.0% | 0.0% | ≥90.0% / ≤5.0% | PASS |

## Decision

**Decision:** `dual_open_acceptance_init_done`

Structured `{intent, args}` repair live (Fake CI; openai_compat optional). PlaceResolve N → ask. INIT-012 **Done**.
