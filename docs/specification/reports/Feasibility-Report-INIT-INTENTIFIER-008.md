# Feasibility report — INIT-INTENTIFIER-008 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-008 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-008.md](../product/INIT-INTENTIFIER-008.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-008-w1-eval-bakeoff` @ `8355c78` |
| Review scope | **W2 only** — full-bank hygiene; re-precompute; suite classify↑; S3 floors. Forward W3–W6 flagged for buildability only — **not** implement |
| Canon | INIT W2 L153; S3 L181; Goals L41; ADR-007 §3; unit/verify L165 |
| Prior | W0 feasibility (docs); W1 **Done** — suite 48 rows; bake-off keep MiniLM; baseline intent **85.4%** / capability **89.6%** |

## Summary

**W2 is buildable** on the existing `data/intents.yaml` + `scripts/precompute_intent_embeddings.py` + `assistant_eval` harness path. **0 Critical** for starting an Implementation-Plan cut. Main gaps before coding: **S3 numeric floors still unlocked** (baseline recorded, floor not chosen); **hygiene scope** ambiguous (Goals “every leaf” vs wave “collision fixtures”); **fruit → `live_data` gold is a product miss** (MiniLM → `on_route_places`; bank examples are factoid Q&A — paraphrases alone won’t fix shopping→knowledge). Seven suite misses are concrete W2 targets. Cut a detailed W2 Implementation-Plan after locking floors + scope + fruit gold.

