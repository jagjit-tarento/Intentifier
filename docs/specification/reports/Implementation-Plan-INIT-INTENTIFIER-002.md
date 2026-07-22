---
goal: INIT-INTENTIFIER-002 — implementation plan (CLI → Textual TUI)
initiative: INIT-INTENTIFIER-002
status: Planned
date_created: 2026-07-21
updated: 2026-07-21
active_wave: W0
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: N/A — draft plan; run /initiative-feasibility before W1 code
---

# Implementation plan — INIT-INTENTIFIER-002

**Base branch:** `main` (after INIT-001 W4/W5 merge).  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

**Active slice:** **W0** (docs/ADR). Product baseline: INIT-001 classify + Typer CLI + batch (**Done**).

## Locked decisions

| Topic | Decision |
|-------|----------|
| Framework | **Textual** |
| Domain APIs | Reuse `classify`, `run_batch`, `append_run`, Settings — UI only |
| CLI | **Retain** Typer subcommands for automation / verify |
| Interim entry | `poetry run intentifier tui` |
| Final entry (W5) | Bare `intentifier` → TUI if TTY; else show Typer help / require subcommand |
| Verify | Textual Pilot / headless; HF live paths **PASS or SKIP** (`VERIFY_HF=0`) |
| Web | Out of scope |
| GitHub Actions | Not required |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT-002 W0 | Spec/ADR/profile: TUI in scope | **Active** |
| REQ-W1 | INIT-002 W1; S1 | Textual app scaffold + `tui` command | Planned |
| REQ-W2 | INIT-002 W2; S2 | Type screen + classify + TSV | Planned |
| REQ-W3 | INIT-002 W3; S2 | Select + Random screens | Planned |
| REQ-W4 | INIT-002 W4; S3 | Batch progress + summary screen | Planned |
| REQ-W5 | INIT-002 W5; S4–S6 | Default entry, polish, docs closure | Planned |

---

## 2. Implementation phases

### Phase W0 — Spec & ADR — **EXECUTE FIRST**

**GOAL-W0:** Product truth allows TUI; ADR locks Textual; INIT-001 CLI remains automation surface.

**Branch:** `feature/INIT-INTENTIFIER-002-w0-tui-spec`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W0-01 | Land / accept `INIT-INTENTIFIER-002.md` | Spec on base branch |
| TASK-W0-02 | Write `docs/specification/adr/ADR-003-textual-tui.md` — why Textual; keep Typer; testing via Pilot | ADR Accepted |
| TASK-W0-03 | Update `00-service-profile.md` — TUI **in scope**; Web still out; entrypoints list `tui` | Profile aligned |
| TASK-W0-04 | Update `docs/specification/README.md` + as-built “Planned” INIT-002 row | Index + as-built note |
| TASK-W0-05 | `/initiative-feasibility` on INIT-002 (optional but recommended before W1) | Report saved |

#### Files (W0)

| ID | Path | Action |
|----|------|--------|
| FILE-W0-01 | `docs/specification/product/INIT-INTENTIFIER-002.md` | create/edit |
| FILE-W0-02 | `docs/specification/adr/ADR-003-textual-tui.md` | create |
| FILE-W0-03 | `docs/specification/product/00-service-profile.md` | edit |
| FILE-W0-04 | `docs/specification/README.md` | edit |
| FILE-W0-05 | `docs/specification/as-built/implementation-status.md` | edit — Planned TUI |

#### Tests (W0)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W0 | toolchain | `make check && make test` | No regressions (docs-only) |

---

### Phase W1 — Textual scaffold

**GOAL-W1:** Install Textual; empty app boots; `intentifier tui` enters App.

**Branch:** `feature/INIT-INTENTIFIER-002-w1-tui-scaffold`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W1-01 | `poetry add textual`; pin compatible with existing Rich | Import works |
| TASK-W1-02 | `src/intentifier/tui/app.py` — `IntentifierApp(App)` with placeholder Home screen | Headless run OK |
| TASK-W1-03 | Typer command `tui` → `app.run()` | `poetry run intentifier tui` |
| TASK-W1-04 | Unit: mount app / assert screen id | `make test` |
| TASK-W1-05 | `verify_tui_app_boots.py` — construct app, push screen, exit 0 (no HF) | PASS |
| TASK-W1-06 | Register verify; as-built + tests README | Docs same PR |

#### Files (W1)

| Path | Action |
|------|--------|
| `pyproject.toml` / `poetry.lock` | edit |
| `src/intentifier/tui/__init__.py` | create |
| `src/intentifier/tui/app.py` | create |
| `src/intentifier/tui/screens/home.py` | create |
| `src/intentifier/cli.py` | edit — `tui` command |
| `tests/unit/test_tui_app.py` | create |
| `tests/verify/verify_tui_app_boots.py` | create |
| `tests/verify/verify_all.py` | edit |
| as-built + `tests/README.md` | edit |

---

### Phase W2 — Type screen

**GOAL-W2:** Interactive type → `classify` → result panel → `append_run` (`input_mode=type`).

**Branch:** `feature/INIT-INTENTIFIER-002-w2-tui-type`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W2-01 | `screens/type.py` — Input + Submit; error toast on ClassifyError | UX works |
| TASK-W2-02 | Result widgets: intent, distance, top-3 | Matches CLI fields |
| TASK-W2-03 | Wire Settings + artifacts paths; log TSV | Row appended |
| TASK-W2-04 | Units: Pilot/submit with mocked `classify` | No network |
| TASK-W2-05 | `verify_tui_type_classify.py` — HF mini or `VERIFY_HF=0` SKIP | PASS or SKIP |
| TASK-W2-06 | Docs / as-built | Updated |

