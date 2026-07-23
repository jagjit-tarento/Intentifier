# INIT-INTENTIFIER-003 — Capability → intent hierarchy

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-003` |
| **Status** | **Done** — W0–W5 landed; capability→intent hierarchy live (bank, centroids, classify, TSV/TUI) |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-001`](INIT-INTENTIFIER-001.md) (**Done**), [`INIT-INTENTIFIER-002`](INIT-INTENTIFIER-002.md) (**Done** on `main`) |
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

## Target taxonomy (normative)

Canon = [`drafts/intents-v2-capabilities.yaml`](drafts/intents-v2-capabilities.yaml). Intent ids below are **exact** (promote in W1).

| Capability | Role | Intent ids |
|------------|------|------------|
| `navigation` | Geo routing / ETA / traffic / transit | `navigate_direct`, `navigate_with_stops`, `navigate_from_candidate`, `distance`, `traffic`, `transit_directions` |
| `places` | Find POIs | `places_search_type`, `places_search_text`, `on_route_places` |
| `media` | Music / podcasts / playback | `music_play`, `play_favorite_song`, `play_podcast`, `suggest_podcast`, `pause_media`, `resume_media`, `next_track`, `set_volume` |
| `reminders` | Time / location reminders | `list_reminders`, `set_reminder`, `cancel_reminder`, `location_reminder` |
| `communication` | Calls / SOS | `make_call`, `sos` |
| `weather` | Conditions / forecast / alerts | `current_weather`, `future_weather`, `past_weather`, `rain_forecast`, `uv_index`, `weather_alerts` |
| `location` | Where am I / save home-office | `user_location`, `save_location` |
| `profile` | Memory / prefs / privacy | `read_profile`, `save_preferences`, `save_relationship`, `save_name`, `save_language`, `data_transparency`, `delete_user_data` |
| `travel` | Flights / trains status & search | `flight_status`, `flight_search` |
| `vehicle_control` | Actuate / query vehicle hardware | `vehicle_status`, `vehicle_command`, `lock_doors`, `unlock_doors`, `open_windows`, `close_windows` |
| `vehicle_settings` | Open / refine settings screens (HMI) | `open_drive_settings`, `open_climate_settings`, `open_display_settings`, `open_audio_settings`, `open_general_settings` |
| `climate` | Cabin HVAC | `set_cabin_temperature`, `set_fan_speed`, `defrost_windows`, `toggle_ac` |
| `time` | Clock / timezone | `locale_time`, `time_in_location` |
| `knowledge` | Facts / manual / trivia | `live_data`, `trivia`, `user_manual` |
| `entertainment` | Jokes | `tell_joke` |
| `assistant` | Meta about Kara | `assistant_info` |
| `unsupported` | Explicit OOS bucket | `out_of_scope` |

Draft **keeps every v1 intent id** (plus new ids above).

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
| **W0** | Docs gate | none (docs) | **Done (this wave)** — Spec + ADR-004 Accepted; draft locked; as-built Planned |
| **W1** | Loader units | IntentBank v2 parse/validate; mini fixture | **Done (this wave)** — promote draft; reject v1; flat intents index |
| **W2** | Precompute verify | Artifact keys / meta schema | **Done (this wave)** — dual centroids + `intent_capability_ids`; schema_version 2 |
| **W3** | Classify verify | Hierarchical FakeEmbedder ranking | **Done (this wave)** — `classify()` / `Prediction` capability + intent; cascade unit; mini verify |
| **W4** | TUI + TSV | append_run columns; screen widgets | **Done (this wave)** — capability + intent on type/select/random; batch via `runs.tsv` |
| **W5** | `verify_all` | Gold capability derivation; summary optional cols | **Done (this wave)** — S6 documented cascade; `expected_capability`; as-built Done; `/ground-spec` |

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

| ID | Criterion | Status (W5) |
|----|-----------|-------------|
| S1 | `data/intents.yaml` is schema v2 with ≥ the capabilities listed above (or documented renames) | **Met** |
| S2 | Precompute writes capability + intent centroids; classify refuses stale meta | **Met** |
| S3 | `classify()` / `Prediction` expose `capability_id` and `intent_id` | **Met** |
| S4 | TUI result panes show **selected capability** and **final intent** | **Met** |
| S5 | `runs.tsv` includes `predicted_capability` (and capability distance or top-k per contracts) | **Met** |
| S6 | Probe in the spirit of “refine drive settings” lands under `vehicle_settings` when examples exist (verify or documented gold fixture) | **Met** — documented gold fixture: `tests/unit/test_classify.py::test_hierarchy_cascade_differs_from_flat` + `data/intents.yaml` `vehicle_settings.open_drive_settings` (live MiniLM paraphrase not required) |
| S7 | `make check && make test && verify_all` green; as-built marks INIT-003 Done | **Met** in W5 close PR |

### Ground-spec (W5)

Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S7. Runtime hierarchy closed; soft re-rank / abstain / ML heads remain deferred past this INIT.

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
| 0.2 | 2026-07-22 | **W0 Accepted** — ADR-004 Accepted; taxonomy ids locked to draft; INIT-002 on `main` |
| 0.3 | 2026-07-22 | **W1** — v2 IntentBank + promoted `data/intents.yaml`; flat classify interim |
| 0.4 | 2026-07-22 | **W2** — dual capability/intent centroids; artifacts schema 2; flat classify + schema refuse |
| 0.5 | 2026-07-22 | **W3** — hard hierarchy classify; Prediction capability fields; S6 live paraphrase deferred W5 |
| 0.6 | 2026-07-22 | **W4** — TSV capability columns; Type/Select/Random show capability + intent |
| 0.7 | 2026-07-23 | **W5 Done** — S6 documented cascade; `expected_capability`; as-built Done; ground-spec S1–S7 |
