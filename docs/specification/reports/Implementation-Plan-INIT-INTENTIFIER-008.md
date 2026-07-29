---
goal: INIT-INTENTIFIER-008 — W1 assistant_eval harness + embedder bake-off
initiative: INIT-INTENTIFIER-008
status: W1 Done
date_created: 2026-07-29
updated: 2026-07-29
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-008.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-008.md
adr: docs/specification/adr/ADR-007-assistant-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-008

**Product lock:** Spec Accepted; **W1 Done** (suite + bake-off keep MiniLM). Feasibility W0: **0 Critical**. **Next:** W2 bank hygiene.

**Active slice:** **W2** (stub until planned in depth). W1 delivered on `feature/INIT-INTENTIFIER-008-w1-eval-bakeoff`.

| Wave | Status | Note |
|------|--------|------|
| W0 | **Done** | Docs gate @ `fbae870` |
| W1 | **Done** | Suite + bake-off; keep MiniLM; baseline intent 85.4% |
| W2–W6 | Stub | Bank / extract / boost+abstain / LlmPort / close-out |

### W1 locked decisions (from Spec + Feasibility SF defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-008-w1-eval-bakeoff` from W0 tip (`fbae870` or later merge tip) |
| SF1 (S1 ownership) | **Option B** — S1 starts **W1**; no W0 suite stub required. Spec nits (S1 label “W0–W1” → “W1”) allowed in same PR docs |
| Suite path | `tests/fixtures/assistant_eval.tsv` (contracts §5f columns) |
| Suite size | ≥ **40** rows stratified across capabilities; include regression anchors (fruit→`live_data`, volume→`set_volume`, Tesla→`places_search_text`, church street→`distance`) + near-misses |
| Gold columns W1 | Require `utterance`, `capability_gold`, `intent_gold`; `args_gold` / `route_gold` may be empty (`-` / blank) until W3–W4 |
| Bake-off candidates | Always: MiniLM (current default) + `BAAI/bge-small-en-v1.5` + `thenlper/gte-small`. Optional third-party: `openai_compat` if env present — **not** required for Done |
| Latency gate | Candidate **fails** if mean `embed_ms` > **1.5×** MiniLM **or** p95 `embed_ms` > **150 ms** on bake-off hardware (document Pi vs desktop in report) |
| Accuracy Δ (SF3) | Promote only if intent top-1 on suite ≥ MiniLM **+ 2.0 percentage points** (absolute) **and** latency gate passes. Else **keep MiniLM**; record “prefer bank/extract (W2+)” |
| Default after W1 | Write decision into Spec Success Criteria note / as-built / short report section; change `.env.example` `EMBEDDING_MODEL` **only if** promote |
| Precompute | If default model changes → re-run `scripts/precompute_intent_embeddings.py` and commit regenerated `data/intent_embeddings.npz` **same PR**. If MiniLM kept → **no** npz regen required |
| Live bake-off | `VERIFY_HF=0` → skip script OK. Live path: env-gated verify script; **not** entire Done bar |
| Overlap | Do **not** re-assert INIT-003 cosine or INIT-004 timing formulas. Assert suite load, metric math, FakeEmbedder determinism, decision record presence |
| Product code | Prefer **no** classifier/route/args behavior change in W1 except embedder default / factory config if promote. Suite harness may live under `tests/` + thin `intentifier.eval` (or `tests` helpers) |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT W0 L151 | Docs gate Done | F1 aligned |
| REQ-W1-S1 | INIT S1 L179; §5f | Stratified `assistant_eval` + loader + unit metrics | SF1 → W1; G6 |
| REQ-W1-S2 | INIT S2 L181; Goals L59; ADR-007 §2 | Bake-off MiniLM vs bge/gte (± optional openai); latency+accuracy; default recorded | SF3 → +2 pp; V1; G5 |
| REQ-W2 | INIT W2 | Bank hygiene + re-precompute + classify↑ | Stub |
| REQ-W3 | INIT W3 | Extract platform + family gold | Stub / G4 |
| REQ-W4 | INIT W4; §8d | Boost + abstain; wrong-tool / direct floors | Stub; G1 abstain-only |
| REQ-W5 | INIT W5 | Real LlmPort env-gated; Fake CI | Stub |
| REQ-W6 | INIT W6 | Select UX + ground-spec Done | Stub |

---

## 2. Implementation phases

### Phase W0 — Spec / ADR / trackers

**GOAL-W0:** Accepted Spec + ADR-007 + Planned contracts + Active INIT trackers.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W0-01 | Docs gate (delivered) | Tip `fbae870`; Status Accepted; W0 Done | `feature/INIT-INTENTIFIER-008-w0-spec` |

#### Files (W0) — delivered

