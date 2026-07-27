# INIT-INTENTIFIER-006 — Arg schemas + extract + missing-required

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-006` |
| **Status** | **Done** — W0–W5 landed; three-intent arg schemas + extract + missing-required; TSV + TUI show args/missing |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-005`](INIT-INTENTIFIER-005.md) (**Done** — RuntimeSession preload) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** After capability→intent classify, fill **constrained args** from a per-intent **arg schema**, return **`ArgsResult`** (`args`, `missing_required`, `unused_spans`), log the decision frame, and show it in the TUI. Vertical slice: three intents only. **No** Cara tool execution in this INIT.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Keep Textual as the only user surface. **No** change to ranking math, hierarchy, centroids, or embedder plug-in interfaces. Extract engine v1 is **deterministic rules/patterns** only (no LLM). Cara tool calls, pipe-delimited formatters that execute tools, and conversational ask/merge loops are **out of scope**.

---

## Problem

Intentifier already classifies **capability → intent**. Cara (and any tool router) needs **args** and a clear **missing-required** signal before a tool can run. Today the pipeline stops at `intent_id`. Embeddings and centroids are the wrong tool for places, times, delays, and free-text tasks — slots are not classes.

Without a schema + extract layer, the next step would either be an LLM-does-everything router (expensive, flaky, fights the taxonomy) or premature full tool wiring in this benchmark repo.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Schema SSOT** | Per-intent arg schemas (`cara_action`, args, required/omit/XOR) for the slice |
| **Extract API** | `extract_args(text, intent_id, schema) → ArgsResult` |
| **Missing-required** | Required/XOR gaps listed explicitly; ready vs incomplete is visible |
| **Gold** | ~20 rows per slice intent: utterance → intent → args → missing |
| **Orchestration** | Library path classify → extract without changing hierarchy math |
| **Observability** | `runs.tsv` + TUI Type/Select/Random show args + missing |
| **Traceability** | As-built + feature map + units for schema/extract |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Slice intents | `navigate_direct`, `distance`, `set_reminder` **only** |
| Schema home | New YAML SSOT — draft [`drafts/arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml); promote to `data/arg_schemas.yaml` in **W1**. **Not** embedded in `intents.yaml` examples |
| Schema fields | Per intent: `cara_action`; args map (`name` → `type`, `required`, omit / enum / XOR constraints) |
| Cara map | Spec rows on schema (`cara_action`); **no** live tool calls this INIT |
| Extract API | `extract_args(text, intent_id, schema) -> ArgsResult` |
| `ArgsResult` | `intent_id`, `cara_action`, `args: dict[str, str]`, `missing_required: list[str]`, `unused_spans: list[str]` (may be empty in v1) |
| Orchestration | `classify_and_extract` (or pipeline helper) = classify then extract for **predicted** `intent_id` |
| Engine v1 | Deterministic rules/regex/parsers per intent; **no** LLM |
| XOR (`set_reminder`) | Exactly one of `time` \| `delay` required with `task`. If **neither** or **both** clear → both `time` and `delay` listed in `missing_required` (unresolved); do not keep conflicting filled values |
| Omit | `navigate_direct.origin` is omit — do not extract; destination-only |
| Gold | Draft [`drafts/args_gold_v1.tsv`](drafts/args_gold_v1.tsv); promote to `tests/fixtures/args_gold.tsv` in **W2** — ~20 rows/intent |
| Gold pass bar | **All** fixture rows must pass unit extract (S2) |
| TSV | W3 adds `args_json` + `missing_required` on `runs.tsv` (after latency cols) |
| Non-slice predicted intent | Skip extract when `intent_id` ∉ `{navigate_direct, distance, set_reminder}`; log `args_json={}` and empty `missing_required` (no `ArgSchemaError`) |
| TUI | W4: Type / Select / Random show intent + filled args + missing; Batch may log columns without rich arg UI |
| TUI ArgsResult delivery | `classify_and_log` returns `(Prediction, ArgsResult)`; widgets `#result-args` / `#result-missing` (`args: …` / `missing_required: …`; empty → `(none)`) |
| Cara execute | **Out of scope** this INIT |
| ADR | [ADR-005](../adr/ADR-005-constrained-arg-extract.md) — constrained slot-fill after classify |

Profile: [00-service-profile](00-service-profile.md). Contracts: [03-data-contracts](03-data-contracts.md) §7.

---

## Normative slice schemas

Canon draft = [`drafts/arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml). Intent ids below are **exact**.

| Intent | `cara_action` | Required / rules | Omit / notes |
|--------|---------------|------------------|--------------|
| `navigate_direct` | `navigation.navigate` | `destination` (place) | omit `origin` (implicit here) |
| `distance` | `navigation.distance` | `destination`; optional `origin`, `mode` | `mode` ∈ drive/walk/cycle/transit when present |
| `set_reminder` | `reminders.set` | `task` + XOR(`time`, `delay`) | conflict/neither → both when/delay in `missing_required` |

---

## Pipeline (target)

```text
[probe]     utterance
[have]      classify → Prediction (capability + intent)   # unchanged math
[new]       extract_args(text, intent_id, schema) → ArgsResult
[gate]      missing_required empty? → ready for tool (not called this INIT)
[present]   TUI / runs.tsv show intent + args + missing
[deferred]  formatter / Cara tool call / ask→merge loop
```

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-006-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs gate | none (docs) | **Done (this wave)** — INIT Accepted; contracts §7; ADR-005; draft schemas + gold; as-built Planned; README / AGENTS / profile Active INIT |
| **W1** | — | Schema load + `ArgsResult` + cara map | **Done (this wave)** — promote `data/arg_schemas.yaml`; `intentifier.args` loaders; units prove validation for 3 intents |
| **W2** | — | Rule extract vs gold | **Done (this wave)** — `extract_args` for slice; gold suite all rows |
| **W3** | optional Type smoke | FakeEmbedder / inject intent | **Done (this wave)** — `classify_and_extract` / pipeline hook; `runs.tsv` `args_json` + `missing_required` |
| **W4** | skip-or-pass Type | Pilot + mocked extract | **Done (this wave)** — Type / Select / Random show args + missing |
| **W5** | Close-out | optional polish | **Done (this wave)** — as-built **Done**; S1–S6 Met; `/ground-spec`; Active INIT → none |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| Schema load / validation | yes | — | — |
| Extract vs gold (3 intents) | yes (no HF) | — | — |
| Pipeline classify→extract | FakeEmbedder or inject `intent_id` | optional live Type smoke | do not re-assert cosine |
| TUI display | Pilot + mocked extract | skip-or-pass live Type | — |
| Cara tool call | — | — | **entire INIT** |

**Overlap rule:** Do not re-assert cosine / hierarchy / INIT-004 timing math. Assert schema fields, extract gold, TSV columns, and TUI display of args/missing.

---

## Success criteria

| ID | Criterion | Status |
|----|-----------|--------|
| S1 | Arg schema SSOT loads for the 3 slice intents with `cara_action` + required/optional/XOR rules | **Met** — `load_arg_schemas` + `tests/unit/test_arg_schema.py` |
| S2 | `extract_args` returns `ArgsResult` matching gold suite (**all** fixture rows) | **Met** — `extract_args` + `tests/unit/test_extract_args.py` (60/60) |
| S3 | Library path classify → extract without changing hierarchy math | **Met** — `classify_and_extract`; non-slice skip |
| S4 | `runs.tsv` logs `args_json` + `missing_required` | **Met** — `append_run` + pipeline/batch |
| S5 | TUI Type/Select/Random show filled args and missing required | **Met** — `#result-args` / `#result-missing`; Pilot + live prefix |
| S6 | `make check && make test && verify_all` green; as-built marks INIT-006 Done | **Met** in W5 close — `VERIFY_HF=0` gate green; as-built Done |

### Ground-spec (W5)

Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S6. Arg extract closed for the three-intent slice; Cara execute / LLM slots / ask-merge / full-bank schemas remain out of scope.

---

## Constraints

- No initiative blocks in `AGENTS.md`
- No Typer CLI revival
- Artifacts / results / `.env` stay gitignored
- No change to hard hierarchy, centroids, or `COMPARISON_METHOD`
- No LLM extract in v1
- No live Cara tool HTTP / in-process execute

---

## Out of scope

- Live Cara tool calls / HTTP adapters
- Pipe-delimited Cara formatter that invokes tools (deferred follow-up)
- LLM slot fill (Option D — later INIT for hard free text)
- Schemas for remaining bank intents (expand one capability at a time after this INIT)
- Soft re-rank / ML heads / abstain
- Conversational ask-for-missing → merge → re-check loop (post-006 UX)
- Mid-batch cancel; hot-reload embedder

---

## Dev read order

1. This INIT
2. [ADR-005](../adr/ADR-005-constrained-arg-extract.md)
3. [03-data-contracts](03-data-contracts.md) §7
4. Drafts: [`arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml), [`args_gold_v1.tsv`](drafts/args_gold_v1.tsv)
5. As-built + `tests/README.md`
6. Existing `classify.py` / `pipeline.py` / TUI Type·Select·Random (do not alter ranking)

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-27 | **W0 Accepted** — arg schemas + extract + missing-required INIT; waves W1–W5 Planned; ADR-005 Accepted; contracts §7; draft SSOT |
| 0.2 | 2026-07-27 | **W1 Done** — `data/arg_schemas.yaml` promoted; `ArgsResult` + `load_arg_schemas`; S1 Met |
| 0.3 | 2026-07-27 | **W2 Done** — `extract_args` + rule modules; gold fixture; S2 Met (60/60) |
| 0.4 | 2026-07-27 | **W3 Done** — `classify_and_extract`; `runs.tsv` args cols; S3–S4 Met |
| 0.5 | 2026-07-27 | **W4 Done** — TUI args + missing display; S5 Met |
| 0.6 | 2026-07-27 | **W5 Done** — Status Done; ground-spec S1–S6; Active INIT → none |
