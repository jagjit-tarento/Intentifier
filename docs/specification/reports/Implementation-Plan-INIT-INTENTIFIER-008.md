---
goal: INIT-INTENTIFIER-008 — W4 route boost + abstain + S5/S6
initiative: INIT-INTENTIFIER-008
status: W4 Done
date_created: 2026-07-29
updated: 2026-07-29
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-008.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-008.md
adr: docs/specification/adr/ADR-007-assistant-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-008

**Product lock:** Spec Accepted; **W0–W4 Done**. **Next:** W5 real LlmPort.

**Active slice:** **W5** (stub until planned). W4 delivered boost + `abstain`; S5–S6 Met; defaults confirmed.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec / ADR-007 |
| W1 | **Done** | Suite + bake-off keep MiniLM @ `8355c78` |
| W2 | **Done** | Bank hygiene; S3 100%/100% @ `0ed8ddd` |
| W3 | **Done** | Type extract; S4 Met (26/37; ~91%) @ `dfe3aca` |
| W4 | **Done** | Boost + abstain; S5–S6 Met; §8d live |
| W5–W6 | Stub | Real LlmPort / close-out |

### W4 locked decisions (Spec + Feasibility A1–A4 + defer defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-008-w4-route-boost-abstain` from W3 tip `dfe3aca` |
| Algorithm | Spec L76–101 / contracts §8d **as written**: incomplete → `llm`; else if margins &lt; floors **and** `d(intent_1) > ROUTE_ABSTAIN_DISTANCE_MAX` → `abstain`; else if score≥τ **and** margins≥floors → `direct`; else `llm` |
| Boost | If complete ∧ `rule_strength ≥ 0.9`, add `ROUTE_STRONG_COMPLETE_BOOST` (default **0.15**) inside `extract_confidence` **before** clamp01; margin floors still required for `direct` |
| Env | Add `ROUTE_STRONG_COMPLETE_BOOST` (0.15) and `ROUTE_ABSTAIN_DISTANCE_MAX` (0.55) to Settings + `.env.example`; keep τ **0.75**, margin mins **0.05** |
| Histogram (PM Q4 / A4) | Measure suite (or FakeEmbedder) distance/margin/score histograms; **confirm Spec defaults** in a short report under `docs/specification/reports/` unless distribution is pathological — retune only if needed, then lock in §8d |
| S5 wrong-tool (SF1 / A1) | **Met** when all hold: (1) ≥1 unit fixture proves `abstain` (no tool, `llm_used=false`); (2) ≥1 unit fixture proves incomplete → `ask` still; (3) FakeEmbedder **collision** fixtures (volume / fruit / similar) yield **0** wrong-tool invokes (no `direct` tool with mismatched gold intent); (4) on suite rows with filled gold `route_class=abstain`, tool invoke count **0**; optional labeled subset wrong-tool ≤ **5%** if scored |
| S6 justified direct (SF2 / A2) | On suite (or FakeEmbedder) rows where extract is complete ∧ `rule_strength ≥ 0.9`: measure **pre-boost** `direct` rate (boost=0), then **post-boost**. **Met** if post ≥ pre **+10 pp** **or** post ≥ **70%** absolute (whichever is used, record both numbers in Spec S6) |
| Suite `route_class` (SF4 / A3) | Fill **(C)** regression anchors + weak-margin / strong-complete **exemplars** only; leave other rows `-`. Gold tokens: `direct` \| `llm_tool` \| `ask` \| `abstain`. Runtime map: `llm_tool` ↔ `route=llm` |
| Abstain copy (defer) | Fixed template: `Weak match — please rephrase` via `format_abstain_message()` (or equivalent) |
| TUI outcome (defer) | `outcome: abstain` when `route=abstain` |
| Live verify (defer) | **No** new verify module; Done bar = units + `VERIFY_HF=0 verify_all` |
| Docs drift | Fix `00-service-profile` wave line; correct any “27/37” → **26/37** in this plan / trackers |
| Product boundaries | Touch `route/`, `pipeline.py`, `config`, `response`, TUI `format_route`, suite/eval helpers, docs. **Do not** implement real LlmPort (W5) or Select UX close (W6) |
| Overlap | Route enum + boost/abstain in **unit** (synthetic `Prediction` / FakeEmbedder); do not re-assert cosine / timing formulas |
| Done bar | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

### Normative score (copy for implementers)

