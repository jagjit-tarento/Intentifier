---
goal: INIT-INTENTIFIER-002 — implementation plan (W0 Done; next W1)
initiative: INIT-INTENTIFIER-002
status: Planned
date_created: 2026-07-21
updated: 2026-07-22
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-002.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md
---

# Implementation plan — INIT-INTENTIFIER-002

**Product lock (2026-07-22):** **TUI only — no Typer CLI** at initiative closure. Prior “keep CLI for automation” decision is **superseded**.

**Base for W0:** docs-only; may land before INIT-001 W4/W5 on `main`.  
**Base for W1+:** `main` after INIT-001 W4/W5 merge.  
**PR rule:** one wave = one branch = one PR.

**Active slice:** **W1** (next). **W0 Done** — Spec/ADR Accepted; service profile TUI-only.

## Locked decisions

| Topic | Decision |
|-------|----------|
| User surface | **Textual TUI only** |
| Typer CLI | **Remove** by W5 (no retained subcommands) |
| Framework | **Textual** (ADR-003 Accepted in W0) |
| Entrypoint | `intentifier` → Textual `App.run()` |
| Verify | Pilot / headless + library units; **retire** CliRunner CLI verifies |
| Profile Type | **Local Textual TUI** (not “CLI + TUI”) |
| Domain APIs | Keep `classify` / `run_batch` / loaders as library |
| Web / GA | Out of scope / not required |
| W0 vs `main` | W0 docs may precede INIT-001 merge; **W1 waits** |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Status |
|----|--------|---------|--------|
| REQ-W0 | INIT-002 W0 | Spec + ADR-003 Accepted; profile TUI-only | **Done** |
| REQ-W1 | INIT-002 W1; S1 | Textual scaffold; entrypoint → App | **Active** |
| REQ-W2 | INIT-002 W2; S2 | Type screen + TSV | Planned |
| REQ-W3 | INIT-002 W3; S2 | Select + Random screens | Planned |
| REQ-W4 | INIT-002 W4; S3 | Batch progress + summary | Planned |
| REQ-W5 | INIT-002 W5; S4–S6 | Remove Typer; migrate verify; polish | Planned |

---

## 2. Implementation phases

### Phase W0 — Spec & ADR (TUI-only) — **DONE**

**GOAL-W0:** Product truth = TUI-only; ADR-003 Accepted; no `src/` changes. **Completed 2026-07-22.**

**Branch:** `feature/INIT-INTENTIFIER-002-w0-tui-spec`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W0-01 | `INIT-INTENTIFIER-002.md` Status → **Spec**; revision notes TUI-only | Status = Spec |
| TASK-W0-02 | `ADR-003` Status → **Accepted**; `adr/README.md` title/status match “replaces Typer CLI” | Accepted |
| TASK-W0-03 | Rewrite `00-service-profile.md`: Type = Local Textual TUI; **in scope** = TUI flows + domain pipeline + TSV; **out of scope** = Web, Typer/Click CLI, fine-tune, extra metrics; entrypoint = `intentifier` (TUI); Related INIT-002 + ADR-003 | No “keep CLI”; TUI not listed as out of scope |
| TASK-W0-04 | Spec README: INIT-002 = Spec (TUI-only); as-built: TUI Planned + note “replaces CLI (INIT-002)” | Index aligned |
| TASK-W0-05 | Amend feasibility report frontmatter/summary note: CLI-retention assumption **superseded** | Note present |
| TASK-W0-06 | `make check && make test` | Exit 0 |

**Out of W0:** Textual dep, `tui/` package, deleting `cli.py` (W1–W5).

#### Normative profile boundaries (after W0)

| In scope | Out of scope |
|----------|--------------|
| Textual TUI: type / select / random / batch | Web UI |
| Domain: load, precompute, classify, TSV/summary | **Typer / Click CLI** |
| Library APIs used by TUI + tests | Fine-tuning; extra metrics; artifacts in git |

#### Files (W0)

