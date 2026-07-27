# Feasibility report — INIT-INTENTIFIER-007 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-007-w4-toolport` @ `3476a09` (W5 not cut yet) |
| Review scope | **W5 only** — `LlmPort` + `FakeLlmPort`; low-conf / incomplete path (`repair_or_decide` → tool or `ask`); response templates / `phrase`; TUI Type/Select/Random show confidence, route, outcome, response; TSV `llm_used` / `response_text`; **S5 + S6 Met**. **Not** INIT close-out / ground-spec (W6) |
| Canon | INIT W5 L115; S5–S6 L140–141; pipeline L96–99; contracts §5e (`llm_used`, `response_text`) + §8a `LLM_PORT` + §8c; ADR-006 §3–§5; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-007.md) Phase W5 **executable** (v1.0) |
| Prior | W4 Done — ToolPort + FakeToolPort; invoke on `direct`; TSV `tool_action`; `response_text=""` / `llm_used=False` placeholders |

## Summary

**W5 is buildable** on W4’s `classify_and_route` + ToolPort and existing Type/Select/Random Pilot patterns, but it is the **largest remaining product wave**: new LlmPort protocol + fake policy, post-route branching (`llm` → repair → tool or `ask`), response text, TSV cols, and TUI widgets. No `LlmPort`, `LLM_PORT`, response templates, or TUI confidence/route/response labels exist yet. Implementation-Plan Phase W5 is **executable** (v1.0) with Q1A/Q2A/Q3A locked. **0 Critical.** Blocking PM questions **answered by plan defaults** (1A, 2A, 3A).

