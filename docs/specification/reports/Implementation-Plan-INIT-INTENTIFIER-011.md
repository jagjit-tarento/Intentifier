---
goal: INIT-INTENTIFIER-011 — W4 bank Hinglish paraphrases + P0 cues
initiative: INIT-INTENTIFIER-011
status: Active
date_created: 2026-08-03
updated: 2026-08-03
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-011.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-011.md
adr: docs/specification/adr/ADR-010-indian-vernacular.md
---

# Implementation plan — INIT-INTENTIFIER-011

**Branch:** `feature/indian-vernacular-011`  
**Active slice:** **W5** — `assistant_eval_in` + dual acceptance (S6); expand at `/pre-implement`.  
**W0 tip:** `1eb3b0b`  
**W1 tip:** `59e9998`  
**W2 tip:** `8b3e4d1`  
**W3 tip:** `6ea35a1`  
**W4 tip:** `c4a0944`

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-010 @ `1eb3b0b` |
| W1 | **Done** | IN gold + baseline; S2 Met @ `59e9998` |
| W2 | **Done** | Gazetteer + filler frames; S3 Met @ `8b3e4d1` |
| W3 | **Done** | Strong-rule Hinglish; S4 Met @ `6ea35a1` — strong-rule 100%/100% |
| W4 | **Done** | Bank + P0 cues; S5 Met @ `c4a0944` — EN eval 96.5% / 98.2% |
| W5 | **Stub** | Expand at `/pre-implement` |

---

## W4 locked decisions (feasibility SF1–SF5 / Blocking Q1–Q4 — applied)

