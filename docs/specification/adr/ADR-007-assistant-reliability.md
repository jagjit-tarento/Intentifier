# ADR-007 — Assistant reliability under latency budget

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-29 |
| **Initiative** | INIT-INTENTIFIER-008 |
| **Deciders** | Intentifier eng (Spec PR) |

## Context

INIT-007 / [ADR-006](ADR-006-confidence-gated-tool-path.md) added a confidence-gated ToolPort/LlmPort path with in-repo fakes. The gate is live, but end-to-end assistant quality across the full intent bank remains weak: sparse extract rules, example collisions, conservative scoring that skips `direct`, FakeLlmPort that cannot repair or phrase knowledge, and no stratified reliability measurement. Latency (local HF / Pi) must stay first-class — always-on LLM classify or large embedders are not acceptable defaults.

## Decision

1. **Measure first.** Introduce a stratified `assistant_eval` suite covering **every** capability in `intents.yaml`, with regression anchors. Numeric S-criteria floors are locked only after measuring the INIT-007 baseline on that suite.

2. **Latency-gated embedder bake-off.** Keep `all-MiniLM-L6-v2` as baseline ([ADR-001](ADR-001-pluggable-embedders.md)). Compare same-class candidates (`bge-small`, `gte-small`; optional `openai_compat`). Promote a new default **only if** suite accuracy improves **and** p95 `embed_ms` ≤ 1.5× MiniLM **and** p95 ≤ 150 ms on short probes.

3. **Bank hygiene before model churn.** Collision audit and paraphrase coverage across all leaves; re-precompute after edits. Do not treat cherry-picked demo utterances as Done.

4. **Extract platform.** Prefer reusable fillers by arg `type` (`number`, `place`, `clock_or_datetime`, `text` patterns) plus thin intent glue over one-off regexes. LLM fill remains only on `route=llm`.

5. **Extend routing (ADR-006):**
   - **Strong-complete boost** when `rule_strength ≥ 0.9` and complete (default +0.15 clamp01) to raise justified `direct` rate.
   - **`abstain`** when margins fail floors **and** top-1 distance exceeds a refuse threshold — **no tool** (avoids wrong zero-arg invokes).
   - Incomplete still never `direct`.

6. **Real LlmPort env-gated.** Fake remains CI Done bar. Live adapter repairs residual slots and phrases knowledge/trivia; never silent wrong Cara tools for open Q&A.

7. **Keep hard hierarchy and cosine.** No soft ML re-rank head and no always-on LLM classify in INIT-008.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Full-bank reliability becomes measurable | Suite authoring cost — stratify by capability, reuse gold |
| Latency stays explicit in promote gates | Bake-off may keep MiniLM — then invest in bank/extract |
| Fewer wrong tools via abstain | Threshold tuning — lock defaults; suite histograms in W4 |
| More justified `direct` via boost | Over-boost risk — require complete + strong extract only |
| Knowledge path without fake-only ask | Live LLM optional; Fake CI unchanged |

## Alternatives considered

| Alternative | Why not (for this INIT) |
|-------------|-------------------------|
| Always-on LLM classify | Breaks latency target; abandons taxonomy investment |
| Soft ML re-rank head | Deferred; try bank/extract/bake-off first |
| Blind MiniLM → large model swap | Latency; no suite proof |
| Patch only demo probes | Not an all-round assistant |

## References

- Initiative: [INIT-INTENTIFIER-008](../product/INIT-INTENTIFIER-008.md)
- Prior: [ADR-006](ADR-006-confidence-gated-tool-path.md), [ADR-001](ADR-001-pluggable-embedders.md), [ADR-002](ADR-002-centroid-cosine.md)
