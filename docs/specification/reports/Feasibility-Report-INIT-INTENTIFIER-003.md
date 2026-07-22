# Feasibility report — INIT-INTENTIFIER-003 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-003 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-003.md](../product/INIT-INTENTIFIER-003.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-003-w2-dual-centroids` @ `940d311` |
| Review scope | **W3 only** — Two-stage classify; extend `Prediction` with capability + intent; hierarchical FakeEmbedder units; classify verify; **not** TSV columns / TUI widgets (W4) |
| Canon | INIT W3 row; S3; ADR-004 §4–5; contracts §4b (artifacts ready); pipeline still flat-rank today |
| Prior | W2 Done — dual centroids + `schema_version: 2` refuse; flat `classify` still ranks all intents |

## Summary

**W3 is buildable** on the W2 artifact bundle: `capability_centroids` / `capability_ids` / `intent_capability_ids` already load; only `classify()` and `Prediction` need the hard-hierarchy cutover. **0 Critical.** Main locks: (1) exact `Prediction` fields beyond S3’s `capability_id` + `intent_id`; (2) whether S6 (“refine drive settings” → `vehicle_settings`) lands in W3 verify or W5; (3) stage-2 subset from **artifacts map only** vs reloading `IntentBank`. Plan Phase W3 is still outline-only — expand TASK/FILE/TEST before coding. Keep TSV/TUI display changes out of this PR (W4), but update every `Prediction(...)` constructor so units compile.