PM Blocking Q1–Q4 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/indian-vernacular-011` |
| Scope | **Bank paraphrases + P0 cues + re-precompute + EN eval remeasure** — no `assistant_eval_in` (W5); no primary `rules_*` / filler / gazetteer edits |
| P0 leaves | `navigate_direct`, `distance`, `set_reminder` — add ≥**3** Latin-Hinglish paraphrases **each** |
| P1 leaves | `traffic`, `transit_directions`, `places_search_text`, `places_search_type`, `music_play`, `make_call`, `current_weather`, `rain_forecast` — add ≥**2** Hinglish paraphrases **each** |
| Bank policy | **Additive only** — do not delete or rewrite EN examples |
| Cues | **P0 only**; high-precision anchors covering W3 gold frames: `le chalo` / `chalo`+dest-ish, `kitna door`, `yaad dilana`/`dilaana`; **not** bare `ko` / `mein` / music verbs |
| Cue negatives | Must remain uncued: `Call Priya`, music play probes, places-search probes (extend `test_cues`) |
| Precompute | Re-run `poetry run python scripts/precompute_intent_embeddings.py` (HF) before claiming S5 Met; artifacts stay gitignored |
| EN Done bar | `verify_assistant_eval` intent ≥**90%** / capability ≥**92%** when `VERIFY_HF≠0`; no floor raise |
| CI | `make check && make test` green without spaCy/HF; HF verifies skip-or-pass when `VERIFY_HF=0` |
| Extract hygiene | Optional: `verify_extract_baseline_in` still PASS (non-gating for S5) |
| EN eval fixture | Do **not** add Hinglish rows to `assistant_eval.tsv` in W4 (dual suite → W5) |
| Out of W4 | `assistant_eval_in`, IN classify floors, kinship, Devanagari, soft re-rank, embedder swap, default hybrid flip |

### W4 procedure (normative)

```text
[bank]   Add Latin-Hinglish paraphrases to locked P0 (≥3) and P1 (≥2) leaves in intents.yaml.
[cues]   Extend cues.py with P0 Hinglish high-precision patterns; keep EN cues.
[unit]   test_cues hit/miss; test_bank_collisions still green; FakeEmbedder if needed.
[pre]    Re-precompute centroids (HF) via scripts/precompute_intent_embeddings.py.
[eval]   VERIFY_HF=1 verify_assistant_eval — floors hold ≥90%/≥92%.
[docs]   Spec S5 Met; as-built; tests/README; plan tip; AGENTS/profile.
[gate]   make check && make test
```

**Suggested paraphrase seeds (non-normative — author freely within locks):**

| Intent | Example seeds |
|--------|----------------|
| navigate_direct | `le chalo Indiranagar`, `chalo Cubbon Park`, `mujhe airport le chalo` |
| distance | `mysore se bangalore kitna door`, `bangalore se chennai kitna door hai` |
| set_reminder | `kal subah yaad dilana call mom`, `aaj shaam ko yaad dilana buy milk` |
| make_call | `Neha ko call karo`, `papa ko phone lagao` |
| music_play | `gaana chalao Tum Hi Ho`, `spotify pe Believer chalao` |
| traffic / weather / places / transit | short romanized frames aligned with existing EN sense |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W3 | S1–S4 | Prior waves | Done @ tips through `6ea35a1` |
| REQ-W4-01 | S5 | Additive Hinglish paraphrases on locked P0 leaves (≥3 each) | SF2 |
| REQ-W4-02 | S5 | Additive Hinglish paraphrases on locked P1 leaves (≥2 each) | SF1 |
| REQ-W4-03 | S5 | P0 Hinglish high-precision cues; EN cues retained | SF3 |
| REQ-W4-04 | S5 | Re-precompute centroids after bank change | SF5; V2 |
| REQ-W4-05 | S5 | EN `assistant_eval` floors hold ≥90%/≥92% | V1 |
| REQ-W4-06 | S5 | Cue + collision units green without HF | V3–V4 |
| REQ-W4-07 | Traceability | Spec S5 Met; as-built; tests/README; plan tip | F5/F6 |

---

## 2. Implementation phases

### Phase W0–W3 — **Done**

| Wave | Tip | Note |
|------|-----|------|
| W0 | `@1eb3b0b` | Spec + ADR-010 |
| W1 | `@59e9998` | IN gold + baseline |
| W2 | `@8b3e4d1` | gazetteer + fillers |
| W3 | `@6ea35a1` (tip record `5ad9aa3`) | strong-rule Hinglish; S4 Met |

### Phase W4 — Bank + cues + EN eval — **Done** (S5 Met)

**GOAL-W4:** Met S5 — Latin-Hinglish paraphrases on P0/P1; P0 Hinglish cues; re-precompute; EN assistant_eval floors hold; units green; **no** `assistant_eval_in`.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Add ≥3 Hinglish paraphrases each to P0 intents in `data/intents.yaml` (additive) | Counts Met; bank loads; no duplicate-example loader fail | `feature/indian-vernacular-011` |
| TASK-W4-02 | Add ≥2 Hinglish paraphrases each to locked P1 intents (additive) | Counts Met; bank loads | same |
| TASK-W4-03 | Extend `cues.py` with P0 Hinglish high-precision patterns; keep EN patterns; avoid greedy bare tokens | `test_cues` Hinglish hits + negatives green | same |
| TASK-W4-04 | Extend `tests/unit/test_cues.py` (and collision units if a paraphrase collides) | Focused pytest green | same |
| TASK-W4-05 | Re-precompute: `poetry run python scripts/precompute_intent_embeddings.py` | Script exit 0; artifacts refreshed locally | same |
| TASK-W4-06 | Remeasure EN eval: `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` | intent ≥90%; capability ≥92% | same |
| TASK-W4-07 | Docs: Spec S5 Met + revision; as-built W4; tests/README; AGENTS + `00-service-profile`; plan tip | Trackers say W4 Done / S5 Met | same |
| TASK-W4-08 | Gate | `make check && make test` exit 0 | same |

**S5 Done checklist**

- [x] P0 ≥3 / P1 ≥2 additive Hinglish paraphrases on locked leaves
- [x] P0 Hinglish cues + negatives; EN cues retained
- [x] Local HF re-precompute succeeded
- [x] `verify_assistant_eval` floors hold (≥90% / ≥92%) when HF on — measured 96.5% / 98.2%
- [x] Cue/collision units + `make check && make test` green
- [x] Spec S5 Met; as-built; tests/README; plan tip
- [x] **No** `assistant_eval_in` / IN classify floor lock / primary extract edits

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `data/intents.yaml` | edit — additive Hinglish examples |
| FILE-W4-02 | `src/intentifier/cues.py` | edit — P0 Hinglish cues |
| FILE-W4-03 | `tests/unit/test_cues.py` | edit — Hinglish hit/miss |
| FILE-W4-04 | `tests/unit/test_bank_collisions.py` | edit if collision introduced |
| FILE-W4-05 | `tests/unit/test_classify.py` | edit optional — cue override Hinglish case |
| FILE-W4-06 | `artifacts/` (local only) | regenerate via precompute — **not** committed |
| FILE-W4-07 | `docs/specification/product/INIT-INTENTIFIER-011.md` | edit — S5 Met |
| FILE-W4-08 | `docs/specification/as-built/implementation-status.md` | edit — W4 Done |
| FILE-W4-09 | `tests/README.md` | edit — W4 feature map |
| FILE-W4-10 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-011.md` | edit — tip after commit |
| FILE-W4-11 | `AGENTS.md` / `00-service-profile.md` | edit — W0–W4 Done status |
| FILE-W4-12 | Optional hygiene note in contracts §3 / profile | edit only if documenting paraphrase policy |

