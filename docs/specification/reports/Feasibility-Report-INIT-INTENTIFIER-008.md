# Feasibility report — INIT-INTENTIFIER-008 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-008 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-008.md](../product/INIT-INTENTIFIER-008.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-008-w3-extract-platform` @ `dfe3aca` |
| Review scope | **W4 only** — strong-complete boost + `route=abstain`; S5–S6; τ/floors from suite histograms. Forward W5–W6 flagged only — **not** implement |
| Canon | INIT W4 L155; locked routing L62–64, L76–101; S5–S6 L183–184; unit/verify L167; ADR-007 §5; contracts §5e / §5f / §8a / §8d |
| Prior | W0–W3 Done; S1–S4 Met; type extract platform live; Implementation-Plan **W4 stub** |

## Summary

**W4 is buildable** on the existing `intentifier.route` + `pipeline.classify_and_route` surface. Normative algorithm and env defaults are already written in Spec / contracts §8d; code still implements **INIT-007-only** scoring (no boost, no `abstain`). **0 Critical** for cutting an Implementation-Plan. Main gaps: **S5/S6 numeric ceilings unset**; suite `route_class` still blank (`-`); no route-class metrics; Implementation-Plan W4 is a stub; pipeline currently treats every non-`direct` as LLM (so a raw `abstain` return would incorrectly call `LlmPort`). Effort is concentrated in `route/score.py`, Settings/env, pipeline branch, response/TUI outcome, suite gold + histogram/lock of thresholds — not greenfield architecture.

**Findings:** 14 total (0 Critical, 4 Should fix, 2 Verify, 8 Gap)

