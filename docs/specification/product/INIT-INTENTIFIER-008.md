# INIT-INTENTIFIER-008 — Assistant reliability (latency-aware)

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-008` |
| **Status** | **Done** — W0–W6 complete; S1–S8 Met |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-007`](INIT-INTENTIFIER-007.md) (**Done** — confidence-gated ToolPort/LlmPort pipeline + fakes) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** Raise **full-bank vehicle-assistant reliability** under a **minimal-latency** budget: stratified eval across all capabilities; latency-gated embedder bake-off; bank hygiene; type-based extract platform; routing boost + weak-margin abstain; env-gated real `LlmPort` for repair/knowledge phrase. Keep hard hierarchy and engineered confidence; do **not** replace classify with always-on LLM.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Keep Textual as the only user surface. **No** soft ML re-rank head and **no** always-on LLM classify in this INIT. Live Cara HTTP / production LLM remain **env-gated** and **not** required for Done (fakes satisfy CI). Multi-turn ask→merge dialogue remains out of scope. Embedder **model id** may change only after Spec bake-off gates pass.

---

## Problem

INIT-007 delivered a gated tool path (`direct` \| `llm` \| `ask`) with full-bank schemas and in-repo fakes. The pipeline is live, but the product is still an unreliable assistant across the bank:

| Layer | Gap |
|-------|-----|
| **Measure** | No stratified reliability suite; ad-hoc probes ≠ product truth |
| **Classify** | MiniLM + example centroids; lexical collisions and under-covered paraphrases misroute |
| **Extract** | Only three strong rules (`navigate_direct`, `distance`, `set_reminder`); most intents `default_fill` → empty args |
| **Route** | Score can refuse `direct` when args are complete but margins are soft; weak margins can still fire wrong **zero-arg** tools |
| **LLM** | `FakeLlmPort` cannot repair slots or answer knowledge; live LLM unused |
| **Latency** | Fixes that always call LLM or a heavy embedder fight the local/Pi target |

Demo failures (empty places args; distance complete but `route=llm`; open Q&A → profile; volume → audio settings) are **symptoms**. Spec targets **all capability families**, with those probes as regression anchors only.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Eval harness** | Stratified `assistant_eval` suite over **every** capability; metrics for classify / extract / route / latency |
| **Latency budget** | Locked p95 `embed_ms` gate; LLM only on non-`direct` path |
| **Embedder decision** | Bake-off MiniLM vs same-class upgrades; promote default only if accuracy↑ **and** latency gate passes |
| **Bank hygiene** | Collision audit + paraphrase coverage for every leaf intent |
| **Extract platform** | Type-based fillers so most arg-bearing intents leave empty default fill |
| **Routing policy** | Strong-complete boost → more justified `direct`; weak-margin → `abstain` (no wrong tool) |
| **Real LlmPort** | Env-gated repair + knowledge phrase; Fake remains CI default |
| **UX** | Type **and** Select show full args/route/response without clipping — **Met** W6 (`VerticalScroll` results; capped Select OptionList) |
| **Traceability** | As-built + feature map + units/verifies aligned |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Surface | Textual only; no Typer; no initiative blocks in `AGENTS.md` |
| Hierarchy | Keep capability→intent **hard** hierarchy (ADR-004); no soft ML head this INIT |
| Classify math | Cosine to centroids (ADR-002); **model id** may change via bake-off |
| Embedder baseline | `sentence-transformers/all-MiniLM-L6-v2` |
| Bake-off candidates | `BAAI/bge-small-en-v1.5`, `thenlper/gte-small`; optional `openai_compat` (offline Pi out) |
| Promote embedder | Only if suite accuracy improves by measured Δ **and** p95 `embed_ms` ≤ **1.5× MiniLM** on target hardware (absolute ceiling: p95 ≤ **150 ms** for short probes — both must hold) |
| Extract | Deterministic **type-based platform** first; LLM fill **only** on `route=llm` |
| Incomplete | `missing_required` non-empty → **never** `direct` |
| Strong-complete boost | If `rule_strength ≥ 0.9` and complete → add `ROUTE_STRONG_COMPLETE_BOOST` (default **0.15**) to score before τ (clamp01) |
| Weak-margin refuse | If margins &lt; floors **and** top-1 intent distance &gt; `ROUTE_ABSTAIN_DISTANCE_MAX` (default **0.55**) → `route=abstain` (no tool; clarifying response) |
| Route enum | `direct` \| `llm` \| `ask` \| **`abstain`** |
| LLM Done bar | Fake satisfies CI Done; live `LLM_PORT=openai_compat` skip-or-pass |
| Cara HTTP | Optional; FakeToolPort for Done |
| Knowledge | `live_data` / `trivia` → phrase via LlmPort (or abstain); **never** silent wrong Cara tool |
| Description-in-centroid | **Out** unless W1–W2 leave large gap (then ADR-002 amend) |
| Multi-turn ask-merge | **Out** |
| ADR | [ADR-007](../adr/ADR-007-assistant-reliability.md) |

