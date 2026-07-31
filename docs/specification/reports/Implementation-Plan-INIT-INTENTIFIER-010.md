---
goal: INIT-INTENTIFIER-010 — W2 bank hygiene + suite remeasure
initiative: INIT-INTENTIFIER-010
status: Accepted
date_created: 2026-07-30
updated: 2026-07-30
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-010.md
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch:** `feature/extract-reliability-010`  
**Active slice:** **W3** next (structured music / make_call). W2 S3 Met.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-009 @ `5a9bd59` |
| W1 | **Done** | ASR gold + false-complete + TUI `(zero-arg)`; S2 Met @ `bb5f96d` |
| W2 | **Done** | Thin-list hygiene + assistant_eval 100%/100%; S3 Met — tip pending commit |
| W3 | **Planned** | Structured music / make_call |
| W4 | **Planned** | Validators + `hybrid` |
| W5 | **Planned** | Ask-merge |
| W6 | **Planned** | Full-bank acceptance + Pi bake-off + close |

---

## W2 locked decisions (feasibility SF1–SF3 — applied)

PM blocking questions unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/extract-reliability-010` |
| Classify math | Unchanged (ADR-002/004); no soft re-rank |
| Thin-leaf scope | All **11** leaves with &lt;3 examples → each ends W2 with **≥3** distinct spoken-style examples |
| Thin list (closed) | `traffic`, `on_route_places`, `location_reminder`, `past_weather`, `uv_index`, `weather_alerts`, `save_language`, `delete_user_data`, `vehicle_command`, `trivia`, `user_manual` |
| Collision | Keep INIT-008 regression pairs green (volume≠audio settings; vehicle_status≠flight; fruit/shopping→`out_of_scope`); add FakeEmbedder case only if a new near-miss appears while authoring |
| S3 floors | Keep INIT-008: intent top-1 **≥90%**, capability top-1 **≥92%** on `assistant_eval` after hygiene + re-precompute. Report measured % (do not invent higher floors). Spec “lock in W3 plan” wording treated as **W2 plan lock** |
| Eval fixture | **Expand** `tests/fixtures/assistant_eval.tsv` with **≥1 row per thin-list intent** (capability/intent gold); keep existing regression anchors |
| Live S3 Met | Eng gate: `VERIFY_HF=1` + re-precompute + `verify_assistant_eval` PASS. Default CI: `VERIFY_HF=0` SKIP still allowed for `verify_all` |
| Artifacts | Re-run `scripts/precompute_intent_embeddings.py` after bank edits before live verify |
| Out of W2 | `hybrid`, music structured schema, validators, ask-merge, ASR gold changes, default engine flip |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0-01 | S1 | Spec + ADR-009 | Done |
| REQ-W1-01…06 | S2 | ASR gold / false-complete / TUI | Done @ `bb5f96d` |
| REQ-W2-01 | S3 | Thin-list leaves ≥3 examples each | SF3 → locked |
| REQ-W2-02 | S3 | Collision regressions remain green | INIT-008 / SF3 |
| REQ-W2-03 | S3 | `assistant_eval` expanded for thin list | Blocking Q3 → expand |
| REQ-W2-04 | S3 | Floors ≥90% / ≥92% after remeasure | SF2 → locked |
| REQ-W2-05 | Testing | Re-precompute; `VERIFY_HF=0` SKIP preserved | V1, V2 |
| REQ-W2-06 | Traceability | As-built + README + Spec S3 Met + plan tip | G1 |
| REQ-W3+ | S4–S7 | Later waves | Out of this phase |

---

## 2. Implementation phases

### Phase W0 — Spec — **Done**

| Task | Done when |
|------|-----------|
| TASK-W0-* | Met @ `5a9bd59` |

### Phase W1 — Measurement + TUI — **Done**

| Task | Done when |
|------|-----------|
| TASK-W1-01…07 | Met @ `bb5f96d`; bake-off INIT-010-W1 |

### Phase W2 — Bank hygiene + suite remeasure — **Done**

**GOAL-W2:** Met S3 — thin leaves paraphrased; collision anchors green; assistant_eval floors Met (90%/92%) after re-precompute.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01…07 | Bank + eval + precompute + floors + docs + gate | **Met** — intent/cap **100%/100%**; [Bank-Hygiene-INIT-INTENTIFIER-010-W2.md](Bank-Hygiene-INIT-INTENTIFIER-010-W2.md) | `feature/extract-reliability-010` |

**S3 Done checklist**

- [x] All 11 thin-list leaves have ≥3 examples
- [x] Collision unit anchors green (`make test`)
- [x] `assistant_eval.tsv` covers each thin-list intent
- [x] Artifacts re-precomputed
- [x] `VERIFY_HF=1 verify_assistant_eval` PASS (100%/100%)
- [x] Spec S3 Met + as-built + README + plan tip
- [x] `make check && make test` green

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `data/intents.yaml` | edit — paraphrases for thin list |
| FILE-W2-02 | `tests/fixtures/assistant_eval.tsv` | edit — +rows for thin intents |
| FILE-W2-03 | `tests/unit/test_bank_collisions.py` | edit only if new collision pair |
| FILE-W2-04 | `tests/unit/test_assistant_eval_suite.py` | edit if header/size asserts need bump |
| FILE-W2-05 | `artifacts/` (gitignored) | regenerate via precompute script |
| FILE-W2-06 | `docs/specification/product/INIT-INTENTIFIER-010.md` | edit — S3 Met; optional L102 wording |
| FILE-W2-07 | `docs/specification/as-built/implementation-status.md` | edit — INIT-010 W2 hygiene row |
| FILE-W2-08 | `tests/README.md` | edit — W2 feature map |
| FILE-W2-09 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-010.md` | edit — tip SHA |
| FILE-W2-10 | `docs/specification/reports/Bank-Hygiene-INIT-INTENTIFIER-010-W2.md` (optional) | create — measured intent/cap % |

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_bank_collisions.py tests/unit/test_assistant_eval_suite.py -q` | collisions + suite load |
| TEST-W2-U2 | unit | `make test` | full regress; no HF required |
| TEST-W2-V1 | live | Re-precompute then `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` | floors ≥90%/≥92% |
| TEST-W2-V2 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | SKIP paths ok; exit 0 |
| TEST-W2-G | gate | `make check && make test` | W2 Done bar (CI) |

### Phase W3+ — stubs

Do **not** implement until W2 tip recorded. Cut Phase W3 plan before music schema coding.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W2-01 | W1 Done @ `bb5f96d` | W2 start |
| DEP-W2-02 | Existing `assistant_eval` + `verify_assistant_eval` + collision units | W2 tasks |
| DEP-W2-03 | HF model + artifacts for live S3 | TASK-W2-05 |
| DEP-W2-04 | W2 Done | W3 structured schemas |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W2-01 | New paraphrases create collisions | Collision-first review; suite before Done |
| RISK-W2-02 | Live floors regress vs historical 100% | Floors stay 90/92; report measured |
| RISK-W2-03 | Skip re-precompute → hash refuse / stale centroids | TASK-W2-04 mandatory before V1 |
| RISK-W2-04 | Example-only duplicates don’t help embed | Require distinct paraphrases in review |

---

## 5. Out of scope (W2)

- `EXTRACT_ENGINE=hybrid` / spaCy order (W4)
- Structured `music_play` / `make_call` schema (W3)
- Validators / ask-merge (W4–W5)
- Changing MiniLM / classify math
- Requiring HF for default `make test` / `VERIFY_HF=0 verify_all`

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — W0–W2 REQs |
| P2 Every REQ ≥1 TASK | PASS — REQ-W2-01…06 → TASK-W2-01…07 |
| P3 Every TASK has FILE paths | PASS — FILE-W2-01…10 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W2-* |
| P6 No scope beyond Spec | PASS — S3 only |
| P7 Feasibility blockers | PASS — locked defaults (SF1–SF3 / V1–V2) |
| P8 Wave order / deps | PASS — DEP table |
| P9 As-built / README in PR | PASS — TASK-W2-06 |
| P10 Self-contained | PASS — thin list + floors + commands |

**Next:** Implement W3 on `feature/extract-reliability-010` (structured `music_play` / `make_call`); do not start until S3 Met (Done).