| ID | Path | Action |
|----|------|--------|
| FILE-W0-01 | `docs/specification/product/INIT-INTENTIFIER-002.md` | edit |
| FILE-W0-02 | `docs/specification/adr/ADR-003-textual-tui.md` | edit — Accepted |
| FILE-W0-03 | `docs/specification/adr/README.md` | edit |
| FILE-W0-04 | `docs/specification/product/00-service-profile.md` | edit |
| FILE-W0-05 | `docs/specification/README.md` | edit |
| FILE-W0-06 | `docs/specification/as-built/implementation-status.md` | edit |
| FILE-W0-07 | `docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-002.md` | edit — superseded note |
| FILE-W0-08 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-002.md` | edit — this plan |

#### Tests (W0)

| ID | Command | Proves |
|----|---------|--------|
| TEST-W0 | `make check && make test` | Docs-only regressions |

---

### Phase W1 — Textual scaffold (outline)

Entrypoint `intentifier` → `IntentifierApp`; Home placeholder; `verify_tui_app_boots`; Typer may remain temporarily unused or thin wrapper that only launches App (no subcommands required). Prefer **no** Typer dependency if `__main__` can call `app.run()` directly.

### Phase W2 — Type screen (outline)

Type → classify → widgets → TSV; Pilot verify; `VERIFY_HF=0` SKIP.

### Phase W3 — Select + Random (outline)

ListView + seed random; Pilot verify.

### Phase W4 — Batch screen (outline)

Progress + `run_batch` worker; summary table; Pilot verify.

### Phase W5 — Remove CLI + closure (outline)

| Task theme | Done when |
|------------|-----------|
| Delete Typer commands / Rich CLI tables | `cli.py` gone or TUI-only launcher |
| Drop `typer` dep if unused | `pyproject.toml` clean |
| Replace `verify_cli_classify_paths` + CLI batch verify with TUI Pilot scripts | `verify_all` has no CliRunner CLI paths |
| Update `test_cli_args.py` → TUI Pilot units | `make test` green |
| README / as-built TUI Done; `/ground-spec` | Closure |

---

## 3. Dependencies (DEP)

```text
INIT-001 domain (merge before W1)
  → W0 docs (TUI-only lock)
  → W1 scaffold → W2 type → W3 select/random → W4 batch → W5 remove CLI
```

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Verify harder without CLI | Invest in Pilot/headless early (W1–W2) |
| RISK-02 | HF blocks UI thread | Workers for classify/batch |
| RISK-03 | Accidental dual surface | W5 deletes Typer; W0 profile forbids CLI |
| RISK-04 | INIT-001 not on `main` | W1 waits for merge |

---

## 5. Out of scope

- Keeping Typer “for scripts”
- Web UI
- New metrics / embedders
- GitHub Actions

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-002
delivery_model: waves
codebase: Intentifier
work:
  - id: W0
    status: done
    title: "[W0] Accept TUI-only Spec and ADR-003; align service profile"
    branch: feature/INIT-INTENTIFIER-002-w0-tui-spec
    verify: "make check && make test"
    merge_gate: "ADR Accepted; profile TUI-only (CLI out of scope); INIT Status Spec"
  - id: W1
    title: "[W1] Textual app scaffold; intentifier launches TUI"
    branch: feature/INIT-INTENTIFIER-002-w1-tui-scaffold
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_app_boots"
  - id: W2
    title: "[W2] TUI type classify screen"
    branch: feature/INIT-INTENTIFIER-002-w2-tui-type
    verify: "make check && make test && poetry run python -m tests.verify.verify_tui_type_classify"
  - id: W3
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
| P1–P6 | PASS (W0 detailed; TUI-only scope) |
| P7 Feasibility | PASS — CLI-retention superseded by product lock; note in W0 TASK-W0-05 |
| P8–P10 | PASS |

**Next action:** Merge W0 → `/pre-implement` W1 (after INIT-001 on `main`) → Textual scaffold.
