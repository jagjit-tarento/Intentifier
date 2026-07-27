# Feasibility report — INIT-INTENTIFIER-007 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-007-w2-extract` @ `9e7e243` (W3 not cut yet) |
| Review scope | **W3 only** — engineered confidence scorer + `RouteDecision` + `classify_and_route`; TSV `extract_confidence` / `route`; S3 Met. **Not** ToolPort invoke, LlmPort, TUI route/response (W4–W5) |
| Canon | INIT W3 L113; S3 L138; Confidence formula L62–84; contracts §5e (W3 cols) + §8a–§8b; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-007.md) Phase W3 **executable** (v0.6) |
| Prior | W2 Done — full-bank extract + `rule_strength` bands; pipeline always extracts |

## Summary

**W3 is buildable** on W2’s `ArgsResult.rule_strength` and existing `Prediction.top_k` / `capability_top_k` margins. No scorer, `RouteDecision`, route TSV columns, or `ROUTE_*` settings exist yet. Spec wave text scopes W3 to **score + route enum + TSV** — ToolPort/LlmPort remain W4/W5; `route=ask` should **not** appear until LlmPort (incomplete → `llm` per formula). Implementation-Plan Phase W3 is **executable** (v0.6) with Q1A/Q2A locked. **0 Critical.** Blocking PM questions **answered by plan defaults** (1A, 2A).

