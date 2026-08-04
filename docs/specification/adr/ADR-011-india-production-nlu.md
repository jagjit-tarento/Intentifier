# ADR-011 — India production NLU (hybrid on-device + soft-fail cloud)

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-08-04 |
| **Initiative** | INIT-INTENTIFIER-012 |
| **Deciders** | Intentifier eng (Spec W0) |

## Context

INIT-011 delivered Latin-Hinglish frames, a tiny `gazetteer_in`, and dual IN suites while remaining English MiniLM + default `regex`. That closed vernacular *hygiene* on a closed bank. Probes like `where is Gandhi Nagar?` still fail: wrong intent with near-tie top-3 scores and empty place args. Market India assistants solve this with **place graphs / geocoders**, **contact books**, and **stronger NLU or LLM on soft fails** — not with a larger English spaCy NER or always-on cloud classify.

Pi / vehicle constraints (ADR-007–010) forbid always-on LLM and large default extract models. Intentifier already has the right *hooks*: pluggable embedders, confidence gate `direct|ask|llm`, and Fake/real LlmPort. Missing is a deliberate **PlaceResolve** layer and a measured path to a multilingual encoder + structured LLM repair.

## Decision

1. **Deployment posture:** **Hybrid.** On-device constrained NLU is the default fast path. Cloud geocode and/or LLM repair are **opt-in** and used on **soft fails** (low margin, missing place, abstain) or connected SKU — not every turn.

2. **Fast path ownership:** Cues → classify → regex extract → **PlaceResolve** (fat local gazetteer/cache) → confidence gate → `direct` / `ask`.

3. **PlaceResolve:** New port abstraction. Local alias/canonical table grows beyond INIT-011 tiny gazetteer; optional remote geocode/POI behind env. Zero matches → leave missing/soft; one → canonical; many → `ask` with candidates (optional city/GPS bias). **Not** full GeoNames in git. **Not** Indic NER as SSOT.

4. **Encoder:** Keep MiniLM until a **bake-off** proves a multilingual candidate improves India open-place classify **without** EN regress or breaking embed_ms/RSS. Promote only on clear gate; otherwise remain.

5. **LLM repair:** On `route=llm`, return **schema-validated** `{intent, args}` JSON only. Never free-form tool invocation. Fake port remains CI Done; real `openai_compat` is live-optional.

6. **Always-on LLM classify:** Still **rejected** (extends ADR-007).

7. **Script:** Latin / romanized primary. Devanagari OOS this INIT.

8. **Extract engine:** Default remains `regex`. spaCy/hybrid remain opt-in; never treat `en_core_web_sm` as India entity SSOT (ADR-010).

9. **Measurement:** Additive open-place India fixtures; EN + INIT-011 IN suites stay regress. Wrong-tool rate and place-resolve accuracy are first-class in W5 acceptance.

10. **Supersession:** Extends ADR-001 (embedder bake-off promote), ADR-006/007 (gate + LLM), ADR-010 (gazetteer → PlaceResolve). Does not flip ADR-009 default extract engine.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Matches market pattern: places via resolve, phrasing via encoder/LLM soft path | Gazetteer/cache ops — document canonical forms; cap git weight |
| Offline-useful fast path; cloud improves ceiling when connected | Ambiguous localities need ask UX — English picker labels OK |
| Measured encoder promote avoids silent MiniLM regress | Bake-off cost — keep candidate set small (1–2) |
| Structured LLM repair reuses existing route | Prompt/schema drift — hard validate before tool |
| Clear OOS for Devanagari / Indic NER | Open Hindi script still deferred |

## Alternatives considered

| Alternative | Why not (this INIT) |
|-------------|---------------------|
| Pure on-device only | Caps open-place / novel phrasing accuracy without huge local POI + large model |
| Pure cloud NLU | Latency, cost, privacy, dead-zone; fights Pi ADRs |
| Always-on LLM classify | Rejected ADR-007; unsafe/expensive for tools |
| Indic NER default extract | RSS/deps; NER ≠ place disambiguation; gazetteer/geocode wins |
| Full GeoNames in repo | Git weight; alias collisions; prefer cache + optional remote |
| Devanagari in same INIT | ASR + script + gold explosion |

## Related

- Initiative: [INIT-INTENTIFIER-012](../product/INIT-INTENTIFIER-012.md)
- Prior: [ADR-010](ADR-010-indian-vernacular.md), [ADR-009](ADR-009-extract-reliability.md), [ADR-007](ADR-007-assistant-reliability.md), [ADR-006](ADR-006-confidence-gated-tool-path.md), [ADR-001](ADR-001-pluggable-embedders.md)