**Findings:** 13 total (0 Critical, 5 Should fix, 2 Verify, 6 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 209 collected | `pytest --collect-only` @ `3476a09` |
| Route + ToolPort | Live — score, `direct` invoke, TSV through `tool_action` | `intentifier.route`, `tools/`, `pipeline.classify_and_route` |
| LlmPort | **Absent** | no `llm/` package; no `LLM_PORT` in Settings / `.env.example` |
| Response | Always empty | `RouteDecision.response_text=""`; `llm_used=False` |
| TSV | Ends at `tool_action` | `logging_tsv.TSV_COLUMNS` |
| TUI | Args + missing + timings only | `tui/screens/{type,select,random}.py` — no `#result-confidence` / route / response |
| TUI call shape | `classify_and_log` → `(Prediction, ArgsResult)` | `type.py` L78–92 |
| As-built | LlmPort + TUI route/reply **Planned** W5 | `implementation-status.md` L38 |
| Plan W5 | Executable TASK/FILE/TEST | Implementation-Plan Phase W5 |
| Verify | W5: skip-or-pass Type; live LLM OOS | INIT L115, L126 |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S5 / W5 L115 | LlmPort + fake; low-conf path; templates/phrase | Nothing | FakeLlmPort call counts / outcomes | skip-or-pass Type | **gap** |
| Pipeline L96–97 | `llm` → repair → tool or `ask` | `classify_and_route` stops after score+direct invoke | must assert branch | — | **gap** |
| Pipeline L98 | `response = template \| phrase` | `response_text=""` always | template + phrase units | — | **gap** |
| S6 | TUI Type/Select/Random show confidence, route, outcome, response | Screens lack widgets | Pilot label asserts | skip-or-pass Type | **gap** |
| contracts §8c | `repair_or_decide` / `phrase` | — | Protocol + FakeLlmPort | — | **gap** |
| contracts §8a | `LLM_PORT=fake` | Settings absent | config unit | — | **gap** |
| contracts §5e | `llm_used`, `response_text` W5 | TSV lacks cols | logging units | optional header | **gap** |
| ADR-006 §3 | Incomplete → llm may become `ask` | `choose_route` never emits `ask` today | route after LlmPort | — | **gap** |
| W6 | Close-out / ground-spec | Out of W5 | — | — | **aligned** |
| Live LLM | Entire Done bar OOS | INIT L126 | — | SKIP | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None if FakeLlmPort + templates satisfy Done and live LLM stays env-gated OOS | INIT OOS / L126 |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 | **Add `LlmPort` Protocol + `FakeLlmPort` + factory** (`repair_or_decide`, `phrase`). Settings `LLM_PORT=fake`. Mirror `tools/` / embedders. | contracts §8c; INIT W5 |
| SF2 | F2 | **Extend `classify_and_route` for `route=llm`:** call LlmPort; if ready → ToolPort + template/phrase; if ask → set `route=ask`, `response_text=ask_message`, no tool; set `llm_used=True` when LlmPort called. Direct path: keep ToolPort; add response (PM Q2). | INIT L96–98; ADR-006 §3 |
| SF3 | F2 | **TSV §5e** add `llm_used`, `response_text` after `tool_action`; wire pipeline + batch; recreate stale `runs.tsv`. | contracts §5e |
| SF4 | F2 | **TUI Type/Select/Random** add Static widgets + labels for confidence, route, outcome (tool/ask), response; feed from `RouteDecision` (PM Q3). | INIT S6; screens lack ids |
| SF5 | F4 / F11 | **Expand Implementation-Plan Phase W5** (TASK/FILE/TEST) before coding — **done** in plan v1.0. Covers S5+S6 in one wave per Spec. | Implementation-Plan Phase W5 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Spec: skip-or-pass Type (Pilot); live LLM **entire Done bar**. Gate = `make check && make test` + optional `VERIFY_HF=0 verify_all`; Type verify may assert new label prefixes when HF path runs. | INIT L115, L126 |
| V2 | F7 | Overlap OK: FakeLlmPort call counts / repair outcomes in unit; verify only TUI label presence (not LLM text quality or cosine). | INIT overlap L128 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built LlmPort/TUI row **Planned** until S5–S6 Met in W5 PR. | as-built L38 |
| G2 | F10 | **FakeLlmPort decide policy unspecified** — when incomplete vs low-conf complete, when `ready` vs `ask`, whether repaired args are invented. | §8c `RepairDecision`; PM Q1 |
| G3 | F10 | **Direct-path response** — Spec wants templates “when possible”; W4 left `response_text` empty. Need lock. | INIT L52, L98; PM Q2 |
| G4 | F10 | **TUI still consumes `(Prediction, ArgsResult)`** — S6 needs confidence/route/response; return-shape change or dual call required. | `type.py` L78–92; PM Q3 |
| G5 | F6 | Feature map / AGENTS already say W0–W4 Done; W5 Planned — aligned until W5 lands. | `tests/README.md`; `AGENTS.md` |
| G6 | F11 | W5 bundles library + TUI + TSV — higher effort than W3/W4; keep FakeLlmPort deterministic to avoid flaky Pilot. | INIT W5 row |

## Impact surface (W5)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| LlmPort | `intentifier/llm/` (`base`, `fake`, `factory`, `types.RepairDecision`) | `test_llm_port.py` |
| Response | template helper (e.g. `response.py`) + `phrase` | template units |
| Orchestration | `pipeline.classify_and_route` (`llm_port=` inject); maybe batch | `test_route_pipeline.py` llm/ask paths |
| Config | `LLM_PORT` + `.env.example` | `test_config.py` |
| TSV | `logging_tsv.py` + pipeline/batch | logging / pipeline / batch units |
| TUI | `screens/type.py`, `select.py`, `random.py`; maybe `format_route.py` | Pilot units + verify Type |
| Docs | INIT S5–S6 Met; as-built; contracts §5e§8 live; Plan → W6 | — |
| Leave alone | Classify ranking; extract `rule_strength` bands; live Cara/LLM HTTP | OOS / prior waves |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | FakeLlmPort “too smart” invents args → flaky gold | Deterministic policy (PM Q1); no network |
| A2 | Changing `classify_and_log` return type breaks TUI/tests | Explicit migration in same PR (PM Q3) |
| A3 | Scope creep into multi-turn ask-merge | INIT OOS — single-shot `ask` only |
| A4 | Stale `runs.tsv` after new cols | Upgrade note; recreate |
| A5 | Wave too large | Still one Spec wave; plan TASKs ordered: ports → orchestrate → TSV → TUI → docs |

## Recommended spec / plan edits

- Expand Implementation-Plan Phase W5 with TASK/FILE/TEST covering S5 and S6 (SF5).
- Lock FakeLlmPort behavior in contracts §8c footnote (PM Q1).
- Clarify direct-path template string format (PM Q2).
- Note `classify_and_log` / TUI may return or consume `RouteDecision` in W5 (PM Q3).
- Footnote: `route=ask` emitted only after LlmPort (not from scorer alone).

## PM questions

### Blocking

1. **FakeLlmPort `repair_or_decide` policy for Done:**
   - **(A)** Incomplete (`missing_required` non-empty) → `ready=False`, fixed `ask_message` (list missing names); complete-but-`route=llm` → `ready=True`, same `args_result` (no invented fills) → then ToolPort + response — **recommended**
   - **(B)** Incomplete → ask; complete low-conf → `ready=False` ask as well (never tool on llm path)
   - **(C)** Incomplete → invent/fill missing args to `ready=True` (reject for Fake — too magical / flaky)

2. **Response text on `route=direct`:**
   - **(A)** Deterministic template from `tool_result` / cara_action+args (e.g. `Invoked {cara_action} with {args_json}`) — **recommended**
   - **(B)** Leave empty on direct; only fill on llm/ask / phrase paths
   - **(C)** Always call `LlmPort.phrase` even on direct (reject — contradicts S4 “without LlmPort”)

3. **How does TUI get confidence / route / response?**
   - **(A)** Change `classify_and_log` to return `RouteDecision` and update Type/Select/Random (+ units) — **recommended**
   - **(B)** Keep log return as `(Prediction, ArgsResult)`; screens call `classify_and_route` separately (double classify risk unless shared)
   - **(C)** Return `(Prediction, ArgsResult, RouteDecision)` triple

### Defer

1. Exact template / ask_message string format (lock constants in W5 plan)?
2. Batch TUI: log new cols only (Spec: “Batch may log cols without rich UI”) — confirm no Batch widgets?
3. Optional live Type verify asserts label prefixes only — required or skip-or-pass as today?
4. Package name `intentifier.llm` vs `intentifier.ports.llm`?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 209 units; ToolPort live; no LlmPort/TUI route UI |
| F2 Spec → service map | FAIL→actionable | SF1–SF4 LlmPort / orchestrate / TSV / TUI |
| F3 Spec → verify map | PASS | skip-or-pass Type; live LLM OOS (V1) |
| F4 Spec → unit map | PASS (plan) | Plan v1.0 fixtures; implement in W5 |
| F5 As-built drift | PASS (expected) | Planned until W5 Done (G1) |
| F6 Docs drift | PASS | Trackers already W5 next (G5) |
| F7 Overlap risk | PASS | Call counts unit; labels verify (V2) |
| F8 CI vs live boundary | PASS | Local make gate; LLM OOS |
| F9 Cross-service touch | SKIPPED | N/A peer services |
| F10 Assumptions | PASS (locked) | Plan Q1A + Q2A + Q3A |
| F11 Effort drivers | PASS | Larger wave — ports + orchestrate + TSV + TUI (G6) |
| F12 PM questions | PASS | Blocking locked in plan; Defer locked (strings + Batch log-only) |

## Verdict

**Proceed.** Plan v1.0 locks **Q1A** / **Q2A** / **Q3A**. Cut `feature/INIT-INTENTIFIER-007-w5-llm-tui` from `3476a09`; implement FakeLlmPort + llm/ask branch + response + TSV cols + TUI labels without live LLM or multi-turn dialogue.
