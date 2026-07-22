---
goal: INIT-INTENTIFIER-003 — W0 Spec acceptance implementation plan
initiative: INIT-INTENTIFIER-003
status: Planned
date_created: 2026-07-22
updated: 2026-07-22
active_wave: W0
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
draft_corpus: docs/specification/product/drafts/intents-v2-capabilities.yaml
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** Two-stage **capability → intent** cosine (hard hierarchy); dual output in library / TSV / TUI. **W0 is docs-only** — no `src/` runtime changes.

**Active slice:** W0 **closing** — Spec acceptance landed in docs; next = W1 after merge.

**Resolved (feasibility Blocking Q1):** INIT-002 W0–W5 merged to `main` (`3b22333`). INIT-003 branch rebased onto `main`.

**Resolved (feasibility Blocking Q2):** Spec + ADR-004 flipped to **Accepted** in W0 implementation.

---

## Locked decisions (carry into all waves)

| Topic | Decision |
|-------|----------|
| Schema | `version: 2` nested `capabilities → intents` |
| Hierarchy | **Hard** — stage-2 only within winning capability |
| Capability prototype | Mean of **all** child-intent example embeddings |
| Intent prototype | ADR-002 (examples only; descriptions not embedded) |
| Artifact map key | Prefer contracts name: `intent_capability_ids` (unify INIT W2 wording) |
| Draft corpus | Canon for W1 promote; INIT taxonomy table must match draft ids |
| Runtime | Unchanged in W0; flat v1 until W1+ |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref | Wave |
|----|---------------|---------|-----------------|------|
| REQ-W0-01 | INIT W0 / §Locked | ADR-004 **Accepted**; INIT Status **Accepted** (Spec accepted — W0) | SF1 | W0 |
| REQ-W0-02 | INIT W0 | Contracts §1a / §4b / §5b present and consistent (v2 bank, dual artifacts, TSV capability cols) | — (exists; scrub G2) | W0 |
| REQ-W0-03 | INIT §Taxonomy / S1 | Draft YAML is canon; INIT taxonomy **Includes** lists **actual draft intent ids** | SF3 | W0 |
| REQ-W0-04 | INIT W0 | Indexes + as-built **Planned**; `tests/README` mentions INIT-003 | SF2 | W0 |
| REQ-W0-05 | INIT W0 verify | Docs gate green: `make check && make test`; no runtime behavior change | V1 | W0 |
| REQ-W0-06 | Feasibility G2 / optional R3 | Contracts §2 CLI wording → TUI; unify `intent_capability_ids` naming in INIT W2 row | G2, R3 | W0 |
| REQ-W0-07 | Feasibility SF4 | Document INIT-002 on `main` as prerequisite (done) | SF4 **resolved** | W0 |
| REQ-W1-01 | Contracts §1 / INIT W1 | `IntentBank` loads v2; reject v1 after cutover | G1 | W1 |
| REQ-W1-02 | INIT S1 | Promote draft → `data/intents.yaml` | — | W1 |
| REQ-W1-03 | INIT W1 | Mini fixtures + unit tests for v2 | — | W1 |
| REQ-W2-01 | Contracts §4b / ADR-004 | Dual centroids + `intent_capability_ids` + meta `schema_version: 2` | R3 | W2 |
| REQ-W3-01 | ADR-004 / INIT S3 | Two-stage `classify`; `Prediction` has capability + intent | — | W3 |
| REQ-W3-02 | INIT S6 | Settings-like probe → `vehicle_settings` / `open_drive_settings` (fixture/verify) | G3 | W3 |
| REQ-W4-01 | Contracts §5b / INIT S4–S5 | TSV + TUI show capability + intent | — | W4 |
| REQ-W5-01 | INIT S7 | verify_all / as-built Done / ground-spec | — | W5 |

---

## 2. Implementation phases

### Phase W0 — Spec acceptance (ACTIVE)

**GOAL-W0:** Spec + ADR accepted; draft corpus locked as promote-canon; feasibility SF1–SF3 + G2 closed; indexes/as-built/`tests/README` aligned; runtime unchanged.

