---
goal: INIT-INTENTIFIER-004 — W4 verify_all scrub + live timing presence asserts
initiative: INIT-INTENTIFIER-004
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-004.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-004.md
---

# Implementation plan — INIT-INTENTIFIER-004

**Product lock:** W0–W4 **Done** (Spec; Prediction; TSV; TUI; verify presence). Close-out / ground-spec remain **W5**.

**Active slice:** **W4 complete** — next expand W5 when closing.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `9321de7` | Done |
| W1 | `31de4d7` | Done — Prediction timings |
| W2 | `63dc611` | Done — `runs.tsv` timing columns |
| W3 | `e3f06b6` | Done — TUI timing display |
| W4 | (this PR) | **Done** — verify presence asserts |
| W5 | — | Stub |

### W4 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Product code | **No** `src/` changes unless verify exposes a bug |
| Live asserts | **Yes** — presence-only (not scrub-without-asserts) |
| TSV header | Assert `embed_ms`, `classify_ms`, and `total_ms` in header for verifies that already check `runs.tsv` header |
| TUI labels | Assert `embed_ms:` and `classify_ms:` substrings on Type / Select / Random result widgets |
| Absolute ms | **Forbidden** — no numeric latency budgets |
| `verify_tui_batch_summary` | **No** timing asserts (script does not read `runs.tsv` header today) |
| Required gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |
| HF live | **Optional** — do not block W4 Done on MiniLM |
| As-built | Flip latency TSV + TUI matrix to `live-verified=skip-or-pass`; note W4 |
| Feature map | Replace “deferred to W4” with verify script names / PASS-or-SKIP |
| INIT | W4 Done revision; Status remains not fully **Done** (W5) |
| Branch | `feature/INIT-INTENTIFIER-004-w4-batch-verify` from W3 tip `e3f06b6` |
| Out of W4 | Batch TUI timing widgets; INIT Status Done; ground-spec; cold-start README (W5) |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W3 | — | Spec + Prediction + TSV + TUI | — | **Done** |
| REQ-W4-01 | SF1 / S4 | Batch + TUI verifies assert timing cols in `runs.tsv` header | SF1 | W4 |
| REQ-W4-02 | SF1 / S3 | Type + Select/Random verifies assert `embed_ms:` / `classify_ms:` labels | SF1 | W4 |
| REQ-W4-03 | W4 row / SF2 | `verify_all` green under `VERIFY_HF=0` | SF2 | W4 |
| REQ-W4-04 | G2 | As-built matrix live columns + feature map updated | G2 | W4 |
| REQ-W4-05 | Docs | INIT W4 Done revision (not initiative Done) | G3 | W4 |
| REQ-W4-06 | Gate | Full W4 gate command green | SF2 | W4 |

---

## 2. Implementation phases

### Phase W0–W3 — **DONE**

Not re-executed. W3 tip `e3f06b6`: timings on Prediction, `runs.tsv`, and Type/Select/Random UI.

---

### Phase W4 — Verify scrub + live presence asserts (**DONE**)

**GOAL-W4:** Existing verifies prove timing **fields present** (TSV header and/or TUI labels) under SKIP-or-PASS; as-built live columns flip; `verify_all` green. **No** initiative close.