**Findings:** 10 total (0 Critical, 3 Should fix, 4 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 67 collected under `tests/unit/`; pytest via `make test` | `pyproject.toml` `[tool.pytest.ini_options]`; collect-only |
| Live verify | 8 scripts + `verify_all` aggregator; HF SKIP on `VERIFY_HF=0` | `tests/verify/`; `verify_all.py` `REGISTERED` |
| As-built | Hierarchy Planned; v2 bank + dual centroids **Done**; classify **flat** until W3 | `implementation-status.md` L18–20, L31, Deferred L71 |
| Artifacts | Schema 2; dual levels + `intent_capability_ids` | `artifacts.py` `ArtifactBundle` L24–33; `load_artifacts` |
| Classify | Flat `engine.rank(probe, bundle.centroids, bundle.intent_ids)` | `classify.py` L112–119 |
| Prediction | `intent_id`, `distance`, `top_k` only | `classify.py` L18–22 |
| Consumers | pipeline / batch / TUI screens read intent fields only | `pipeline.py` L56–58; TUI `type.py` / `select.py` / `random.py` `_show_prediction` |
| TSV | No `predicted_capability` (contracts §5b = **W4**) | `logging_tsv.py` `TSV_COLUMNS` L8–20 |
| Classify verify | Mini fixture; asserts intent `distance` only | `verify_classify_fixture_intent.py` L18–19, L75–80 |
| Mini fixture | 3 caps / 1 intent each — no `vehicle_settings` | `tests/fixtures/intents_mini.yaml` |
| Plan W3 | Outline only | Implementation-Plan L170–172 |
| Feature map | Cosine classify still described as flat INIT-001 W3 | `tests/README.md` L56 |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W3 / S3 | `classify()` / `Prediction` expose `capability_id` + `intent_id` | `Prediction` has no capability fields | `test_classify.py` flat | `verify_classify_fixture_intent` intent-only | **gap** |
| W3 / ADR-004 §4 | Stage-1 argmin over capabilities; stage-2 within capability | Flat rank all intents L112 | FakeEmbedder hierarchy + cascade | Live smoke | **gap** |
| W3 | top-k **within** chosen capability | Flat top-k across all intents; test expects `len(top_k)==2` | Must change expectations | — | **gap** / **drift** |
| W3 | Mismatch guards | Schema/embedder/hash already; no empty-subset / map consistency | extend | — | **partial** |
| S6 | “refine drive settings” → `vehicle_settings` | Examples in `data/intents.yaml`; not in mini fixture | cascade FakeEmbedder possible | full-bank HF or documented fixture | **gap** — wave lock |
| W4 / S4–S5 | TUI + TSV capability columns | Out of W3 | — | — | **deferred** |
| Contracts intro | Still says flat ranking until later waves | `03-data-contracts.md` L3 | — | — | **drift** (fix in W3 docs) |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock `Prediction` shape for W3.** Minimum for S3: `capability_id`, `intent_id`, intent `distance`, intent `top_k` (within capability). ADR-004 also recommends capability top-k; contracts §5b want `capability_distance` / `top3_capabilities` on TSV in **W4**. Recommend W3 put `capability_id`, `capability_distance`, and `capability_top_k` on `Prediction` now so W4 only wires logging/UI — avoid a second dataclass churn. | ADR-004 L36; INIT S3; contracts §5b L190–196; `classify.py` L18–22 |
| SF2 | F2 / F7 | **Keep W4 out of W3:** do not change `TSV_COLUMNS` / screen widgets. Still **must** update every `Prediction(...)` construction (TUI/batch/pipeline units) when fields are added — otherwise W3 breaks `make test` without touching display. | `logging_tsv.py`; `tests/unit/test_tui_*.py`; INIT W3 vs W4 rows |
| SF3 | F10 | **Lock stage-2 source:** prefer filtering `bundle.centroids` / `intent_ids` by `bundle.intent_capability_ids == winning_capability` — no `IntentBank.load` in the hot path. Bank already encoded in artifacts; avoids path/hash double-dependency beyond existing `assert_artifacts_match`. | `ArtifactBundle`; ADR-004 §4; `classify.py` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Extend `verify_classify_fixture_intent`: after hierarchical cutover assert `pred.capability_id == "navigation"` (and intent still `distance`). Keep `VERIFY_HF=0` SKIP. | INIT W3 verify focus; verify script L75–84; mini fixture L3–10 |
| V2 | F4 / F7 | Unit matrix must include: (a) happy path capability+intent; (b) **cascade** where flat nearest intent would differ from hierarchical winner; (c) top_k length ≤ intents-in-capability; (d) empty subset / corrupt map → `ClassifyError`. Do **not** re-prove MiniLM quality in TUI verify. | INIT unit vs verify table L113–119; current `test_classify_picks_nearest_intent` L119–121 will fail post-cutover (`len==2` → `1`) |
| V3 | F3 / S6 | Mini fixture has **no** `vehicle_settings`. Full S6 on production bank needs either a new fixture, `data/intents.yaml` + live HF, or a documented FakeEmbedder gold in units. Lock wave ownership (see Blocking Q2). | `intents_mini.yaml`; `data/intents.yaml` `open_drive_settings`; INIT S6 |
| V4 | F8 | No CI; local `make check && make test` + classify verify SKIP-or-PASS. Users with schema-2 artifacts already need no re-precompute for W3 (classify-only change). | as-built; W2 README re-precompute note still valid for schema 1 only |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Plan Phase W3 is **outline-only** — expand TASK/FILE/TEST (`/spec-implementation-plan W3`) before coding. | Implementation-Plan L170–172 |
| G2 | F5 / F6 | As-built + `tests/README.md` still describe classify as flat; contracts §1 intro still says hierarchical “later”. Flip in W3 PR: two-stage **Done**; TSV/TUI capability still Planned. | as-built L31, L71; tests/README L56; contracts L3 |
| G3 | F9 | W0–W2 not on `main` (`main` @ INIT-002 merge). W3 stacks on W2 tip — merge order W0→W1→W2→W3 or stacked PR. | `git log main..HEAD` |

## Impact surface (W3)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Classify | `src/intentifier/classify.py` — two-stage rank; extend `Prediction` | Rewrite `test_classify.py` (+ cascade) |
| Compare | Reuse `CosineDistanceEngine.rank` twice (cap matrix, then intent subset) — no API change required | Existing `test_cosine.py` unchanged |
| Pipeline / batch | May ignore new fields until W4; constructors if they build `Prediction` | `test_pipeline.py`, `test_batch_summary.py` |
| TUI | Screens can keep showing intent only; update mocked `Prediction(...)` kwargs | `test_tui_type.py`, `test_tui_select_random.py`, `test_tui_batch.py` |
| Verify | `verify_classify_fixture_intent.py` (+ optional S6 script) | assert `capability_id` |
| Docs | INIT revision; as-built; contracts intro; feature map; plan W3 Done | — |
| Out of scope | `logging_tsv.py` columns; TUI Static labels for capability | W4 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Wrong capability cascades (product known) | Document; soft re-rank out of scope; unit cascade proves hierarchy ≠ flat |
| R2 | `Prediction` field add breaks many unit constructors | Grep `Prediction(`; update in same PR |
| R3 | Existing classify unit expects global top_k length | Rewrite expectations for within-capability top_k |
| R4 | Live S6 on full MiniLM bank may be flaky / env-heavy | Prefer FakeEmbedder S6-spirit unit; optional HF verify |
| A1 | W3 does not write `predicted_capability` to TSV | Matches INIT W4 / contracts §5b |
| A2 | Schema 2 artifacts from W2 are sufficient — no precompute API change | `ArtifactBundle` already has both levels |
| A3 | `rank()` works on any id list + centroid matrix (capabilities or intents) | `compare/cosine.py` L11–32 |

## Recommended spec / plan edits (flag only)

1. Expand Phase W3 with full TASK/FILE/TEST and locked Prediction fields.
2. Clarify S6 acceptance: unit cascade + mini `capability_id` assert in W3 vs live full-bank paraphrase in W5.
3. Contracts §1: replace “flat ranking until later” with “hierarchical classify (W3+)”.
4. Note that post-W3, `top3_intents` semantics become **within capability** even before TSV gains capability columns.

## PM questions

### Blocking

1. **`Prediction` fields in W3:** (A) minimum S3 only (`capability_id`, `intent_id`, intent `distance`, intent `top_k`), or (B) also `capability_distance` + `capability_top_k` on the dataclass now (recommended for W4 readiness)?
2. **S6 ownership:** (A) W3 FakeEmbedder cascade + mini verify `capability_id`, (B) W3 live HF on full `data/intents.yaml` paraphrase, or (C) defer live paraphrase to W5 and document gold fixture in W3?
3. **Stage-2 subset:** artifacts `intent_capability_ids` only (recommended) vs reload `IntentBank` and use `bank.capability_ids` / child intents?

### Defer

1. Merge W0–W2 to `main` before opening W3 PR, or continue stacked feature branches?
2. Expand `intents_mini.yaml` with ≥2 intents under one capability (cleaner top_k>1 asserts)?
3. Add a dedicated `verify_classify_hierarchy_settings.py` vs extend the existing classify verify only?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W2 artifacts ready; classify still flat; 67 units |
| F2 Spec → service map | PASS | `classify.py` + `Prediction`; compare engine reuse; SF3 subset source |
| F3 Spec → verify map | PASS / V1 / V3 | Extend classify verify; S6 fixture gap |
| F4 Spec → unit map | PASS / G1 / V2 | Need plan expand + cascade / top_k rewrite |
| F5 As-built drift | PASS / G2 | Flat-until-W3 expected pre-implement |
| F6 Docs drift | PASS / G2 | contracts intro + feature map |
| F7 Overlap risk | PASS / SF2 | Units own hierarchy math; TUI display stays W4 |
| F8 CI vs live | PASS / V4 | No CI; HF skip; no re-precompute for W3 |
| F9 Cross-service | PASS / G3 | Merge stack W0–W2 |
| F10 Assumptions | FAIL→SF1–SF3 | Prediction / scope / subset locks |
| F11 Effort drivers | PASS | See below |
| F12 PM questions | PASS | Numbered Blocking + Defer |

### F11 Effort drivers (W3)

| Driver | Why |
|--------|-----|
| Two-stage ranking cutover | Core behavior change; cascade test design |
| `Prediction` API churn | Many unit constructors + optional W4-ready fields |
| top_k semantics change | Existing asserts assume global ranking |
| S6 evidence strategy | Mini vs full bank vs FakeEmbedder |
| Scope discipline | Easy to slip TSV/TUI into W3 |

---

**Merge recommendation:** **Buildable — proceed after Blocking Q1–Q3** (or adopt defaults: **B** Prediction with capability distance/top-k; **A** S6 via FakeEmbedder cascade + mini `capability_id` assert; **artifacts-only** stage-2 subset). Expand implementation plan before coding. Do **not** land TSV columns or TUI capability widgets in W3.
