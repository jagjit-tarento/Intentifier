---
goal: INIT-INTENTIFIER-012 — W2 PlaceResolve port + fat local gazetteer + ask-on-ambiguity
initiative: INIT-INTENTIFIER-012
status: Active
date_created: 2026-08-04
updated: 2026-08-04
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-012.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-012.md
adr: docs/specification/adr/ADR-011-india-production-nlu.md
---

# Implementation plan — INIT-INTENTIFIER-012

**Branch:** `feature/india-production-nlu-012`  
**Active slice:** **W3** — open-place bank/cues/frames (after W2 PlaceResolve).  
**W0 tip:** `7b687c0`  
**W1 tip:** `a71e6ae`  
**W2 tip:** (deliver commit — PlaceResolve; S3 Met)

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-011 @ `7b687c0` |
| W1 | **Done** | Open-place baseline @ `a71e6ae` — extract 75.0%; classify 33.3%/46.7% |
| W2 | **Done** | PlaceResolve + fat table + thin ask hook; S3 Met |
| W3 | **Planned** | Open-place bank/cues/frames |
| W4 | **Planned** | Multilingual encoder bake-off |
| W5 | **Planned** | LLM structured repair + acceptance close |

---

## W2 locked decisions (feasibility SF1–SF5 / Blocking Q1–Q3 — silent defaults applied)

PM Blocking Q1–Q3 unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend). Defer Q1–Q2 also locked as recommended:

| Topic | Lock |
|-------|------|
| Branch | `feature/india-production-nlu-012` |
| Scope | Port + Fake + fat local alias table + **thin finalize/ask hook**; **no** bank/cues/`kahan hai` frames; **no** encoder/LLM repair; **no** picker TUI; **no** GeoNames |
| Port | `PlaceResolvePort` Protocol; package `src/intentifier/place_resolve/`; clone ToolPort shape |
| Env | `PLACE_RESOLVE_PORT` default **`fake`**; `ALLOWED_PLACE_RESOLVE_PORTS = {"fake"}` this wave (cloud adapter **not** in W2 Done) |
| Fake 0/1/N | **0** → leave filled value / missing unchanged; **1** → replace with **canonical** string; **N** → do **not** pick; attach English city-qualified candidate list for ask |
| Call site | **Thin wire in W2** after surface extract fill: honorific strip (`gazetteer_in`) → PlaceResolve on place-like args → constraints; before route score |
| City aliases | **Absorb** INIT-011 tiny city aliases into PlaceResolve local table; `gazetteer_in.normalize_place_alias` becomes thin delegate **or** honorific-only + resolve owns aliases — **one order documented**; EN `args_gold` city canons must still green |
| Ask UX | English candidate list in ask / `response_text` (extend `format_ask_message` or sibling helper); reuse Type one follow-up; **no** structured `RouteDecision` candidates field; **no** picker TUI |
| Fat table | ≥**50** alias→canonical rows; include ≥**1** ambiguous multi-city name (e.g. Gandhi Nagar × ≥2 cities) for Fake N unit; cap documented; not GeoNames |
| Place-like args | Same set as gazetteer today: `destination`, `origin`, `location`, `place`, `near`, `query` (whole-value match only for query) |
| Success metrics | S3 = Fake + units + thin hook + docs; **not** open-place classify 33% lift; **not** `kahan hai` extract fill |
| Remeasure | **Optional** report-only open-place extract remeasure (no floor raise); skip if schedule tight |
| Regress | EN `args_gold` / IN gold / assistant_eval* floors hold; INIT-011 reports untouched |
| CI | `make check && make test` without spaCy/HF/cloud |
| Out of W2 | Bank/cues; open-place frames; encoder; LLM repair; real geocode; ASR twin; acceptance floors; Select ask-merge |

### W2 procedure (normative)

```text
[port]    Create place_resolve Protocol + Fake + factory; Settings PLACE_RESOLVE_PORT=fake.
[data]    Author ≥50 alias rows incl. multi-city ambiguity; absorb city canons.
[wire]    Thin hook: honorific → resolve place-like args in finalize path; N → ask candidates.
[ask]     English candidate list in ask message / response_text; no picker.
[unit]    Fake 0/1/N; config; EN gold still exact; ambiguity ask copy; no MiniLM floors.
[docs]    Spec S3 Met; contracts §7/§8 live; as-built; tests/README; plan tip.
[gate]    make check && make test
[opt]     Optional open-place extract remeasure report-only (no floor).
```

