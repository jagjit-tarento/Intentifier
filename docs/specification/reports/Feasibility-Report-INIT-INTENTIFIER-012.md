# Feasibility report — INIT-INTENTIFIER-012 W3

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-012 |
| Wave | **W3** (open-place bank + cues + extract frames; S4) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-012.md`](../product/INIT-INTENTIFIER-012.md) |
| ADR | [`docs/specification/adr/ADR-011-india-production-nlu.md`](../adr/ADR-011-india-production-nlu.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 — bank/cues/frames **Planned** W3 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-012.md`](Implementation-Plan-INIT-INTENTIFIER-012.md) — active_wave **W3** (stub only) |
| Prior | W2 **Done** @ `9532a6f` (tip `cb0050c`) — PlaceResolve Fake + thin finalize/ask; S3 Met |
| Baseline | [Open-Place-Baseline W1](Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md) — extract **75.0%**; classify intent **33.3%** / cap **46.7%** |
| Repo | Intentifier |
| Date | 2026-08-04 |
| Branch | `feature/india-production-nlu-012` |

## Summary

**W3 is buildable** by cloning the INIT-011 W4 pattern: additive `places_search_*` bank paraphrases, high-precision lexical cues for `where is` / `kahan hai` → `places_search_text` (and type-aware `kahan hai` → `places_search_type`), plus Hinglish `X kahan hai` query fill frames — then re-precompute and hold EN/IN regress floors. PlaceResolve finalize is **already live** (W2); Spec W3 “wire resolve” is stale. **0 Critical.** Must lock before Done: ambiguous-gold policy (Gandhi Nagar now clears → ask), P0 utterance list, open-place progress metrics (floors vs report-only), and cue scope so hospital/`how far`/`navigate` do not regress.

