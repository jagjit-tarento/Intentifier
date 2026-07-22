---
goal: INIT-INTENTIFIER-002 — implementation plan (W3 expanded; W2 Done)
initiative: INIT-INTENTIFIER-002
status: Planned
date_created: 2026-07-21
updated: 2026-07-22
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md
---

# Implementation plan — INIT-INTENTIFIER-002

**Product lock:** **TUI only — no Typer CLI** at initiative closure (W5).

**Active slice:** **W4** (next). **W3 Done** — Select + Random screens.

## Locked decisions (W3) — from feasibility defer Q1–Q6

| Topic | Decision |
|-------|----------|
| Select UI | **OptionList** (or ListView) `#sentence-list` of bank sentences; classify **highlighted** row — not index-only Input |
| Random UI | **Seed Input** `#seed-input` **required** (int); show picked probe `#picked-probe`; then classify |
| Probe helpers | Add `pick_by_index(bank, index)` + `pick_random(bank, seed)` in `src/intentifier/probes.py` (no Typer); CLI may keep its logic until W5 (optional thin refactor OK if tests stay green) |
| Classify path | Reuse `pipeline.classify_and_log(..., input_mode="select"\|"random")` + Type’s **`@work(thread=True)`** pattern |
| Result widgets | Same pattern as Type: `#result-intent` / `#result-distance` / `#result-top3` + screen status id |
| Home → Select/Random | **Both** — Buttons `#btn-select` / `#btn-random` **and** bindings **`s`** / **`r`** (Home-local only) |
| Units | Pilot + mocked `classify_and_log`; assert TSV `input_mode=select` and `random`; seed reproducibility unit for helper |
| Live verify | One script both flows; mini fixture + HF or **`VERIFY_HF=0` → SKIP** |
| Overlap | No cosine/mismatch re-assert in TUI verify |
| Typer / CLI verifies | **Keep** until W5; W3 only **adds** `verify_tui_select_random` |
| Out of W3 | Batch screen; deleting Typer; Type redesign; list search/filter |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT-002 W0 | Spec + ADR + profile TUI-only | **Done** |
| REQ-W1 | INIT-002 W1; S1 | Textual scaffold; entrypoint → App; boot verify | **Done** |
| REQ-W2 | INIT-002 W2; S2 | Type screen + TSV (`input_mode=type`) | **Done** |
| REQ-W3 | INIT-002 W3; S2 | Select + Random screens + TSV | **Done** |
| REQ-W4 | INIT-002 W4; S3 | Batch progress + summary | **Active** |
| REQ-W5 | INIT-002 W5; S4–S6 | Remove Typer; migrate verify; polish | Planned |

---

## 2. Implementation phases

### Phase W0 — **DONE** (2026-07-22)

Spec Accepted; ADR-003 Accepted. Branch: `feature/INIT-INTENTIFIER-002-w0-tui-spec` @ `77f505d`.

### Phase W1 — Textual scaffold — **DONE**

Branch: `feature/INIT-INTENTIFIER-002-w1-tui-scaffold` @ `0ec47df`.

### Phase W2 — Type screen — **DONE**

Branch: `feature/INIT-INTENTIFIER-002-w2-tui-type` @ `29a652a`. `pipeline.classify_and_log` + Type worker + `verify_tui_type_classify`.

---

### Phase W3 — Select + Random — **DONE**

**GOAL-W3:** Select/Random → classify → TSV; Pilot; VERIFY_HF SKIP. Branch: `feature/INIT-INTENTIFIER-002-w3-tui-select-random`.

See TASK-W3-01…13 (completed this wave).

### Phase W4 — Batch screen (outline)

Progress + `run_batch` worker; summary; `verify_tui_batch_summary`.

### Phase W5 — Remove CLI + closure (outline)

Delete Typer/`cli.py` commands; drop `typer` if unused; replace CLI verifies with TUI Pilot; README TUI-only; `/ground-spec`.

---

## 3. Dependencies (DEP)

```text
W0 Done → W1 Done → W2 Done → W3 (this) → W4 → W5
Base: W2 tip (or main after W2 merge)
```

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W3-01 | W2 Type + `classify_and_log` + worker pattern | Select/Random classify UX |
| DEP-W3-02 | `SentenceBank.load` + Settings paths | List / random pick |
| DEP-W3-03 | Mini fixtures + VERIFY_HF skip pattern | `verify_tui_select_random` |
| DEP-W3-04 | Keep `cli.py` until W5 | CLI verifies mid-initiative |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W3-01 | HF freezes TUI | Reuse Type `@work(thread=True)` |
| RISK-W3-02 | Pilot hard to highlight OptionList | Document: highlight index 0 + click `#btn-classify`; or `pilot.press` arrows |
| RISK-W3-03 | `s`/`r` conflict on other screens | Home-local bindings only |
| RISK-W3-04 | Empty / missing sentences file | Status/notify; verify uses temp bank |
| RISK-W3-05 | Invalid seed string | Validate int before pick |
| RISK-W3-06 | Large lists | v1 ~40 sentences OK; no filter in W3 |

---

## 5. Out of scope (W3)

- Batch screen / progress UI
- Removing Typer or retiring `verify_cli_*`
- Web UI / GitHub Actions
- Changing contracts §5 / `input_mode` vocabulary
- Re-testing cosine / mismatch math in TUI verify
- Sentence list search/filter
- Mandatory CLI refactor onto `probes.py`

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-002
delivery_model: waves
codebase: Intentifier
work:
  - id: W0
    status: done
    branch: feature/INIT-INTENTIFIER-002-w0-tui-spec
  - id: W1
    status: done
    branch: feature/INIT-INTENTIFIER-002-w1-tui-scaffold
  - id: W2
    status: done
    title: "[W2] TUI type classify screen"
    branch: feature/INIT-INTENTIFIER-002-w2-tui-type
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_type_classify"
  - id: W3
    status: done
    title: "[W3] TUI select and random screens"
    branch: feature/INIT-INTENTIFIER-002-w3-tui-select-random
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_select_random"
  - id: W4
    title: "[W4] TUI batch progress and summary"
    branch: feature/INIT-INTENTIFIER-002-w4-tui-batch
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_batch_summary"
  - id: W5
    title: "[W5] Remove Typer CLI; migrate verify; polish"
    branch: feature/INIT-INTENTIFIER-002-w5-tui-polish
    verify: "make check && make test && poetry run python -m tests.verify.verify_all"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS (W3 TASK-W3-01…13) |
| P3 Every TASK has FILE paths | PASS (FILE-W3-*) |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS (TEST-W3-*) |
| P6 Scope = W3 select/random only | PASS |
| P7 Feasibility addressed | PASS — SF1 expand; SF2 OptionList; G2 probes.py; Q1–Q6 locked |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W3-12) |
| P10 Self-contained for W3 | PASS |

**Next action:** `/pre-implement` W4 → Batch screen.
