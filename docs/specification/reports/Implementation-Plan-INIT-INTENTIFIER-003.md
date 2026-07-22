---
goal: INIT-INTENTIFIER-003 — W3 hierarchical classify + Prediction
initiative: INIT-INTENTIFIER-003
status: Planned
date_created: 2026-07-22
updated: 2026-07-22
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** Intent bank v2 (W1) + dual centroids schema 2 (W2) are **Done**. **W3** cuts over `classify()` to hard hierarchy and extends `Prediction`. TSV columns / TUI capability widgets remain **W4**.

**Active slice:** **W3** — two-stage classify + `Prediction` + classify verify.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `e45d46d` | Done — Spec/ADR Accepted |
| W1 | `e736f1b` | Done — IntentBank v2 + promoted corpus |
| W2 | `940d311` | Done — dual centroids; schema_version 2 refuse; flat classify interim |

### W3 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Inference | Hard hierarchy: stage-1 argmin over `capability_centroids`; stage-2 argmin over intents where `intent_capability_ids[i] == winning_capability` |
| Stage-2 source | **Artifacts only** — filter `bundle.centroids` / `intent_ids` by `intent_capability_ids`; **no** `IntentBank.load` in classify hot path |
| Comparison | Reuse `build_comparison_engine` / `CosineDistanceEngine.rank` for both stages (same `COMPARISON_METHOD`) |
| `Prediction` fields | **(B)** `capability_id`, `capability_distance`, `capability_top_k`, `intent_id`, `distance`, `top_k` — intent `top_k` **within** capability only |
| top_k param | Applies to **intent** ranking within capability (existing `top_k=3`); capability top-k uses same `k` clamped to capability count |
| TSV / TUI display | **Out of W3** — do not change `TSV_COLUMNS` or screen labels; still update every `Prediction(...)` constructor |
| S6 (this wave) | **(A)** FakeEmbedder **cascade** unit (flat nearest ≠ hierarchical winner) + mini verify asserts `capability_id == "navigation"`; live full-bank “refine drive settings” **deferred to W5** |
| Mismatch guards | Keep schema/embedder/hash; add refuse if winning capability has **zero** intent rows; optional: refuse if `len(intent_capability_ids) != len(intent_ids)` already implied by load |
| Re-precompute | **Not required** for schema-2 artifacts (classify-only change) |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-* / REQ-W1-* / REQ-W2-* | — | Spec + v2 bank + dual centroids | — | **Done** |
| REQ-W3-01 | ADR-004 §4 / INIT pipeline | Stage-1 capability rank then stage-2 intent subset | SF3 | W3 |
| REQ-W3-02 | S3 / ADR-004 §5 | `Prediction` exposes capability + intent (+ distances / top-k) | SF1 B | W3 |
| REQ-W3-03 | INIT W3 | Hierarchical FakeEmbedder units: happy path, cascade, top_k scope, empty subset | V2 | W3 |
| REQ-W3-04 | INIT W3 verify | Extend classify verify: assert `capability_id` + intent | V1 | W3 |
| REQ-W3-05 | S6 partial | Cascade unit documents hierarchy ≠ flat; full paraphrase → W5 | V3 / Blocking Q2 A | W3 |
| REQ-W3-06 | SF2 | Update all `Prediction(...)` call sites; leave TSV/TUI display unchanged | SF2 | W3 |
| REQ-W3-07 | G2 | Docs: as-built two-stage Done; contracts intro; feature map; INIT W3 row | G2 | W3 |
| REQ-W4-01 | S4–S5 | TSV + TUI capability | — | W4 |
| REQ-W5-01 | S6 live / S7 | Full-bank paraphrase verify optional; close initiative | — | W5 |

---

## 2. Implementation phases

### Phase W0 / W1 / W2 — **DONE**

Not re-executed. W2 tip `940d311` provides `ArtifactBundle` with `capability_*` + `intent_capability_ids` and schema refuse. Classify is still flat until this wave.

---

### Phase W3 — Hierarchical classify (ACTIVE)

**GOAL-W3:** `classify()` returns capability + intent via hard hierarchy; `Prediction` carries dual fields; units prove cascade; classify verify asserts capability; TSV/TUI display deferred.