**Fake N demo (minimum):** resolve `"Gandhi Nagar"` (or locked ambiguous key) → ≥2 candidates with distinct city qualifiers → ask text lists them; does not canonicalize.

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0/W1 | S1–S2 | Spec + open-place baseline | Done |
| REQ-W2-01 | S3 | `PlaceResolvePort` + Fake + `build_place_resolve_port` | V1 |
| REQ-W2-02 | S3 / L59 | `PLACE_RESOLVE_PORT` in Settings / `.env.example` / contracts §8a | SF2; V1 |
| REQ-W2-03 | S3 | Fat local alias table ≥50 + ≥1 multi-city ambiguity | SF3; Q3→A |
| REQ-W2-04 | S3 / L82–87 | Thin finalize hook: honorific → resolve → constraints | SF1; Q1→A |
| REQ-W2-05 | S3 / L86–87 | N-match → English ask candidates (no silent pick) | SF2; Q2→A |
| REQ-W2-06 | Testing | Units green; EN/IN regress hold; no cloud required | V2–V3 |
| REQ-W2-07 | Traceability | Spec S3 Met; contracts live; as-built; tests/README; plan tip | F6 |

---

## 2. Implementation phases

### Phase W0–W1 — **Done**

| Wave | Tip |
|------|-----|
| W0 | `7b687c0` |
| W1 | `a71e6ae` (tip record `a4714ce`) — Open-Place-Baseline |

### Phase W2 — PlaceResolve + fat gazetteer + ask — **Done**

**GOAL-W2:** Met S3 — PlaceResolvePort + Fake; fat local table; thin finalize/ask hook; ambiguity → English ask candidates; units green; EN/IN regress hold; gate green. Does **not** claim open-place classify or `kahan hai` extract floors.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Add `src/intentifier/place_resolve/` — `PlaceResolvePort`, result type (resolved canon **or** candidates), `FakePlaceResolvePort`, `build_place_resolve_port` | Importable; Fake records calls | same |
| TASK-W2-02 | Author ≥50 alias→canonical rows (+ multi-city ambiguity); load in Fake/local backend | Unit asserts size + ambiguity ≥2 candidates | same |
| TASK-W2-03 | Settings: `PLACE_RESOLVE_PORT` / `ALLOWED_PLACE_RESOLVE_PORTS={"fake"}`; `.env.example` | Invalid port rejected; default fake | same |
| TASK-W2-04 | Absorb city aliases: PlaceResolve owns city normalize; `gazetteer_in` keeps honorific (and optional thin delegate); EN city gold still exact | `test_gazetteer_in` / extract gold green | same |
| TASK-W2-05 | Thin wire in `_finalize_filled` (or shared helper): after honorific, resolve place-like args; 1→canon; N→clear/keep surface + stash candidates for ask | Unit covers 0/1/N on extract path | same |
| TASK-W2-06 | Ask copy: helper lists candidates (e.g. `Missing required: destination — did you mean: Gandhi Nagar (Bengaluru); Gandhi Nagar (Delhi)?`); wire into route ask / `response_text` when candidates present | Unit asserts candidate text; Type follow-up unchanged | same |
| TASK-W2-07 | Units: `test_place_resolve_port.py` (+ config + ask + EN regress smoke) | Focused pytest green | same |
| TASK-W2-08 | Docs: Spec S3 Met; contracts §7 PlaceResolve **live** + §8a/§8c API; as-built W2 Done; tests/README; plan tip; AGENTS Active stays INIT-012 (W3 next) | Trackers aligned | same |
| TASK-W2-09 | Optional: remeasure `verify_extract_baseline_open_place` report-only note in progress doc — **skip OK** | If run: no floor fail | same |
| TASK-W2-10 | Gate | `make check && make test` exit 0 | same |

**S3 Done checklist**

- [x] `PlaceResolvePort` + Fake + factory
- [x] `PLACE_RESOLVE_PORT=fake` in config + `.env.example`
- [x] ≥50 alias rows + multi-city ambiguity demo
- [x] Thin finalize hook; honorific → resolve order documented
- [x] N-match English ask candidates (no silent pick)
- [x] Units green; EN `args_gold` / IN load-smoke hold
- [x] Spec/contracts/as-built/tests/README/plan tip
- [x] `make check && make test` green
- [x] **No** bank/cues/`kahan hai` frames; **no** real geocode; **no** picker TUI; **no** INIT-011 report clobber

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/place_resolve/base.py` | **create** — Protocol + result types |
| FILE-W2-02 | `src/intentifier/place_resolve/fake.py` | **create** — Fake 0/1/N + call log |
| FILE-W2-03 | `src/intentifier/place_resolve/factory.py` | **create** — `build_place_resolve_port` |
| FILE-W2-04 | `src/intentifier/place_resolve/__init__.py` | **create** — exports |
| FILE-W2-05 | `src/intentifier/place_resolve/aliases.py` (or `data/place_aliases_in.*`) | **create** — ≥50 rows + ambiguity |
| FILE-W2-06 | `src/intentifier/config.py` | edit — `PLACE_RESOLVE_PORT` |
| FILE-W2-07 | `.env.example` | edit — `PLACE_RESOLVE_PORT=fake` |
| FILE-W2-08 | `src/intentifier/args/gazetteer_in.py` | edit — honorific-first; city alias absorb/delegate |
| FILE-W2-09 | `src/intentifier/args/extract.py` | edit — thin resolve hook in `_finalize_filled` |
| FILE-W2-10 | `src/intentifier/response.py` (± `pipeline.py` / route ask path) | edit — candidate ask copy |
| FILE-W2-11 | `tests/unit/test_place_resolve_port.py` | **create** |
| FILE-W2-12 | `tests/unit/test_gazetteer_in.py` / `test_config.py` / `test_response.py` or extract units | edit — regress + ask |
| FILE-W2-13 | `docs/specification/product/INIT-INTENTIFIER-012.md` | edit — S3 Met |
| FILE-W2-14 | `docs/specification/product/03-data-contracts.md` | edit — §7 live; §8a/§8c PlaceResolve |
| FILE-W2-15 | `docs/specification/as-built/implementation-status.md` | edit — W2 Done |
| FILE-W2-16 | `tests/README.md` | edit — feature map |
| FILE-W2-17 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-012.md` | edit — tip |
| FILE-W2-18 | `AGENTS.md` / `00-service-profile.md` | edit — W0–W2 Done; W3–W5 Planned |

