# ADR-002 — Example centroids and cosine distance classification

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-21 |
| **Initiative** | INIT-INTENTIFIER-001 |
| **Deciders** | Intentifier eng (Spec PR) |

## Context

Each known intent has a **description** and many **examples**. Classification must map a probe string to one intent using vector similarity. We need a single, reproducible prototype per intent for v1, plus a comparison metric that can be swapped later.

## Decision

1. **Prototype = centroid of example embeddings only.**  
   For intent \(i\) with example embeddings \(e_{i1},\ldots,e_{in}\):

   \[
   \bar{e}_i = \frac{1}{n}\sum_{j=1}^{n} e_{ij}
   \]

2. **Do not** include `description` text in the embedding average (description remains for UI/logs).
3. Store centroids in `artifacts/intent_centroids.npz`; prefer **L2-normalize** each centroid (and each probe embedding) before distance so cosine is well-behaved.
4. **v1 comparison method:** `cosine_distance` where

   \[
   d_{\cos}(a,b) = 1 - \frac{a\cdot b}{\|a\|\|b\|}
   \]

   (with normalized vectors this is \(1 - a\cdot b\)). Predicted intent = \(\arg\min_i d_{\cos}(q, \bar{e}_i)\). Expose top-k.
5. Expose a **`ComparisonEngine` protocol** so later metrics (euclidean, etc.) plug in without changing the CLI. v1 accepts only `COMPARISON_METHOD=cosine_distance`.

## Consequences

| Positive | Negative / mitigations |
|----------|-------------------------|
| Stable one-vector-per-intent for logging | Centroid can blur multi-modal intents; nearest-example can be added later as another method |
| Simple precompute + classify | Must re-precompute when examples change (`intents_hash`) |
| Metric seam ready for benchmarks | Only one metric implemented in W3 |

## Alternatives considered

| Alternative | Why not (for v1) |
|-------------|------------------|
| Nearest example → intent | Valid; deferred — product chose centroid |
| Embed description only | Ignores rich example bank |
| Description + examples mixed | Ambiguous weighting; harden later if needed |
| Cosine **similarity** as sort key | Equivalent ordering; product asked for cosine **distance** in logs |

## Related

- [03-data-contracts.md](../product/03-data-contracts.md)
- [ADR-001](ADR-001-pluggable-embedders.md)
- [INIT-INTENTIFIER-001](../product/INIT-INTENTIFIER-001.md)
