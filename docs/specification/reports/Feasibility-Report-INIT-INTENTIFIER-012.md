# Feasibility report — INIT-INTENTIFIER-012 W2

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-012 |
| Wave | **W2** (`PlaceResolvePort` + Fake + fat local gazetteer/cache; ask-on-ambiguity) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-012.md`](../product/INIT-INTENTIFIER-012.md) |
| ADR | [`docs/specification/adr/ADR-011-india-production-nlu.md`](../adr/ADR-011-india-production-nlu.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 PlaceResolve **Planned** W2 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-012.md`](Implementation-Plan-INIT-INTENTIFIER-012.md) — active_wave **W2** |
| Prior | W1 **Done** @ `a71e6ae` — open-place extract exact **75.0%**; classify intent **33.3%** / cap **46.7%**; tip record `a4714ce` |
| Repo | Intentifier |
| Date | 2026-08-04 |
| Branch | `feature/india-production-nlu-012` |

## Summary

**W2 is buildable** by cloning the ToolPort/LlmPort package pattern into `PlaceResolvePort` + Fake, growing a fat **local** alias/cache (not GeoNames), and proving 0/1/N → leave / canonicalize / ask in units. Optional cloud geocode stays env-gated and not required for Done. **0 Critical.** Must lock: call-site vs Spec W3 “wire into finalize”, Fake 0/1/N + ask message shape, gazetteer absorb vs dual-layer, and fat-table size floor. W2 **cannot** fix W1 classify cascade or empty `kahan hai` extract — those remain W3+.

