# ADR-010 — Indian vernacular readiness (Latin Hinglish via gazetteer + frames)

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-08-03 |
| **Initiative** | INIT-INTENTIFIER-011 |
| **Deciders** | Intentifier eng (Spec W0) |

## Context

INIT-010 closed full-bank extract reliability with default `EXTRACT_ENGINE=regex` (hybrid remain opt-in after Pi RSS). The intent bank already contains many Indian **entities** (Bengaluru POIs, Mumbai, Delhi, names like Neha) but almost no **romanized Hinglish** frames. Type fillers and strong rules are English-preposition/verb shaped (`to`/`from`/`near`/`call`/`tomorrow`). Optional `en_core_web_sm` NER is OntoNotes-English and frequently mis-labels Indian GPEs/PERSON tokens — unsuitable as the India path.

A separate Indic NER or multilingual embedder could help later, but on Pi it conflicts with the remain-regex / no-large-model posture unless a full promote bake-off justifies it. Production assistants typically solve city aliases with **gazetteers**, not open NER.

## Decision

1. **Script scope:** Latin / romanized Hinglish only this INIT. Devanagari OOS.

2. **No new model family** in INIT-011: keep MiniLM classify + regex-default extract. Do not adopt Indic NER, Hindi spaCy, or multilingual embedder here. Follow-on INIT may *evaluate* one candidate only if W5 dual floors still fail hard names/places.

3. **Extract path:** Extend regex synonym frames (fillers + strong rules) and add a **tiny IN gazetteer** (city/locality aliases + honorific strip) applied post-capture on the default regex path. Gold for places expects **canonical** alias forms.

4. **Hybrid policy (when opt-in):** gazetteer/regex before spaCy; never treat `en_core_web_sm` as India NER SSOT.

5. **Classify path:** Add Hinglish paraphrases to the file bank + high-precision lexical cues for P0 (`navigate_direct` / `distance` / `set_reminder`). Re-precompute centroids. No soft re-rank / fine-tune.

6. **Measurement:** Additive fixtures — `args_gold_in.tsv`, `args_gold_asr_in.tsv`, `assistant_eval_in.tsv`. EN suites remain CI regress; do not replace them. EN floors hold (intent ≥90% / capability ≥92%). IN floors start softer; lock in W5 plan after W1 baseline.

7. **UX copy:** Ask/clarify/LLM system prompts remain English this INIT.

8. **Supersession:** Does not change ADR-009 engine values or default. Extends ADR-005/007/009 with locale hygiene inside the existing architecture.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Deterministic, Pi-cheap IN place/name wins | Gazetteer maintenance — keep tiny; document canonical forms |
| Dual suites prevent EN silent regress | Authoring cost for IN gold/eval |
| Clear follow-on gate for “new model” | Hinglish outside synonym list still misses — expand bank/cues iteratively |
| Aligns with remain-`regex` | Does not solve Devanagari |

## Alternatives considered

| Alternative | Why not (this INIT) |
|-------------|---------------------|
| Indic NER / Hindi spaCy default | RSS/latency + CI dep; EN spaCy already weak on IN entities |
| Multilingual MiniLM swap now | Needs full classify bake-off; bank+cues cheaper first |
| Devanagari in same INIT | Embedder + extract + gold scope explosion |
| Full GeoNames | Too large; alias collisions; git weight |
| Localized ask-merge copy | Orthogonal UX; defer |

## Related

- Initiative: [INIT-INTENTIFIER-011](../product/INIT-INTENTIFIER-011.md)
- Prior: [ADR-009](ADR-009-extract-reliability.md), [ADR-008](ADR-008-optional-spacy-extract.md), [ADR-007](ADR-007-assistant-reliability.md), [ADR-005](ADR-005-constrained-arg-extract.md), [ADR-002](ADR-002-centroid-cosine.md)
