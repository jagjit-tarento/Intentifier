---
goal: INIT-INTENTIFIER-008 — W2 bank hygiene + suite classify↑
initiative: INIT-INTENTIFIER-008
status: W2 Done
date_created: 2026-07-29
updated: 2026-07-29
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-008.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-008.md
adr: docs/specification/adr/ADR-007-assistant-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-008

**Product lock:** Spec Accepted; **W0–W2 Done**. Feasibility W2: **0 Critical**. **Next:** W3 extract platform.

**Active slice:** **W3** (stub until planned). W2 delivered on `feature/INIT-INTENTIFIER-008-w2-bank-hygiene` — suite intent/cap **100%** / **100%**.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec / ADR-007 @ `fbae870` |
| W1 | **Done** | Suite + bake-off keep MiniLM @ `8355c78`; baseline intent **85.4%** / cap **89.6%** |
| W2 | **Done** | Collision-first hygiene; S3 Met 100%/100% |
| W3–W6 | Stub | Extract / boost+abstain / LlmPort / close-out |

### W2 locked decisions (Spec + Feasibility defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-008-w2-bank-hygiene` from W1 tip `8355c78` (or later merge tip) |
| SF1 S3 floors | Intent top-1 ≥ **90%** **and** capability top-1 ≥ **92%** on `assistant_eval.tsv` (MiniLM) |
| SF3 hygiene scope | **Collision-first (A)** — fix suite misses + collision neighbors; full-bank thin-leaf pass = **audit checklist** (note thin leaves ≥1 example remain OK unless they collide); **not** equal rewrite of all 63 |
| SF4 fruit gold | Retarget suite row to **`unsupported` / `out_of_scope`** (shopping free-form ≠ knowledge Q&A). Update Spec regression-anchor wording accordingly |
| Anchors after W2 | volume→`set_volume`; Tesla→`places_search_text`; church→`distance`; shopping/fruit→`out_of_scope`; clear factoid Q&A still→`live_data` |
| Collision edit rule | Prefer **remove/rephrase colliding neighbor examples** (e.g. drop “Open volume settings screen” from `open_audio_settings`) **and** add disambiguating paraphrases on the gold intent |
| Must-fix miss set (W1 MiniLM) | See table below — all must classify correctly on live remeasure **or** documented gold retarget in same PR |
| Same-cap near-ties | `rain_forecast` vs `future_weather`, `places_search_type` vs `places_search_text` — **must** be distinguishable on suite rows (defer merge) |
| Thin-leaf minimum | **Defer** hard ≥3 examples/leaf; optional light enrich if touched as neighbor |
| Product `src/` | Prefer **no** classify/route/args changes — bank + artifacts + suite gold + FakeEmbedder units only |
| Re-precompute | After bank edits: `poetry run python scripts/precompute_intent_embeddings.py`; commit `artifacts/intent_centroids.npz` + `artifacts/meta.json` **same PR** |
| Live remeasure | Optional: `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` (new thin script) **or** MiniLM-only path. **Done bar:** `VERIFY_HF=0 verify_all` still green |
| Overlap | Units = FakeEmbedder collision structure; live = suite top-1 only — **no** cosine / timing re-assert |
| S3 Met | Floors Met on live MiniLM suite remeasure; Spec S3 updated; as-built hygiene **Done** |

### W1 suite misses (collision backlog)

| Utterance (abbrev) | Gold (post-SF4) | Was / risk | Hygiene action |
|--------------------|-----------------|------------|----------------|
| Set the volume to 50 percent | `set_volume` | → `open_audio_settings` | Enrich volume-to-N; remove “volume settings” from audio settings |
| Will it rain tomorrow in Bangalore? | `rain_forecast` | → `future_weather` | Rain/umbrella paraphrases; keep forecast general on `future_weather` |
| I want to buy some fruit… | **`out_of_scope`** | was gold `live_data` → `on_route_places` | Retarget gold; add shopping/refuse examples on `out_of_scope` |
| vehicle status? | `vehicle_status` | → `flight_status` | Car/door status paraphrases; keep flight id patterns on travel |
| What can you help me with? | `assistant_info` | → `out_of_scope` | Help/capabilities paraphrases on assistant |
| Solve this calculus homework… | `out_of_scope` | → `locale_time` | Homework/essay refuse paraphrases (avoid time-like wording) |
| Find charging stations near me | `places_search_type` | → `places_search_text` | Category “charging/EV stations” on type; named venues on text — move EV example off text if needed |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT W0 | Docs gate | Done |
| REQ-W1-S1/S2 | INIT S1–S2 | Suite + bake-off | Done @ `8355c78` |
| REQ-W2-S3 | INIT W2 L153; S3 L181; Goals L41; ADR-007 §3 | Collision-first hygiene; re-precompute; floors Met | SF1–SF4 defaults |
| REQ-W3 | INIT W3 | Extract platform | Stub |
| REQ-W4 | INIT W4; §8d | Boost + abstain | Stub |
| REQ-W5 | INIT W5 | Real LlmPort | Stub |
| REQ-W6 | INIT W6 | UX + close-out | Stub |

