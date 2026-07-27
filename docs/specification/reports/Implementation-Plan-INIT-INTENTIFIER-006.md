---
goal: INIT-INTENTIFIER-006 — W4 TUI args + missing display
initiative: INIT-INTENTIFIER-006
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-006.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-006.md
adr: docs/specification/adr/ADR-005-constrained-arg-extract.md
---

# Implementation plan — INIT-INTENTIFIER-006

**Product lock:** W0–W4 **Done**. **Next:** W5 close-out / ground-spec. Cara **out of INIT**.

**Active slice:** **W5** — S6 Done flips. W4 (S5) closed this wave.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `6b59a4d` | **Done** |
| W1 | `8677db0` | **Done** — schema loaders |
| W2 | `cb9b4b4` | **Done** — extract + gold 60/60 |
| W3 | `6e29af5` | **Done** — `classify_and_extract` + TSV args |
| W4 | (this PR tip) | **Done** — TUI args + missing |
| W5 | — | Planned stub |

### W4 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-006-w4-tui-args` from W3 tip `6e29af5` |
| ArgsResult delivery (SF2) | **(A)** Change `classify_and_log` → `tuple[Prediction, ArgsResult]`; screens unpack; no double extract/log |
| Widget ids (SF3) | `#result-args`, `#result-missing` on Type / Select / Random (after timing / before or after top3 — prefer **after** `result-classify-ms`, **before** `result-top3`) |
| Display format (SF3) | Shared helper → full Static lines: `args: k=v; k=v` (sorted keys) and `missing_required: a;b` |
| Empty / non-slice (SF4) | Always show widgets; use `args: (none)` and `missing_required: (none)` when empty |
| `cara_action` / `unused_spans` | **Not** shown in W4 (S5 wording is args + missing only) |
| Batch UI | **Unchanged** — TSV already logs args (W3); no Batch result-pane widgets |
| Live verify (SF5) | Extend type + select/random: label **prefix** presence (`args:` / `missing_required:`); TSV header includes `args_json` + `missing_required`. Batch verify: header cols only. No gold/cosine asserts |
| Overlap (V1) | Unit Pilot asserts **mocked** args/missing text; live asserts prefixes / header only |
| Hierarchy / extract rules | **Unchanged** |
| Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W3 | Spec | Spec + schema + extract + pipeline/TSV | — | **Done** |
| REQ-W4-01 | S5 / SF1 | Cut W4 branch from `6e29af5` | SF1 | W4 |
| REQ-W4-02 | SF2 | `classify_and_log` returns `(Prediction, ArgsResult)` | SF2 | W4 |
| REQ-W4-03 | SF3 | Shared `format_args_display(ArgsResult) -> tuple[str, str]` (args line, missing line) | SF3 | W4 |
| REQ-W4-04 | S5 / SF3–SF4 | Type / Select / Random: widgets + show formatted args/missing | SF3/SF4 | W4 |
| REQ-W4-05 | G1 / V1 | Pilot units: mocked ArgsResult → widget text (slice + empty/non-slice) | V1 | W4 |
| REQ-W4-06 | SF5 | Live verify: label prefixes + TSV header cols (type/select/random; batch header) | SF5 | W4 |
| REQ-W4-07 | G1/G2/V2 | INIT W4 Done; S5 Met; contracts §7 TUI live; as-built; tests README | V2 | W4 |
| REQ-W4-08 | V1 | Regression gate green | — | W4 |
| REQ-W4-09 | Plan | WorkManifest W4 Done; `active_wave` → W5 | SF1 | W4 |
| REQ-W5-* | S6 | Close-out / ground-spec | — | **Stub** |

---

## 2. Implementation phases

### Phase W0–W3 — **Done**

See prior commits / closed waves. Library extract + `runs.tsv` args live; TUI still Prediction-only display.

### Phase W4 — TUI display (**ACTIVE**)

