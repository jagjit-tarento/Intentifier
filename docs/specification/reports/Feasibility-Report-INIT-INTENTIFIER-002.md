# Feasibility report — INIT-INTENTIFIER-002 (W0)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-002 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-002.md](../product/INIT-INTENTIFIER-002.md) (wave **W0**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-001-w5-batch-benchmark` @ `3356efb` (`origin/main` still W3 `@e11d872`) |
| Review scope | **W0 only** — Spec/ADR/profile docs; no Textual product code |
| Canon | INIT-002 W0 table; plan Phase W0 TASK-W0-01…05; ADR-003 |

## Summary

**W0 is buildable as a docs-only wave.** Draft INIT-002, implementation plan, and ADR-003 (**Proposed**) already exist on the W5 feature branch; as-built already has a Planned TUI row; spec README indexes INIT-002. Remaining W0 work is acceptance/alignment: flip ADR to **Accepted**, rewrite `00-service-profile` so TUI is **in scope** (still lists TUI under out of scope today), mark INIT status beyond Planned, and optionally save a full-initiative feasibility before W1. **0 Critical.** No `src/` or test changes required for W0 gate (`make check && make test`).

> **Amendment 2026-07-22:** Product lock changed to **TUI-only — no Typer CLI**. Prior “keep Typer for automation/verify” assumptions in this report are **superseded**. See updated INIT-002, ADR-003, and Implementation Plan. Verify strategy = Textual Pilot/headless; CLI verifies retired in W5.