---

## 2. Implementation phases

### Phase W0 / W1 — delivered (archive)

See git tips above. W1 artifacts: `tests/fixtures/assistant_eval.tsv`, `intentifier.eval`, `verify_embedder_bakeoff`, bake-off report (keep MiniLM).

---

### Phase W2 — Bank hygiene + S3 floors

**GOAL-W2:** Collision-first example hygiene so MiniLM suite intent ≥ **90%** and capability ≥ **92%**; artifacts regenerated; FakeEmbedder collision units green; Spec S3 **Met**.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Retarget fruit/shopping suite gold → `unsupported`/`out_of_scope`; update Spec anchor text (L141 / W1 notes) | Suite load units green; gold matches bank | `…-w2-bank-hygiene` |
| TASK-W2-02 | Audit + edit collision intents in `data/intents.yaml` (miss table + neighbors): remove lexical traps; add paraphrases | Diff covers all 7 miss families | same |
| TASK-W2-03 | Thin-leaf **audit** only: list leaves with &lt;3 examples in PR notes or Spec; enrich only if in collision set | Audit recorded; no mandatory mass rewrite | same |
| TASK-W2-04 | FakeEmbedder collision fixtures (mini banks) for volume↔audio settings, vehicle vs flight status, shopping→unsupported | `tests/unit/test_bank_collision_*.py` (or extend assistant_eval metrics) green | same |
| TASK-W2-05 | Re-precompute MiniLM centroids; commit `artifacts/` | `meta.json` intents_hash matches bank; schema 2 | same |
| TASK-W2-06 | Add optional `tests/verify/verify_assistant_eval.py`: load suite, classify with session/artifacts, assert floors when `VERIFY_HF=1`; SKIP when 0; register in `verify_all` | Skip OK under VERIFY_HF=0; live proves S3 | same |
| TASK-W2-07 | Live remeasure (VERIFY_HF=1): record post-hygiene intent/cap % in Spec S3 + short note in bake-off report or new hygiene note | Floors Met (≥90% / ≥92%); miss set resolved or gold-retargeted | same |
| TASK-W2-08 | Spec / as-built / tests README / AGENTS wave status: W2 **Done**; S3 **Met**; hygiene capability Done | Trackers aligned | same |
| TASK-W2-09 | Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` green | same |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `tests/fixtures/assistant_eval.tsv` | edit — fruit gold; optional near-miss tweaks |
| FILE-W2-02 | `data/intents.yaml` | edit — collision hygiene |
| FILE-W2-03 | `artifacts/intent_centroids.npz` | regen |
| FILE-W2-04 | `artifacts/meta.json` | regen |
| FILE-W2-05 | `tests/unit/test_bank_collisions.py` | create — FakeEmbedder collision cases |
| FILE-W2-06 | `tests/unit/test_assistant_eval_suite.py` | edit — anchors expect `out_of_scope` for fruit |
| FILE-W2-07 | `tests/verify/verify_assistant_eval.py` | create — skip-or-pass floor check |
| FILE-W2-08 | `tests/verify/verify_all.py` | edit — register |
| FILE-W2-09 | `docs/specification/product/INIT-INTENTIFIER-008.md` | edit — W2 Done; S3 Met; floors; fruit anchor |
| FILE-W2-10 | `docs/specification/as-built/implementation-status.md` | edit — hygiene Done |
| FILE-W2-11 | `tests/README.md` | edit — collision units + verify_assistant_eval |
| FILE-W2-12 | `AGENTS.md` / `docs/specification/README.md` | edit — W0–W2 Done |

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_bank_collisions.py tests/unit/test_assistant_eval_suite.py -q` | Collision FakeEmbedder + suite gold |
| TEST-W2-U2 | unit | `make test` | Full suite green |
| TEST-W2-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | New script SKIP; gate green |
| TEST-W2-V-live | verify (required for S3 Met claim) | `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` | Floors ≥90% / ≥92% |