**GOAL-W4:** S5 Met — Type / Select / Random show filled args and missing-required after classify. Live verifies assert label prefixes + TSV args header cols. No Batch arg UI; no Cara.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Cut branch from W3 tip | HEAD is w4 branch; contains `6e29af5` | w4 |
| TASK-W4-02 | Change `classify_and_log` return to `tuple[Prediction, ArgsResult]` | Signature + callers updated; still single extract/log | w4 |
| TASK-W4-03 | Add `format_args_display` (empty → `(none)`) | Unit covers filled + empty | w4 |
| TASK-W4-04 | Type screen: widgets + unpack tuple + update Static | Pilot sees args/missing labels | w4 |
| TASK-W4-05 | Select screen: same | Pilot green | w4 |
| TASK-W4-06 | Random screen: same | Pilot green | w4 |
| TASK-W4-07 | Update `test_pipeline.py` for tuple return | Assertions unpack / still check TSV | w4 |
| TASK-W4-08 | Update TUI Pilot fakes + assert widget text (slice + empty) | `test_tui_type` / `test_tui_select_random` green | w4 |
| TASK-W4-09 | Extend `verify_tui_type_classify` + `verify_tui_select_random` (labels + header); `verify_batch_benchmark_tsv` header | Presence-only; SKIP under `VERIFY_HF=0` | w4 |
| TASK-W4-10 | Docs: INIT W4 Done / S5 Met / rev; contracts §7 TUI live; as-built Done; tests README; AGENTS / spec README | Docs aligned | w4 |
| TASK-W4-11 | Gate | Commands below green | w4 |
| TASK-W4-12 | WorkManifest W4 Done; active_wave W5 | Plan updated | w4 |

#### API / display sketch (TASK-W4-02–06)

```python
def classify_and_log(...) -> tuple[Prediction, ArgsResult]:
    prediction, args_result = classify_and_extract(...)
    # append_run with format_args_for_tsv(args_result) — unchanged
    return prediction, args_result


def format_args_display(args_result: ArgsResult) -> tuple[str, str]:
    if args_result.args:
        body = "; ".join(f"{k}={args_result.args[k]}" for k in sorted(args_result.args))
        args_line = f"args: {body}"
    else:
        args_line = "args: (none)"
    if args_result.missing_required:
        missing_line = "missing_required: " + ";".join(args_result.missing_required)
    else:
        missing_line = "missing_required: (none)"
    return args_line, missing_line
```

Screen worker:

```python
prediction, args_result = classify_and_log(...)
self.app.call_from_thread(self._show_prediction, prediction, args_result)
```

`_show_prediction` updates existing fields plus:

```python
args_line, missing_line = format_args_display(args_result)
self.query_one("#result-args", Static).update(args_line)
self.query_one("#result-missing", Static).update(missing_line)
```

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `src/intentifier/pipeline.py` | edit — `classify_and_log` return type |
| FILE-W4-02 | `src/intentifier/tui/format_args.py` | create — `format_args_display` |
| FILE-W4-03 | `src/intentifier/tui/screens/type.py` | edit — widgets + show |
| FILE-W4-04 | `src/intentifier/tui/screens/select.py` | edit — widgets + show |
| FILE-W4-05 | `src/intentifier/tui/screens/random.py` | edit — widgets + show |
| FILE-W4-06 | `tests/unit/test_format_args.py` | create — formatter units |
| FILE-W4-07 | `tests/unit/test_pipeline.py` | edit — tuple return |
| FILE-W4-08 | `tests/unit/test_tui_type.py` | edit — fakes + widget asserts |
| FILE-W4-09 | `tests/unit/test_tui_select_random.py` | edit — fakes + widget asserts |
| FILE-W4-10 | `tests/verify/verify_tui_type_classify.py` | edit — labels + header |
| FILE-W4-11 | `tests/verify/verify_tui_select_random.py` | edit — labels + header |
| FILE-W4-12 | `tests/verify/verify_batch_benchmark_tsv.py` | edit — header `args_json` / `missing_required` |
| FILE-W4-13 | `docs/specification/product/INIT-INTENTIFIER-006.md` | edit — W4 Done; S5 Met; locked TUI API; rev |
| FILE-W4-14 | `docs/specification/product/03-data-contracts.md` | edit — §7 TUI live; intro |
| FILE-W4-15 | `docs/specification/as-built/implementation-status.md` | edit — TUI args Done; verify matrix |
| FILE-W4-16 | `tests/README.md` | edit — feature map + Initiatives blurb |
| FILE-W4-17 | `AGENTS.md` / `docs/specification/README.md` | edit — W4 Done pointer |
| FILE-W4-18 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-006.md` | edit — WorkManifest |

**Out of W4:** Batch rich arg UI; Cara execute; extract rule/gold changes; shared result-pane refactor (optional G3 — skip unless cheap); W5 ground-spec / INIT Done; cosine re-tests.

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U1 | unit | `poetry run pytest tests/unit/test_format_args.py -q` | SF3/SF4 format |
| TEST-W4-U2 | unit | `poetry run pytest tests/unit/test_pipeline.py -q` | tuple return + TSV |
| TEST-W4-U3 | unit | `poetry run pytest tests/unit/test_tui_type.py tests/unit/test_tui_select_random.py -q` | S5 Pilot |
| TEST-W4-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W4-08 |

**Pilot acceptance (examples):**

1. Mocked slice ArgsResult `{destination: Mysore}` → `#result-args` contains `args: destination=Mysore`; `#result-missing` is `missing_required: (none)`
2. Mocked empty / non-slice → both `(none)`
3. Live (when HF on): after Done, widgets contain `args:` and `missing_required:` prefixes; TSV header has new cols