```text
score = clamp01(
  0.40 * norm_margin(intent_margin)
+ 0.20 * norm_margin(capability_margin)
+ 0.40 * rule_strength
+ (ROUTE_STRONG_COMPLETE_BOOST if complete and rule_strength >= 0.9 else 0)
)

if not complete:
  route = llm                    # → ask after FakeLlmPort if still incomplete
elif margins < floors and d(intent_1) > ROUTE_ABSTAIN_DISTANCE_MAX:
  route = abstain                # no tool; llm_used=false
elif score >= τ and margins ≥ floors:
  route = direct
else:
  route = llm
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W3 | INIT W0–W3 | Docs / suite / bank / extract | Done |
| REQ-W4-BOOST | INIT L62, L84–88; §8a/§8d; ADR-007 §5 | Strong-complete boost in score | G1; SF3 |
| REQ-W4-ABSTAIN | INIT L63–64, L93–94, L115; §8d | `ROUTE_ABSTAIN`; pipeline no tool / no LLM | G2–G5 |
| REQ-W4-S5 | INIT S5 L183 | Wrong-tool ceiling + abstain/ask fixtures | SF1 / A1 |
| REQ-W4-S6 | INIT S6 L184 | Justified `direct` ↑ on strong-complete subset | SF2 / A2 |
| REQ-W4-SUITE | INIT L155, §5f | `route_class` exemplars + optional score helper | SF4 / A3 |
| REQ-W4-HIST | INIT L101, L155 | Histogram measure; lock or confirm defaults | A4 / PM Q4 |
| REQ-W4-DOCS | INIT L155; as-built; contracts §8d | W4 Done; S5–S6 Met; §8d live | G7 |
| REQ-W5 | INIT W5 | Real LlmPort | Stub |
| REQ-W6 | INIT W6 | UX + close-out | Stub |

---

## 2. Implementation phases

### Phase W0–W3 — delivered (archive)

Tips: W1 `8355c78`; W2 `0ed8ddd`; W3 `dfe3aca`. Extract type platform + S4 Met. Route still INIT-007 (no boost / abstain).

W3 tasks/files: see git history / prior plan revision; not re-executed.

---

### Phase W4 — Boost + abstain

**GOAL-W4:** Implement §8d; prove S5–S6 under locked floors; fill suite `route_class` exemplars; histogram report; Spec/as-built/contracts trackers **Done** for W4.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Add `ROUTE_ABSTAIN = "abstain"`; export from `route` package; extend `RouteDecision` comment | Constant importable; `__all__` updated | `…-w4-route-boost-abstain` |
| TASK-W4-02 | Settings + `.env.example`: `route_strong_complete_boost`, `route_abstain_distance_max` with Spec defaults | `test_config` override round-trip | same |
| TASK-W4-03 | `extract_confidence(..., boost=…)`: add boost when complete ∧ strength ≥ 0.9; clamp01 | Unit: complete+0.9 raises score by ~boost vs incomplete/weak; clamp at 1.0 | same |
| TASK-W4-04 | `choose_route`: implement abstain branch **before** direct; pass abstain max + margins; accept confidence already boosted | Units: weak margin + high d1 → abstain; incomplete → llm; high score+margins → direct; boost can flip llm→direct when margins OK | same |
| TASK-W4-05 | `classify_and_route`: if `abstain` → no ToolPort, no LlmPort; `response_text=format_abstain_message()`; `llm_used=false` | Pipeline unit asserts tool_count=0, repair_count=0 | same |
| TASK-W4-06 | `format_abstain_message` + TUI `format_route_display`: `outcome: abstain` | `test_response` / `test_format_route` | same |
| TASK-W4-07 | Fill `assistant_eval.tsv` `route_class` for anchors + exemplars (C); document `llm_tool`↔`llm` in loader or metrics helper | Suite load green; ≥1 row each of `direct` / `abstain` / `ask` or `llm_tool` as applicable | same |
| TASK-W4-08 | Eval helpers: map runtime route→`route_class`; wrong-tool rate; strong-complete `direct` rate (pre/post boost) | Unit math tests without HF | same |
| TASK-W4-09 | Prove S5: abstain+ask fixtures; collision FakeEmbedder → 0 wrong tool; gold-abstain rows → 0 tool | `test_route_s5_floors` (or extend `test_route_*`) green; numbers → Spec S5 | same |
| TASK-W4-10 | Prove S6: FakeEmbedder (or synthetic suite) strong-complete subset pre/post boost; Met A2 | Numbers recorded in Spec S6 | same |
| TASK-W4-11 | Histogram report: intent distances / margins / scores on suite with FakeEmbedder; confirm or retune defaults; note in Spec L101 / §8d | Report file committed; defaults locked or change table updated | same |
| TASK-W4-12 | Spec / contracts §8d **live**; as-built boost+abstain **Done**; tests README / AGENTS / `00-service-profile` wave line | Trackers aligned | same |
| TASK-W4-13 | Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` green | same |

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/route/score.py` | edit — boost + abstain + `ROUTE_ABSTAIN` |
| FILE-W4-02 | `src/intentifier/route/__init__.py` | edit — export |
| FILE-W4-03 | `src/intentifier/route/types.py` | edit — route comment includes abstain |
| FILE-W4-04 | `src/intentifier/config.py` | edit — two new settings |
| FILE-W4-05 | `.env.example` | edit — document env vars |
| FILE-W4-06 | `src/intentifier/pipeline.py` | edit — abstain branch |
| FILE-W4-07 | `src/intentifier/response.py` | edit — `format_abstain_message` |
| FILE-W4-08 | `src/intentifier/tui/format_route.py` | edit — outcome abstain |
| FILE-W4-09 | `src/intentifier/eval/assistant_suite.py` (and/or new `route_metrics.py`) | edit — route map + S5/S6 helpers |
| FILE-W4-10 | `tests/fixtures/assistant_eval.tsv` | edit — `route_class` exemplars |
| FILE-W4-11 | `tests/unit/test_route_score.py` | edit — boost + abstain cases |
| FILE-W4-12 | `tests/unit/test_route_pipeline.py` | edit — abstain path |
| FILE-W4-13 | `tests/unit/test_config.py` | edit — new env |
| FILE-W4-14 | `tests/unit/test_response.py` / `test_format_route.py` | edit |
| FILE-W4-15 | `tests/unit/test_route_s5_s6_floors.py` | create — S5/S6 floors |
| FILE-W4-16 | `docs/specification/reports/Route-Histogram-INIT-INTENTIFIER-008.md` | create — histogram + threshold lock |
| FILE-W4-17 | `docs/specification/product/INIT-INTENTIFIER-008.md` | edit — W4 Done; S5–S6 Met + numbers |
| FILE-W4-18 | `docs/specification/product/03-data-contracts.md` | edit — §8d / §8a / §5e abstain **live** |
| FILE-W4-19 | `docs/specification/as-built/implementation-status.md` | edit — boost+abstain Done |
| FILE-W4-20 | `tests/README.md` / `AGENTS.md` / `docs/specification/README.md` / `00-service-profile.md` | edit — wave status |
| FILE-W4-21 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-008.md` | edit — W4 Done when closing | 

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U1 | unit | `poetry run pytest tests/unit/test_route_score.py tests/unit/test_config.py -q` | Boost + abstain choice + env |
| TEST-W4-U2 | unit | `poetry run pytest tests/unit/test_route_pipeline.py tests/unit/test_response.py tests/unit/test_format_route.py -q` | Pipeline abstain; copy; TUI outcome |
| TEST-W4-U3 | unit | `poetry run pytest tests/unit/test_route_s5_s6_floors.py tests/unit/test_assistant_eval_suite.py -q` | S5/S6 floors; suite load |
| TEST-W4-U4 | unit | `make test` | Full suite; no INIT-007 regressions |
| TEST-W4-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Gate green; no new HF |