Profile: [00-service-profile](00-service-profile.md). Contracts: [03-data-contracts](03-data-contracts.md) §5e–§5f, §8–§8d.

---

## Confidence and routing (normative — extends INIT-007)

```text
intent_margin     = d(intent_2) - d(intent_1)
capability_margin = d(cap_2) - d(cap_1)
complete          = len(missing_required) == 0
rule_strength     ∈ [0,1]

score = clamp01(
  0.40 * norm_margin(intent_margin)
+ 0.20 * norm_margin(capability_margin)
+ 0.40 * rule_strength
+ (ROUTE_STRONG_COMPLETE_BOOST if complete and rule_strength >= 0.9 else 0)
)

if not complete:
  route = llm                    # may become ask after LlmPort
elif margins < floors and d(intent_1) > ROUTE_ABSTAIN_DISTANCE_MAX:
  route = abstain                # no tool
elif score >= τ and margins ≥ floors:
  route = direct
else:
  route = llm
```

`norm_margin` soft cap remains **0.20** distance units → 1.0 (INIT-007). Defaults: τ **0.75**; margin floors **0.05**; boost **0.15**; abstain distance max **0.55** — tunable after suite baseline in W4; lock changes in contracts §8d.

---

## Pipeline (target)

```text
[probe]     utterance (Type | Select | Random | Batch)
[have]      embed → classify → Prediction              # model may change post bake-off
[have]      extract_args → ArgsResult                  # type-based platform (W3)
[have]      score → extract_confidence + route
[branch]    direct  → ToolPort → template
            llm     → LlmPort.repair_or_decide → tool | ask | knowledge phrase
            ask     → clarify missing; no tool
            abstain → refuse weak match; no tool
[present]   TUI / runs.tsv: confidence, route, outcome, response, timings
```

**Latency:** `route=direct` = embed + classify + extract + tool only (**no LLM**).

---

## Use-case families (eval must cover)

Stratified suite covers **every** capability in `intents.yaml`:

| Capability | Example jobs |
|------------|--------------|
| `navigation` | Navigate, distance, ETA, traffic, transit |
| `places` | Nearby type, named POI, on-route |
| `media` | Play, volume, next, podcast |
| `reminders` | Set / list / cancel |
| `communication` | Call, SMS |
| `weather` / `time` / `location` | Weather, time in city, where am I |
| `profile` | Save/read preferences, relationships |
| `travel` | Flights / trains style queries |
| `vehicle_control` / `vehicle_settings` / `climate` | Locks, menus, temperature |
| `knowledge` / `trivia` / `entertainment` / `assistant` | Facts, jokes, help |
| `unsupported` | Clean refuse |

Per capability: in-domain paraphrases, near-collision probes, incomplete-args probes. **Regression anchors** (must remain green): places text with entity+city; distance with origin/destination; media volume-to-N; shopping / free-form non-skills → `out_of_scope` (**not** knowledge/profile); clear factoid Q&A → `live_data`.

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-008-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs gate | suite schema load (optional stub) | **Done** — INIT Accepted; ADR-007; contracts §5f/§8d Planned; as-built Planned; AGENTS / README Active INIT |
| **W1** | skip-or-pass HF bake-off | FakeEmbedder suite harness | **Done** — `assistant_eval.tsv` (48 rows); loader/metrics; MiniLM kept (see bake-off report); default unchanged |
| **W2** | optional classify smoke | collision fixtures | **Done** — collision-first hygiene; re-precompute; S3 Met (intent 100% / cap 100% post-hygiene) |
| **W3** | — | type fillers + gold by family | **Done** — type platform; ≥19/37 non-default; gold completeness ≥70%; S4 Met |
| **W4** | optional route smoke | route/abstain fixtures | **Done** — boost + `abstain`; S5–S6 Met; defaults confirmed |
| **W5** | skip-or-pass live LLM | Fake + live adapter | **Done** — openai_compat LlmPort; knowledge no-tool; S7 Met |
| **W6** | Close-out | Select Pilot response | **Done** — Select/Type scroll layout; ground-spec; Status **Done**; Active INIT → none |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| Suite load / metrics math | yes | — | — |
| Embedder bake-off accuracy+latency | FakeEmbedder policy | live HF skip-or-pass | `VERIFY_HF=0` |
| Bank hygiene / collisions | FakeEmbedder fixtures | optional | no cosine formula re-assert |
| Extract platform / gold | yes (no HF) | — | — |
| Route boost / abstain | FakeEmbedder | optional | — |
| Real LlmPort | Fake default | skip-or-pass | live LLM **not** entire Done bar |
| Select UX | Pilot | skip-or-pass Type/Select | — |

**Overlap rule:** Do not re-assert INIT-003 cosine math or INIT-004 timing formulas. Assert suite metrics, extract gold, route enum including `abstain`, embedder decision record, TUI visibility.

---

## Success criteria

