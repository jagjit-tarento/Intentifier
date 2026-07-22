# INIT-INTENTIFIER-003 — Capability → intent hierarchy

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-003` |
| **Status** | **Draft** — Spec / ADR / draft corpus only (no runtime code yet) |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-001`](INIT-INTENTIFIER-001.md) (**Done**), [`INIT-INTENTIFIER-002`](INIT-INTENTIFIER-002.md) (**Done**) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** Restructure the intent bank into **capabilities** that contain **intents**, classify in two stages (capability then intent), and surface **both** `predicted_capability` and `predicted_intent` in library results, TSV, and TUI.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Amend contracts / ADR in the same wave PRs that land them. Keep Textual as the only user surface.

---

## Problem

Flat nearest-centroid over all intents confuses **cross-capability** paraphrases (e.g. “take me to the page where I can refine drive settings” → `navigate_from_candidate`). Kara needs a branched taxonomy: pick a **capability** first, then an **intent** within it, and expand coverage (especially **vehicle settings / HMI**).

---

## Goals

| Goal | Outcome |
|------|---------|
| **Branched bank** | `intents.yaml` schema **v2**: `capabilities → intents → examples` |
| **Two-stage classify** | Capability centroid match → intent centroid match **within** that capability |
| **Dual output** | Every prediction exposes `capability_id` + `intent_id` (+ distances / top-k) |
| **Expanded corpus** | Migrate all v1 intents; add suitable Kara capabilities/intents (settings, climate, …) |
| **Observability** | TUI + `runs.tsv` show selected capability and final intent |
| **Traceability** | As-built + feature map + verifies for hierarchy |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Schema | **version: 2** nested `capabilities.<id>.intents.<id>` |
| Capability prototype | Centroid of **all example embeddings** under that capability (union of child intent examples) |
| Intent prototype | Unchanged: centroid of that intent’s examples only (ADR-002 math, scoped) |
| Stage-1 metric | Same `COMPARISON_METHOD` as today (`cosine_distance` v1 of this INIT) |
| Stage-2 scope | Rank **only** intents under the winning capability (hard hierarchy for this INIT) |
| Descriptions | Still **not** embedded into centroids |
| Gold labels | Remain **intent_id**; capability derived via bank lookup for accuracy splits |
| Flat classify | **Removed** after cutover — no dual flat/hierarchical runtime modes |
| Soft re-rank / ML heads | **Out of scope** this INIT (deferred) |
| Abstain thresholds | Optional polish in W5; not required for S-criteria |

Canon draft corpus: [`drafts/intents-v2-capabilities.yaml`](drafts/intents-v2-capabilities.yaml). ADR: [ADR-004](../adr/ADR-004-capability-intent-hierarchy.md). Contracts: [03-data-contracts](03-data-contracts.md) §1 / §4 / §5 amendments.

---

## Target taxonomy (normative summary)

Promote and extend the draft YAML. Capability ids (`snake_case`):

| Capability | Role | Includes (non-exhaustive) |
|------------|------|---------------------------|
| `navigation` | Geo routing / ETA / traffic on route | `navigate_*`, `distance`, `traffic`, `transit_directions` |
| `places` | Find POIs | `places_search_*`, `on_route_places` |
| `media` | Music / podcasts | `music_play`, `play_*`, `suggest_podcast` |
| `reminders` | Time / location reminders | `*_reminder*` |
| `communication` | Calls / SOS | `make_call`, `sos` |
| `weather` | Conditions / forecast / alerts | `*_weather`, `rain_*`, `uv_*`, … |
| `location` | Where am I / save home-office | `user_location`, `save_location` |
| `profile` | Memory / prefs / privacy | `read_profile`, `save_*`, `data_*`, `delete_*` |
| `travel` | Flights / trains status & search | `flight_*` |
| `vehicle_control` | Actuate car systems | `vehicle_command`, `vehicle_status`, locks, … |
| `vehicle_settings` | **Open / refine settings screens (HMI)** | `open_drive_settings`, `open_*_settings`, … |
| `climate` | Cabin HVAC | `set_temperature`, `set_fan_*`, `defrost`, … |
| `time` | Clock / timezone | `locale_time`, `time_in_location` |
| `knowledge` | Facts / manual / trivia | `live_data`, `trivia`, `user_manual` |
| `entertainment` | Jokes | `tell_joke` |
| `assistant` | Meta about Kara | `assistant_info` |
| `unsupported` | Explicit OOS bucket (examples for “not a skill”) | `out_of_scope` |