**Findings:** 6 total (0 Critical, 3 Should fix, 1 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit / verify | INIT-001 W1–W5 present on this branch; no TUI tests | `tests/unit/` (42); `verify_all` registers through `verify_batch_benchmark_tsv` |
| As-built | INIT-001 W0–W5 **Done**; TUI **Planned** | [implementation-status.md](../as-built/implementation-status.md) L9–15, L27 |
| INIT-002 docs | Draft INIT + plan + ADR-003 Proposed committed | `3356efb`; paths under `product/`, `reports/`, `adr/` |
| Service profile | Still **TUI out of scope** (INIT-001 framing) | [00-service-profile.md](../product/00-service-profile.md) L12–14 |
| TUI code | Absent; no `textual` dep | `NO_TUI`; `pyproject.toml` has `rich` only |
| Base branch risk | INIT-001 W4/W5 **not on `main`** | `origin/main` @ `e11d872`; W5 not ancestor of main |

## Traceability matrix (W0)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| INIT W0 / TASK-W0-01 | Land / accept INIT-002 | File exists; Status=**Planned** | n/a | `make check && make test` | **partial** |
| INIT W0 / TASK-W0-02 | ADR-003 Accepted | ADR exists; Status=**Proposed** | n/a | n/a | **partial** |
| INIT W0 / TASK-W0-03 | Profile: TUI in scope; entrypoints | Profile still “Web / TUI UI” out of scope; no `tui` entry | n/a | n/a | **gap** |
| INIT W0 / TASK-W0-04 | Spec README + as-built Planned | README indexes INIT-002; as-built Planned row | n/a | n/a | **exists** |
| INIT W0 / TASK-W0-05 | Initiative feasibility before W1 | This W0 report; full INIT optional | n/a | n/a | **partial** (W0 done by this file) |
| INIT baseline | classify / CLI / batch reusable | `classify.py`, `cli.py`, `batch.py` on branch | yes | yes | **aligned** (prerequisite) |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | `00-service-profile` still lists **TUI** under out of scope and scopes the in-scope column to INIT-001 only — blocks W0 “product truth allows TUI.” | Profile L12–14 vs INIT-002 L45–47 / plan TASK-W0-03 |
| SF2 | F6/F10 | ADR-003 remains **Proposed**; W0 done-when requires **Accepted**. | [ADR-003](../adr/ADR-003-textual-tui.md) L5; plan TASK-W0-02 |
| SF3 | F5/F10 | INIT-002 Status still **Planned**; W0 should mark Spec accepted (or equivalent) once profile+ADR land. | INIT-002 L6; plan TASK-W0-01 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F8 | W0 gate is toolchain only — no new verify script. Confirm `make check && make test` after docs PR. | INIT-002 L75; plan TEST-W0 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No `src/intentifier/tui/`, no `textual`, no `verify_tui_*` — **expected** (W1+). | Repo scan; plan Phase W1 |
| G2 | F10 | INIT-001 W4/W5 not merged to `main` — does not block W0 docs, but blocks clean W1 branch-from-main. | `origin/main` @ W3; plan “Base branch: main after INIT-001 merge” |

## Impact surface (W0 implementation)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Spec status | `INIT-INTENTIFIER-002.md` | none |
| ADR | `ADR-003-textual-tui.md` → Accepted; `adr/README.md` | none |
| Profile | `00-service-profile.md` — TUI in scope; Web out; entrypoints + Related INIT-002 | none |
| Index / as-built | Already largely done; tweak wording if needed | `make check && make test` |
| Feasibility | This report (+ optional full INIT-002 feasibility before W1) | none |

**Not in W0:** `poetry add textual`, `tui` command, screens, Pilot verifies (W1+).

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Docs live on W5 feature branch, not `feature/INIT-INTENTIFIER-002-w0-tui-spec` | Open dedicated W0 branch from agreed base, or fold W0 acceptance into a docs PR |
| A2 | Merging profile change without ADR Accepted causes drift | Same PR: Accept ADR-003 + profile + INIT status |
| A3 | Textual choice contested later | Lock via ADR Accepted in W0 (defer Q1) |
| A4 | `main` behind INIT-001 | Merge W4/W5 before W1 code; W0 docs can merge earlier |

## Recommended spec / docs edits (W0 PR — do not silent-fix here)

- Set ADR-003 **Status = Accepted**.
- Rewrite `00-service-profile` boundaries: TUI **in scope** (INIT-002); Web still out; Type column not INIT-001-only; entrypoints include `intentifier tui` (planned until W1).
- Set INIT-002 Status to **Spec** / **Accepted** (process label of choice).
- Link ADR-003 + INIT-002 under profile Related.
- Prefer branch `feature/INIT-INTENTIFIER-002-w0-tui-spec` for the acceptance PR.

## PM questions

### Blocking

_None for executing W0 docs acceptance under the defer assumptions below._

### Defer

1. **Accept ADR-003 (Textual + keep Typer) in W0?** *(Assumption: **yes**.)*
2. **W0 docs may land before INIT-001 W4/W5 reach `main`?** *(Assumption: **yes**; W1 waits for merge.)*
3. **Service profile Type field:** keep “Local CLI tool” or change to “Local CLI + TUI”? *(Assumption: **“Local CLI + Textual TUI”**.)*
4. **Run full-initiative `/initiative-feasibility` before W1, or is this W0 report enough to start W0 PR?** *(Assumption: **W0 PR now**; full INIT feasibility before W1 code.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Docs draft + INIT-001 baseline on branch |
| F2 Spec → service map | SKIPPED for TUI modules | N/A in W0; G1 notes expected absence |
| F3 Spec → verify map | PASS | W0 = toolchain only (V1) |
| F4 Spec → unit map | PASS | W0 = no new units |
| F5 As-built drift | PASS / note | Planned TUI row aligned; SF3 INIT status |
| F6 Docs drift | FAIL | SF1 profile; SF2 ADR Proposed |
| F7 Overlap risk | PASS | No TUI verify yet; overlap rule deferred to W1+ |
| F8 CI vs live boundary | PASS | W0 docs; local make gate |
| F9 Cross-service | SKIPPED | N/A — local tool |
| F10 Assumptions | FAIL | SF2/SF3; G2 main lag; A1 branch naming |
| F11 Effort drivers | PASS | Docs edits only; low complexity |
| F12 PM questions | PASS | Defer Q1–Q4 |

**W0 start recommendation:** **Done** (2026-07-22) — Spec Accepted, ADR-003 Accepted, service profile TUI-only. Next: W1 after INIT-001 on `main`.

_Prior recommendation:_ **Go** — open `feature/INIT-INTENTIFIER-002-w0-tui-spec`, accept ADR-003, fix service profile, mark INIT Spec/Accepted, run `make check && make test`.
