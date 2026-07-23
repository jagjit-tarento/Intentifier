---
goal: INIT-INTENTIFIER-004 — W5 close-out / ground-spec Done
initiative: INIT-INTENTIFIER-004
status: Done
date_created: 2026-07-23
updated: 2026-07-23
active_wave: none
source_spec: docs/specification/product/INIT-INTENTIFIER-004.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-004.md
---

# Implementation plan — INIT-INTENTIFIER-004

**Product lock:** W0–W5 **Done** — Spec; Prediction; TSV; TUI; verify presence; close / ground-spec.

**Active slice:** **none** — initiative closed.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `9321de7` | Done |
| W1 | `31de4d7` | Done — Prediction timings |
| W2 | `63dc611` | Done — `runs.tsv` timing columns |
| W3 | `e3f06b6` | Done — TUI timing display |
| W4 | `8a2a25b` | Done — verify presence asserts |
| W5 | (this PR) | **Done** — close / ground-spec |

### W5 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Product `src/` | **No** changes unless ground-spec finds a bug |
| New verifies / units | **None** — re-run existing gate only |
| Absolute ms | **Forbidden** |
| Cold-start README | **Include** one-liner in root `README.md` (cheap; contracts already state warm-up ∈ `embed_ms`) |
| Summary latency aggregates | **Skip** — leave as-built Deferred; no `SummaryRow` fields |
| Prediction `live-verified` | **Leave `no`** (unit-owned; note W1 in matrix) |
| Ground report file | **Inline only** — S1–S6 Met table on INIT (INIT-003 style); no separate `Ground-Report-*.md` |
| Batch TUI per-probe timings | **Out of scope** |
| Contracts §5c | **No** amend unless drift found (already live) |
| Required gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |
| HF live | **Optional** |
| Branch | `feature/INIT-INTENTIFIER-004-w5-close` from W4 tip `8a2a25b` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W4 | — | Spec + Prediction + TSV + TUI + verify presence | — | **Done** |
| REQ-W5-01 | S1–S5 / A1 | Document S1–S5 **Met** (no re-implementation) | A1 | **Done** |
| REQ-W5-02 | S6 / SF2 | INIT Status **Done**; as-built marks INIT-004 Done | SF2 | **Done** |
| REQ-W5-03 | Ground-spec | Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S6 | A3 | **Done** |
| REQ-W5-04 | SF2 | Flip AGENTS / spec README / profile Active INIT → Done (pointer only) | SF2 | **Done** |
| REQ-W5-05 | G1 / lock | README cold-start + timing visibility one-liner | G1 | **Done** |
| REQ-W5-06 | G2 / lock | Confirm summary latency aggregates **skipped** (Deferred retained) | G2 | **Done** |
| REQ-W5-07 | V1 / S6 | Full W5 gate green under `VERIFY_HF=0` | V1 | **Done** |

---

## 2. Implementation phases

### Phase W0–W4 — **DONE**

Not re-executed. W4 tip `8a2a25b`: timings on Prediction, `runs.tsv`, Type/Select/Random UI, and verify presence asserts.

---

### Phase W5 — Close-out / ground-spec (**DONE**)

**GOAL-W5:** Initiative Status **Done**; S1–S6 documented Met; router docs flipped; cold-start README landed; summary latency skip confirmed; gate green. **No** new timing product features.

