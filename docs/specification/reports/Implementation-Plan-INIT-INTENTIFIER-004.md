---
goal: INIT-INTENTIFIER-004 — W3 TUI embed/classify timing display
initiative: INIT-INTENTIFIER-004
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-004.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-004.md
---

# Implementation plan — INIT-INTENTIFIER-004

**Product lock:** W0–W3 **Done** (Spec; Prediction; TSV; TUI timings). Verify scrub (W4) and close-out (W5) remain next.

**Active slice:** **W3 complete** — next expand W4 when coding.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `9321de7` | Done |
| W1 | `31de4d7` | Done — Prediction timings |
| W2 | `63dc611` | Done — `runs.tsv` timing columns |
| W3 | (this PR) | **Done** — TUI timing display |
| W4–W5 | — | Stub |

### W3 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Display fields | **`embed_ms` + `classify_ms` only** — do **not** show `total_ms` on TUI (log-only) |
| Labels | `embed_ms: …` and `classify_ms: …` (match existing `predicted_intent:` style) |
| Format | Shared `format_latency_ms(ms: float) -> str`: if `ms < 0.1` → 3 fractional digits + ` ms`; else 1 fractional digit + ` ms` (INIT Precision) |
| Widget ids | `#result-embed-ms`, `#result-classify-ms` on Type / Select / Random |
| Placement | After distance / with other result Statics (after `#result-distance` or after top3 — prefer **after `#result-distance`**, before top3) |
| Error path | Leave timing Statics empty / unchanged on classify error (no invented zeros) |
| Helper location | `src/intentifier/tui/format_latency.py` (or `tui/latency.py`) — imported by the three screens |
| Verify | **Pilot-unit-first**; **no** new verify script; **no** timing label asserts in `verify_tui_*` this wave (defer to W4) |
| Fixtures | Use non-trivial timings in Pilot mocks (e.g. `12.3` and `0.045`) so both format branches are visible |
| As-built | W3 **Done**; matrix unit-tested=yes (live still no until W4) |
| Feature map | Add TUI timing display row in `tests/README.md` |
| Branch | `feature/INIT-INTENTIFIER-004-w3-tui-timing` from W2 tip `63dc611` |
| Gate | `make check && make test` |
| Out of W3 | Batch screen timings; Home history; cold-start README (W5); absolute ms asserts |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W2 | — | Spec + Prediction + TSV timings | — | **Done** |
| REQ-W3-01 | S3 / SF1 | Type / Select / Random show embed + classify timings | SF1 | W3 |
| REQ-W3-02 | Precision / SF2 | Shared `format_latency_ms` with 1-digit / `<0.1`→3-digit rules | SF2 | W3 |
| REQ-W3-03 | W3 unit | Pilot asserts label substrings on all three screens | V1 | W3 |
| REQ-W3-04 | G4 | Format unit covers both precision branches | G4 | W3 |
| REQ-W3-05 | Docs | As-built W3 Done; INIT revision; feature map row | G2/G3 | W3 |
| REQ-W3-06 | Gate | `make check && make test` green | — | W3 |

---

## 2. Implementation phases

### Phase W0–W2 — **DONE**

Not re-executed. W2 tip `63dc611`: timings on `Prediction` and `runs.tsv`.

---

### Phase W3 — TUI timing display (**DONE**)

**GOAL-W3:** After a successful classify on Type / Select / Random, result panes show formatted `embed_ms` and `classify_ms`. Units prove labels via Pilot + format helper. **No** Batch UI; **no** live verify timing asserts.