**Do not touch in W2:** `data/intents.yaml` paraphrases; `cues.py` where-is cues; Hinglish `kahan hai` filler frames (W3); `EMBEDDING_MODEL`; LLM repair prompts; INIT-011 reports; full GeoNames import.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_place_resolve_port.py tests/unit/test_config.py -q` | Port Fake 0/1/N + env |
| TEST-W2-U2 | unit | `poetry run pytest tests/unit/test_gazetteer_in.py tests/unit/test_extract_args.py -q` | Honorific + EN gold / finalize |
| TEST-W2-U3 | unit | Ask/response (+ route if wired) focused pytest | Candidate ask text; no silent N-pick |
| TEST-W2-U4 | unit | `make test` | Full unit green |
| TEST-W2-V1 | verify | optional `poetry run python -m tests.verify.verify_extract_baseline_open_place` | Report-only remeasure; skip OK |
| TEST-W2-G | gate | `make check && make test` | W2 Done bar |

### Phase W3–W5 — stubs

| Wave | Outcome |
|------|---------|
| W3 | Open-place bank/cues/`where is`+`kahan hai` frames; re-precompute; regress floors hold |
| W4 | Multilingual encoder bake-off; remain or promote |
| W5 | LLM structured repair; open-place floors (post-baseline lock); INIT Done |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W1 open-place baseline Done | Ambiguity demo names; prioritization |
| DEP-02 | ToolPort/LlmPort package pattern | PlaceResolve clone |
| DEP-03 | Feasibility W2 silent defaults (this plan) | Implement start |
| DEP-04 | W2 PlaceResolve live | W3 frames can assume resolve on filled spans |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W2-01 | Silent pick on N-match | Fake + wire forbid canon on N; ask text required |
| RISK-W2-02 | EN city gold regress after absorb | Keep EN-aligned canons (Bangalore not Bengaluru) |
| RISK-W2-03 | Scope creep into W3 frames | Out of W2 list; S3 metrics exclude classify/`kahan hai` |
| RISK-W2-04 | Fat table bloat | ≥50 floor + documented cap; no GeoNames |
| RISK-W2-05 | Dual normalize double-apply | Absorb aliases; single order honorific→resolve |

---

## 5. Out of scope

**W2:** Bank/cues; `kahan hai` / where-is frames; encoder; LLM repair; real cloud geocode; picker TUI; open-place acceptance floors; INIT-011 file edits.

**Initiative later / never:** Devanagari; always-on LLM classify; Indic NER default; full GeoNames in git; default extract engine flip.

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | **PASS** — W2 REQs; prior Done; W3–W5 stubbed |
| P2 Every REQ ≥1 TASK | **PASS** — REQ-W2-01…07 → TASK-W2-01…10 |
| P3 Every TASK has FILE paths or docs | **PASS** — FILE-W2-01…18 |
| P4 Every TASK has done when | **PASS** |
| P5 Test TASKs name unit/verify + command | **PASS** — TEST-W2-* |
| P6 No scope beyond Spec | **PASS** — S3 only; W3 frames deferred |
| P7 Feasibility blockers addressed | **PASS** — Q1–Q3→A; absorb + no cloud locked |
| P8 Wave order / deps | **PASS** |
| P9 As-built / README in same PR | **PASS** — TASK-W2-08 |
| P10 Self-contained for fresh agent | **PASS** — locks + procedure + checklist |

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-08-04 | W0 Accepted; W1 Planned stub |
| 0.2 | 2026-08-04 | W1 executable plan — silent defaults |
| 0.3 | 2026-08-04 | W1 Done — open-place baseline; active_wave W2 |
| 0.4 | 2026-08-04 | W2 executable plan — PlaceResolve silent defaults (Q1–Q3→A) |
| 0.5 | 2026-08-04 | W2 Done — PlaceResolve; S3 Met; active_wave W3 |