**Branch:** `feature/INIT-INTENTIFIER-003-w3-hierarchical-classify` (from W2 tip `940d311` / stack after W2 merge).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Extend `Prediction` frozen dataclass with `capability_id: str`, `capability_distance: float`, `capability_top_k: list[tuple[str, float]]` (keep `intent_id`, `distance`, `top_k`) | Type-check / constructors updated | w3 |
| TASK-W3-02 | Rewrite `classify()`: rank capabilities → filter intents by `intent_capability_ids` → rank subset → build `Prediction`; `ClassifyError` if empty probe (existing), empty ranking, or empty intent subset for winner | Unit happy path green | w3 |
| TASK-W3-03 | Rewrite `test_classify.py`: happy path asserts `capability_id` + within-cap `top_k` length; fix prior `len(top_k)==2` expectation | Tests pass | w3 |
| TASK-W3-04 | Add **cascade** unit: craft centroids so flat nearest intent ≠ hierarchical intent; assert hierarchical winner | Proves product claim | w3 |
| TASK-W3-05 | Add empty-subset / corrupt map guard unit → `ClassifyError` | Match raises | w3 |
| TASK-W3-06 | Grep/update all `Prediction(` constructions (pipeline/batch/TUI units) with new required fields; **do not** change `append_run` columns or `_show_prediction` labels | `make test` green; TSV schema unchanged | w3 |
| TASK-W3-07 | Extend `verify_classify_fixture_intent`: assert `pred.capability_id == "navigation"` and intent `distance` | PASS or SKIP (`VERIFY_HF=0`) | w3 |
| TASK-W3-08 | Docs: as-built, contracts intro, `tests/README.md`, INIT W3 Done / revision; note S6 live deferred W5 | Rows accurate | w3 |
| TASK-W3-09 | Gate | Commands below green | w3 |

#### Normative classify algorithm (TASK-W3-02)

```text
probe = embed(text)                         # existing
cap_ranking = engine.rank(probe, capability_centroids, capability_ids)
capability_id, capability_distance = cap_ranking[0]
capability_top_k = cap_ranking[:k_cap]

mask = [cid == capability_id for cid in intent_capability_ids]
intent_ids_sub = [id for id, m in zip(intent_ids, mask) if m]
centroids_sub = centroids[mask]             # rows where mask
if not intent_ids_sub:
    raise ClassifyError("no intents under capability …")

intent_ranking = engine.rank(probe, centroids_sub, intent_ids_sub)
intent_id, distance = intent_ranking[0]
top_k = intent_ranking[:k_intent]

return Prediction(
    capability_id=capability_id,
    capability_distance=capability_distance,
    capability_top_k=capability_top_k,
    intent_id=intent_id,
    distance=distance,
    top_k=top_k,
)
```

`k_intent = max(1, min(top_k_param, len(intent_ranking)))`  
`k_cap = max(1, min(top_k_param, len(cap_ranking)))`  
(Reuse the existing `top_k` kwarg for both clamps — simplest; document in docstring.)

#### `Prediction` (target)

```text
capability_id: str
capability_distance: float
capability_top_k: list[tuple[str, float]]   # id, distance
intent_id: str
distance: float                             # intent distance
top_k: list[tuple[str, float]]              # intents within capability only
```

#### Cascade unit sketch (TASK-W3-04)

Inline YAML/artifacts (no mini fixture change required):

- Cap `navigation`: intent `navigate_from_candidate` centroid near “take me to …” lexical direction
- Cap `vehicle_settings`: intent `open_drive_settings` centroid near “drive settings”
- Capability centroids biased so probe picks `vehicle_settings` at stage-1
- Intent under navigation closer to probe than settings intent **if ranked flat** → hierarchical must still pick `open_drive_settings`

FakeEmbedder returns fixed vectors by keyword; hand-write L2-normalized centroid matrices via `save_artifacts` (same pattern as current `_write_artifacts`).

#### `Prediction(` call sites to update (TASK-W3-06)

| Path | Notes |
|------|-------|
| `tests/unit/test_pipeline.py` | Add capability fields to mock |
| `tests/unit/test_batch_summary.py` | Same |
| `tests/unit/test_tui_type.py` | Same; screen still shows intent only |
| `tests/unit/test_tui_select_random.py` | Same |
| `tests/unit/test_tui_batch.py` | Same |

Do **not** edit `logging_tsv.TSV_COLUMNS` or TUI Static capability labels (W4).

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/classify.py` | two-stage classify + Prediction fields |
| FILE-W3-02 | `tests/unit/test_classify.py` | rewrite + cascade + empty subset |
| FILE-W3-03 | `tests/unit/test_pipeline.py` | Prediction kwargs |
| FILE-W3-04 | `tests/unit/test_batch_summary.py` | Prediction kwargs |
| FILE-W3-05 | `tests/unit/test_tui_type.py` | Prediction kwargs |
| FILE-W3-06 | `tests/unit/test_tui_select_random.py` | Prediction kwargs |
| FILE-W3-07 | `tests/unit/test_tui_batch.py` | Prediction kwargs |
| FILE-W3-08 | `tests/verify/verify_classify_fixture_intent.py` | assert capability_id |
| FILE-W3-09 | `docs/specification/as-built/implementation-status.md` | two-stage Done; Deferred row remove/update |
| FILE-W3-10 | `docs/specification/product/03-data-contracts.md` | intro: hierarchical live; note top3_intents = within-cap |
| FILE-W3-11 | `tests/README.md` | feature map hierarchical classify |
| FILE-W3-12 | `docs/specification/product/INIT-INTENTIFIER-003.md` | W3 Done row / revision 0.5 |
| FILE-W3-13 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-003.md` | mark W3 done in WorkManifest after land |