**Findings:** 13 total (0 Critical, 5 Should fix, 4 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W1 deliver `a71e6ae` / tip `a4714ce` | `git log` |
| PlaceResolve | **Absent** | no `src/intentifier/place_resolve/` |
| ToolPort / LlmPort | Protocol + Fake + factory live | `tools/base.py` L8–14; `llm/`; `build_*` |
| Gazetteer | Tiny **12** alias pairs → 6 canons; honorific strip | `gazetteer_in.py` L12–25, L85 lines |
| Finalize hook | `_finalize_filled` → `normalize_filled_args` | `extract.py` L85–106 |
| Ask copy | Slot names only — no candidates | `response.format_ask_message` L15–17 |
| Ask-merge | Type one follow-up free-text | `ask_merge.py`; Select deferred |
| Open-place gold | Surface-form; extract 75%; 4× `kahan hai` empty | Open-Place-Baseline W1 |
| Classify open-place | Intent 33.3% — nav/location cascade | same report |
| Contracts §7 | PlaceResolve + fat aliases **Planned** W2 | `03-data-contracts.md` L439–440 |
| As-built | PlaceResolve row **Planned** | `implementation-status.md` |
| CI | Unit-only pytest; no live cloud required | `pyproject.toml` testpaths; Spec L13 |
| Plan W2 | Stub only (“port + fat + ask”) | Implementation-Plan L170 |

## Traceability matrix (W2 / S3)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S3 / W2 | `PlaceResolvePort` + Fake | absent; clone Tool/Llm | new `test_place_resolve*` | optional smoke | **gap** |
| S3 / W2 | Fat local gazetteer/cache | tiny `gazetteer_in` only | grow + Fake data | — | **partial** |
| S3 / W2 | Ambiguity → ask | ask exists; no candidate list | Fake N→ask | — | **partial** |
| S3 / W2 | Units + Fake green | — | planned | CI no cloud | **planned** |
| Spec L59 | `PLACE_RESOLVE_PORT` optional cloud | env not in contracts §3/§8a | config | — | **gap** |
| Spec L82–87 | Resolve after extract, before route | not wired | — | — | **gap** |
| Plan L171 | “Wire resolve into finalize” in **W3** | conflicts with Spec target flow / S3 ask | lock call-site | — | **drift** |
| W1 miss `kahan hai` | Empty query | extract frames | — | — | **defer W3** |
| W1 classify cascade | Wrong intent | bank/cues/encoder | — | — | **defer W3–W4** |
| OOS | Full GeoNames / always-on cloud / Indic NER | Spec OOS | — | — | **defer** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Call-site unlocked.** Spec target flow places PlaceResolve after extract before route (L82–87); Plan stubs “wire into finalize” under **W3** (L171). S3 still requires ask-on-ambiguity + Fake green in W2. Need lock: W2 = port+Fake+fat table **(+ thin finalize hook)** vs port-only until W3. | Spec L102, L115–116; Plan L170–171 |
| SF2 | F10 | **Fake 0/1/N policy + ask message shape unlocked.** How N-match reaches `route=ask` (extend `format_ask_message` vs Fake-only unit API) and whether candidates are English text only. | Spec L59, L86–87; `response.py` L15–17 |
| SF3 | F10 | **Fat gazetteer size / source unlocked.** “Grow beyond tiny” with no row floor; risk of either too thin (no ambiguity demos) or GeoNames creep. | Contracts L439–440; Spec L68 |
| SF4 | F10 | **Absorb vs dual-layer.** Keep `gazetteer_in` city aliases then PlaceResolve, or move aliases into PlaceResolve Fake/local backend and leave honorifics in gazetteer. | `extract.py` L95–96; `gazetteer_in.py` |
| SF5 | F5 | **Spec/Plan wave split drift** on wiring — as-built/plan must agree before implement or W2 under-delivers S3 ask path. | Spec W2 vs Plan W3 wire |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F2 | Clone `src/intentifier/place_resolve/` from `tools/` + `llm/` (Protocol, Fake, factory, `__init__`). | `tools/base.py`; `llm/factory.py` |
| V2 | F4 | Units: Fake 0/1/N; config `PLACE_RESOLVE_PORT`; optional thin extract/pipeline hook tests; grow alias units (extend `test_gazetteer_in` or new). | `test_tool_port.py`; `test_llm_port.py`; `test_gazetteer_in.py` |
| V3 | F8 | Done bar = Fake + local table; cloud geocode SKIP when unset; no HF required. | Spec L13; ADR-011 hybrid |
| V4 | F3 | No new live verify required for S3 if units cover Fake; optional open-place extract remeasure report-only after hook (do not raise floors yet). | Spec L66 floors post-W1; Open-Place-Baseline |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F1 | PlaceResolve package absent (expected). | path missing |
| G2 | F11 | Ask UX = text candidates only; no picker TUI / structured `RouteDecision` candidates field. | `format_ask_message`; Select ask deferred |
| G3 | F11 | W1 primary misses (classify + `kahan hai`) **out of W2 leverage**. | Open-Place-Baseline L40–43, L58–68 |
| G4 | F9 | No Cara/HTTP PlaceResolve required; Fake satisfies Done. | Spec Cara optional |

## Impact surface (W2)

| Area | Likely files | Test touch |
|------|--------------|------------|
| New port package | `src/intentifier/place_resolve/{base,fake,factory,__init__}.py` (+ optional cloud stub) | `tests/unit/test_place_resolve*.py` |
| Config / env | `config.py`, `.env.example` | `test_config.py` |
| Fat aliases | grow `gazetteer_in` **or** `data/` / module table behind Fake | gazetteer / resolve units |
| Thin wire (if locked) | `extract.py` `_finalize_filled` and/or `pipeline` / `response.py` ask copy | extract + route units |
| Docs | contracts §7→live + §8a env; as-built; tests/README; Spec S3; plan tip | — |
| **Out of W2** | bank/cues; `kahan hai` frames; encoder; LLM repair; GeoNames dump; new picker TUI | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Expecting W2 to lift open-place classify 33% | Document: W3–W4 only |
| A2 | N-match without ask UX → silent wrong place | Lock ask text candidates; never pick arbitrarily |
| A3 | Fat table → git bloat / collisions | Cap rows; city-qualified canons; no GeoNames |
| A4 | Dual normalize (gazetteer + resolve) double-transforms | Absorb or strict order: surface → alias → resolve |
| A5 | Wiring deferred to W3 leaves S3 “ask” unproven in product path | Prefer thin hook in W2 (SF1 recommended default) |

## Recommended defaults (if PM silent)

| Topic | Default |
|-------|---------|
| Port | `PlaceResolvePort`; env `PLACE_RESOLVE_PORT` default **`fake`**; optional `geocode`/`http` later — not required for Done |
| Fake policy | **0** → leave value/missing unchanged; **1** → canonical string; **N** → do not fill canon; signal ask with English candidate list (city-qualified) |
| Call site | **Thin wire in W2:** after surface fill + existing `normalize_filled_args` (or absorb aliases into local resolve backend); before route score. W3 still owns open-place **frames/bank/cues** |
| Ask UX | Extend ask copy to list candidates in `response_text`; reuse Type one follow-up; **no** picker TUI |
| Fat table | ≥**50** alias/locality rows including ≥1 multi-city ambiguous name (e.g. Gandhi Nagar ×2 cities) for Fake N demos; still ≪ GeoNames |
| Gazetteer | **Absorb** city aliases into PlaceResolve local backend; keep honorific strip in `gazetteer_in` **or** call honorific then resolve — document one order |
| Verify | Units sufficient for S3; optional open-place extract remeasure report-only (no floor raise) |
| Cloud | Stub interface OK; real geocode OOS for Done |

## Recommended spec / plan edits

- Lock W2 = port + Fake + fat table + **thin finalize/ask hook** (silent default); keep W3 = bank/cues/frames (+ any remaining pipeline polish).
- Contracts: add `PLACE_RESOLVE_PORT` to §8a; PlaceResolve API to §8c when implementing.
- Clarify in Spec S3 notes that classify/`kahan hai` extract lifts are **not** W2 success metrics.

## PM questions

### Blocking

1. W2 product wire = **(A)** thin finalize/ask hook now (**recommended**), or **(B)** port+Fake+table only (ask proven in units; pipeline wire waits W3)?
2. On N-match, ask UX = **(A)** English candidate list in `response_text` / ask message (**recommended**), **(B)** structured candidates field on `RouteDecision` (+ TUI later), or **(C)** leave missing only with no candidate text?
3. Fat local table bar = **(A)** ≥50 rows + ≥1 ambiguous multi-city name (**recommended**), **(B)** grow lightly (~20–30), or **(C)** other floor?

### Defer

1. Absorb `gazetteer_in` city aliases into PlaceResolve vs keep dual-layer order?
2. Real cloud geocode adapter in W2 vs stub-only until connected SKU?
3. Open-place extract remeasure report after W2 hook (no floors)?
4. Structured place-picker TUI (post-INIT)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Ports pattern, tiny gazetteer, W1 baseline, ask gaps documented |
| F2 Spec → service map | PASS | Clone path clear; PlaceResolve absent; finalize hook identified |
| F3 Spec → verify map | PASS | S3 unit-primary; optional remeasure (V4) |
| F4 Spec → unit map | FAIL | PlaceResolve units absent (expected); clone targets named (V2) |
| F5 As-built drift | FAIL | Plan W3-wire vs Spec W2/S3 ask (SF1/SF5) |
| F6 Docs drift | PASS | Active INIT-012 W2; contracts Planned aligned |
| F7 Overlap risk | PASS | Fake policy in units; avoid duplicating extract exact floors |
| F8 CI vs live boundary | PASS | Fake/local Done; cloud opt-in (V3) |
| F9 Cross-service touch | PASS | No Cara required (G4) |
| F10 Assumptions | FAIL | Call-site, ask shape, table size, absorb vs dual (SF1–SF4) |
| F11 Effort drivers | PASS | Port clone + table authoring + thin ask hook; W3 owns frames |
| F12 PM questions | PASS | Blocking Q1–Q3 |

## Verdict

| Question | Answer |
|----------|--------|
| Buildable in-repo today? | **Yes** |
| Implement W2? | **Yes** after Blocking Q1–Q3 or silent defaults above |
| Fixes W1 classify / `kahan hai`? | **No** — W3+ |
| Cloud geocode required for Done? | **No** |
