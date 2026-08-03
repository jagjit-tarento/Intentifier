# Feasibility report — INIT-INTENTIFIER-011 W4

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-011 |
| Wave | **W4** (P0/P1 bank paraphrases + Hinglish cues + re-precompute; EN `assistant_eval` floors hold) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-011.md`](../product/INIT-INTENTIFIER-011.md) |
| ADR | [`docs/specification/adr/ADR-010-indian-vernacular.md`](../adr/ADR-010-indian-vernacular.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §3 bank examples; §5f assistant eval |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-011.md`](Implementation-Plan-INIT-INTENTIFIER-011.md) — active_wave W4; Phase W4 still **stub** |
| Prior | W3 **Done** @ `6ea35a1` (tip record `5ad9aa3`); IN strong-rule exact **100%/100%**; overall **95.5%/92.9%** |
| Repo | Intentifier |
| Date | 2026-08-03 |
| Branch | `feature/indian-vernacular-011` |

## Summary

**W4 is buildable** on the existing classify stack: extend `data/intents.yaml` with Latin-Hinglish paraphrases on P0/P1 leaves, extend `src/intentifier/cues.py` with high-precision **P0** Hinglish gates (today all sampled IN utterances cue to `None`), re-run `scripts/precompute_intent_embeddings.py`, and remeasure EN `verify_assistant_eval` floors (≥90% / ≥92%). **0 Critical** for coding after locking the P1 leaf id set, paraphrase budget, and cue precision bar. **Do not** build `assistant_eval_in` (W5). Recommend proceed with documented defaults if PM silent.