#### Docs checklist (TASK-W4-10)

| Doc | Flip |
|-----|------|
| INIT-006 | W4 **Done**; S5 **Met**; lock tuple return + widget/format; rev 0.4 (W3) + 0.5 (W4) if missing |
| contracts §7 | TUI **live** (W4+); intro line |
| as-built product | TUI args + missing **Done** |
| as-built matrix | unit yes; live skip-or-pass |
| tests/README.md | Feature map W4 Done; Initiatives “W4 Done; W5 Planned” |
| AGENTS / spec README | W4 Done; Planned W5 |

### Phase W5 — Close-out (**STUB**)

**GOAL-W5:** S6 — as-built INIT-006 Done; `/ground-spec`; Active INIT → none.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W3 tip `6e29af5` (`classify_and_extract`, TSV args, non-slice skip) | W4 TUI display |
| DEP-02 | W4 Done | W5 close |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Tuple return breaks Pilot fakes / typed unpack | Grep `classify_and_log`; update all call sites in TASK-W4-02/07/08 |
| RISK-02 | Live probe predicts non-slice → empty args | Assert prefixes only in verify; unit covers `(none)` |
| RISK-03 | Triplicate screen drift | Shared `format_args_display`; keep show logic parallel (no mandatory shared mixin) |
| RISK-04 | Stale local `runs.tsv` header | Contracts upgrade note; header asserts fail until recreate |

---

## 5. Out of scope (W4)

- Batch rich arg / missing UI
- Live Cara tool execute / formatter
- Extract rule or gold changes
- Showing `cara_action` / `unused_spans`
- Hierarchy / centroid / timing scope changes
- Full INIT Done / ground-spec (W5)
- New verify scripts (extend existing only)

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-006
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W5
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
    tip: "6e29af5"
    title: "[W3] classify_and_extract + runs.tsv args"
    branch: feature/INIT-INTENTIFIER-006-w3-pipeline-tsv
    status: done
    depends_on: [W2]
  - id: W4
    title: "[W4] TUI args + missing display"
    branch: feature/INIT-INTENTIFIER-006-w4-tui-args
    status: done
    depends_on: [W3]
    base: "6e29af5"
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-006-w5-close
    status: next
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | W4 REQ-W4-01…09; prior Done; W5 stub |
| P2 | PASS | TASK-W4-01…12 |
| P3 | PASS | FILE-W4-01…18 |
| P4 | PASS | Done when on every TASK |
| P5 | PASS | TEST-W4-U1/U2/U3/G |
| P6 | PASS | No Cara / Batch UI / extract changes |
| P7 | PASS | SF2=A, SF3/SF4 format, SF5 live presence |
| P8 | PASS | DEP + WorkManifest |
| P9 | PASS | TASK-W4-10 docs same PR |
| P10 | PASS | Fresh agent can execute W4 from this file |