**Out of W3:** `logging_tsv` capability columns; TUI capability widgets; soft re-rank; live full-bank S6 paraphrase; precompute changes.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `pytest tests/unit/test_classify.py -v` | hierarchy, cascade, top_k scope, guards |
| TEST-W3-U2 | unit | `make test` | all Prediction constructors + no TUI display regress |
| TEST-W3-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent` | SKIP or PASS with capability_id |
| TEST-W3-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent` | W3 gate |

**Overlap:** Units own hierarchy ≠ flat proof; HF verify only smoke capability+intent ids on mini fixture — no MiniLM quality claims.

**PR checklist:** Initiative `INIT-INTENTIFIER-003`; Spec path `docs/specification/product/INIT-INTENTIFIER-003.md`; Verify `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent`.

---

### Phase W4 — TSV + TUI (PENDING)

Wire `predicted_capability` / `capability_distance` / optional `top3_capabilities` into `append_run` and show capability on Type/Select/Random (and batch as needed). Consumes W3 `Prediction` fields.

---

### Phase W5 — Close (PENDING)

Optional live S6 on `data/intents.yaml`; gold capability derivation; `verify_all` scrub; as-built Done; `/ground-spec`.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W2 | Schema 2 artifacts + `ArtifactBundle` dual levels (`940d311`) | W3 |
| DEP-W3 | Hierarchical `Prediction` | W4 TSV/TUI |
| DEP-merge | Prefer W0–W2 on `main` before W3 merge | clean history (defer OK — stack branches) |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Wrong capability cascades (known product limit) | Document; soft re-rank out of scope; cascade unit proves hierarchy ≠ flat |
| RISK-02 | `Prediction` field add breaks many unit constructors | TASK-W3-06 grep checklist + full `make test` |
| RISK-03 | Existing classify unit expects global `top_k` length | TASK-W3-03 rewrite expectations |
| RISK-04 | Scope creep into TSV/TUI | Explicit out-of-W3 list; PR review |
| RISK-05 | Empty capability subset from corrupt npz | `ClassifyError` + unit |

---

## 5. Out of scope (W3)

- TSV `predicted_capability` / `capability_distance` / `top3_capabilities` columns (W4)
- TUI widgets showing selected capability (W4)
- Soft top-2 capability re-rank / ML heads
- Live full-bank “refine drive settings” HF verify (W5)
- Changing precompute / artifact schema
- Expanding `intents_mini.yaml` (optional later; cascade uses inline fixtures)
- Typer CLI / `AGENTS.md` initiative blocks

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W4
work:
  - id: W0
    status: done
    tip: e45d46d
  - id: W1
    status: done
    tip: e736f1b
    branch: feature/INIT-INTENTIFIER-003-w1-intent-bank-v2
  - id: W2
    status: done
    tip: 940d311
    title: "[W2] Dual centroid precompute schema_version 2"
    branch: feature/INIT-INTENTIFIER-003-w2-dual-centroids
    verify: "make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture"
  - id: W3
    status: done
    title: "[W3] Hierarchical classify + Prediction"
    branch: feature/INIT-INTENTIFIER-003-w3-hierarchical-classify
    verify: "make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent"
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
| P1 | PASS | REQ-W3-01…07 (+ Done priors, W4/W5 stubs) |
| P2 | PASS | TASK-W3-01…09 |
| P3 | PASS | FILE-W3-01…13 |
| P4 | PASS | Done when set per task |
| P5 | PASS | `test_classify` + `verify_classify_fixture_intent` + gate |
| P6 | PASS | No TSV/TUI/precompute scope creep |
| P7 | PASS | Feasibility SF1–SF3 / Blocking Q1–Q3 locked as defaults B / A / artifacts-only |
| P8 | PASS | DEP-W2 → W3 → W4 |
| P9 | PASS | as-built / contracts / tests README / INIT in same PR |
| P10 | PASS | Fresh agent can execute Phase W3 from this doc |

**Next action:** Implement W4 on `feature/INIT-INTENTIFIER-003-w4-…` after W3 lands.
