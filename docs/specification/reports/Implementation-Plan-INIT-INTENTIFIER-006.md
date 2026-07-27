---
goal: INIT-INTENTIFIER-006 — W3 classify_and_extract + runs.tsv args
initiative: INIT-INTENTIFIER-006
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-006.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-006.md
adr: docs/specification/adr/ADR-005-constrained-arg-extract.md
---

# Implementation plan — INIT-INTENTIFIER-006

**Product lock:** W0–W3 **Done**. **Next:** W4 TUI args + missing display. Cara **out of INIT**.

**Active slice:** **W4** — TUI result pane (S5). W3 (S3–S4) closed this wave.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `6b59a4d` | **Done** |
| W1 | `8677db0` | **Done** — schema loaders |
| W2 | `cb9b4b4` | **Done** — extract + gold 60/60 |
| W3 | (this PR tip) | **Done** — `classify_and_extract` + TSV args |
| W4–W5 | — | Planned stubs |

### W3 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-006-w3-pipeline-tsv` from W2 tip `cb9b4b4` |
| TSV columns | Append after `total_ms`: `args_json`, `missing_required` (contracts §5d) |
| `args_json` | Compact JSON object of filled args (`json.dumps(args, separators=(",", ":"), sort_keys=True)`); `{}` when empty / skipped |
| `missing_required` | `;`.join of names in schema order; `""` when none / skipped |
| Non-slice intent (SF3) | **(B)** If `predicted_intent not in SLICE_INTENT_IDS`, **skip** `extract_args`; use empty `ArgsResult` placeholder (`intent_id`, `cara_action=""`, `args={}`, `missing_required=()`) |
| API (SF4) | Public `classify_and_extract(...) -> tuple[Prediction, ArgsResult]` |
| `classify_and_log` | Calls `classify_and_extract`, writes TSV including args cols, **returns `Prediction` only** (TUI-compatible) |
| Batch | After each classify, same extract/skip rule; pass args cols into `append_run` |
| `append_run` | New kwargs `args_json: str = "{}"`, `missing_required: str = ""` (or accept `ArgsResult` and format inside — prefer explicit str kwargs matching other fields) |
| Hierarchy / timings | **Unchanged** — do not modify `classify.py` math or INIT-004 scopes |
| Live verify header | **Defer** presence asserts to W4 (units cover S4). No new verify script |
| Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W2 | Spec | Spec + schema + extract/gold | — | **Done** |
| REQ-W3-01 | S3 / SF2 | Cut W3 branch from `cb9b4b4` | SF2 | W3 |
| REQ-W3-02 | S4 / §5d | Extend `TSV_COLUMNS` / `HEADER` / `append_run` with args cols | — | W3 |
| REQ-W3-03 | S3 / SF4 | Implement `classify_and_extract`; wire `classify_and_log` | SF4 | W3 |
| REQ-W3-04 | SF3 B | Non-slice → skip extract; empty args TSV fields | SF3 | W3 |
| REQ-W3-05 | S4 | Batch path writes args cols | — | W3 |
| REQ-W3-06 | G2 | Update unit + TUI Pilot `append_run` call sites / defaults | G2 | W3 |
| REQ-W3-07 | S3–S4 | Units: mocked classify→extract + TSV header/row asserts | — | W3 |
| REQ-W3-08 | G1 / G5 / P9 | INIT W3 Done; S3–S4 Met; contracts §5d live; as-built; tests README | G1/G5 | W3 |
| REQ-W3-09 | V1 | Regression gate green (no new verify required) | V1 | W3 |
| REQ-W3-10 | Plan | WorkManifest W3 Done; `active_wave` → W4 | SF1 | W3 |
| REQ-W4-* … | S5–S6 | TUI display → close | — | **Stub** |

---

## 2. Implementation phases

### Phase W0–W2 — **DONE**

W2 tip `cb9b4b4`: `extract_args`, rules, gold 60/60, S1–S2 Met.

---

### Phase W3 — Pipeline + TSV (**ACTIVE**)

