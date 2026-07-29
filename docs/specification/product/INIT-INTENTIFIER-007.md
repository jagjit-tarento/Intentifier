# INIT-INTENTIFIER-007 — Confidence-gated tool workflow

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-007` |
| **Status** | **Done** — W0–W6 complete; S1–S7 Met |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-006`](INIT-INTENTIFIER-006.md) (**Done** — arg schemas + extract + missing-required slice) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** After capability→intent classify and constrained arg extract, **score completeness + confidence**, then either **invoke a tool directly** (high confidence) or **ask an LLM to repair/decide** (low confidence / incomplete), then turn the tool result into a **user-facing response** (templates or LLM phrase). Full intent bank gets arg schemas. Tool and LLM are **pluggable ports** with in-repo **fakes** required for Done.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Keep Textual as the only user surface. **No** change to ranking math, hierarchy, centroids, or embedder plug-in interfaces. Live Cara HTTP / production LLM are **env-gated** and **not** required for Done. Multi-turn ask→merge dialogue remains out of scope.

---

## Problem

INIT-006 delivered a decision frame (`ArgsResult`: args + `missing_required` + `cara_action`) for three intents and stopped before tool execution. Non-slice intents showed empty args; there was no confidence score, tool invoke, or LLM fallback.

This INIT closed that gap: full-bank schemas, engineered confidence + route, pluggable ToolPort/LlmPort (fakes for Done), and TUI/TSV observability — without always-LLM cost or brittle always-tool calls.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Full-bank schemas** | Every leaf intent in `intents.yaml` has an `arg_schemas.yaml` entry (`cara_action` + args; zero-arg allowed) |
| **Extract coverage** | No non-slice skip; zero-arg → `{}`; weak fills surface via missing or low confidence |
| **Confidence + route** | Engineered score + hard completeness gate → `direct` \| `llm` \| `ask` |
| **ToolPort** | High-conf complete path invokes tool via pluggable port (`FakeToolPort` for Done) |
| **LlmPort** | Low-conf / incomplete path uses LLM to repair/decide (or `ask`); phrase after tool |
| **Observability** | `runs.tsv` + TUI show confidence, route, tool/ask outcome, response |
| **Traceability** | As-built + feature map + units for schemas / route / ports |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Ports | **1A** — `ToolPort` + `LlmPort` protocols; in-repo **fakes** for units/verify. Real Cara/LLM HTTP env-gated; **not** required for Done |
| Schema coverage | **2A** — **Every** leaf intent (63) gets a schema entry this INIT |
| Zero-arg intents | `args: {}`; extract returns empty filled; never missing; confidence from classify margins + default high rule_strength when no slots needed |
| Non-slice skip | **Removed in W2** — W1 promotes full-bank schemas but pipeline still skips extract outside `SLICE_INTENT_IDS` until rules cover the bank |
| Engine extract | Keep deterministic rules/parsers; expand coverage in W2. LLM fills/repairs **only** on `route=llm` |
| Confidence | Engineered `[0,1]` from `intent_margin`, `capability_margin`, `rule_strength`; **not** a neural head |
| Hard gate | `missing_required` non-empty → **never** `route=direct` |
| Thresholds | `ROUTE_CONFIDENCE_TAU` (default **0.75**); optional margin floors `ROUTE_INTENT_MARGIN_MIN` / `ROUTE_CAPABILITY_MARGIN_MIN` (defaults **0.05** / **0.05**) — contracts §8 |
| Route enum | `direct` → ToolPort; `llm` → LlmPort then maybe ToolPort; `ask` → no tool (clarify / missing) |
| Response | Deterministic templates when possible; else `LlmPort.phrase(tool_result)` |
| Orchestration | `classify_and_route` (or `run_probe`) → `RouteDecision`; `classify_and_log` writes new TSV cols |
| TUI | Type / Select / Random show confidence, route, response (W5); Batch may log cols without rich UI |
| ADR | [ADR-006](../adr/ADR-006-confidence-gated-tool-path.md) — gated tool path; classify math unchanged |
| Draft schemas | [`drafts/arg_schemas_v2.yaml`](drafts/arg_schemas_v2.yaml) → promote to `data/arg_schemas.yaml` in **W1** |

Profile: [00-service-profile](00-service-profile.md). Contracts: [03-data-contracts](03-data-contracts.md) §7–§8.

---

## Confidence and routing (normative)

```text
intent_margin     = d(intent_2) - d(intent_1)   # from Prediction.top_k (cosine distance; larger gap ⇒ clearer)
capability_margin = d(cap_2) - d(cap_1)          # from Prediction.capability_top_k
complete          = len(missing_required) == 0
rule_strength     ∈ [0,1]                       # extractor metadata (strong pattern vs weak/empty)

score = clamp01(
  0.40 * norm_margin(intent_margin)
+ 0.20 * norm_margin(capability_margin)
+ 0.40 * rule_strength
)

if not complete:
  route = llm   # may become ask after LlmPort
elif score >= τ and margins ≥ floors:
  route = direct
else:
  route = llm
```

`norm_margin` maps raw distance gaps into `[0,1]` with a soft cap (lock implementation constant in W3; default cap **0.20** distance units → 1.0).

---

## Pipeline (target)