**Merge recommendation:** Spec Accepted already covers W4 product locks. Resolve **Blocking** PM questions (S5/S6 floors + suite `route_class` / histogram Done bar) in Implementation-Plan before coding; no Spec merge blocker for W0.

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **260** collected | `pytest --collect-only` @ `dfe3aca` |
| Route API | Live: `extract_confidence` + `choose_route` → `direct` \| `llm` (incomplete → `llm`; ask via LlmPort) | `src/intentifier/route/score.py` L39–75 |
| Route constants | `ROUTE_DIRECT` / `ROUTE_LLM` / `ROUTE_ASK` only — **no** `ROUTE_ABSTAIN` | `score.py` L14–16; `route/__init__.py` |
| Score formula | `0.40·intent + 0.20·cap + 0.40·rule_strength` — **no** strong-complete boost | `extract_confidence` L46–49 vs Spec L84–88 |
| Pipeline | `direct` → tool; else → `LlmPort` → ask or llm+tool | `pipeline.py` L112–147 |
| Tool dispatch | Invokes only on `ROUTE_DIRECT` | `tools/dispatch.py` L16–17 |
| Settings | `ROUTE_CONFIDENCE_TAU`, margin mins — **no** boost / abstain env | `config.py` L100–102; `.env.example` L24–26 |
| Contracts §8d | Normative boost + abstain **Planned** W4 | `03-data-contracts.md` L442–464 |
| Suite §5f | 48 rows; `route_class` column present; **all `-`** | `assistant_eval.tsv`; loader `assistant_suite.py` |
| Suite metrics | Cap/intent top-1 + embed_ms only — **no** route / wrong-tool | `score_predictions` L124–156 |
| As-built | Route boost + abstain **Planned** W4 | `implementation-status.md` L44 |
| Implementation-Plan | W4 **stub** (`TASK-W4-01` plan later) | Plan L158–164 |
| Verify for route | Units primary; Spec “optional route smoke” | INIT L155, L167 |
| W3 prerequisite | Type platform + S4 Met (strong-complete extract available) | Spec L154, L182; fillers live |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| W4 L155 | Boost + abstain; τ/floors from suite histograms | Score/pipeline INIT-007 only | `test_route_score*` partial | optional | **gap** |
| Locked L62–64 | `ROUTE_STRONG_COMPLETE_BOOST` 0.15; `ROUTE_ABSTAIN_DISTANCE_MAX` 0.55; enum +`abstain` | Env/constants absent; enum 3-way | — | — | **gap** |
| Normative L76–101 / §8d | Boost in score; abstain before direct when weak margin + high distance | `choose_route` has no abstain branch | — | — | **gap** |
| S5 L183 | Wrong-tool ≤ ceiling; abstain/ask in fixtures | Ceiling **unset**; no wrong-tool metric | fixtures TBD | — | **gap** (assumption) |
| S6 L184 | Justified `direct` ↑ vs INIT-007 baseline on strong-complete subset | Baseline **unmeasured**; no S6 helper | TBD | — | **gap** (assumption) |
| L167 | Route boost/abstain: FakeEmbedder units; verify optional | Aligns with policy | planned | optional | **aligned** (policy) |
| §5e `route` | Allow `abstain` | TSV free string; no validation | TSV units | header smoke | **partial** |
| §5f `route_class` | Gold from W4 (`direct` \| `llm_tool` \| `ask` \| `abstain`) | All `-`; unscored | load only | — | **gap** |
| ADR-007 §5 | Boost + abstain; histogram tuning in W4 | Accepted ADR; code lag | — | — | **aligned** (docs) / **gap** (code) |
| W5 knowledge | Phrase via LlmPort or abstain | Out of W4 | — | — | forward |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None — hooks (`choose_route`, Settings, pipeline, suite column) exist; Spec algorithm is concrete | `route/score.py`; contracts §8d |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F12 | **Lock S5 ceiling + proof shape.** “Wrong-tool rate ≤ ceiling” has no number and no definition (suite gold mismatch? FakeEmbedder zero-arg fires? only when `route=direct`?). Abstain/ask “proven in fixtures” needs N cases. | INIT S5 L183; baseline rule L188 |
| SF2 | F10 / F12 | **Lock S6 baseline + improvement.** Need INIT-007-tip (or pre-boost) justified-`direct` rate on the strong-complete subset, then Δ or absolute floor for Done. | INIT S6 L184; ADR-007 L25 |
| SF3 | F4 / F11 | **Cut detailed Implementation-Plan W4** (score+boost, `choose_route` abstain order, pipeline branch, Settings/env, response template, TUI outcome, suite `route_class` + histogram task, S5/S6 units, Done bar). | Plan L158–164 stub |
| SF4 | F10 | **Define suite `route_class` scope + mapping.** Contracts use `llm_tool` vs runtime `llm`. Which rows get gold in W4 — (A) regression anchors only, (B) all 48, (C) weak-margin / strong-complete subset for S5–S6? | §5f L267; suite all `-` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | W4 verify “optional route smoke” — **Done bar remains** `make check && make test && VERIFY_HF=0 verify_all`. No new HF required for boost/abstain. | INIT L155, L167, L186 |
| V2 | F7 | Overlap OK: route enum + boost/abstain in **unit** with FakeEmbedder / synthetic `Prediction`; do not re-assert cosine math. Optional live only if smoke added. | INIT L171 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | `extract_confidence` omits `ROUTE_STRONG_COMPLETE_BOOST` when complete ∧ `rule_strength ≥ 0.9` | Spec L84–88 vs `score.py` L46–49 |
| G2 | F2 | `choose_route` never returns `abstain`; missing `ROUTE_ABSTAIN` export | Spec L93–94; `score.py` L53–75 |
| G3 | F2 | `classify_and_route` has no `abstain` branch — non-direct always hits `LlmPort` | `pipeline.py` L124–147; §8d L464 `llm_used=false` |
| G4 | F2 | Settings / `.env.example` lack boost + abstain distance max | `config.py`; `.env.example`; §8a L410–411 |
| G5 | F2 | No `format_abstain` (or equivalent) clarifying `response_text`; TUI `format_route_display` maps non-ask empty-tool → `outcome: none` (not `abstain`) | `response.py`; `format_route.py` L12–17 |
| G6 | F4 | Suite metrics ignore `route_class`; no wrong-tool / justified-direct helpers | `score_predictions` L124–156 |
| G7 | F6 | `00-service-profile.md` still “W0 Done; W1–W6 Planned” vs Active INIT W0–W3 Done | profile L23; AGENTS L20 |
| G8 | F6 | Implementation-Plan frontmatter says S4 “≥27/37”; Spec S4 “**26/37**” — docs drift (non-blocking for W4) | Plan L17 vs INIT L182 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Score + boost | `src/intentifier/route/score.py` (`extract_confidence`) | `test_route_score.py` |
| Abstain choice | `choose_route` + `ROUTE_ABSTAIN` + exports | new abstain cases in `test_route_score.py` |
| Settings | `config.py`, `.env.example` | `test_config.py` |
| Pipeline | `pipeline.py` — branch before LlmPort; no tool | `test_route_pipeline.py` |
| Response / TUI | `response.py`, `format_route.py` | `test_response.py`, `test_format_route.py` |
| Suite gold | `tests/fixtures/assistant_eval.tsv` `route_class` | `test_assistant_eval_*` |
| Metrics / S5–S6 | `intentifier.eval` helpers + floor units | new `test_route_s5_s6*.py` or extend eval metrics |
| Histograms | script or verify note under `tests/` / report | document τ/floors/boost/abstain lock |
| Contracts / Spec | §8d → **live**; S5–S6 Met + numbers; as-built L44 | same PR |
| Docs | tests README feature map; AGENTS wave line; profile L23 | same PR |
| Out of W4 | Real `LlmPort` (W5); Select UX close (W6); bank/embedder churn | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Boost over-promotes marginal completes → wrong `direct` | Keep boost only if complete ∧ strength ≥ 0.9; margin floors still required for `direct` |
| R2 | Abstain too aggressive → many clarifies on valid soft-margin asks | Histogram on suite distances; Spec default 0.55 until measured; lock in §8d |
| R3 | Pipeline forgets abstain → accidental LLM/tool | Explicit branch + unit asserting `llm_used=false`, `tool_result is None` |
| R4 | S5 “wrong-tool” undefined → unfalsifiable Done | SF1 lock denominator (e.g. `direct` invokes where gold intent ≠ predicted, or gold `route_class=abstain` but tool fired) |
| R5 | Measuring S6 needs pre-boost baseline on same suite | Record baseline once (FakeEmbedder or MiniLM) before enabling boost |
| A1 | Default S5 if unanswered: ≥1 unit fixture each for abstain + ask; wrong-tool on labeled subset ≤ **5%** (or 0 on FakeEmbedder collision fixtures) | Lock in plan |
| A2 | Default S6 if unanswered: on suite rows with complete ∧ strength ≥ 0.9, `direct` rate ≥ INIT-007 baseline **+10 pp** (or absolute ≥ **70%**) | Measure baseline in TASK-W4 histogram |
| A3 | Default suite gold: fill `route_class` for regression anchors + weak/strong-complete exemplars only; leave rest `-` until W6 | SF4-C |
| A4 | Histogram task may **confirm** Spec defaults (0.75 / 0.05 / 0.15 / 0.55) without retuning if distribution is sane | Spec L101 “tunable… lock changes” |

