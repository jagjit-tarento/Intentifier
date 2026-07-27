# ADR-006 — Confidence-gated tool path after extract

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-27 |
| **Initiative** | INIT-INTENTIFIER-007 |
| **Deciders** | Intentifier eng (Spec PR) |

## Context

INIT-006 / [ADR-005](ADR-005-constrained-arg-extract.md) added constrained arg extract after classify and deliberately left **tool execution out of band**. The decision frame (`ArgsResult`) is live for a three-intent slice. Downstream needs a way to:

1. Call a tool when args are complete and the pipeline is confident enough, **without** an LLM routing round-trip.
2. Fall back to an LLM when confidence is low or required args are missing / ambiguous.
3. Turn structured tool output into a natural-language user response (templates or LLM phrase).

An always-LLM router fights the existing taxonomy and wastes latency/cost. An always-tool path mis-fires on weak margins and incomplete slots.

## Decision

1. **Keep classify and extract.** Capability→intent ranking math (ADR-002 / ADR-004) and schema+rules extract (ADR-005) stay. This ADR does **not** change centroid cosine.

2. **Add a third stage:** score completeness + engineered confidence → **`RouteDecision`** with `route ∈ {direct, llm, ask}`.

3. **Hard gate:** `missing_required` non-empty ⇒ never `direct`. Incomplete probes go to `llm` (which may yield `ask`).

4. **Confidence** is an engineered `[0,1]` score from intent/capability **margins** (from existing `Prediction` top-k) plus extractor **`rule_strength`**. No neural confidence head in this INIT.

5. **Pluggable ports:**
   - **`ToolPort.invoke(cara_action, args) → tool_result`**
   - **`LlmPort.repair_or_decide(...)`** and **`LlmPort.phrase(tool_result)`**
   - In-repo **fakes** are the Done bar. Live Cara/LLM HTTP is env-gated and optional.

6. **Full-bank schemas.** Every leaf intent in `intents.yaml` has an arg schema entry (zero-arg allowed). Non-slice skip from INIT-006 is removed once W1+ lands.

7. **Supersession of ADR-005 §5 (execute OOS):** For INIT-007’s gated path, Intentifier **may** invoke tools via `ToolPort` when `route=direct` (or after a successful LLM repair). ADR-005’s extract frame remains; “never execute in-repo” no longer applies to this gated workflow. Live Cara production wiring remains optional.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Skips LLM when deterministic path is solid | Threshold tuning — lock defaults; gold route fixtures |
| Recoverability via LLM on weak extracts | Fake ports required so Done does not need network |
| Full-bank schema parity with intent bank | Large schema/rules surface — zero-arg stubs + shared parsers |
| Clear TSV/TUI telemetry (`route`, `llm_used`) | Wrong intent + high conf still a risk — margin floors in gate |

## Alternatives considered

| Alternative | Why not (for this INIT) |
|-------------|-------------------------|
| Always LLM router | Expensive; fights taxonomy; defeats INIT-006 extract |
| Always tool when `missing_required` empty | Ignores weak intent margins; unsafe |
| Neural confidence head | Scope / data; defer past engineered score |
| Require live Cara + LLM for Done | Breaks FakeEmbedder-style local gate; Intentifier is a benchmark/TUI |
| Keep three-intent slice only | Product lock 2A — full bank this INIT |

## Related

- Initiative: [INIT-INTENTIFIER-007](../product/INIT-INTENTIFIER-007.md)
- Prior: [ADR-005](ADR-005-constrained-arg-extract.md), [ADR-004](ADR-004-capability-intent-hierarchy.md), [ADR-002](ADR-002-centroid-cosine.md)
- Contracts: [03-data-contracts §7–§8](../product/03-data-contracts.md)