```text
[probe]     utterance
[have]      classify → Prediction                         # unchanged math
[have]      extract_args → ArgsResult                     # full bank
[new]       score → extract_confidence + route
[branch]    direct → ToolPort.invoke(cara_action, args)
            llm    → LlmPort.repair_or_decide(...) → tool or ask
            ask    → response_text clarifying; no tool
[new]       response = template(tool_result) | LlmPort.phrase(...)
[present]   TUI / runs.tsv: confidence, route, llm_used, response
```

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-007-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs gate | none (docs) | **Done** — INIT Accepted; ADR-006; contracts §7–§8; draft full-bank schemas; as-built Planned; README / AGENTS / profile Active INIT |
| **W1** | — | Full-bank schema load + bank id parity | **Done (this wave)** — promote `arg_schemas_v2` → `data/arg_schemas.yaml`; loaders reject missing/extra vs bank; empty `args` + `number` |
| **W2** | — | Extract vs expanded gold | **Done (this wave)** — shared default + zero-arg; gold expanded; non-slice skip removed; `rule_strength` |
| **W3** | optional smoke | FakeEmbedder route fixtures | **Done (this wave)** — scorer + `RouteDecision` + `classify_and_route`; TSV `extract_confidence` / `route` |
| **W4** | — | FakeToolPort call counts | **Done (this wave)** — `ToolPort` + fake; high-conf invoke; TSV `tool_action` |
| **W5** | skip-or-pass Type | FakeLlmPort + Pilot | **Done** — `LlmPort` + fake; low-conf path; templates/phrase; TUI confidence/route/response |
| **W6** | Close-out | optional polish | **Done (this wave)** — as-built **Done**; S1–S7 Met; `/ground-spec`; Active INIT → none |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| Full-bank schema load / parity | yes | — | — |
| Extract vs gold | yes (no HF) | — | — |
| Confidence / route | FakeEmbedder + fixtures | optional | do not re-assert cosine |
| ToolPort direct | FakeToolPort | — | live Cara **entire Done bar** |
| LlmPort + response / TUI | FakeLlmPort + Pilot | skip-or-pass | live LLM **entire Done bar** |

**Overlap rule:** Do not re-assert cosine / hierarchy / INIT-004 timing math. Assert schemas, extract gold, route telemetry, port call counts, TSV columns, TUI labels.

---

## Success criteria

| ID | Criterion | Status |
|----|-----------|--------|
| S1 | Full-bank arg schemas load; every `intents.yaml` leaf has a schema | **Met** — `data/arg_schemas.yaml` (63); `load_arg_schemas` parity + empty/`number` |
| S2 | Extract works for all intents (zero-arg empty; gold suite passes) | **Met** — default weak + zero-arg; gold ≥75 rows; skip removed |
| S3 | Confidence + route: incomplete never `direct`; high/low fixtures assert route | **Met** — `intentifier.route`; `classify_and_route`; TSV §5e; incomplete→llm |
| S4 | High-conf path invokes `ToolPort` without `LlmPort` | **Met** — `FakeToolPort`; `classify_and_route` invoke on `direct` only; TSV `tool_action` |
| S5 | Low-conf path uses `LlmPort` before tool (or `ask`) | **Met** — `FakeLlmPort`; incomplete→`ask`; complete low-conf→tool+phrase; `llm_used` |
| S6 | TUI Type/Select/Random show confidence, route, outcome, response | **Met** — widgets + `format_route_display`; Pilot label asserts |
| S7 | `make check && make test && verify_all` green; as-built marks INIT-007 Done | **Met** — `VERIFY_HF=0` gate; as-built Done; Active INIT none |

### Ground-spec (W6)

Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S7. Live Cara/LLM not required for Done; multi-turn ask-merge remains out of scope.

---

## Constraints

- No initiative blocks in `AGENTS.md`
- No Typer CLI revival
- Artifacts / results / `.env` stay gitignored
- No change to hard hierarchy, centroids, or `COMPARISON_METHOD`
- Fakes satisfy Done; live HTTP optional behind env

---

## Out of scope

- Live Cara HTTP / production LLM **required** for Done
- Multi-turn ask-for-missing → merge → re-check dialogue
- Replacing classify with LLM
- Soft re-rank / ML confidence heads
- Mid-batch cancel; hot-reload embedder

---

## Dev read order

1. This INIT
2. [ADR-006](../adr/ADR-006-confidence-gated-tool-path.md)
3. [ADR-005](../adr/ADR-005-constrained-arg-extract.md) (extract frame; execute supersession noted in ADR-006)
4. [03-data-contracts](03-data-contracts.md) §7–§8
5. Draft: [`arg_schemas_v2.yaml`](drafts/arg_schemas_v2.yaml)
6. As-built + `tests/README.md`
7. Existing `pipeline.py` / `args/` / TUI Type·Select·Random (do not alter ranking)

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-27 | **W0 Accepted** — confidence-gated tool workflow INIT; waves W1–W6 Planned; ADR-006 Accepted; contracts §7–§8; draft full-bank schemas |
| 0.2 | 2026-07-27 | **W1 Done** — full-bank `arg_schemas.yaml`; loader parity; S1 Met; non-slice skip clarified → W2 |
| 0.3 | 2026-07-27 | **W2 Done** — extract all schemas; `rule_strength`; skip removed; gold expanded; S2 Met |
| 0.4 | 2026-07-27 | **W3 Done** — scorer + `RouteDecision` + `classify_and_route`; TSV §5e; S3 Met |
| 0.5 | 2026-07-27 | **W4 Done** — ToolPort + FakeToolPort; direct invoke; TSV `tool_action`; S4 Met |
| 0.6 | 2026-07-27 | **W5 Done** — LlmPort + FakeLlmPort; ask/llm paths; response templates; TUI route/reply; S5–S6 Met |
| 0.7 | 2026-07-29 | **W6 Done** — Status Done; ground-spec S1–S7; Active INIT → none |