## Recommended spec edits

- Lock S5 numeric ceiling + definition of wrong-tool (and which fixtures prove abstain/ask).
- Lock S6 baseline method + improvement (Δ pp or absolute floor) on strong-complete subset.
- State W4 `route_class` gold scope and `llm` ↔ `llm_tool` mapping for scoring.
- Clarify whether “τ/floors from suite histograms” requires retuning or only a written measurement that keeps Spec defaults.
- After W4: mark §8d **live**; S5–S6 Met with numbers; as-built boost/abstain **Done**.

## PM questions

### Blocking

1. **S5 ceiling (SF1):** What closes wrong-tool — (A) ≤5% of suite `direct` rows where predicted intent ≠ gold, (B) 0 tools when gold `route_class=abstain`, (C) FakeEmbedder collision fixtures only, or (D) other?
2. **S6 improvement (SF2):** How is justified-`direct` measured — (A) absolute floor on strong-complete suite subset, (B) +N pp vs pre-boost baseline on same subset, (C) both? Propose numbers if (A)/(B).
3. **Suite `route_class` (SF4):** Fill (A) anchors only, (B) all 48 rows, or (C) anchors + S5/S6 exemplars? Confirm gold token `llm_tool` maps to runtime `route=llm`.
4. **Histogram Done bar:** Must W4 **change** τ / margin floors / boost / abstain max from measured histograms, or is a report that **keeps Spec defaults** enough when distributions look sane?

### Defer

1. **Abstain copy:** Fixed template (e.g. `Weak match — please rephrase`) vs capability-aware wording — OK to ship fixed string in W4?
2. **TUI outcome label:** Prefer `outcome: abstain` vs keep `none` when `route=abstain`?
3. **Optional live smoke:** Add `verify_route_abstain` or leave units-only + `VERIFY_HF=0 verify_all`?
4. **Profile / plan typos (G7–G8):** Fix `00-service-profile` wave line and Plan “27/37” in W4 docs PR or earlier?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 260 units; route INIT-007; suite `route_class` blank; plan stub |
| F2 Spec → service map | FAIL | Boost/abstain/pipeline/settings **gap** (G1–G5) |
| F3 Spec → verify map | PASS | Optional smoke; gate = `VERIFY_HF=0 verify_all` (V1) |
| F4 Spec → unit map | FAIL | Need abstain/boost fixtures + S5/S6 helpers (SF3, G6) |
| F5 As-built drift | PASS | Planned W4 aligned with Spec Planned |
| F6 Docs drift | FAIL | Profile W1–W6 Planned; Plan 27/37 vs Spec 26/37 (G7–G8) |
| F7 Overlap risk | PASS | Units for route; no cosine re-assert (V2) |
| F8 CI vs live boundary | PASS | Fakes/units Done; HF optional (V1) |
| F9 Cross-service touch | PASS / N/A | Contracts §8d in-repo; no Cara HTTP required |
| F10 Assumptions | FAIL | S5/S6 floors + suite gold + histogram policy unlocked (SF1–SF2, SF4) |
| F11 Effort drivers | PASS | Listed impact surface; concentrated in `route` + pipeline |
| F12 PM questions | PASS | Blocking 1–4 cover SF1–SF4 |

**Overall:** W4 **feasible** after Implementation-Plan locks SF1–SF4; **do not implement** until Blocking PM answers (or documented A1–A4 defaults) are accepted.