**Branch:** `feature/INIT-INTENTIFIER-004-w4-batch-verify` (from `e3f06b6`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | `verify_batch_benchmark_tsv`: after capability header check, require `embed_ms`, `classify_ms`, `total_ms` in header | FAIL message if missing; PASS path unchanged otherwise | w4 |
| TASK-W4-02 | `verify_tui_type_classify`: assert `embed_ms:` / `classify_ms:` on result widgets; assert three timing cols in TSV header | Same | w4 |
| TASK-W4-03 | `verify_tui_select_random`: same for select + random screens + TSV header | Same | w4 |
| TASK-W4-04 | Confirm `verify_tui_batch_summary` unchanged (no `runs.tsv` header read) | No edit unless plan changes | w4 |
| TASK-W4-05 | As-built: latency TSV + TUI rows `live-verified=skip-or-pass`; harness note W4 | Rows accurate | w4 |
| TASK-W4-06 | `tests/README.md`: feature-map verify column points at scripts; drop “deferred to W4” | Aligned | w4 |
| TASK-W4-07 | INIT: W4 Done revision; Status still open for W5 | Docs accurate | w4 |
| TASK-W4-08 | Gate | Commands below green | w4 |

#### Assert sketch (presence-only)

```text
# TSV header (batch / type / select-random verifies):
for col in ("embed_ms", "classify_ms", "total_ms"):
    if col not in header_line:
        FAIL(f"missing {col} in header")

# TUI widgets (type / select / random):
if "embed_ms:" not in str(screen.query_one("#result-embed-ms").render()):
    FAIL(...)
if "classify_ms:" not in str(screen.query_one("#result-classify-ms").render()):
    FAIL(...)
# Do NOT parse or bound the numeric ms value.
```

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `tests/verify/verify_batch_benchmark_tsv.py` | edit — timing header asserts |
| FILE-W4-02 | `tests/verify/verify_tui_type_classify.py` | edit — labels + TSV header |
| FILE-W4-03 | `tests/verify/verify_tui_select_random.py` | edit — labels + TSV header |
| FILE-W4-04 | `docs/specification/as-built/implementation-status.md` | edit — live columns + notes |
| FILE-W4-05 | `tests/README.md` | edit — feature map |
| FILE-W4-06 | `docs/specification/product/INIT-INTENTIFIER-004.md` | edit — W4 Done revision |
| FILE-W4-07 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-004.md` | WorkManifest W4 |

**Out of W4:** `src/` product changes (unless bugfix); Batch TUI timing widgets; `verify_tui_batch_summary` timing asserts; INIT Status **Done**; ground-spec; cold-start README; absolute ms checks.

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U | unit | `make test` | no regressions (no new units required) |
| TEST-W4-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | SKIP/PASS; timing asserts run on HF scripts only when not SKIP — under HF=0 those scripts SKIP before asserts (acceptable); when HF enabled, asserts fire |
| TEST-W4-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W4-06 |
| TEST-W4-V-opt | verify optional | `poetry run python -m tests.verify.verify_all` (HF on) | live PASS if env allows |

**Note on SKIP:** Under `VERIFY_HF=0`, HF-gated verifies exit early with SKIP and never hit new asserts. That still satisfies “SKIP verifies still green.” Presence asserts are exercised whenever `VERIFY_HF` enables those scripts (optional) and remain correct for future HF runs.

**Overlap:** Assert **presence** of column names / label prefixes only. Do not re-assert cosine, hierarchy, format_latency math, or ms magnitudes.

**PR checklist:** Initiative `INIT-INTENTIFIER-004`; Spec `docs/specification/product/INIT-INTENTIFIER-004.md`; Verify: `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all`.

---

### Phase W5 — STUB

| Wave | Goal |
|------|------|
| W5 | Close-out / ground-spec; INIT Status **Done**; optional cold-start README; summary latency skip confirmed |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W3 | TUI widgets + TSV cols @ `e3f06b6` | Live presence asserts |
| DEP-branch | `feature/INIT-INTENTIFIER-004-w4-batch-verify` | Clean W4 PR |
| DEP-W5 | W4 live matrix flipped | Initiative Done / ground-spec |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Absolute ms creep into verify | Explicit forbidden in lock table |
| RISK-02 | Scope creep to INIT Done / Batch UI | Out-of-W4; W5 owns Done |
| RISK-03 | HF=0 never executes new asserts | Documented; optional HF run; asserts ready for live |
| RISK-04 | Stale results dir | Verifies already use temp/results isolation |

---

## 5. Out of scope (W4)

- Product `src/` feature work (unless bugfix)
- Batch screen timing display
- Timing asserts in `verify_tui_batch_summary`
- INIT Status **Done** / `/ground-spec` (W5)
- Cold-start README one-liner (W5)
- Absolute latency SLOs

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-004
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W5
waves:
  - id: W0
    tip: "9321de7"
    status: done
  - id: W1
    tip: "31de4d7"
    status: done
  - id: W2
    tip: "63dc611"
    status: done
  - id: W3
    tip: "e3f06b6"
    branch: feature/INIT-INTENTIFIER-004-w3-tui-timing
    status: done
  - id: W4
    title: "[W4] verify_all scrub + timing presence asserts"
    branch: feature/INIT-INTENTIFIER-004-w4-batch-verify
    status: done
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
| P1 Every wave/section ≥1 REQ | PASS | REQ-W4-01…06; W0–W3 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W4-01…08 |
| P3 Every TASK has FILE paths | PASS | FILE-W4-01…07 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W4-U/V/G (+ optional HF) |
| P6 No scope beyond INIT | PASS | Done/ground-spec deferred W5 |
| P7 Feasibility blockers addressed | PASS | SF1 asserts yes; SF2 HF=0 required; SF3 branch; three cols; skip batch TUI verify |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W4-05 |
| P10 Self-contained for fresh agent | PASS | Assert sketch + SKIP note + gate |