#### Hygiene procedure (TASK-W2-02)

1. For each miss family: read current examples on gold + predicted intents.
2. Remove or rewrite **neighbor** phrases that share the gold’s distinctive tokens (`volume` in settings; bare `status?` colliding with flights; EV charging on `places_search_text` if suite gold is type).
3. Add **≥2** new paraphrases on the gold intent close to the failing utterance.
4. Do **not** change cosine code or τ.
5. Re-precompute → live suite remeasure → iterate if under floor (cap iterations; if stuck on one row, retarget gold with Spec note — prefer not).

#### FakeEmbedder collision cases (TASK-W2-04)

Minimal multi-intent banks (dim≥3) proving **structure** after example intent (not MiniLM fidelity):

1. Probe “set volume to 50” → `set_volume` not settings (keyword vectors).
2. Probe “vehicle status” → `vehicle_status` not `flight_status`.
3. Probe “buy fruit and vegetables” → `out_of_scope`.

---

### Phase W3 — Extract platform (stub)

**GOAL-W3:** Type-based fillers; majority arg-bearing non-default; `args_gold`; S4.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | (plan later) | — | `…-w3-extract` |

---

### Phase W4 — Boost + abstain (stub)

**GOAL-W4:** §8d; weak margin → **`abstain` only**; S5–S6.

---

### Phase W5 — Real LlmPort (stub)

**GOAL-W5:** Env-gated adapter; Fake CI; knowledge phrase; S7.

---

### Phase W6 — UX + close-out (stub)

**GOAL-W6:** Select visibility; ground-spec; Status Done; S8.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W1 Done (suite + baseline) | W2 start |
| DEP-2 | W2 Feasibility SF1–SF4 locked (this plan) | W2 coding |
| DEP-3 | W2 S3 Met | Meaningful W4 wrong-tool / floors |
| DEP-4 | W3 extract | W4 boost / justified direct |
| DEP-5 | W4 abstain + boost | W5 LLM clarity |
| DEP-6 | W1–W5 Met | W6 Done |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W2-1 | Overfitting 48-row suite | Floors &lt;100%; keep near-misses; don’t delete hard probes |
| RISK-W2-2 | Neighbor edits break other suite rows | Remeasure full suite each iteration |
| RISK-W2-3 | Forgetting to commit artifacts | TASK-W2-05 mandatory; hash mismatch fails classify |
| RISK-W2-4 | FakeEmbedder green but MiniLM still under floor | Live remeasure gates S3; iterate bank |
| RISK-W2-5 | Scope creep to all-63 rewrite | Collision-first lock; thin-leaf audit only |
| RISK-W2-6 | Fruit→unsupported contested | Locked SF4; Spec anchor update same PR |

---

## 5. Out of scope (W2)

- Extract platform / new `_RULES` (W3)
- Confidence boost / `abstain` (W4)
- Real LlmPort (W5)
- Select OptionList UX (W6)
- Embedder model swap (W1 closed — MiniLM)
- Soft ML head / always-on LLM classify
- Mandatory ≥3 examples on every leaf
- Live Cara HTTP required for Done

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave ≥1 REQ | **PASS** |
| P2 Every REQ ≥1 TASK | **PASS** — W2 TASK-W2-01…09; W3+ stub |
| P3 FILE paths | **PASS** — FILE-W2-01…12 |
| P4 Done when | **PASS** |
| P5 Test commands | **PASS** — TEST-W2-U* / V* |
| P6 Scope ≤ Spec | **PASS** — W2 = S3 / bank hygiene only |
| P7 Feasibility | **PASS** — SF1→90/92; SF3→collision-first; SF4→unsupported; SF2=this file |
| P8 Wave order | **PASS** — DEP |
| P9 As-built/README same PR | **PASS** — TASK-W2-08 |
| P10 Self-contained W2 | **PASS** — locked decisions + miss table + procedure |

**Fresh-agent entry:** Read Spec INIT-008 W2 + this plan § W2 locked decisions → branch from `8355c78` → TASK-W2-01…09 → do not start extract/abstain/LLM work in the same PR.