Draft file **must** keep every v1 intent id (possibly remapped only if INIT documents an alias table — default: **same intent ids**).

---

## Pipeline (after cutover)

```text
[before run]  intents.yaml (v2) → Embedder
              → capability_centroids + intent_centroids + meta.json
[probe]       embed(q)
[stage 1]     capability_id = argmin d(q, capability_centroids)
[stage 2]     intent_id     = argmin d(q, intent_centroids[capability_id])
[present]     capability + intent (+ top-k each) → TUI / TSV / library Prediction
```

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-003-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs gate | none (docs) | Accept INIT + ADR-004; contracts amended; draft YAML reviewed; as-built “Planned” |
| **W1** | Loader units | IntentBank v2 parse/validate; mini fixture | Promote draft → `data/intents.yaml`; fixtures; reject v1 |
| **W2** | Precompute verify | Artifact keys / meta schema | Dual centroids + `capability_of_intent` map in artifacts |
| **W3** | Classify verify | Hierarchical FakeEmbedder ranking | `classify()` returns capability + intent; mismatch guards |
| **W4** | TUI + TSV | append_run columns; screen widgets | Show/log capability + intent on type/select/random/batch |
| **W5** | `verify_all` | Gold capability derivation; summary optional cols | Polish, as-built Done, `/ground-spec`; optional weak-margin note in docs |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| v2 YAML load | Full validation matrix | — | — |
| Precompute shapes | FakeEmbedder | Live HF mini or SKIP | `VERIFY_HF=0` |
| Two-stage rank | FakeEmbedder centroids | Live hierarchical smoke | `VERIFY_HF=0` |
| TUI dual fields | Pilot + mocked Prediction | Live type/select smoke | as today |
| Domain cosine math | Do not re-prove ADR-002 formula | — | — |

**Overlap rule:** Do not re-assert MiniLM quality in TUI verify; assert **capability_id present** and consistent with bank map.

---

## Success criteria

| ID | Criterion |
|----|-----------|
| S1 | `data/intents.yaml` is schema v2 with ≥ the capabilities listed above (or documented renames) |
| S2 | Precompute writes capability + intent centroids; classify refuses stale meta |
| S3 | `classify()` / `Prediction` expose `capability_id` and `intent_id` |
| S4 | TUI result panes show **selected capability** and **final intent** |
| S5 | `runs.tsv` includes `predicted_capability` (and capability distance or top-k per contracts) |
| S6 | Probe in the spirit of “refine drive settings” lands under `vehicle_settings` when examples exist (verify or documented gold fixture) |
| S7 | `make check && make test && verify_all` green; as-built marks INIT-003 Done |

---

## Constraints

- No initiative blocks in `AGENTS.md`
- No Typer CLI revival
- Artifacts / results / `.env` stay gitignored
- Hard hierarchy only (no soft top-2 capability re-rank) unless a later INIT
- Supervised ML classifier heads are **out of scope** (future INIT)

---

## Out of scope

- Replacing cosine with a trained classifier
- Approximate nearest neighbor indexes
- LLM-as-router
- Slot filling / dialog state
- Changing embedder plug-in model (ADR-001 stands)

---

## Dev read order

1. This INIT + [ADR-004](../adr/ADR-004-capability-intent-hierarchy.md)
2. [03-data-contracts](03-data-contracts.md) (v2 sections)
3. [draft corpus](drafts/intents-v2-capabilities.yaml)
4. [Implementation plan](../reports/Implementation-Plan-INIT-INTENTIFIER-003.md)
5. As-built + `tests/README.md`
6. ADR-002 (centroid math reused per level)

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-22 | Draft INIT — capability→intent; waves W0–W5; draft YAML; no code |