**Findings:** 12 total (0 Critical, 5 Should fix, 4 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W3 deliver `6ea35a1` | `git log` |
| Extract IN | strong-rule 100%/100%; overall 95.5%/92.9% | `Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md` |
| Bank Hinglish | **~0** real romanized paraphrases (strict token scan) | `data/intents.yaml`; scan 2026-08-03 |
| P0 example counts | navigate_direct 13; distance 12; set_reminder 7 | bank |
| P1-ish leaves | `traffic`, `transit_directions`, `places_search_text/type`, `music_play`, `make_call`, `current_weather`, `rain_forecast`, … | Spec L67 vs bank ids |
| Cues | EN-only P0 patterns; IN probes → `None` | `src/intentifier/cues.py`; probe script |
| Cue units | EN only | `tests/unit/test_cues.py` |
| Classify wiring | `match_intent_cue` sticky override live | `classify.py` L167–180 |
| Precompute | `scripts/precompute_intent_embeddings.py`; `artifacts/` gitignored | script; `.gitignore` |
| EN eval | `tests/fixtures/assistant_eval.tsv`; floors 90%/92% | `verify_assistant_eval.py` |
| IN eval suite | **Absent** (`assistant_eval_in` Planned W5) | contracts §7; no fixture |
| As-built | INIT-011 In progress; W4 Planned | `implementation-status.md` |
| Plan | active_wave **W4**; W4–W5 stub | Implementation-Plan L16–28 |
| CI | Local make gate; HF verify skip-or-pass | `tests/README.md` |

## Traceability matrix (W4 / S5)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S5 / W4 | P0/P1 bank paraphrases | EN-only examples | collision / FakeEmbedder | precompute + assistant_eval | **gap** |
| S5 / W4 | Hinglish cues (P0 high-precision) | EN `_CUE_SPECS` only | extend `test_cues` | — | **gap** |
| S5 / W4 | Re-precompute | script exists; artifacts local | — | `verify_precompute_hf_fixture` | **partial** (mech exists; bank stale) |
| S5 / W4 | EN `assistant_eval` floors hold | floors locked 90%/92% | suite load units | `verify_assistant_eval` | **exists** (regress) |
| Spec L80–81 | cue then embed/classify with Hinglish bank | cue miss on IN; bank no Hinglish | — | — | **gap** |
| Spec L114 vs L115 | W4 bank+cues; W5 `assistant_eval_in` | no `assistant_eval_in.tsv` | — | — | **exists** (wave split clear) |
| ADR-010 L26 | paraphrases + P0 cues; no soft re-rank | cues are regex gates | — | — | **partial** |
| S6 | Dual IN classify suite | OOS W4 | — | — | **defer** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **P1 leaf id set unlocked.** Spec L67: “traffic/transit, places search, `music_play`, `make_call`, current/rain weather” — bank has `traffic`, `transit_directions`, `places_search_text`, `places_search_type`, `current_weather`, `rain_forecast` (plus `future_weather` / `on_route_places`). Need locked id list for paraphrase authoring. | Spec L67; `data/intents.yaml` |
| SF2 | F10 | **Paraphrase budget unlocked.** No W4 minimum count per leaf (INIT-010 used ≥3 for thin lists). Need N paraphrases/leaf and whether to **add** vs rewrite EN examples. | Spec S5; contracts §3 ≥1 example only |
| SF3 | F10 | **Cue precision vs greed.** Spec limits cues to **P0 high-precision**. Bare `chalo` / `ko` would false-cue (`Call Priya`, music). Lock anchored patterns mirroring W3 extract gold (`le chalo`, `kitna door`, `yaad dilana`) + negative units. | Spec L43, L80; `cues.py`; `test_cues.py` `test_no_cue_for_unrelated` |
| SF4 | F7 | **W4 must not absorb W5.** `assistant_eval_in`, IN classify floors, INIT Done hygiene reports stay W5. S5 Done = bank+cues+precompute+EN floors hold. | Spec L101–102, L114–115 |
| SF5 | F10 | **HF re-precompute Done dependency.** Artifacts are gitignored; live MiniLM precompute needs HF env. Clarify: local recompute required for tip Done vs CI skip-or-pass only + document “operator re-precompute”. | `.gitignore` `artifacts/`; `verify_precompute_hf_fixture`; Spec L101 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Remeasure `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` after bank+precompute; floors intent ≥90% / cap ≥92%. | Spec L65; `verify_assistant_eval.py` |
| V2 | F3 | Run `scripts/precompute_intent_embeddings.py` (or documented make target) after bank edit; `verify_precompute_hf_fixture` when HF on. | `scripts/precompute_intent_embeddings.py` |
| V3 | F4 | Extend `test_cues.py` for Hinglish P0 hits + negatives; keep FakeEmbedder classify units for collision-sensitive paraphrases; do not put full EN suite exact in unit. | `test_cues.py`; `test_bank_collisions.py` |
| V4 | F8 | Core `make test` must stay green **without** spaCy/HF. HF verifies remain skip-or-pass. | Spec L13; `tests/README.md` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Impact surface: `data/intents.yaml`, `cues.py`, cue/collision units, optional hygiene note in as-built/README; no `rules_*` / gazetteer required. | Spec W4 vs W2–W3 deliverables |
| G2 | F11 | Effort drivers: authoring P0+P1 paraphrases without collisions; cue regex precision; HF remeasure; Implementation-Plan W4 expand. | stub plan L28 |
| G3 | F6 | Plan/README still W3-centric for extract verify; W4 docs update at deliver. | Implementation-Plan; `tests/README.md` L103 |

## Impact surface (W4)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Bank | `data/intents.yaml` — add Latin-Hinglish examples on locked P0/P1 ids | collision units; load counts |
| Cues | `src/intentifier/cues.py` — P0 Hinglish high-precision patterns | `test_cues.py` |
| Classify | unchanged math (cue hook already live) | optional FakeEmbedder cases |
| Precompute | operator: `scripts/precompute_intent_embeddings.py` | `verify_precompute_hf_fixture` |
| EN eval | remeasure only (fixture may stay) | `verify_assistant_eval` |
| Docs | Spec S5 Met; as-built; tests/README; plan tip; AGENTS/profile | — |
| **Not W4** | `assistant_eval_in`, IN extract floor lock, `rules_*` / fillers as primary, Devanagari, embedder swap | W5 / prior |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Greedy cues steal call/music/weather probes | Anchored P0 patterns; negative cue units (SF3) |
| R2 | Hinglish paraphrases collide EN centroids → floor drop | Collision review; FakeEmbedder cases; V1 remeasure gate |
| R3 | Declaring W4 Done without HF remeasure | SF5 + V1 — floors must be measured when HF available |
| R4 | Scope creep into `assistant_eval_in` | SF4 — W5 only |
| A1 | Cue escape hatch already sticky-confident in classify | `classify.py` L167–180 |
| A2 | Extract path already W3 Met; W4 is classify hygiene | Progress W3 report |

## Recommended defaults (if PM silent) — for Implementation Plan W4

| Topic | Default lock |
|-------|--------------|
| Branch | `feature/indian-vernacular-011` |
| P0 leaves | `navigate_direct`, `distance`, `set_reminder` — ≥3 Latin-Hinglish paraphrases **each** (additive) |
| P1 leaves | `traffic`, `transit_directions`, `places_search_text`, `places_search_type`, `music_play`, `make_call`, `current_weather`, `rain_forecast` — ≥2 Hinglish paraphrases **each** (additive) |
| Cues | **P0 only**; gold-covering anchors: `le chalo` / `chalo`+place-ish, `kitna door`, `yaad dilana`/`dilaana`; negatives: `Call Priya`, music play, places search |
| Bank policy | **Add** paraphrases; do not delete EN examples |
| Precompute | Re-run local HF precompute before claiming S5 Met; CI remains skip-or-pass when `VERIFY_HF=0` |
| EN Done bar | `verify_assistant_eval` intent ≥90% / capability ≥92% (hold; no floor raise) |
| Extract | No new extract Done bar; optional smoke that IN extract verify still PASS |
| Units | Hinglish cue hit/miss; keep collision suite green |
| Out of W4 | `assistant_eval_in`, IN classify floors, kinship, Devanagari, default engine flip, soft re-rank |

## Recommended spec / plan edits

- Expand Implementation-Plan **Phase W4** with REQ/TASK/FILE after locks applied.
- Spec revision at deliver: S5 Met + note EN eval remeasure (no Spec edit required to start).
- Optionally name P1 leaf ids in Spec (Defer Q).

## PM questions

### Blocking

1. **P1 leaf set:** (A) recommended eight ids above (**recommended**), (B) narrower (drop transit/places_type), (C) wider (add `future_weather` / `on_route_places` / `places_nearby` if present)?
2. **Paraphrase budget:** (A) P0 ≥3 / P1 ≥2 additive (**recommended**), (B) P0/P1 both ≥3, (C) author until EN floors hold with no minimum?
3. **Cue scope:** (A) P0 high-precision only per Spec (**recommended**), (B) also P1 cues (`ko call`, `gaana chalao`, weather `mein`)?
4. **Precompute Done bar:** (A) require local HF recompute + `verify_assistant_eval` PASS when HF on (**recommended**), (B) bank+cues+units only with documented “operator must recompute”?

### Defer

1. Whether Spec should hard-name P1 leaf ids now vs plan-only lock.
2. Whether to expand EN `assistant_eval.tsv` with a few Hinglish rows in W4 vs wait for `assistant_eval_in` (W5) — recommend **wait for W5** (dual suite).
3. Optional IN extract verify re-run as non-gating hygiene in W4.
4. Cue spelling variants (`yaad dilao`, `kitni door`) beyond gold-covering set.

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W3 extract Met; bank/cues EN-only |
| F2 Spec → service map | PASS | G1 — intents.yaml + cues.py + precompute |
| F3 Spec → verify map | PASS | V1–V2 — assistant_eval + precompute |
| F4 Spec → unit map | PASS | V3 — cue + collision units |
| F5 As-built drift | PASS | Correctly Planned for W4 |
| F6 Docs drift | PASS | G3 — update at deliver |
| F7 Overlap / wave split | FAIL | SF4 — document W4 vs W5 |
| F8 CI vs live | PASS | V4 — HF skip-or-pass; no spaCy require |
| F9 Cross-service | SKIPPED | No Cara/HTTP required for bank/cues |
| F10 Assumptions | FAIL | SF1–SF3, SF5 locks needed |
| F11 Effort drivers | PASS | G2 |
| F12 PM questions | PASS | Blocking Q1–Q4 |

| Start W4 implement? | **Yes** — after Implementation-Plan W4 locks Blocking Q1–Q4 (recommended defaults above if PM silent) |
| Touch `rules_*` / gazetteer as primary? | **No** |
| Build `assistant_eval_in` in W4? | **No** (W5) |