**Branch:** `feature/INIT-INTENTIFIER-004-w5-close` (from `8a2a25b`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Cut branch from W4 tip | `feature/INIT-INTENTIFIER-004-w5-close` exists @ `8a2a25b`+ | w5 |
| TASK-W5-02 | INIT: Status **Done**; W5 row Done; Success criteria S1–S6 **Met** table (mirror INIT-003); Ground-spec note; revision 0.6 | Docs accurate | w5 |
| TASK-W5-03 | As-built: harness line INIT-004 **Done**; retain Deferred summary latency / OTel / SLOs; optional note “W5 close” | Rows accurate | w5 |
| TASK-W5-04 | `tests/README.md`: initiative line latency **Done** (drop “close Planned W5”) | Aligned | w5 |
| TASK-W5-05 | `AGENTS.md`: Active INIT → none / latest closed INIT-004 **Done** (pointer only; **no** initiative block) | Aligned | w5 |
| TASK-W5-06 | `docs/specification/README.md` + `00-service-profile.md`: INIT-004 **Done** | Aligned | w5 |
| TASK-W5-07 | Root `README.md`: one cold-start sentence (`embed_ms` may include model warm-up on first call) + mention Type/Select/Random show embed/classify timings | Present | w5 |
| TASK-W5-08 | Confirm no `src/` / contracts edits unless bug | Diff is docs (+ plan) only | w5 |
| TASK-W5-09 | Gate | Commands below green | w5 |
| TASK-W5-10 | WorkManifest: W5 Done; `active_wave` cleared / status complete | Plan updated | w5 |

#### Ground-spec checklist (inline)

| ID | Criterion | Evidence to cite in INIT Met column |
|----|-----------|-------------------------------------|
| S1 | Prediction timings | `classify.py` + `test_classify.py` |
| S2 | `total_ms` sum invariant | FakeEmbedder units |
| S3 | TUI display | widgets + Pilot + `verify_tui_*` labels |
| S4 | `runs.tsv` cols | `append_run` + header asserts |
| S5 | Batch parity | shared `append_run` + `verify_batch_benchmark_tsv` |
| S6 | Gate + as-built Done | this PR gate + as-built harness |

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `docs/specification/product/INIT-INTENTIFIER-004.md` | edit — Status Done; S Met; W5 Done; rev 0.6 |
| FILE-W5-02 | `docs/specification/as-built/implementation-status.md` | edit — INIT-004 Done; Deferred confirm |
| FILE-W5-03 | `tests/README.md` | edit — initiative Done |
| FILE-W5-04 | `AGENTS.md` | edit — Active INIT pointer |
| FILE-W5-05 | `docs/specification/README.md` | edit — product + Active initiative |
| FILE-W5-06 | `docs/specification/product/00-service-profile.md` | edit — INIT-004 Done |
| FILE-W5-07 | `README.md` | edit — cold-start + timing visibility |
| FILE-W5-08 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-004.md` | edit — this phase / WorkManifest |

**Out of W5:** `src/` feature work; new verifies; summary latency columns; Batch TUI timings; absolute ms SLOs; separate Ground-Report file; contracts churn; AGENTS initiative *blocks*.

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U | unit | `make test` | no regressions (no new units) |
| TEST-W5-V | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | SKIP/PASS green |
| TEST-W5-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W5-07 / S6 |
| TEST-W5-V-opt | verify optional | `poetry run python -m tests.verify.verify_all` (HF on) | live PASS if env allows |

**Overlap:** Do not add cosine / hierarchy / absolute-ms asserts in the close PR.

**PR checklist:** Initiative `INIT-INTENTIFIER-004`; Spec `docs/specification/product/INIT-INTENTIFIER-004.md`; Verify: `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all`.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W4 | Verify presence @ `8a2a25b` | S3–S5 live evidence |
| DEP-branch | `feature/INIT-INTENTIFIER-004-w5-close` | Clean close PR |
| DEP-gate | TEST-W5-G green | S6 Met |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Scope creep to summary latency / Batch UI | Locked skip / out of scope |
| RISK-02 | Stale Active INIT pointers | TASK-W5-04…06 checklist |
| RISK-03 | Absolute ms creep | Forbidden; no verify edits |
| RISK-04 | Treating cold-start as blocking product code | README only; contracts already cover |

---

## 5. Out of scope (W5)

- Product `src/` feature work (unless bugfix)
- New unit or verify modules
- Latency aggregates in `summary_*.tsv`
- Batch screen per-probe timing widgets
- Absolute latency SLOs / CI fail-on-slow
- Separate `Ground-Report-*.md`
- Soft re-rank / ML heads / abstain (still deferred past INIT-003)
- Amending contracts §5c without drift

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-004
delivery_model: waves
codebase: Intentifier
status: done
active_wave: none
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
    tip: "8a2a25b"
    title: "[W4] verify_all scrub + timing presence asserts"
    branch: feature/INIT-INTENTIFIER-004-w4-batch-verify
    status: done
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-004-w5-close
    status: done
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 Every wave/section ≥1 REQ | PASS | REQ-W5-01…07; W0–W4 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W5-01…10 |
| P3 Every TASK has FILE paths | PASS | FILE-W5-01…08 (docs) |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W5-U/V/G (+ optional HF) |
| P6 No scope beyond INIT | PASS | No src/summary/Batch UI |
| P7 Feasibility blockers addressed | PASS | Plan expanded; cold-start include; summary skip; HF=0 gate; branch tip |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W5-03 |
| P10 Self-contained for fresh agent | PASS | Locks + ground-spec checklist + gate |
