---
goal: INIT-INTENTIFIER-007 — W3 confidence + route (executable)
initiative: INIT-INTENTIFIER-007
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock (W3):** Engineered confidence scorer + `RouteDecision` + `classify_and_route`; TSV `extract_confidence` / `route`. Incomplete never `direct`. Feasibility **Q1A** / **Q2A**: populate score+route fields only; single-candidate top_k → max margin. **No** ToolPort / LlmPort / TUI route UI. **S3 Met.**

**Active slice:** **W4** next — W3 **Done** on this branch.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `453e440` | **Done** |
| W1 | `0714e10` | **Done** |
| W2 | `9e7e243` | **Done** — extract + `rule_strength` |
| W3 | (this branch) | **Done** — confidence + route |
| W4–W6 | — | Planned |

### W3 locked decisions (from feasibility + defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w3-route` from `9e7e243` |
| RouteDecision fill (Q1) | **A** — set `prediction`, `args_result`, `extract_confidence`, `route`; `tool_result=None`, `response_text=""`, `llm_used=False` |
| `ask` | **Not emitted in W3** — incomplete → `route=llm` (ask deferred to W5 after LlmPort) |
| Single top_k (Q2) | **A** — missing runner-up → margin treated as max (`norm_margin=1.0`; floor satisfied) |
| Formula | Spec L70–81; `norm_margin` soft cap **0.20** distance → 1.0; weights 0.40 / 0.20 / 0.40 |
| Thresholds | `ROUTE_CONFIDENCE_TAU=0.75`, `ROUTE_INTENT_MARGIN_MIN=0.05`, `ROUTE_CAPABILITY_MARGIN_MIN=0.05` on Settings / `.env.example` |
| Module layout | New `intentifier.route` package (`types.py`, `score.py`, `pipeline` hook) — Defer Q1 locked to package |
| Logging return | Keep `classify_and_log` → `(Prediction, ArgsResult)` for TUI compatibility; internally call route and write §5e cols. Add `classify_and_route` → `RouteDecision` for library/tests (Defer Q2) |
| TSV §5e W3 | Add **only** `extract_confidence`, `route` (defer `llm_used` / `tool_action` / `response_text` to W4–W5) |
| Verify | No required new verify; optional smoke skip; `make check && make test`; optional `VERIFY_HF=0 verify_all` |
| Out of W3 | ToolPort, LlmPort, TUI confidence/route labels, `ask` path |

### Score + route (normative)

```text
intent_margin = (d2 - d1) if len(intent_top_k) >= 2 else +inf  # → norm 1.0
capability_margin = same for capability_top_k
norm_margin(m) = clamp01(m / 0.20)   # +inf → 1.0
score = clamp01(0.40*norm(intent_margin) + 0.20*norm(capability_margin) + 0.40*rule_strength)

if missing_required non-empty:
  route = llm
elif score >= tau AND intent_margin >= intent_floor AND capability_margin >= cap_floor:
  route = direct   # floors: treat +inf as satisfying
else:
  route = llm
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0–W2 | Prior waves | Spec / schemas / extract | Done through `9e7e243` |
| REQ-W3-01 | S3; L62–84 | Scorer computes `extract_confidence`; incomplete never `direct` | SF1 |
| REQ-W3-02 | W3; §8b | `RouteDecision` + `classify_and_route` | SF2 |
| REQ-W3-03 | §5e; §8a | TSV cols + `ROUTE_*` Settings | SF3 |
| REQ-W3-04 | INIT unit table | FakeEmbedder / injected Prediction fixtures for high/low/incomplete | F4 |
| REQ-W3-05 | Docs | S3 Met; as-built Done; Plan W3 Done | G1 |
| REQ-W4+ | W4–W6 | Ports / TUI / close | deferred |

---

## 2. Implementation phases

### Phase W0–W2 — **Done**

W0 Spec; W1 full-bank schemas; W2 extract + `rule_strength` @ `9e7e243`.

### Phase W3 — Confidence + route — **Done**

**GOAL-W3:** S3 Met — scorer + `RouteDecision` + route TSV; incomplete never `direct`; high/low fixtures pass.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Cut branch from W2 tip | `feature/INIT-INTENTIFIER-007-w3-route` from `9e7e243` | W3 |
| TASK-W3-02 | `RouteDecision` type + score helpers | Module importable; norm_margin / score / choose_route unit-tested | W3 |
| TASK-W3-03 | Settings `ROUTE_*` + `.env.example` | Defaults match contracts; config unit | W3 |
| TASK-W3-04 | `classify_and_route` | Returns filled RouteDecision (Q1A fields) | W3 |
| TASK-W3-05 | TSV §5e `extract_confidence` + `route` | Header + `append_run` + pipeline/batch log path | W3 |
| TASK-W3-06 | Route fixtures (incomplete / high / low) | S3 asserts green | W3 |
| TASK-W3-07 | Docs / trackers | INIT S3 Met; as-built; contracts live; Plan WorkManifest → W4 | W3 |
| TASK-W3-08 | Gate | `make check && make test`; optional `VERIFY_HF=0 verify_all` | W3 |

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/route/__init__.py` | create — exports |
| FILE-W3-02 | `src/intentifier/route/types.py` | create — `RouteDecision` |
| FILE-W3-03 | `src/intentifier/route/score.py` | create — margins, norm, score, `choose_route` |
| FILE-W3-04 | `src/intentifier/pipeline.py` | add `classify_and_route`; log §5e from route when logging |
| FILE-W3-05 | `src/intentifier/config.py` | `route_confidence_tau`, margin mins |
| FILE-W3-06 | `.env.example` | document `ROUTE_*` |
| FILE-W3-07 | `src/intentifier/logging_tsv.py` | columns + `append_run` kwargs |
| FILE-W3-08 | `src/intentifier/batch.py` | pass new TSV fields if logging args today |
| FILE-W3-09 | `tests/unit/test_route_score.py` | create — formula + floors + single top_k |
| FILE-W3-10 | `tests/unit/test_route_pipeline.py` | create — classify_and_route fixtures |
| FILE-W3-11 | `tests/unit/test_logging_tsv.py` / `test_pipeline.py` / `test_batch_summary.py` | header + cell asserts |
| FILE-W3-12 | `tests/unit/test_config.py` | ROUTE defaults / override |
| FILE-W3-13 | INIT / as-built / contracts §5e§8 / README / AGENTS / Plan | S3 Met; W3 Done |