#### Design notes (TASK-W4-03…06)

1. **Pass boost into score:** Prefer `extract_confidence(..., strong_complete_boost=settings…)` and have `classify_and_route` pass Settings values so units can set `boost=0` for S6 baseline without editing code paths twice.
2. **Abstain vs llm:** When margins fail but `d(intent_1) ≤ abstain_max`, fall through → score gate fails on margins → `llm` (not abstain). Only **high** absolute distance + weak margins refuse.
3. **Ask unchanged:** Incomplete still `choose_route` → `llm` → FakeLlmPort → `ask`. Do not map incomplete to `abstain`.
4. **Logging:** `runs.tsv` `route=abstain`; `tool_action` empty; `llm_used=false`.
5. **dispatch.py:** Already direct-only — keep; pipeline must not call invoke on abstain.

#### S5 / S6 measurement (TASK-W4-08…10)

1. **S5 fixtures:** Construct `Prediction` with intent margins &lt; 0.05 and `distance` (top-1) &gt; 0.55, complete args → `abstain`. Incomplete music/`Play` → `ask`. Collision: reuse bank-collision utterances with FakeEmbedder; assert no tool when predicted intent ≠ gold (or route is abstain/llm/ask).
2. **S6:** Select suite rows (FakeEmbedder classify + real extract) where `missing_required` empty and `rule_strength ≥ 0.9`. Run routing with `boost=0` then `boost=0.15`. Record `direct` rates; assert Met criterion.
3. Write measured numbers into Spec S5/S6 status cells in TASK-W4-12.

