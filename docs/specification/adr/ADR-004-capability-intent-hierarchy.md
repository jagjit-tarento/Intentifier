# ADR-004 — Capability → intent hierarchical classification

| Field | Value |
|-------|-------|
| **Status** | Proposed (accept in INIT-INTENTIFIER-003 W0) |
| **Date** | 2026-07-22 |
| **Initiative** | INIT-INTENTIFIER-003 |
| **Deciders** | Intentifier eng (Spec PR) |

## Context

INIT-001/002 classify a probe against a **flat** set of intent centroids (ADR-002). At Kara scale, unrelated skills collide in embedding space (UI “take me to the settings page” vs geo “take me to the airport”). Product wants a **branched** bank: **capability** then **intent**, with both ids visible in results.

## Decision

1. **Taxonomy:** Intent bank schema **version 2** nests intents under capabilities. Intent ids remain globally unique across the file.
2. **Capability prototype:** For capability \(c\) with the multiset of all example embeddings under its child intents \(E_c\):

   \[
   \bar{e}_c = \frac{1}{|E_c|}\sum_{e \in E_c} e
   \]

   L2-normalize \(\bar{e}_c\) when using cosine distance (same convention as intent centroids).

3. **Intent prototype:** Unchanged from ADR-002 — mean of that intent’s examples only; description text still **not** embedded.

4. **Inference (hard hierarchy):**

   \[
   \hat{c} = \arg\min_c d(q, \bar{e}_c),\quad
   \hat{i} = \arg\min_{i \in \mathrm{intents}(\hat{c})} d(q, \bar{e}_i)
   \]

   with the same \(d\) as `COMPARISON_METHOD` (v1 of INIT-003: `cosine_distance`).

5. **Outputs:** Every prediction includes at least `capability_id`, `intent_id`, intent distance, and top-k **within the chosen capability**. Capability top-k is recommended for logs.

6. **Artifacts:** Precompute stores both capability and intent centroid matrices plus an intent→capability map; `meta.json` schema_version bumps per [03-data-contracts](../product/03-data-contracts.md).

7. **ADR-002** remains the definition of per-intent centroids and cosine distance; this ADR **scopes** ranking and adds a second prototype level.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Reduces cross-domain collisions (nav vs settings) | Wrong capability cascades — mitigate later with soft re-rank (out of scope) |
| Matches Kara product mental model | Larger YAML / precompute; clearer validation rules |
| Dual labels aid debugging and UX | TSV / Prediction breaking change — one INIT cutover |
| OOS can sit under `unsupported` | Still argmax unless thresholds added later |

## Alternatives considered

| Alternative | Why not (for this INIT) |
|-------------|-------------------------|
| Flat intents + `capability` field only (single-stage still) | Does not change ranking; fails the product ask |
| Soft hierarchy (re-rank intents from top-2 capabilities) | Better cascade control; deferred to keep W3 small |
| Supervised capability/intent classifiers | Future INIT; needs labeled training beyond example banks |
| Capability = mean of intent centroids (not raw examples) | Biases toward intents with fewer examples less; example-union is simpler and matches “capability = all phrases in domain” |

## Related

- [INIT-INTENTIFIER-003](../product/INIT-INTENTIFIER-003.md)
- [ADR-002](ADR-002-centroid-cosine.md)
- [03-data-contracts.md](../product/03-data-contracts.md)
- Draft corpus: [intents-v2-capabilities.yaml](../product/drafts/intents-v2-capabilities.yaml)