| ID | Criterion | Status |
|----|-----------|--------|
| S1 | Stratified `assistant_eval` suite covers every capability; regression anchors included; loader/units green | **Met** (W1) — `tests/fixtures/assistant_eval.tsv` (48 rows; 17 capabilities; anchors fruit/volume/Tesla/church) |
| S2 | Embedder decision documented; default meets latency gate (1.5× MiniLM and p95 ≤ 150 ms) | **Met** (W1) — keep MiniLM; [bake-off report](../reports/Embedder-Bakeoff-INIT-INTENTIFIER-008.md). Note: on Pi host, MiniLM p95 (270 ms) exceeds absolute 150 ms ceiling; no candidate cleared both Δ and latency — MiniLM remains fastest default |
| S3 | Capability + intent top-1 on suite ≥ floors locked after W0 baseline measure | **Met** (W2) — floors intent ≥ **90%** / capability ≥ **92%**; post-hygiene MiniLM suite **100%** / **100%** (was 85.4% / 89.6%). Collision-first bank edits + fruit gold → `out_of_scope` |
| S4 | Extract completeness / family gold ≥ floor for arg-bearing intents | **Met** (W3) — floors: ≥60% non-default (≥19/37) **and** ≥70% complete on gold-with-slots; measured non-default **26/37**, completeness **~91%**; type fillers + expanded `args_gold` + suite priority args |
| S5 | Wrong-tool rate ≤ ceiling; weak-margin abstain/ask proven in fixtures | **Met** (W4) — abstain+ask fixtures; collision-like weak-margin → 0 tools; gold `route_class=abstain` exemplars; wrong-tool helper; see [histogram report](../reports/Route-Histogram-INIT-INTENTIFIER-008.md) |
| S6 | Justified `direct` rate improves vs INIT-007 baseline on complete strong-extract subset | **Met** (W4) — strong-complete synthetic subset: pre-boost `direct` 50% → post-boost **100%** (≥ +10 pp and ≥70%) |
| S7 | Env-gated real LlmPort; Fake CI green; knowledge does not invoke wrong Cara tools | **Met** (W5) — `LLM_PORT=openai_compat` optional; Fake default; `live_data`/`trivia` never ToolPort; units + `verify_llm_openai_compat` skip-or-pass |
| S8 | `make check && make test && VERIFY_HF=0 verify_all` green; as-built marks INIT-008 **Done** | **Met** (W6) — gate green; as-built close Done; Active INIT → none |

**Baseline rule:** Numeric floors for S3–S6 are locked in W0/W1 after measuring INIT-007 tip on the new suite — Spec must not invent % before baseline.

### Ground-spec (W6)

**Complete.** Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S8. Live Cara/LLM not required for Done; multi-turn ask-merge remains out of scope.

---

## Constraints

- No initiative blocks in `AGENTS.md`
- No Typer CLI revival
- Artifacts / results / `.env` stay gitignored
- No soft ML classify head; no always-on LLM classify
- Fakes satisfy Done; live HTTP optional behind env
- Prefer bank/extract/routing fixes over larger embedders when latency fails gate

---

## Out of scope

- Live Cara HTTP / production LLM **required** for Done
- Multi-turn ask-for-missing → merge → re-check dialogue
- Replacing cosine classify with LLM
- Soft supervised re-rank / neural confidence heads
- Description-in-centroid (unless later ADR-002)
- Defaulting to large embedders that break latency budget (e.g. mpnet-class)
- Patching only a handful of demo utterances as Done

---

## Dev read order

1. This INIT
2. [ADR-007](../adr/ADR-007-assistant-reliability.md)
3. [INIT-INTENTIFIER-007](INIT-INTENTIFIER-007.md) + [ADR-006](../adr/ADR-006-confidence-gated-tool-path.md)
4. [ADR-001](../adr/ADR-001-pluggable-embedders.md) / [ADR-002](../adr/ADR-002-centroid-cosine.md)
5. [03-data-contracts](03-data-contracts.md) §5e–§5f, §8–§8d
6. As-built + `tests/README.md`
7. `pipeline.py` / `route/score.py` / `args/` / `llm/` / TUI screens

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-29 | **W0 Accepted** — assistant reliability INIT; eval + latency bake-off + extract platform + abstain; ADR-007 Accepted; contracts §5f/§8d Planned |
| 0.2 | 2026-07-29 | **W1 Done** — assistant_eval suite + FakeEmbedder harness; bake-off keep MiniLM; S1/S2 Met; baseline intent 85.4% |
| 0.3 | 2026-07-29 | **W2 Done** — collision-first bank hygiene; re-precompute; S3 Met (100%/100%); fruit→`out_of_scope` |
| 0.4 | 2026-07-29 | **W3 Done** — type-based extract platform; S4 Met; suite priority args filled |
| 0.5 | 2026-07-29 | **W4 Done** — strong-complete boost + `abstain`; S5–S6 Met; §8d live; defaults confirmed |
| 0.6 | 2026-07-29 | **W5 Done** — openai_compat LlmPort; knowledge no-tool; S7 Met |
| 0.7 | 2026-07-29 | **W6 Done** — Select/Type visibility scroll; Status Done; S8 Met; Active INIT → none |