**GOAL-W3:** S3–S4 Met — library classify→extract; `runs.tsv` logs `args_json` + `missing_required` for type/select/random/batch paths that use `append_run`. No TUI args UI.

**Branch:** `feature/INIT-INTENTIFIER-006-w3-pipeline-tsv` (from `cb9b4b4`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Cut branch from W2 tip | HEAD is w3 branch; contains `cb9b4b4` | w3 |
| TASK-W3-02 | Add `args_json`, `missing_required` to `TSV_COLUMNS` / `HEADER` / `append_run` | Header ends with those cols; kwargs default safe | w3 |
| TASK-W3-03 | Helper `_empty_args_result(intent_id)` + `_format_args_fields(ArgsResult) -> (args_json, missing_required)` | Unit-testable | w3 |
| TASK-W3-04 | `classify_and_extract` — classify then extract or skip; return `(Prediction, ArgsResult)` | Importable; does not change classify math | w3 |
| TASK-W3-05 | `classify_and_log` — use extract path; `append_run` with args cols; return Prediction | Existing TUI call sites still type-check | w3 |
| TASK-W3-06 | `run_batch` — extract/skip after classify; pass args cols | Batch TSV has new cols | w3 |
| TASK-W3-07 | Fix Pilot/unit helpers that call `append_run` (add kwargs or rely on defaults) | `make test` green | w3 |
| TASK-W3-08 | Units: logging header order; pipeline mocked classify returns slice intent → non-empty args; non-slice → `{}` / `""`; batch optional assert | pytest green | w3 |
| TASK-W3-09 | Docs: INIT W3 Done; S3–S4 Met; contracts §5d **live** + intro; as-built Done rows; tests README; locked non-slice note on INIT | Docs aligned | w3 |
| TASK-W3-10 | Gate | Commands below green | w3 |
| TASK-W3-11 | WorkManifest W3 Done; active_wave W4 | Plan updated | w3 |

#### API sketch (TASK-W3-03–05)

```python
# pipeline.py
def classify_and_extract(...) -> tuple[Prediction, ArgsResult]:
    prediction = classify(...)
    if prediction.intent_id in SLICE_INTENT_IDS:
        args_result = extract_args(text, prediction.intent_id)  # or bank from session later
    else:
        args_result = ArgsResult(
            intent_id=prediction.intent_id,
            cara_action="",
            args={},
            missing_required=(),
        )
    return prediction, args_result

def classify_and_log(...) -> Prediction:
    prediction, args_result = classify_and_extract(...)
    args_json, missing = format_args_for_tsv(args_result)
    append_run(..., total_ms=..., args_json=args_json, missing_required=missing)
    return prediction
```

`format_args_for_tsv`:

- `args_json = json.dumps(args_result.args, separators=(",", ":"), sort_keys=True)`
- `missing_required = ";".join(args_result.missing_required)`

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/logging_tsv.py` | edit — columns + `append_run` kwargs |
| FILE-W3-02 | `src/intentifier/pipeline.py` | edit — `classify_and_extract` + log wiring |
| FILE-W3-03 | `src/intentifier/batch.py` | edit — extract + args cols |
| FILE-W3-04 | `tests/unit/test_logging_tsv.py` | edit — header/row new cols |
| FILE-W3-05 | `tests/unit/test_pipeline.py` | edit — extract orchestration + TSV |
| FILE-W3-06 | `tests/unit/test_batch_summary.py` | edit — args cols if asserts header/row |
| FILE-W3-07 | `tests/unit/test_tui_type.py` / `test_tui_select_random.py` | edit — `append_run` fakes if required kwargs |
| FILE-W3-08 | `docs/specification/product/INIT-INTENTIFIER-006.md` | edit — W3 Done; S3–S4 Met; non-slice lock; rev |
| FILE-W3-09 | `docs/specification/product/03-data-contracts.md` | edit — §5d live; intro |
| FILE-W3-10 | `docs/specification/as-built/implementation-status.md` | edit — W3 rows Done |
| FILE-W3-11 | `tests/README.md` | edit — feature map |
| FILE-W3-12 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-006.md` | edit — WorkManifest |
| FILE-W3-13 | `AGENTS.md` / spec README | edit — W3 Done pointer |

**Out of W3:** TUI widgets showing args/missing; Cara execute; changing extract rules/gold; new verify scripts; absolute latency asserts; cosine re-tests.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `poetry run pytest tests/unit/test_logging_tsv.py -q` | S4 columns |
| TEST-W3-U2 | unit | `poetry run pytest tests/unit/test_pipeline.py -q` | S3 orchestration |
| TEST-W3-U3 | unit | `poetry run pytest tests/unit/test_batch_summary.py -q` | batch TSV parity |
| TEST-W3-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W3-09 |

Suggested cases:

1. Header includes `args_json` after `total_ms` then `missing_required`
2. Mocked classify → `distance` + text in gold → TSV `args_json` matches `extract_args` / non-empty
3. Mocked classify → `music_play` (non-slice) → `args_json={}` and empty missing
4. `classify_and_log` return type remains `Prediction`
5. **Do not** re-assert cosine formula or gold suite (W2 owns gold)

#### Docs checklist (TASK-W3-09)

| Doc | Change |
|-----|--------|
| INIT-006 | W3 **Done**; S3–S4 **Met**; locked non-slice skip; rev 0.4 |
| contracts §5d | **live** (W3+); intro line fix |
| as-built product | classify_and_extract + TSV args **Done** |
| as-built matrix | unit-tested **yes**; live-verified **no** or n/a (deferred) |
| tests/README.md | Feature map W3 Done |
| AGENTS / spec README | W3 Done; Planned W4–W5 |

---

### Phase W4 — TUI display (**STUB**)

**GOAL-W4:** S5 — Type/Select/Random show args + missing; optional live header asserts.

### Phase W5 — Close-out (**STUB**)

**GOAL-W5:** S6 — Done flips; `/ground-spec`.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W2 tip `cb9b4b4` (`extract_args`, slice lock) | W3 orchestration |
| DEP-02 | W3 Done (TSV + pipeline) | W4 TUI display |
| DEP-03 | W4 Done | W5 close |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Non-slice extract raises and breaks probes | SF3 B skip |
| RISK-02 | TUI breaks if return type changes | `classify_and_log` still returns Prediction |
| RISK-03 | Call-site kwargs miss → TypeError | Defaults on `append_run`; grep all callers |
| RISK-04 | Stale local `runs.tsv` header | Contracts upgrade note |

---

## 5. Out of scope (W3)

- TUI args / missing labels (W4)
- Live verify header presence (deferred)
- Cara tool execute / formatter
- Extract rule / gold changes
- Hierarchy / centroid / timing scope changes

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-006
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W4
waves:
  - id: W0
    tip: "6b59a4d"
    status: done
  - id: W1
    tip: "8677db0"
    status: done
  - id: W2
    tip: "cb9b4b4"
    status: done
  - id: W3
    title: "[W3] classify_and_extract + runs.tsv args"
    branch: feature/INIT-INTENTIFIER-006-w3-pipeline-tsv
    status: done
    depends_on: [W2]
    base: "cb9b4b4"
  - id: W4
    title: "[W4] TUI args + missing display"
    branch: feature/INIT-INTENTIFIER-006-w4-tui-args
    status: next
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-006-w5-close
    status: planned
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | W3 REQ-W3-01…10; prior Done; W4–W5 stub |
| P2 | PASS | TASK-W3-01…11 |
| P3 | PASS | FILE-W3-01…13 |
| P4 | PASS | Done when on every TASK |
| P5 | PASS | TEST-W3-U1/U2/U3/G |
| P6 | PASS | No TUI args UI / Cara |
| P7 | PASS | SF3=B, SF4 public extract API, live verify deferred |
| P8 | PASS | DEP + WorkManifest |
| P9 | PASS | TASK-W3-09 docs same PR |
| P10 | PASS | Fresh agent can execute W3 from this file |
