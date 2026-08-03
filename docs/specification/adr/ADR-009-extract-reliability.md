# ADR-009 — Full-bank extract reliability (regex-first, structured slots, ask-merge)

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-30 |
| **Initiative** | INIT-INTENTIFIER-010 |
| **Deciders** | Intentifier eng (Spec W0) |

## Context

ADR-005 / ADR-007 / ADR-008 delivered constrained extract, type fillers, and opt-in **spaCy-first** (regex on miss) with default `regex`. INIT-009 bake-off on regex-aligned gold showed spaCy-first **worse** exact/completeness and much worse p95 latency on Pi. Production faults remain: blob `text` schemas (e.g. music `query` only), no ASR gold / false-complete metric, TUI `args: (none)` ambiguity for zero-arg vs miss, thin bank coverage, single-shot ask, and no regex-first+spaCy-on-miss engine.

Vehicle-assistant production needs **predictable** extract, **structured** tool args where Cara needs them, and **recovery** (llm/ask-merge) without making spaCy the default brain.

## Decision

1. **Keep classify unchanged** (ADR-002 / ADR-004). Invest in bank hygiene inside INIT-010; no soft re-rank head.

2. **Extract engine values** (contracts §3):
   - `regex` — default; type fillers regex only.
   - `hybrid` — **regex first**; spaCy only when regex returns miss (place / clock / contact). Production candidate.
   - `spacy` — legacy **spaCy-first** then regex (INIT-009); retained for bake-off / debug only.

3. **Strong-rule intents** remain regex SSOT; engines do not replace them.

4. **Structured schemas** for tool-critical free-text intents. Minimum W3: `music_play` gains track/artist/platform (with `query` fallback per Spec). Prioritize further stubs (`make_call`, …) by tool need — do not rely on NER to invent schema keys.

5. **Validators** after fill: reject garbage → missing or lower `rule_strength` so false-complete does not easily reach `direct`.

6. **Ask-merge in scope:** when route yields ask (or llm→ask), accept a follow-up utterance, merge into slot state / combined text, re-extract, re-score. Single-shot ask is insufficient for production UX.

7. **Measurement:** keep clean `args_gold.tsv`; add ASR-style gold; report **false-complete** alongside exact/completeness. Promote default to `hybrid` only after Pi gate in INIT-010 W6; else remain `regex`. **W6 outcome (2026-07-31):** quality+p95 gates passed on Pi; peak RSS exceeded 512 MiB budget → **remain `regex`**; `hybrid` stays opt-in.

8. **TUI:** distinguish zero-arg empty args from extract-miss empty args.

9. **Supersession note vs ADR-008:** ADR-008 remains valid for opt-in spaCy and `en_core_web_sm`. INIT-010 **adds** `hybrid` and locks production preference to regex-first ordering; does **not** flip default on W0.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Avoids spaCy false-positive short-circuit on common path | Three engine values — document clearly; default still `regex` |
| Tool-ready structured music/call args | Schema + Cara key alignment cost |
| ASR gold unlocks honest promote decisions | Authoring cost; keep clean gold as regress |
| Ask-merge recovers incompleteness | Session state in TUI — scope Type first |
| Full-bank bar is explicit | Multi-wave; do not claim Done at W3 alone |

## Alternatives considered

| Alternative | Why not |
|-------------|---------|
| Promote spaCy-first default now | Failed INIT-009 bake-off; false-positive risk |
| Regex only forever | Leaves ASR-ish misses on table; hybrid is measured opt-in |
| LLM extract for all slots | Fights latency / ADR-005–007 story |
| spaCy for music track/platform without schema | Cannot emit fields that do not exist |
| Defer ask-merge again | Blocks production UX for incomplete args |

## Related

- Initiative: [INIT-INTENTIFIER-010](../product/INIT-INTENTIFIER-010.md)
- Prior: [ADR-008](ADR-008-optional-spacy-extract.md), [ADR-007](ADR-007-assistant-reliability.md), [ADR-005](ADR-005-constrained-arg-extract.md), [ADR-006](ADR-006-confidence-gated-tool-path.md)