**Branch:** `feature/INIT-INTENTIFIER-003-w0-capability-spec` (already exists; tip should stay docs-only ahead of `main`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W0-01 | Flip INIT Status **Draft → Accepted** (wording: Spec accepted — W0); bump Revision table | INIT header Status = Accepted; revision row dated | current W0 branch |
| TASK-W0-02 | Flip ADR-004 **Proposed → Accepted**; update `docs/specification/adr/README.md` | ADR Status = Accepted; index matches | same |
| TASK-W0-03 | Align INIT taxonomy “Includes” with **draft intent ids** (see §2.1 canon list) | No divergent names (`set_temperature` etc. gone) | same |
| TASK-W0-04 | Confirm contracts §1a/§4b/§5b; fix §2 “CLI select/random” → **TUI** select/random | Contracts grep shows TUI; no CLI select claim | same |
| TASK-W0-05 | Unify INIT W2 target wording to **`intent_capability_ids`** (match contracts §4b) | INIT W2 row uses that key name | same |
| TASK-W0-06 | Update `docs/specification/README.md` Active: Accepted + link Feasibility; ADR Accepted | README Active table accurate | same |
| TASK-W0-07 | Update `tests/README.md` Initiatives line: INIT-003 Planned (capability→intent) | Feature map mentions 003 | same |
| TASK-W0-08 | Confirm as-built hierarchy row remains **Planned**; note INIT-002 on `main` if useful | as-built L18 Planned; no false “Done” | same |
| TASK-W0-09 | Ensure feasibility report committed on branch; annotate SF4 resolved / Blocking Q1 answered | Report file tracked; SF4 note updated | same |
| TASK-W0-10 | Gate: no `src/` / `data/intents.yaml` runtime edits in W0 commit | `git diff` vs main for W0 = docs (+ tests/README) only | same |

#### §2.1 Canon capability → intent ids (from draft — normative for TASK-W0-03)

| Capability | Intent ids |
|------------|------------|
| `navigation` | `navigate_direct`, `navigate_with_stops`, `navigate_from_candidate`, `distance`, `traffic`, `transit_directions` |
| `places` | `places_search_type`, `places_search_text`, `on_route_places` |
| `media` | `music_play`, `play_favorite_song`, `play_podcast`, `suggest_podcast`, `pause_media`, `resume_media`, `next_track`, `set_volume` |
| `reminders` | `list_reminders`, `set_reminder`, `cancel_reminder`, `location_reminder` |
| `communication` | `make_call`, `sos` |
| `weather` | `current_weather`, `future_weather`, `past_weather`, `rain_forecast`, `uv_index`, `weather_alerts` |
| `location` | `user_location`, `save_location` |
| `profile` | `read_profile`, `save_preferences`, `save_relationship`, `save_name`, `save_language`, `data_transparency`, `delete_user_data` |
| `travel` | `flight_status`, `flight_search` |
| `vehicle_control` | `vehicle_status`, `vehicle_command`, `lock_doors`, `unlock_doors`, `open_windows`, `close_windows` |
| `vehicle_settings` | `open_drive_settings`, `open_climate_settings`, `open_display_settings`, `open_audio_settings`, `open_general_settings` |
| `climate` | `set_cabin_temperature`, `set_fan_speed`, `defrost_windows`, `toggle_ac` |
| `time` | `locale_time`, `time_in_location` |
| `knowledge` | `live_data`, `trivia`, `user_manual` |
| `entertainment` | `tell_joke` |
| `assistant` | `assistant_info` |
| `unsupported` | `out_of_scope` |

Draft path: `docs/specification/product/drafts/intents-v2-capabilities.yaml` (**do not promote** in W0).

#### Files (W0)

| ID | Path | Action |
|----|------|--------|
| FILE-W0-01 | `docs/specification/product/INIT-INTENTIFIER-003.md` | edit — Status Accepted; taxonomy ids; W2 key name; revision |
| FILE-W0-02 | `docs/specification/adr/ADR-004-capability-intent-hierarchy.md` | edit — Status Accepted |
| FILE-W0-03 | `docs/specification/adr/README.md` | edit — ADR-004 Accepted |
| FILE-W0-04 | `docs/specification/product/03-data-contracts.md` | edit — §2 TUI wording (v2 sections already present) |
| FILE-W0-05 | `docs/specification/README.md` | edit — Active Accepted + feasibility link |
| FILE-W0-06 | `tests/README.md` | edit — INIT-003 Planned |
| FILE-W0-07 | `docs/specification/as-built/implementation-status.md` | edit only if needed (keep Planned) |
| FILE-W0-08 | `docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md` | create/commit if missing; note SF4 resolved |
| FILE-W0-09 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-003.md` | this plan (replace/expand) |
| FILE-W0-10 | `docs/specification/product/drafts/intents-v2-capabilities.yaml` | **no content change** unless taxonomy bug found |
| FILE-W0-11 | `AGENTS.md` | confirm Active INIT points at 003 (already); no initiative block |

#### Tests (W0)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W0-U | unit | `make check && make test` | No regressions; W0 did not break flat runtime |
| TEST-W0-V | verify | none required | Docs wave — do not add hierarchy verify yet |
| TEST-W0-D | diff hygiene | `git diff origin/main --stat` | Only docs (+ `tests/README.md`); **no** `src/` |

**PR checklist (W0):** Initiative `INIT-INTENTIFIER-003`; Spec path `docs/specification/product/INIT-INTENTIFIER-003.md`; Verify `make check && make test`.

---

### Phase W1 — IntentBank v2 + promote (PENDING — do not start in W0)

**GOAL-W1:** Loader accepts v2; `data/intents.yaml` = promoted draft; fixtures/units green; clear error if artifacts/classify still v1.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Rewrite `IntentBank` for v2 (capabilities, global unique intents) | Units pass for valid/invalid v2 | `feature/INIT-INTENTIFIER-003-w1-…` |
| TASK-W1-02 | Promote draft → `data/intents.yaml` | File `version: 2`; load succeeds | same |
| TASK-W1-03 | Rewrite `tests/fixtures/intents_mini.yaml` → v2 | `test_intents` + `verify_data_load_counts` green | same |
| TASK-W1-04 | If classify/precompute still flat: refuse with actionable message | ClassifyError / docs note; prefer land W2 next | same |

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `src/intentifier/data/intents.py` | edit |
| FILE-W1-02 | `data/intents.yaml` | replace |
| FILE-W1-03 | `tests/fixtures/intents_mini.yaml` | edit |
| FILE-W1-04 | `tests/unit/test_intents.py` | edit |

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U | unit | `make test` / `pytest tests/unit/test_intents.py -v` | v2 load + validation |
| TEST-W1-V | verify | `poetry run python -m tests.verify.verify_data_load_counts` | counts load |

---

### Phase W2 — Dual centroid precompute (PENDING)

**GOAL-W2:** Artifacts schema_version 2 with capability + intent centroids + `intent_capability_ids`.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Precompute capability + intent centroids | npz keys match contracts §4b | `…-w2-…` |
| TASK-W2-02 | `meta.json` schema_version 2 + counts | meta fields present | same |
| TASK-W2-03 | Update artifacts load + mismatch guards | Units + HF verify SKIP/PASS | same |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `scripts/precompute_intent_embeddings.py` | edit |
| FILE-W2-02 | `src/intentifier/artifacts.py` | edit |
| FILE-W2-03 | `tests/unit/test_artifacts.py` / centroid tests | edit |
| FILE-W2-04 | `tests/verify/verify_precompute_hf_fixture.py` | edit |

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U | unit | `make test` | shapes / map consistency (FakeEmbedder) |
| TEST-W2-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture` | SKIP or PASS |

---

### Phase W3 — Hierarchical classify (PENDING)

**GOAL-W3:** `classify()` two-stage; Prediction exposes capability + intent; S6 fixture.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Extend `Prediction` | Fields: capability_id, capability_distance, intent_id, distance, top_k, top_k_capabilities | `…-w3-…` |
| TASK-W3-02 | Stage-1 then stage-2 rank | FakeEmbedder unit forces both | same |
| TASK-W3-03 | Settings probe fixture/verify | → `vehicle_settings` / `open_drive_settings` | same |
| TASK-W3-04 | Update mismatch guards for schema 2 | Stale v1 artifacts refused | same |

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/classify.py` | edit |
| FILE-W3-02 | `tests/unit/test_classify.py` | edit |
| FILE-W3-03 | fixtures / `verify_classify_fixture_intent.py` | edit |

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U | unit | `pytest tests/unit/test_classify.py -v` | hierarchy |
| TEST-W3-V | verify | `VERIFY_HF=0 … verify_classify_fixture_intent` | SKIP/PASS + S6 |

---

### Phase W4 — TSV + TUI (PENDING)

**GOAL-W4:** Log and show capability + intent.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | TSV columns `predicted_capability`, `capability_distance`, optional `top3_capabilities` | `test_logging_tsv` | `…-w4-…` |
| TASK-W4-02 | `pipeline` / `batch` wire-through | Units + batch verify | same |
| TASK-W4-03 | Type / Select / Random show both fields | Pilot units | same |

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/logging_tsv.py` | edit |
| FILE-W4-02 | `src/intentifier/pipeline.py`, `batch.py` | edit |
| FILE-W4-03 | `src/intentifier/tui/screens/{type,select,random}.py` | edit |
| FILE-W4-04 | TUI/batch unit + verify scripts | edit |

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U | unit | `make test` | TSV + TUI mocked |
| TEST-W4-V | verify | TUI verifies + batch (`VERIFY_HF=0` as today) | capability visible |

---

### Phase W5 — Close (PENDING)

**GOAL-W5:** INIT Done; as-built Done; verify_all green; ground-spec.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | As-built hierarchy **Done**; feature map complete | Rows updated | `…-w5-…` |
| TASK-W5-02 | INIT Status **Done**; scrub deferred items | Docs consistent | same |
| TASK-W5-03 | `verify_all` green | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | same |

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | S7 |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | INIT-001 Done | All |
| DEP-02 | INIT-002 on `main` (**done** `3b22333`) | W0 merge / W1+ |
| DEP-03 | W0 Spec Accepted | W1 coding |
| DEP-04 | W1 bank promote | W2 precompute |
| DEP-05 | W2 artifacts | W3 classify |
| DEP-06 | W3 Prediction shape | W4 TSV/TUI |
| DEP-07 | W1–W4 | W5 close |

**Wave order:** W0 → W1 → W2 → W3 → W4 → W5 (no parallel runtime waves). Prefer W1+W2 close together so `main` is not left with v2 YAML + flat classify.

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | W0 merged without Status/ADR flip | TASK-W0-01/02 mandatory before merge |
| RISK-02 | Taxonomy drift draft vs INIT | TASK-W0-03 + §2.1 canon list |
| RISK-03 | W1 alone breaks classify | Refuse + land W2 immediately (feasibility R4) |
| RISK-04 | Hard hierarchy cascade / `unsupported` absorbs | Defer soft re-rank; W3 fixture for S6 (feasibility G3 / Defer Qs) |
| RISK-05 | Artifact key rename mid-flight | Lock `intent_capability_ids` in W0 (TASK-W0-05) |

---

## 5. Out of scope (this initiative / W0)

- Any `src/` classify / loader / precompute / TUI code in **W0**
- Promoting draft YAML to `data/intents.yaml` (W1)
- Soft capability re-rank, ML classifier heads, ANN indexes, LLM router
- Abstain thresholds (optional W5 polish only; not S-criteria)
- Answering deferred PM questions 1–4 beyond documenting defaults: keep `unsupported` in catalog for stage-1; single S6 probe OK unless PM expands; hard hierarchy only; single `.npz` preferred

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W0
work:
  - id: W0
    status: done
    title: "[W0] Accept Spec + ADR-004; close feasibility Should-fix"
    branch: feature/INIT-INTENTIFIER-003-w0-capability-spec
    verify: "make check && make test"
    depends_on: ["INIT-002 on main"]
  - id: W1
    status: pending
    title: "[W1] IntentBank v2 + promote intents.yaml"
  - id: W2
    status: pending
    title: "[W2] Dual centroid precompute"
  - id: W3
    status: pending
    title: "[W3] Hierarchical classify + Prediction"
  - id: W4
    status: pending
    title: "[W4] TSV + TUI capability display"
  - id: W5
    status: pending
    title: "[W5] Verify scrub + ground-spec Done"
```

---

## 7. Plan check summary (P1–P10)

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | Every wave W0–W5 has ≥1 REQ |
| P2 | PASS | Every REQ mapped to TASK(s) in its phase |
| P3 | PASS | W0 FILE table; later waves FILE tables |
| P4 | PASS | Done when on each TASK |
| P5 | PASS | W0: make check/test; later waves name unit/verify |
| P6 | PASS | No ML/soft-rerank/scope creep |
| P7 | PASS | SF1–SF3 → W0 tasks; SF4 resolved (INIT-002 on main); Defer Qs documented |
| P8 | PASS | DEP + wave order |
| P9 | PASS | as-built / README / tests/README in W0 FILE list |
| P10 | PASS | Fresh agent can execute **W0 only** from § Phase W0 |

**Next action:** Merge W0 PR to `main`. Then open `feature/INIT-INTENTIFIER-003-w1-…` for loader + promote YAML.