**Do not touch in W4:** `assistant_eval_in.tsv` (create = W5), `rules_*` / `fillers/*` / `gazetteer_in.py` as primary, EN `assistant_eval.tsv` Hinglish expansion, default `EXTRACT_ENGINE`, soft re-rank.

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U1 | unit | `poetry run pytest tests/unit/test_cues.py tests/unit/test_bank_collisions.py -q` | cues + collisions |
| TEST-W4-U2 | unit | `poetry run pytest tests/unit/test_intents.py tests/unit/test_classify.py -q` | bank load + cue sticky |
| TEST-W4-U3 | unit | `make test` | full regress without spaCy/HF |
| TEST-W4-V1 | live | `poetry run python scripts/precompute_intent_embeddings.py` | centroids refreshed |
| TEST-W4-V2 | live | `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` | EN floors hold |
| TEST-W4-V3 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | aggregator exit 0 |
| TEST-W4-V4 | live (optional) | `poetry run python -m tests.verify.verify_extract_baseline_in` | extract still PASS |
| TEST-W4-G | gate | `make check && make test` | W4 Done bar |

### Phase W5 — **Stub**

| Wave | Goal (spec) | Expand when |
|------|-------------|-------------|
| W5 | `assistant_eval_in` + dual acceptance; IN floors; INIT Done (S6) | After W4 tip |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W4-01 | W3 tip `6ea35a1` | W4 start |
| DEP-W4-02 | TASK-W4-01…02 bank | TASK-W4-05 precompute |
| DEP-W4-03 | TASK-W4-03 cues | TASK-W4-04 units |
| DEP-W4-04 | TASK-W4-05 precompute | TASK-W4-06 EN eval |
| DEP-W4-05 | TASK-W4-01…06 | TASK-W4-07 docs |
| DEP-W4-06 | TASK-W4-01…07 | TASK-W4-08 gate |
| DEP-W4-07 | W4 tip | W5 `/pre-implement` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W4-01 | Greedy cues steal call/music/places | Anchored P0 only; negative cue units (SF3) |
| RISK-W4-02 | Paraphrases depress EN floors | Additive careful authoring; V2 remeasure gate; collision review |
| RISK-W4-03 | Claiming Done without HF recompute | SF5 lock — V1+V2 required when HF available |
| RISK-W4-04 | Scope creep into `assistant_eval_in` | SF4 — W5 only |
| RISK-W4-05 | Duplicate examples in bank | Loader warn/dedupe; prefer unique strings |

---

## 5. Out of scope (W4)

- `assistant_eval_in` / IN classify floors / INIT Done close (W5)
- Primary extract / strong-rule / gazetteer work (W2–W3 Done)
- Expanding EN `assistant_eval.tsv` with Hinglish (use dual suite in W5)
- Kinship normalize; Devanagari; Indic NER; multilingual embedder
- Soft ML re-rank / always-on LLM classify
- Default `EXTRACT_ENGINE` flip

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W4-01…07 (+ prior Done) |
| P2 Every REQ ≥1 TASK | PASS — TASK-W4-01…08 |
| P3 Every TASK has FILE paths | PASS — FILE-W4-01…12 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W4-* |
| P6 No scope beyond Spec | PASS — S5 only; assistant_eval_in OOS |
| P7 Feasibility blockers | PASS — Q1–Q4 locked to recommended defaults (A/A/A/A) |
| P8 Wave order / deps | PASS — DEP-W4-* |
| P9 As-built / README in PR | PASS — TASK-W4-07 |
| P10 Self-contained | PASS — locks + procedure + commands |

---

## Fresh-agent W4 start

1. Read Spec S5 + W4 locks + Feasibility SF1–SF5.  
2. Add additive Hinglish paraphrases (P0 ≥3, P1 ≥2) to locked leaves.  
3. Add P0 Hinglish cues with negatives; keep EN cues.  
4. Units green; HF re-precompute; `verify_assistant_eval` floors hold.  
5. Docs S5 Met; `make check && make test`; record tip SHA.