**Findings:** 12 total (0 Critical, 4 Should fix, 2 Verify, 6 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **229** collected | `pytest --collect-only` @ `8355c78` |
| Live verify | 9 scripts incl. `verify_embedder_bakeoff`; aggregator | `tests/verify/verify_all.py` |
| Suite | **live** — 48 rows / 17 caps; §5f loader | `tests/fixtures/assistant_eval.tsv`; `intentifier.eval.assistant_suite` |
| MiniLM baseline (W1) | intent **85.4%** (41/48); cap **89.6%** (43/48) | Bake-off report; remeasure confirms 7 intent misses |
| Embedder default | MiniLM kept (latency gate) | `Embedder-Bakeoff-INIT-INTENTIFIER-008.md` |
| Bank | 63 intents / 17 caps; thin leaves (1–2 examples) exist | `data/intents.yaml` |
| Artifacts | schema 2 MiniLM centroids committed | `artifacts/meta.json` |
| As-built W2 row | Full-bank intent hygiene **Planned** | `implementation-status.md` L42 |
| Implementation-Plan W2 | **Stub** only (`TASK-W2-01`) | `Implementation-Plan-INIT-INTENTIFIER-008.md` L153–161 |
| Extract / route | Unchanged (W3/W4) | 3 strong rules; no `abstain` |

### Suite intent misses @ MiniLM (W2 collision list)

| Utterance (abbrev) | Gold | Predicted | Cap gold→pred |
|--------------------|------|-----------|---------------|
| Set the volume to 50 percent | `set_volume` | `open_audio_settings` | media→vehicle_settings |
| Will it rain tomorrow in Bangalore? | `rain_forecast` | `future_weather` | weather (same) |
| I want to buy some fruit and vegetables… | `live_data` | `on_route_places` | knowledge→places |
| vehicle status? | `vehicle_status` | `flight_status` | vehicle_control→travel |
| What can you help me with? | `assistant_info` | `out_of_scope` | assistant→unsupported |
| Solve this calculus homework… | `out_of_scope` | `locale_time` | unsupported→time |
| Find charging stations near me | `places_search_type` | `places_search_text` | places (same) |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| W2 L153 | Full-bank hygiene; re-precompute; suite classify↑ | Bank editable; precompute script live; suite metrics live | collision FakeEmbedder planned | optional classify smoke | **gap** (not started) |
| Goals L41 | Collision audit + paraphrase **every leaf** | 63 leaves; many thin (1–2 ex) | — | — | **partial** vs W2 “collision fixtures” |
| S3 L181 | Cap+intent top-1 ≥ floors from baseline | Baseline 85.4% / 89.6% recorded; **floors unset** | suite units exist | optional / bake-off style | **gap** (assumption) |
| L165 | FakeEmbedder collision fixtures; optional verify; no cosine re-assert | Pattern in `test_classify.py` / `test_assistant_eval_metrics.py` | yes | optional | **aligned** (policy) |
| ADR-007 §3 | Bank hygiene before model churn | MiniLM kept; W2 next | — | — | **aligned** |
| Anchors L141 | volume; knowledge Q&A not profile; places; distance | volume miss live; fruit gold=`live_data` but pred places | — | — | **partial** (fruit gold) |
| W3–W6 | Extract / abstain / LlmPort / UX | Packages exist; unchanged in W2 | — | — | **gap** (forward) |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None — W2 does not block on missing platform code | Precompute + suite + bank all exist |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F12 | **Lock S3 floors.** Baseline measured; Spec still says “≥ floors locked after … baseline” without stating e.g. intent ≥ **90%** or **+X pp** vs 85.4%. Without a number, W2 Done is unfalsifiable. | INIT S3 L181; baseline rule L188 |
| SF2 | F4 / F11 | **Cut detailed Implementation-Plan W2** (TASK/FILE/TEST for audit, bank edits, FakeEmbedder collision cases, re-precompute, suite remeasure). Current plan is one stub task. | Plan L153–161 |
| SF3 | F2 / F10 | **Lock hygiene scope:** Goals L41 “every leaf” vs W2 L153 “collision fixtures.” Recommend: **priority = 7 suite misses + known neighbors** (`set_volume`↔`open_audio_settings`, `places_search_*`, status collisions); full-bank thin-leaf pass as stretch / checklist, not all-63 rewrite Done bar. | Goals L41; W2 L153; miss table above |
| SF4 | F10 | **Resolve fruit / shopping gold.** Suite gold `live_data` for “buy fruit and vegetables”; bank `live_data` examples are factoid Q&A; MiniLM → `on_route_places`. Options: (A) retarget gold to `unsupported` or a places intent; (B) keep knowledge only for clear Q&A and add shopping→refuse; (C) force `live_data` with shopping paraphrases (weak product fit). Spec anchor L141 says knowledge for open Q&A — shopping is not Q&A. | Suite row; miss table; `live_data` examples in bank |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | W2 “optional classify smoke” — no dedicated script yet. Prefer: remeasure suite via `VERIFY_HF=1` path (thin script or bake-off MiniLM-only mode) after re-precompute; **Done bar remains** `VERIFY_HF=0 verify_all`. Do not re-assert cosine. | INIT L153, L165; `verify_embedder_bakeoff` exists |
| V2 | F7 | Overlap OK if units use FakeEmbedder mini collision banks; live only reports suite top-1 lift. | INIT L171 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F11 | Lexical trap: `open_audio_settings` includes “Open volume settings screen” — fights `set_volume` (“Set volume to 10”). Hygiene must **edit/remove colliding phrases**, not only add volume paraphrases. | bank examples (snapshot) |
| G2 | F11 | Thin leaves (1 example): `location_reminder`, `past_weather`, `weather_alerts`, `delete_user_data`, etc. — full-bank claim implies enrichment cost. | bank example counts |
| G3 | F2 | W2 product code = mostly `data/intents.yaml` (+ committed `artifacts/` after precompute). Little/no `src/` classify change expected. | Spec W2; ADR-007 §3 |
| G4 | F6 | Docs trackers already say W0–W1 Done; W2 Planned — no drift vs Spec after W1. | as-built L42; AGENTS; tests README |
| G5 | F9 | No cross-service; contracts §5f live; no new contract for bank shape. | contracts §5f |
| G6 | F11 | Nearby same-cap confusions (`rain_forecast`↔`future_weather`, `places_search_type`↔`text`) need differentiated examples more than new capabilities. | miss table |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| W2 bank hygiene | `data/intents.yaml`; possibly suite gold rows | FakeEmbedder collision units; optional suite load asserts |
| Re-precompute | `scripts/precompute_intent_embeddings.py` → `artifacts/` | existing HF verifies skip-or-pass |
| Suite remeasure | `intentifier.eval` / bake-off or new thin verify | report numbers → Spec S3 |
| Docs same PR | INIT Spec S3; as-built L42; tests README if new verify | — |
| W3+ (out) | `args/`, `route/`, `llm/`, TUI | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Chasing 100% suite overfits 48 rows | Lock floors below 100%; keep near-miss probes; don’t delete hard cases |
| R2 | Fruit gold blocks S3 if kept as `live_data` | SF4 — change gold or accept miss outside floor |
| R3 | Re-precompute hash breaks local artifacts until regen | Always recompute + commit npz/meta in same PR |
| R4 | FakeEmbedder units ≠ MiniLM lift | Units prove collision **structure**; live suite proves S3 |
| A1 | Default: W2 Done = suite intent ≥ floor **and** 4 regression anchors green (after SF4) | Confirm in Implementation-Plan |
| A2 | Default scope: collision-first (7 misses + neighbors), not rewrite all 63 equally | SF3 |

## Recommended spec edits

- Lock **S3 floors** (e.g. intent top-1 ≥ **90%** and capability ≥ **92%**, or ≥ baseline + **4 pp** intent) — pick one.
- Clarify W2 Done = collision-priority hygiene + re-precompute + floors Met; “every leaf” = audit checklist, not equal rewrite.
- Fix fruit/shopping anchor gold (or move to unsupported) to match L141 knowledge meaning.
- After W2: mark as-built hygiene **Done**; note suite post-hygiene %.

## PM questions

### Blocking

1. **S3 floor (SF1):** What numeric bar closes W2 — (A) intent ≥ 90% / cap ≥ 92%, (B) ≥ baseline + 4 pp intent (→ ≥ 89.4%), (C) other, or (D) “all 7 current misses fixed”?
2. **Hygiene scope (SF3):** Is W2 Done (A) collision-first on suite misses + neighbors, or (B) mandatory paraphrase pass on all 63 leaves?
3. **Fruit / shopping gold (SF4):** Retarget to (A) `unsupported`, (B) places intent, (C) keep `live_data` and force with examples, or (D) drop row from suite?

### Defer

1. Add a dedicated `verify_assistant_eval_suite` (MiniLM-only remeasure) vs reuse bake-off / one-off script for W2 smoke?
2. Minimum examples-per-leaf floor (e.g. ≥3) as a hard W2 requirement or W2+ backlog?
3. Same-cap near-ties (`rain_forecast` / `future_weather`) — must both be distinguishable in W2, or allow one family merge in gold?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 229 units; suite+baseline live; 7 misses listed |
| F2 Spec→service | PASS | Bank + precompute + eval; no new service |
| F3 Spec→verify | PASS | Optional smoke; aggregator OK; V1 note |
| F4 Spec→unit | PASS | FakeEmbedder path; SF2 plan stub |
| F5 As-built | PASS | W2 Planned aligned |
| F6 Docs | PASS | Trackers match W1 Done |
| F7 Overlap | PASS | Policy clear |
| F8 CI vs live | PASS | Done = VERIFY_HF=0; live optional |
| F9 Cross-service | PASS / N/A | None |
| F10 Assumptions | FAIL | SF1 floors; SF3 scope; SF4 fruit gold |
| F11 Effort | PASS | G1–G2, G6 drivers noted |
| F12 PM questions | PASS | 3 blocking + 3 defer |

**W2 coding: proceed after Implementation-Plan + answers (or documented defaults) for SF1–SF4.** Suggested defaults if unanswered: **S3 = intent ≥ 90% and cap ≥ 92%**; scope = **collision-first (A)**; fruit gold → **`unsupported`**.