**Branch:** `feature/INIT-INTENTIFIER-004-w3-tui-timing` (from `63dc611`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Add `format_latency_ms(ms: float) -> str` per locked rules | Unit covers `12.3` → `12.3 ms`, `0.045` → `0.045 ms`, `0.0` → `0.000 ms` | w3 |
| TASK-W3-02 | Type screen: widgets `#result-embed-ms`, `#result-classify-ms`; `_show_prediction` updates them | Pilot sees labels | w3 |
| TASK-W3-03 | Select screen: same | Pilot sees labels | w3 |
| TASK-W3-04 | Random screen: same | Pilot sees labels | w3 |
| TASK-W3-05 | Update Pilot fixtures to non-trivial timings; assert `embed_ms:` / `classify_ms:` (and formatted values) in `test_tui_type.py` + `test_tui_select_random.py` | TEST-W3-U* green | w3 |
| TASK-W3-06 | Docs: as-built W3 Done + matrix; INIT W3 Done revision; `tests/README.md` feature-map row | Rows accurate | w3 |
| TASK-W3-07 | Gate | Commands below green | w3 |

#### Format sketch (TASK-W3-01)

```text
def format_latency_ms(ms: float) -> str:
    if ms < 0.1:
        return f"{ms:.3f} ms"
    return f"{ms:.1f} ms"
```

Display lines:

```text
embed_ms: {format_latency_ms(prediction.embed_ms)}
classify_ms: {format_latency_ms(prediction.classify_ms)}
```

#### `_show_prediction` sketch (TASK-W3-02…04)

```text
# after result-distance update:
self.query_one("#result-embed-ms", Static).update(
    f"embed_ms: {format_latency_ms(prediction.embed_ms)}"
)
self.query_one("#result-classify-ms", Static).update(
    f"classify_ms: {format_latency_ms(prediction.classify_ms)}"
)
```

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/tui/format_latency.py` | create — `format_latency_ms` |
| FILE-W3-02 | `src/intentifier/tui/screens/type.py` | edit — widgets + show |
| FILE-W3-03 | `src/intentifier/tui/screens/select.py` | edit — widgets + show |
| FILE-W3-04 | `src/intentifier/tui/screens/random.py` | edit — widgets + show |
| FILE-W3-05 | `tests/unit/test_format_latency.py` | create — precision branches |
| FILE-W3-06 | `tests/unit/test_tui_type.py` | edit — fixture timings + asserts |
| FILE-W3-07 | `tests/unit/test_tui_select_random.py` | edit — fixture timings + asserts |
| FILE-W3-08 | `docs/specification/as-built/implementation-status.md` | W3 Done + matrix |
| FILE-W3-09 | `docs/specification/product/INIT-INTENTIFIER-004.md` | W3 Done + revision |
| FILE-W3-10 | `tests/README.md` | feature map TUI timing row |
| FILE-W3-11 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-004.md` | WorkManifest W3 |

**Out of W3:** Batch screen timing widgets; `verify_tui_*` / TSV header live asserts (W4); `total_ms` on TUI; cold-start README; Home latency history.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U1 | unit | `poetry run pytest tests/unit/test_format_latency.py -v` | precision branches |
| TEST-W3-U2 | unit | `poetry run pytest tests/unit/test_tui_type.py tests/unit/test_tui_select_random.py -v` | Pilot labels |
| TEST-W3-U3 | unit | `make test` | no regressions |
| TEST-W3-G | gate | `make check && make test` | REQ-W3-06 |
| TEST-W3-V | verify (optional smoke) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | no break; **no** timing label asserts |

**Overlap:** Assert **label presence** / formatted fixture strings only. Do not re-assert cosine, hierarchy, TSV schema, or absolute HF ms.

**PR checklist:** Initiative `INIT-INTENTIFIER-004`; Spec `docs/specification/product/INIT-INTENTIFIER-004.md`; Verify: `make check && make test`.

---

### Phase W4–W5 — STUB

| Wave | Goal |
|------|------|
| W4 | `verify_all` scrub; optional timing labels in `verify_tui_*` + TSV header asserts |
| W5 | Close-out / ground-spec; optional cold-start README note |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W2 | TSV + Prediction timings @ `63dc611` | Display same values already logged |
| DEP-branch | `feature/INIT-INTENTIFIER-004-w3-tui-timing` | Clean W3 PR |
| DEP-W4 | W3 UI labels live | Optional live verify asserts |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Format drift across three screens | Single helper TASK-W3-01 |
| RISK-02 | Scope creep to Batch / total_ms / verify | Explicit out-of-W3 |
| RISK-03 | `0.0` fixtures hide format branches | Non-trivial Pilot fixtures (G4) |
| RISK-04 | Live verify asserts absolute ms | Labels only; defer live to W4 |

---

## 5. Out of scope (W3)

- Batch TUI timing display
- Showing `total_ms` in result panes
- New or updated `verify_*` timing asserts (W4)
- Cold-start documentation (W5)
- Home-screen latency history / dashboards
- Absolute latency SLOs

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-004
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W4
waves:
  - id: W0
    tip: "9321de7"
    status: done
  - id: W1
    branch: feature/INIT-INTENTIFIER-004-w1-timing-prediction
    tip: "31de4d7"
    status: done
  - id: W2
    branch: feature/INIT-INTENTIFIER-004-w2-tsv-timing
    tip: "63dc611"
    status: done
    depends_on: [W1]
  - id: W3
    title: "[W3] TUI timing display"
    branch: feature/INIT-INTENTIFIER-004-w3-tui-timing
    status: done
    depends_on: [W2]
  - id: W4
    title: "[W4] Batch / verify_all scrub"
    branch: feature/INIT-INTENTIFIER-004-w4-batch-verify
    status: stub
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-004-w5-close
    status: stub
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 Every wave/section ≥1 REQ | PASS | REQ-W3-01…06; W0–W2 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W3-01…07 |
| P3 Every TASK has FILE paths | PASS | FILE-W3-01…11 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W3-U1/U2/U3/G (+ optional V) |
| P6 No scope beyond INIT | PASS | Batch/total/verify deferred |
| P7 Feasibility blockers addressed | PASS | SF1 embed+classify; SF2 helper; V1 Pilot-first; SF3 branch |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W3-06 |
| P10 Self-contained for fresh agent | PASS | Sketch + widget ids + gate |