| ID | Path | Action |
|----|------|--------|
| FILE-W0-* | Spec / ADR-007 / contracts / as-built / AGENTS / README / profile | edit (Done) |

#### Tests (W0)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W0 | docs | `make check && make test` | No product regressions |

---

### Phase W1 — Eval suite + embedder bake-off

**GOAL-W1:** Runnable stratified suite with FakeEmbedder unit metrics; skip-or-pass HF bake-off; default embedder decision recorded under latency + **+2 pp** accuracy gates.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Author `tests/fixtures/assistant_eval.tsv` (≥40 rows; all capabilities represented; 4 regression anchors + near-misses; §5f header) | File loads; row count ≥40; capability set covers bank tops | `…-w1-eval-bakeoff` |
| TASK-W1-02 | Loader + metrics helpers (parse TSV; compute capability/intent top-1, wrong-tool rate placeholders; ignore empty gold cols) | Pure functions unit-tested without HF | same |
| TASK-W1-03 | FakeEmbedder suite harness: run classify (or bank-only top-1) over suite with injected FakeEmbedder; assert harness runs + metric math | `tests/unit/test_assistant_eval*.py` green | same |
| TASK-W1-04 | Baseline measure on MiniLM (document): record INIT-007 tip / W1 start intent top-1 + embed_ms p50/p95 on bake-off host into Spec note or report appendix | Numbers written in PR (report or Spec Success Criteria baseline subsection) | same |
| TASK-W1-05 | Bake-off runner (script under `scripts/` or `tests/verify/`): for each candidate model, load bank, classify suite, collect accuracy + `embed_ms` stats; write markdown/JSON under `docs/specification/reports/` (gitignored raw optional; **decision summary committed**) | Report lists MiniLM + bge + gte; pass/fail latency; Δ vs MiniLM | same |
| TASK-W1-06 | Verify wrapper: skip-or-pass when `VERIFY_HF=0` or models unavailable; live when HF on | `poetry run python -m tests.verify.verify_embedder_bakeoff` (name TBD) exits 0 on skip | same |
| TASK-W1-07 | Apply promote/keep decision: update Spec S2 note + as-built + `.env.example` / Settings default **only if** promote; re-precompute npz if promote | Decision explicit; MiniLM keep = no silent model change | same |
| TASK-W1-08 | Spec nit: retarget S1 to **Planned W1** (or **Met** if suite complete this PR); Goals L43 abstain-only align with lock L63 if touching Spec | S1 ownership clear; G1 optional same PR | same |
| TASK-W1-09 | As-built + `tests/README.md`: suite path, bake-off verify row, W1 Done | Trackers match code | same |
| TASK-W1-10 | Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` green | same |

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `tests/fixtures/assistant_eval.tsv` | create |
| FILE-W1-02 | `src/intentifier/eval/assistant_suite.py` (or `tests/helpers/assistant_suite.py`) | create — load + metrics |
| FILE-W1-03 | `tests/unit/test_assistant_eval_suite.py` | create |
| FILE-W1-04 | `tests/unit/test_assistant_eval_metrics.py` | create (FakeEmbedder) |
| FILE-W1-05 | `scripts/bakeoff_embedders.py` **or** `tests/verify/verify_embedder_bakeoff.py` | create |
| FILE-W1-06 | `tests/verify/verify_all.py` | edit — register bake-off skip-or-pass |
| FILE-W1-07 | `docs/specification/reports/Embedder-Bakeoff-INIT-INTENTIFIER-008.md` | create — results + decision |
| FILE-W1-08 | `docs/specification/product/INIT-INTENTIFIER-008.md` | edit — W1 Done; S1/S2; baseline numbers; optional Goals L43 |
| FILE-W1-09 | `docs/specification/as-built/implementation-status.md` | edit — suite + bake-off rows |
| FILE-W1-10 | `tests/README.md` | edit — suite + verify map |
| FILE-W1-11 | `.env.example` / `data/intent_embeddings.npz` | edit **only if** promote |

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_assistant_eval_suite.py tests/unit/test_assistant_eval_metrics.py -q` | Load + FakeEmbedder metrics |
| TEST-W1-U2 | unit | `make test` | Full suite green |
| TEST-W1-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Bake-off skipped OK |
| TEST-W1-V-live | verify (optional) | `VERIFY_HF=1` … bake-off | Live numbers for decision |

#### Suite authoring checklist (TASK-W1-01)

Capabilities (from `data/intents.yaml` tops — ensure ≥1 row each):  
`navigation`, `places`, `media`, `reminders`, `communication`, `weather`, `location`, `profile`, `travel`, `vehicle_control`, `vehicle_settings`, `climate`, `time`, `knowledge`, `entertainment`, `assistant`, `unsupported` (if leaf tools exist).

**Must-include anchors:**