**Findings:** 10 total (0 Critical, 4 Should fix, 2 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 193 collected | `pytest --collect-only` |
| Extract | Full bank + `rule_strength` live | `args/extract.py`; W2 @ `9e7e243` |
| Classify | `Prediction` has distances + top_k lists | `classify.py` |
| Route / score | **Absent** | no `RouteDecision`, `extract_confidence`, `classify_and_route` |
| Settings | No `ROUTE_*` keys | `config.py` |
| TSV | Ends at `args_json` / `missing_required` | `logging_tsv.TSV_COLUMNS` |
| As-built | Confidence scorer **Planned** INIT-007 W3 | `implementation-status.md` |
| Plan W3 | Executable TASK/FILE/TEST | Implementation-Plan Phase W3 |
| Active wave | W3 next | Plan `active_wave: W3` |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S3 / W3 L113 | Scorer + `RouteDecision` + `classify_and_route`; TSV confidence/route | Nothing implemented | FakeEmbedder fixtures planned | optional smoke | **gap** |
| Formula L70–81 | Incomplete → never `direct`; score+τ+margins → `direct` else `llm` | — | must assert | — | **gap** |
| contracts §5e | `extract_confidence`, `route` cols W3 | TSV header lacks them | logging units | header asserts optional | **gap** |
| contracts §8a | `ROUTE_*` env defaults | Settings/env absent | config units | — | **gap** |
| §8b full `RouteDecision` | Includes tool_result / response / llm_used | Ports are W4–W5 | — | — | **partial** — see PM Q1 |
| `ask` route | After LlmPort need_clarify | W5 | — | — | **aligned** — W3 emit `llm` only for incomplete |
| W4–W5 | Tool / LLM / TUI | Out of W3 | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None if W3 stays score+route+TSV (no ports) | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 | **Implement scorer** — `norm_margin` (cap 0.20), weighted score, hard completeness gate, margin floors, τ from Settings. | INIT L62–84; contracts §8a |
| SF2 | F2 | **Add `RouteDecision` + `classify_and_route`** (and wire logging). Keep classify math unchanged. | INIT W3; §8b |
| SF3 | F2 / F10 | **Extend `runs.tsv` §5e** — `extract_confidence`, `route` after `missing_required`; upgrade note (recreate TSV). Defer `llm_used` / `tool_action` / `response_text` to W4–W5 unless PM wants empty stubs now. | contracts §5e; `logging_tsv.py` |
| SF4 | F4 / F11 | **Expand Implementation-Plan Phase W3** (TASK/FILE/TEST) before coding — **done** in plan v0.6. | Implementation-Plan Phase W3 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Spec “optional smoke”; no required new verify. Gate = `make check && make test`; optional `VERIFY_HF=0 verify_all`. Route units use FakeEmbedder / injected Prediction — do not re-assert cosine. | INIT L113, L124 |
| V2 | F7 | Overlap OK if verify only checks TSV header presence, not score formula. | INIT overlap L128 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built W3 row **Planned** until Done + S3 Met in W3 PR. | as-built |
| G2 | F10 | **Single-element top_k** (only one intent under capability): margin undefined — need lock (recommend treat as max margin / pass floor). | `Prediction.top_k` length may be 1 |
| G3 | F2 | `classify_and_log` / TUI still return `(Prediction, ArgsResult)` — W3 may add parallel `classify_and_route` without forcing TUI rewrite (TUI route display is W5). | `pipeline.py`; TUI screens |
| G4 | F9 | No cross-service; ToolPort OOS until W4. | INIT OOS |

## Impact surface (W3)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Scorer | `intentifier/route/score.py` (or `pipeline`) | unit fixtures |
| Types | `RouteDecision` dataclass | units |
| Orchestration | `classify_and_route`; optional log helper | `test_route.py`, pipeline |
| Config | `Settings` + `.env.example` for `ROUTE_*` | `test_config.py` |
| TSV | `logging_tsv.py` + callers | `test_logging_tsv.py`, pipeline/batch |
| Docs | INIT S3 Met; as-built; contracts §5e/§8 live W3; Plan | — |
| Leave alone | ToolPort, LlmPort, TUI confidence widgets, extract rules | W4–W5 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Scope creep into ToolPort in W3 | Lock W3 = score+route+TSV only (PM Q1) |
| A2 | τ/floors untuned → all `llm` or all `direct` | Unit fixtures with synthetic margins/strength; defaults from contracts |
| A3 | Old `runs.tsv` header mismatch | Document recreate; same as prior column upgrades |
| A4 | TUI still shows args only | Accept until W5 |

## Recommended spec / plan edits

- Expand Implementation-Plan Phase W3 with TASK list matching SF1–SF3.
- Clarify in INIT W3 footnote: `route` ∈ {`direct`,`llm`} only; `ask` deferred to W5.
- Optionally note `RouteDecision.tool_result` / `response_text` / `llm_used` are placeholders until W4–W5.

## PM questions

### Blocking

1. **W3 `RouteDecision` completeness:** For Done of S3, should W3:
   - **(A)** Populate `prediction`, `args_result`, `extract_confidence`, `route` only; leave `tool_result=None`, `response_text=""`, `llm_used=False` — **recommended**
   - **(B)** Also stub empty TSV cols for `llm_used` / `tool_action` / `response_text` in W3
   - **(C)** Require ToolPort/LlmPort in W3 (reject — contradicts wave table)

2. **Margin when `top_k` length &lt; 2:** Treat missing runner-up as:
   - **(A)** Infinite / max margin (norm_margin → 1.0; floor satisfied) — **recommended**
   - **(B)** Margin `0.0` (forces `llm` unless incomplete already)
   - **(C)** Other

### Defer

1. New package `intentifier.route` vs functions inside `pipeline.py`?
2. Should `classify_and_log` return `RouteDecision` in W3, or keep `(Prediction, ArgsResult)` and only append extra TSV fields from an internal route call?
3. Optional live Type smoke asserting TSV header only — required or skip?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 193 units; rule_strength live; no route code |
| F2 Spec → service map | FAIL→actionable | SF1–SF3 scorer/RouteDecision/TSV |
| F3 Spec → verify map | PASS | Optional only (V1) |
| F4 Spec → unit map | PASS (plan) | Plan v0.6 fixtures; implement in W3 |
| F5 As-built drift | PASS (expected) | Planned until W3 Done (G1) |
| F6 Docs drift | PASS | Active wave W3 |
| F7 Overlap risk | PASS | Formula unit-only (V2) |
| F8 CI vs live boundary | PASS | Local make gate |
| F9 Cross-service touch | SKIPPED | N/A |
| F10 Assumptions | PASS (locked) | Plan Q1A + Q2A |
| F11 Effort drivers | PASS | Modest — math + types + TSV + settings |
| F12 PM questions | PASS | Blocking locked in plan; Defer locked (package + return shape) |

## Verdict

**Proceed.** Plan v0.6 locks **Q1A** / **Q2A**. Cut `feature/INIT-INTENTIFIER-007-w3-route` from `9e7e243`; implement scorer + `RouteDecision` + TSV cols without ToolPort/LlmPort.
