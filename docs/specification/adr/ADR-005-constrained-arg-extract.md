# ADR-005 — Constrained arg extract after classify

| Field | Value |
|-------|-------|
| **Status** | Accepted — extract frame remains; **execute OOS (§5) superseded** for gated path by [ADR-006](ADR-006-confidence-gated-tool-path.md) (INIT-007) |
| **Date** | 2026-07-27 |
| **Initiative** | INIT-INTENTIFIER-006 |
| **Deciders** | Intentifier eng (Spec PR) |

## Context

Intentifier classifies probes with a hard **capability → intent** hierarchy (ADR-004). Downstream Kara tooling needs **typed arguments** and a clear **missing-required** signal before a tool can run. Centroid similarity is the wrong mechanism for places, clock times, delays, and free-text tasks. An LLM-only router would fight the existing taxonomy and make gold tests expensive and flaky.

## Decision

1. **Keep classify.** Capability and intent selection remain embedding + centroid cosine (ADR-002 / ADR-004). This ADR does **not** change ranking math.

2. **Add a second stage:** given `(utterance, intent_id)`, run **`extract_args`** against a per-intent **arg schema** SSOT (YAML), producing an **`ArgsResult`**:
   - `args` — filled slot values
   - `missing_required` — required / unresolved XOR gaps
   - `unused_spans` — optional leftover spans (may be empty in v1)
   - `cara_action` — Intentifier intent id → Cara `capability.action` string (map only; **no execute** in INIT-006)

3. **Engine v1:** deterministic rules / patterns / parsers per intent. **No** LLM extract in INIT-006. LLM slot-fill is deferred for hard free-text slots only.

4. **Schemas are separate from the intent bank.** Arg schemas live in their own YAML (`data/arg_schemas.yaml` after promote); they are **not** mixed into `intents.yaml` example lists.

5. **Tool execution is out of band.** Intentifier owns the decision frame (intent + args + missing). Calling Cara tools happens only after required args are complete, in a later INIT or external adapter — not in ADR-005’s INIT-006 scope.

6. **Vertical slice first.** INIT-006 implements schemas + extract + TUI/TSV for three intents only (`navigate_direct`, `distance`, `set_reminder`); expand coverage later one capability at a time.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Matches Cara routing mental model | Per-intent extractors to maintain — start with three |
| Gold-testable, deterministic | Rules fail on messy free text — defer LLM (Option D) |
| Clear missing-required UX | Ask/merge dialogue still out of scope |
| Does not disturb classify benchmarks | Wrong intent cascades wrong schema — hierarchy quality remains upstream |

## Alternatives considered

| Alternative | Why not (for this INIT) |
|-------------|-------------------------|
| LLM does intent + args + tool call | Expensive, flaky, hard to test; fights taxonomy |
| Embeddings / centroids for slots | Slots are not classes; places/times fail |
| Classify → LLM fill slots only | Useful later for hard slots; overkill for v1 slice |
| Wire Cara tools in-repo now | Scope blow-up before extract frame is solid |
| Schemas for entire Cara surface at once | Slow, unvalidated; reject big-bang |

## Related

- Initiative: [INIT-INTENTIFIER-006](../product/INIT-INTENTIFIER-006.md)
- Follow-on: [ADR-006](ADR-006-confidence-gated-tool-path.md) (INIT-007 — confidence-gated `ToolPort` / `LlmPort`)
- Contracts: [03-data-contracts §7](../product/03-data-contracts.md)
- Prior: [ADR-004](ADR-004-capability-intent-hierarchy.md), [ADR-002](ADR-002-centroid-cosine.md)