| Utterance (approx) | intent_gold | Notes |
|--------------------|-------------|-------|
| fruit / produce shopping | `live_data` | was save_preferences miss |
| volume 50% / set volume | `set_volume` | was open_audio_settings |
| Find Tesla nearby | `places_search_text` | |
| How far is church street | `distance` | strong extract later |

Near-misses: 1–2 paraphrases per anchor; mix short/long; include at least one knowledge / unsupported / entertainment.

#### Bake-off procedure (TASK-W1-05)

1. Fix suite + Fake harness first (CI green without HF).
2. On bake-off host (prefer Pi if that’s deploy target): for `model in [minilm, bge-small, gte-small]`:
   - set embedder; ensure matching npz **or** re-precompute temp for that model (do not commit failed candidates’ npz).
   - run suite classify; collect intent top-1 %, capability top-1 %, embed_ms p50/p95/mean.
3. Apply gates: latency fail → disqualify; else rank by intent top-1; promote iff ≥ MiniLM + 2 pp.
4. Commit decision report; Spec/as-built; optionally `.env.example` + npz.

---

### Phase W2 — Bank hygiene (stub)

**GOAL-W2:** Full-bank example hygiene for collision intents; re-precompute; suite classify↑; lock S3 floors from W1 baseline.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Enrich `live_data` / `set_volume` / collision neighbors; FakeEmbedder fixtures; suite intent↑ | Floors Met or Spec-adjusted | `…-w2-bank` |

*(Detail in follow-on plan cut.)*

---

### Phase W3 — Extract platform (stub)

**GOAL-W3:** Majority arg-bearing intents non-default extract; `args_gold` filled for families; S4.

---

### Phase W4 — Boost + abstain (stub)

**GOAL-W4:** §8d boost + `abstain` route; τ/floors from suite; S5–S6. Lock: weak margin → **`abstain` only** (not ask).

---

### Phase W5 — Real LlmPort (stub)

**GOAL-W5:** Env-gated HTTP/openai_compat LlmPort; Fake CI; knowledge phrase; S7.

---

### Phase W6 — UX + close-out (stub)

**GOAL-W6:** Select visibility; ground-spec; Status Done; Active INIT → none; S8.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W0 Spec Accepted @ tip | W1 start |
| DEP-2 | Feasibility SF1/SF3 locked (this plan) | W1 promote/keep |
| DEP-3 | W1 suite + baseline numbers | W2 S3 floors; W3 args_gold fill |
| DEP-4 | W2 classify quality | W4 wrong-tool ceiling meaningful |
| DEP-5 | W3 extract completeness | W4 boost / justified direct |
| DEP-6 | W4 abstain + boost | W5 LLM path clarity |
| DEP-7 | W1–W5 Met | W6 Done |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-1 | Pi p95 > 150 ms for bge/gte | Disqualify; keep MiniLM; invest W2+ |
| RISK-2 | Desktop bake-off ≠ Pi | Document host; prefer Pi for gate; note if desktop-only |
| RISK-3 | Suite too small / biased → false promote | ≥40 stratified; anchors mandatory; +2 pp absolute |
| RISK-4 | Re-precompute wrong model committed | Only commit npz when default promotes |
| RISK-5 | OpenAI bake-off flaky / cost | Optional; not required for Done |
| RISK-6 | Scope creep into W2 bank edits in W1 | W1 = measure + decide; bank edits → W2 unless trivial fixture-only |

---

## 5. Out of scope (W1)

- Bank collision rewrites (W2)
- New extract rules / `args_gold` enforcement (W3)
- Confidence boost / `abstain` (W4)
- Real LlmPort (W5)
- Select OptionList UX (W6)
- Soft ML head / always-on LLM classify
- Live Cara HTTP required for Done
- Changing cosine / timing contracts

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave ≥1 REQ | **PASS** — W0–W6 REQs |
| P2 Every REQ ≥1 TASK | **PASS** — W1 detailed; W2–W6 stub tasks |
| P3 FILE paths | **PASS** — FILE-W1-01…11 |
| P4 Done when | **PASS** — per TASK-W1-* |
| P5 Test commands | **PASS** — TEST-W1-U* / V |
| P6 Scope ≤ Spec | **PASS** — W1 = S1/S2 only |
| P7 Feasibility | **PASS** — SF1→W1; SF2=this file; SF3→+2 pp; G1 noted |
| P8 Wave order | **PASS** — DEP table |
| P9 As-built/README same PR | **PASS** — TASK-W1-09 |
| P10 Self-contained W1 | **PASS** — locked decisions + procedure |

**Fresh-agent entry:** Read Spec INIT-008 W1 + this plan § W1 locked decisions → implement TASK-W1-01…10 → do not start W2 bank work in the same PR unless promote requires npz only.