---

### Phase W3 — Select + Random screens

**GOAL-W3:** Browse sentence bank; random with seed field; both log TSV.

**Branch:** `feature/INIT-INTENTIFIER-002-w3-tui-select-random`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W3-01 | Select: ListView / OptionList over SentenceBank; classify on enter | Works |
| TASK-W3-02 | Random: seed input + run; deterministic pick | Same as CLI seed semantics |
| TASK-W3-03 | Home navigation among Type / Select / Random / Batch | Keys documented |
| TASK-W3-04 | Units mocked classify; verify Pilot paths or SKIP | Green |
| TASK-W3-05 | Docs / as-built | Updated |

---

### Phase W4 — Batch screen

**GOAL-W4:** Run batch with progress; show summary table; optional gold path picker.

**Branch:** `feature/INIT-INTENTIFIER-002-w4-tui-batch`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W4-01 | Batch screen: start/cancel; ProgressBar | Progress visible |
| TASK-W4-02 | Call `run_batch` (worker/thread so UI stays responsive) | Summary file written |
| TASK-W4-03 | Bind summary rows into DataTable; show `__overall__` accuracy | Matches CLI summary |
| TASK-W4-04 | Optional gold path Input (default if file exists) | Parity with CLI |
| TASK-W4-05 | Units: mock `run_batch`; verify mini fixture or SKIP | Green |
| TASK-W4-06 | Docs / as-built | Updated |

---

### Phase W5 — Default entry + polish + closure

**GOAL-W5:** TTY-aware default; status bar; help; INIT-002 Done; CLI still verified.

**Branch:** `feature/INIT-INTENTIFIER-002-w5-tui-polish`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W5-01 | Status bar: embedder, model, artifacts ok/mismatch hint | Visible |
| TASK-W5-02 | Help screen / keybindings footer | Documented in README |
| TASK-W5-03 | `__main__` / Typer: no-args + TTY → `tui`; non-TTY → help | Unit for TTY helper |
| TASK-W5-04 | `verify_tui_default_entry.py` + ensure INIT-001 verifies still in `verify_all` | Full gate green |
| TASK-W5-05 | As-built INIT-002 Done; README TUI-first; soft-deprecate “CLI-only” wording | Closure |
| TASK-W5-06 | `/ground-spec` INIT-002 | Ground report |

#### CLI UX (normative after W5)

```bash
poetry run intentifier              # TUI if TTY
poetry run intentifier tui          # always TUI
poetry run intentifier type "…"     # automation (unchanged)
poetry run intentifier batch --gold …
```

---

## 3. Dependencies (DEP)

```text
INIT-001 (W0–W5 done)
    → INIT-002 W0 (spec)
    → W1 scaffold → W2 type → W3 select/random → W4 batch → W5 polish
```

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | INIT-001 classify/CLI/batch on base | All INIT-002 code waves |
| DEP-02 | W0 ADR/profile | W1+ |
| DEP-03 | W1 app shell | W2–W4 screens |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | TUI hard to verify without TTY | Textual Pilot / headless; keep Typer for INIT-001 verifies |
| RISK-02 | HF blocks UI thread | Workers / threads for classify & batch |
| RISK-03 | Dual UX drift | Shared domain APIs only; no copy-paste classify |
| RISK-04 | Textual↔Rich version pins | Lock in W1; smoke import in unit |
| RISK-05 | INIT-001 W4/W5 not on `main` | Merge before opening INIT-002 W1 |

---

## 5. Out of scope

- Web UI
- Removing Typer CLI
- New metrics / embedders
- Mouse-only design
- GitHub Actions

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-002
delivery_model: waves
codebase: Intentifier
work:
  - id: W0
    title: "[W0] TUI spec and ADR-003 Textual"
    branch: feature/INIT-INTENTIFIER-002-w0-tui-spec
    verify: "make check && make test"
  - id: W1
    title: "[W1] Textual app scaffold and intentifier tui"
    branch: feature/INIT-INTENTIFIER-002-w1-tui-scaffold
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_app_boots"
  - id: W2
    title: "[W2] TUI type classify screen"
    branch: feature/INIT-INTENTIFIER-002-w2-tui-type
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_type_classify"
    merge_gate: "units green; verify PASS or SKIP (VERIFY_HF=0)"
  - id: W3
    title: "[W3] TUI select and random screens"
    branch: feature/INIT-INTENTIFIER-002-w3-tui-select-random
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_select_random"
  - id: W4
    title: "[W4] TUI batch progress and summary"
    branch: feature/INIT-INTENTIFIER-002-w4-tui-batch
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_batch_summary"
  - id: W5
    title: "[W5] TUI default entry polish and closure"
    branch: feature/INIT-INTENTIFIER-002-w5-tui-polish
    verify: "make check && make test && poetry run python -m tests.verify.verify_all"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS |
| P3 Every TASK has FILE paths (W0–W1 detailed; W2–W5 module-level) | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS |
| P6 Scope = TUI surface only | PASS |
| P7 Feasibility | Deferred — run before W1 |
| P8 Wave order documented | PASS |
| P9 As-built/README each wave | PASS |
| P10 Self-contained | PASS |

**PM assumptions to confirm (defer, not blocking plan draft):**

1. Textual (not curses/urwid/prompt_toolkit alone)? → **yes**  
2. Keep Typer forever in this INIT? → **yes**  
3. `intentifier tui` first, TTY default in W5? → **yes**

**Next action:** Accept INIT-002 → implement **W0** (ADR-003 + profile) → `/initiative-feasibility` → `/pre-implement` W1.