#### Histogram (TASK-W4-11)

- Collect on FakeEmbedder suite (no HF required): intent top-1 distance, intent/cap margins, extract_confidence with Spec boost.
- If p50/p95 look compatible with floors 0.05, τ 0.75, abstain 0.55 → **confirm defaults**.
- Only change env defaults if many true-positive completes abstain or many weak zero-arg still `direct`.

---

### Phase W5 — Real LlmPort (stub)

**GOAL-W5:** Env-gated adapter; Fake CI; S7. Depends on W4 abstain clarity for knowledge refuse path.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | (plan later) | — | `…-w5-llm` |

---

### Phase W6 — UX + close-out (stub)

**GOAL-W6:** Select visibility; ground-spec; Status Done; S8.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W6-01 | (plan later) | — | `…-w6-close` |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W3 Done @ `dfe3aca` (S4 Met) | Meaningful strong-complete boost population |
| DEP-2 | W4 Feasibility SF1–SF4 locked (this plan A1–A4) | W4 coding |
| DEP-3 | TASK-W4-03…05 (score + pipeline) | S5/S6 measurement |
| DEP-4 | W4 S5–S6 Met | W5 LLM path / knowledge refuse clarity |
| DEP-5 | W1–W5 Met | W6 Done |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W4-1 | Boost over-promotes wrong completes → wrong `direct` | Boost only complete+≥0.9; margins still required; S5 collision fixtures |
| RISK-W4-2 | Abstain too aggressive on soft but valid matches | Histogram; default 0.55; confirm before retune |
| RISK-W4-3 | Pipeline forgets abstain → LLM/tool | Explicit branch + pipeline unit |
| RISK-W4-4 | S6 gamed by tiny suite subset | Define strong-complete subset from extract on suite; record N in Spec |
| RISK-W4-5 | `route_class` gold disagrees with runtime after tune | Exemplars only (C); leave rest `-`; map `llm_tool`↔`llm` |
| RISK-W3-* | (closed) | See W3 tip |

---

## 5. Out of scope (W4)

- Real `LlmPort` / openai_compat adapter (W5)
- Knowledge phrase via live LLM (W5)
- Select OptionList / clipping UX close (W6)
- Soft ML re-rank / always-on LLM classify
- Bank hygiene / embedder bake-off re-open
- Filling `route_class` for all 48 suite rows
- New live HF verify module
- Multi-turn ask-merge
- Changing Spec algorithm order (incomplete / abstain / direct / llm)

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave ≥1 REQ | **PASS** — REQ-W4-* + stubs W5/W6 |
| P2 Every REQ ≥1 TASK | **PASS** — TASK-W4-01…13; W5/W6 stub tasks |
| P3 FILE paths | **PASS** — FILE-W4-01…21 |
| P4 Done when | **PASS** — observable per task |
| P5 Test commands | **PASS** — TEST-W4-U1…U4 / V |
| P6 Scope ≤ Spec | **PASS** — W4 = §8d / S5–S6 only |
| P7 Feasibility blockers | **PASS** — SF1–SF4 locked via A1–A4 + defer defaults in § W4 locked decisions |
| P8 Wave order | **PASS** — DEP |
| P9 As-built/README same PR | **PASS** — TASK-W4-12 |
| P10 Self-contained W4 | **PASS** — locked decisions + algorithm + design notes |

**Fresh-agent entry:** Read Spec INIT-008 W4 + ADR-007 §5 + contracts §8d + this plan § W4 locked decisions → branch from `dfe3aca` → TASK-W4-01…13 → do **not** implement real LlmPort or W6 UX in the same PR.