**Findings:** 14 total (0 Critical, 6 Should fix, 4 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W2 deliver `9532a6f` / tip `cb0050c` | `git log` |
| PlaceResolve | **live** Fake + ≥50 aliases; N→ask | `src/intentifier/place_resolve/`; `extract._finalize_filled` |
| Cues | distance / navigate / reminder (+ INIT-011 P1); **no** places `where is` / `kahan hai` | `cues.py` L13–88; probe → `None` on open-place where-is |
| Bank | `places_search_text` has McDonald’s/`ke paas`; **no** `where is <locality>` / bare `X kahan hai` | `data/intents.yaml` L106–118 |
| Extract query | `_FIND_NEAR` covers EN `where is` / `where's`; **no** `X kahan hai` | `fillers/text.py` L23–26, L246–248 |
| Open-place gold | 16 extract + 15 classify rows; surface-form | `args_gold_open_place.tsv`; `assistant_eval_open_place.tsv` |
| Ambiguity interaction | `where is Gandhi Nagar?` → fill then PlaceResolve clears `query` + candidates | live probe; W1 gold still expects filled surface |
| As-built | W3 row **Planned** | `implementation-status.md` L62 |
| Contracts | bank/cues/frames **Planned** W3 | `03-data-contracts.md` L441 |
| Plan W3 | Stub one-liner only | Implementation-Plan L164 |
| CI | Unit pytest; HF verify skip-or-pass | Spec L13; `tests/README.md` |
| Unit / verify inventory | ~50 unit modules; 20 verify scripts; open-place extract + classify verifies exist | `tests/unit/`; `tests/verify/` |

## Traceability matrix (W3 / S4)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S4 / W3 | Open-place bank paraphrases | bank lacks locality where-is / bare kahan hai | `test_bank_collisions` / intents | re-precompute + `verify_assistant_eval*` | **gap** |
| S4 / W3 | Lexical cues for open place | no places cues in `_CUE_SPECS` | `test_cues.py` | open-place classify | **gap** |
| S4 / W3 | Extract frames fill place/query | EN where-is works; 4× `kahan hai` empty (W1) | fillers + `test_args_gold_open_place` | `verify_extract_baseline_open_place` | **partial** |
| S4 / W3 | Destination/place fill on P0 | P0 list unlocked; schema uses `query` not `destination` for text search | — | — | **drift** |
| S4 / W3 | Regress EN + INIT-011 IN hold | floors live elsewhere | suites unchanged as regress | `verify_assistant_eval`, `verify_assistant_eval_in`, `verify_extract_baseline_in` | **exists** (must remeasure) |
| Spec L116 | “wire resolve into extract finalize” | already wired W2 | `test_place_resolve_port` | — | **drift** (done) |
| Spec L66 | Open-place floors lock after W1 | still unlocked in plan | — | floors TBD | **gap** |
| W1 miss classify | where-is → nav/location | cue `None`; cosine cascade | cues + bank | open-place classify | **gap** |
| W1 miss extract | `X kahan hai` empty query | no frame | text filler | open-place extract | **gap** |
| Ambiguous gold | surface `query=Gandhi Nagar` | PlaceResolve N clears arg | gold policy | extract remeasure | **drift** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F5 / F10 | **Spec W3 line stale.** Wave text still says “wire resolve into extract finalize”; W2 already Met S3 with thin finalize hook. | Spec L116 vs `extract.py` L98–103; as-built L61 |
| SF2 | F10 | **Ambiguous open-place gold vs PlaceResolve.** W1 gold expects filled `query`/`destination` for Gandhi Nagar; post-W2 resolve clears + `place_candidates`. S4 “fill” cannot mean silent unique for N-match. | Open-Place-Baseline L23; probe `where is Gandhi Nagar?` → miss + candidates; `apply_place_resolve` |
| SF3 | F10 | **P0 open queries unlocked.** S4 says “P0 open queries” without listing utterances or intents. | Spec L103; W1 miss tables L40–43, L58–67 are natural candidates |
| SF4 | F10 | **Open-place success bar unlocked.** Spec defers floor lock to Implementation Plan after W1; plan W3 is stub — no intent%/extract%/wrong-tool targets. | Spec L66–67; Plan L164 |
| SF5 | F2 / F11 | **Cue collision surface.** `where is` must force `places_search_text` for localities without stealing type probes (`Where is the best hospital…`, petrol pump) or distance (`how far`). | Bank L99–103; cue probe hospital where-is → `None` today; distance cue already owns `how far` |
| SF6 | F6 | **Plan W3 not executable.** Need REQ/TASK/FILE/TEST + locked defaults (like W2 plan) before implement. | Implementation-Plan L160–166 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Reuse `verify_extract_baseline_open_place` + `verify_assistant_eval_open_place` for progress; do **not** clobber W1 baseline numbers — write W3 progress section/report or env flag. | `tests/README.md` L108–109, L129–130; W2 remeasure clobber risk |
| V2 | F3 / F8 | Bank change ⇒ `verify_precompute_hf_fixture` + EN `verify_assistant_eval` (≥90%/≥92%) + IN `verify_assistant_eval_in` (≥80%/≥85%); `VERIFY_HF=0` skip-or-pass. | Spec L64–65; INIT-011 W4 pattern |
| V3 | F4 | Units: cues, `X kahan hai` filler, bank collision smoke, open-place extract load/exact on non-ambiguous rows; FakeEmbedder where needed. | Spec L142; `test_cues.py`; `test_arg_fillers.py` |
| V4 | F7 | No unit/verify overlap risk if units assert frame/cue branches and verify asserts suite rates only. | testing-verify policy |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | `places_search_text` query fill for `X kahan hai` absent. | W1 extract misses L40–43; `fillers/text.py` query path |
| G2 | F2 | No places lexical cues. | `cues.py` ends at weather; open-place where-is → `None` |
| G3 | F11 | `navigate_with_stops` / multi-stop miss in classify suite — likely **out of W3** core (where-is/POI). | Open-Place-Baseline L67 |
| G4 | F9 | Contracts §7 W3 row still Planned — flip to live when bank/cues/frames land. | `03-data-contracts.md` L441 |

## Impact surface (W3)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Bank | `data/intents.yaml` — additive `where is` / locality `kahan hai` / POI paraphrases under `places_search_text` (+ type rows if needed) | `test_bank_collisions`; re-precompute |
| Cues | `src/intentifier/cues.py` — places text (+ optional type) patterns; order vs distance/navigate | `test_cues.py` |
| Extract frames | `src/intentifier/args/fillers/text.py` (± place.py) — `X kahan hai` → `query`; guard type/`nazdeek` | `test_arg_fillers.py`; open-place gold units |
| Gold policy | `args_gold_open_place.tsv` — ambiguous → missing + document ask; unique surface/canon lock | `test_args_gold_open_place.py` |
| Artifacts | centroids after bank hash change | `verify_precompute_hf_fixture` |
| Docs | Spec S4 notes; contracts §7 live; as-built W3; tests/README; plan tip; progress report | trackers |
| **Out of W3** | Encoder bake-off (W4); LLM repair (W5); GeoNames; Devanagari; picker TUI; always-on cloud; flipping `EXTRACT_ENGINE` | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Cue too broad steals hospital/petrol type intents | Pattern: `where is` + locality-like span **or** exclude known place_type lexicon / require no “nearest/best … hospital” |
| A2 | `kahan hai` alone steals navigate (`X le chalo` already cued) | Prefer trailing `\bkahan\s+hai\b` → places_search_text; type words → places_search_type |
| A3 | Treating Gandhi Nagar as “fill success” undoes W2 ask-on-ambiguity | Gold + S4 metrics: N-match = ask path success, not exact filled surface |
| A4 | Bank paraphrase collision drops EN floors | Collision-first review (INIT-008/011); remeasure before Done |
| A5 | Overwriting W1 baseline report loses historical 75%/33.3% | Separate W3 progress artifact or section; leave W1 file stable |
| A6 | Spec “destination/place fill” wording vs `query` slot | Document S4 fills `query` (text) / `place_type` (type) / nav `destination` only when intent is nav |

## Recommended spec / plan edits

- Spec W3 wave: remove “wire resolve into extract finalize” (Done W2); state bank + cues + `kahan hai`/where-is frames; PlaceResolve assumed live.
- Spec S4 notes: clarify P0 list (from W1 misses); state ambiguous → ask is success; slot names (`query` vs destination).
- Implementation Plan: expand W3 executable REQ/TASK/FILE/TEST + silent defaults; lock open-place progress metrics (floors or report-only lift targets).
- Contracts: keep Planned until code lands; note gold policy for ambiguity.
- Do **not** edit INIT-011 Dual-Acceptance / IN baseline reports.

## Recommended silent defaults (if PM defers)

| Topic | Default |
|-------|---------|
| Call-site | PlaceResolve stays as W2 (no re-wire) |
| P0 utterances | W1 extract `kahan hai` foursome + W1 classify where-is/`kahan hai`/`find … near me` places_search_text rows; type: `nazdeek hospital kahan hai` + petrol/hospital where-type; **exclude** `navigate_with_stops` |
| Ambiguous gold | Expect missing required + non-empty `place_candidates` (ask), not filled surface |
| Unique localities | Keep surface or EN-aligned identity (no forced title-case of ASR-only spans) |
| Cues | High-precision `where(?:'s|\s+is)\s+` → `places_search_text` when not place_type lexicon; `\bkahan\s+hai\b` → text unless type token present → type |
| Floors W3 | Report-only open-place lift vs W1 + hard hold EN/IN floors; numeric open-place floors still W5 unless PM locks earlier |
| Verify | Progress report `Open-Place-Progress-INIT-INTENTIFIER-012-W3.md` (or env); do not clobber W1 baseline |

## PM questions

### Blocking

1. **Ambiguous gold / S4 “fill”:** For Gandhi Nagar-class N-match, is W3 success **(A)** ask + candidates (recommended; honors W2), **(B)** keep surface fill and skip PlaceResolve on `query`, or **(C)** pick a city-biased canon silently?
2. **P0 list:** Confirm P0 = W1 miss-driven places_search_text/type set above, with `navigate_with_stops` **out** of W3?
3. **Open-place bar:** W3 Done = **(A)** report-only lift vs W1 + EN/IN floors hold (recommended), or **(B)** lock numeric open-place intent/extract floors now (what %)?

### Defer

1. Absorb city-bias / GPS into PlaceResolve N-rank (Spec target flow L86) — keep flat candidate list until later?
2. Select/TUI place-picker UX beyond English ask string — stay Type ask-merge only?
3. Expand open-place fixtures beyond W1 n=16/15 this wave, or only frames/cues against existing suites?
4. `places_search_type` cue/frame depth beyond `nazdeek … kahan hai` / hospital-petrol where-type — minimal vs broader type lexicon?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Tip W2; PlaceResolve live; cues/bank/frames gaps documented |
| F2 Spec → service map | FAIL | Bank/cues/`kahan hai` frames gap; resolve wire claim drift |
| F3 Spec → verify map | PASS | Open-place + EN/IN verifies exist; progress artifact caution |
| F4 Spec → unit map | PASS | Extend cues/fillers/bank units; pattern known |
| F5 As-built drift | FAIL | Spec W3 text vs as-built W2 Done (resolve); W3 Planned OK |
| F6 Docs drift | FAIL | Plan W3 stub; Spec L116 stale |
| F7 Overlap risk | PASS | Unit frames vs verify suite rates |
| F8 CI vs live boundary | PASS | HF skip-or-pass; core unit gate |
| F9 Cross-service / contracts | PASS | Contracts Planned W3; Cara optional |
| F10 Assumptions | FAIL | P0, floors, ambiguous fill unlocked |
| F11 Effort drivers | PASS | Cue precision, bank collisions, gold policy, re-precompute |
| F12 PM questions | PASS | 3 Blocking + 4 Defer |

**Merge / implement recommendation:** Proceed to **Implementation Plan W3 expansion** after Blocking Q1–Q3 (or apply silent defaults above). Do not start coding on ambiguous-gold or cue scope until locked. Spec line L116 should be edited in the same PR that accepts the plan.