**Do not touch (W3):** ToolPort, LlmPort, TUI result widgets for route, extract rule modules, classify ranking math.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `poetry run pytest tests/unit/test_route_score.py -q` | Formula, incomplete→llm, single top_k |
| TEST-W3-U2 | unit | `poetry run pytest tests/unit/test_route_pipeline.py -q` | `classify_and_route` high/low |
| TEST-W3-U3 | unit | `poetry run pytest tests/unit/test_logging_tsv.py tests/unit/test_pipeline.py tests/unit/test_batch_summary.py -q` | §5e columns |
| TEST-W3-U4 | unit | `make test` | Full regression |
| TEST-W3-C | check | `make check` | Lint/format |
| TEST-W3-V | verify (optional) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Aggregator |

#### Fixture matrix (TASK-W3-06)

| Case | Setup | Expect |
|------|--------|--------|
| Incomplete | `missing_required` non-empty | `route=llm` (ignore high score) |
| High direct | complete; large margins; `rule_strength≥0.9`; score≥τ | `route=direct` |
| Low llm | complete; tiny margins or weak strength; score&lt;τ | `route=llm` |
| Single top_k | `top_k` length 1; complete; strong | `route=direct` if score/floors ok |

### Phase W4–W6 — **Stub**

ToolPort → LlmPort+TUI → close.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W2 tip `9e7e243` (`rule_strength`) | W3 — **satisfied** |
| DEP-02 | Feasibility Q1A/Q2A locked | Scope |
| DEP-03 | TASK-W3-02/03 before TSV wire | Consistent thresholds |
| DEP-04 | W3 Done | W4 ToolPort uses `route=direct` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Scope creep to ports | Explicit OOS; Q1A placeholders only |
| RISK-02 | Stale `runs.tsv` headers | Upgrade note in contracts; recreate file |
| RISK-03 | TUI/batch callers miss new `append_run` kwargs | Default empty route cols; update all call sites |
| RISK-04 | Float formatting inconsistency | Serialize confidence like distances (`f"{x}"`) |

---

## 5. Out of scope (W3)

- `ToolPort` / `FakeToolPort` invoke (W4)
- `LlmPort` / `ask` / response phrasing / TUI route labels (W5)
- Changing extract rules or `rule_strength` bands
- Changing classify / hierarchy / centroids
- Requiring live HF for Done

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-007
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W4
waves:
  - id: W0
    tip: "453e440"
    status: done
  - id: W1
    tip: "0714e10"
    status: done
  - id: W2
    tip: "9e7e243"
    status: done
  - id: W3
    title: "[W3] Confidence + route"
    branch: feature/INIT-INTENTIFIER-007-w3-route
    status: done
    depends_on: [W2]
    base: "9e7e243"
  - id: W4
    title: "[W4] ToolPort direct path"
    status: next
    depends_on: [W3]
  - id: W5
    title: "[W5] LlmPort + response + TUI"
    status: planned
    depends_on: [W4]
  - id: W6
    title: "[W6] Close-out / ground-spec"
    status: planned
    depends_on: [W5]
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W0–W2, REQ-W3-01…05, REQ-W4+ |
| P2 Every REQ ≥1 TASK | PASS — TASK-W3-01…08 |
| P3 Every TASK has FILE or docs | PASS — FILE-W3-01…13 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name module + command | PASS — TEST-W3-U1…V |
| P6 No scope beyond Spec W3/S3 | PASS — ports/TUI OOS |
| P7 Feasibility blockers addressed | PASS — Q1A/Q2A locked; SF1–SF4 tasked |
| P8 Wave order / deps | PASS |
| P9 As-built / README in same PR | PASS — TASK-W3-07 |
| P10 Fresh agent can execute W3 | PASS — formula + fixture matrix |

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1–0.5 | 2026-07-27 | W0–W2 Done |
| 0.6 | 2026-07-27 | **W3 executable plan** — scorer + RouteDecision + TSV; Q1A/Q2A locked |
| 0.7 | 2026-07-27 | **W3 Done** — S3 Met; active_wave → W4 |
