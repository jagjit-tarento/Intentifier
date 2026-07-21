# Feasibility report — INIT-INTENTIFIER-001 (W0)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-001 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) (§ W0 scope) |
| Repo | `/home/vigil/Workspace/Intentifier` (`jagjit-tarento/Intentifier`) |
| Date | 2026-07-21 |
| Branch | `main` |
| Review scope | **W0 only** (structure / scaffold) |
| Prior report | [Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md](Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md) (full INIT) |

## Summary

**W0 is buildable** on this greenfield repo. Expected pre-W0 gaps (`pyproject.toml`, `Makefile`, `src/`, `data/`) match the Spec’s “docs-only Spec; W0 lands code” baseline and as-built “Not started” rows — not drift. No Critical blockers to open the W0 implementation PR. Tighten three Spec ambiguities before or in W0: portable seed corpus (host absolute path), what `make check` means, and whether the optional CI stub is required for the W0 gate.

**Findings:** 7 total (0 Critical, 3 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | Dir exists; no test modules; no pytest config | `tests/unit/.gitkeep` only; **no** `pyproject.toml` |
| Live verify | Dir exists; no scripts; no aggregator | `tests/verify/.gitkeep` only; inventory in `tests/README.md` is planned W1+ |
| As-built | Poetry/Makefile W0 = Not started; harness skeleton present | [implementation-status.md](../as-built/implementation-status.md) |
| Poetry / package | Absent | `NO_PYPROJECT`, `NO_SRC` |
| Makefile / CI | Absent | `NO_MAKEFILE`, `NO_CI` |
| Data seed | Not in repo; external file present on this host | `NO_DATA`; `/home/vigil/Downloads/intent_definitions.txt` exists |
| `.gitignore` | Already covers `.env`, `artifacts/`, `results/` | [.gitignore](../../../.gitignore) — partial W0 deliverable **already done** |

## Traceability matrix (W0)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W0 Poetry | `pyproject.toml`, `src/intentifier` shell, Python ≥3.11 | none | smoke planned | — | **gap** (expected) |
| W0 Makefile | `check`, `test` → pytest `tests/unit/` only | none | — | gate = make | **gap** (expected) |
| W0 CI stub | Optional workflow `make check && make test` | no `.github/workflows` | — | — | **gap** / ambiguity |
| W0 Data seed | `data/intents.yaml` + `data/sentences.txt` from Downloads | seed file on host only | — | — | **gap** (expected) |
| W0 `.gitignore` | artifacts, results, `.env`, caches | [.gitignore](../../../.gitignore) | — | — | **exists** (partial) |
| W0 Docs | Refresh as-built W0 rows; keep feature map | as-built skeleton; [tests/README.md](../../../tests/README.md) | — | docs paths | **partial** |
| W0 Smoke unit | Import package / version smoke only | no tests | planned | — | **gap** (expected) |
| W0 non-goals | No embedders / classify / CLI beyond shell | none present | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | Seed corpus is pinned to a **host-absolute** path. Cloners/CI without that file cannot run W0 conversion unless `data/` is committed in the W0 PR (stated in W0 table but contracts still cite only Downloads). | Spec appendix / [03-data-contracts.md](../product/03-data-contracts.md) L5: `/home/vigil/Downloads/intent_definitions.txt`; repo has `NO_DATA` |
| SF2 | F8 / F6 | W0 gate requires `make check && make test`, but Spec never defines **what `check` runs** (ruff? format?). AGENTS already documents those commands. | INIT L77–78, L145; [AGENTS.md](../../../AGENTS.md) L44–46; `NO_MAKEFILE` |
| SF3 | F8 | CI workflow is **Optional**, yet Wave PR gate / W0 verify focus treat `make check && make test` as the acceptance gate — unclear if missing CI blocks W0 merge. | INIT L79 “CI stub \| Optional”; L93 gate; L97 verify focus |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F6 | `tests/README.md` lists `tests/fixtures/` as W0+, but W0 deliverable table does not create that directory — confirm fixtures land in W0 or slip to W1/W2. | [tests/README.md](../../../tests/README.md) L13; INIT W0 table L75–83 |
| V2 | F5 / F11 | Prior full-INIT feasibility mentions Poetry pins for `sentence-transformers`/`torch` in **W0/W2**. W0 scope forbids embedders — confirm W0 `pyproject.toml` stays **shell-only** (pytest/ruff), heavy ML deps deferred to W2. | [Initiative-Feasibility-Report](Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md) §3.1; INIT L85 “W0 does not: implement embedders” |

### Gap (informational)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F1–F4 | No `src/`, unit modules, verify scripts, or pytest — correct for Spec-only baseline. | F1 snapshot |
| G2 | F3 | W0 has **no** named verify script (unlike W1+). Acceptance is Makefile + layout — fine if documented; do not invent `verify_all` in W0. | INIT L97; `tests/README.md` inventory starts W1 |

## Impact surface (W0 implementation)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Poetry package | `pyproject.toml`, `src/intentifier/__init__.py` (+ `__version__`) | `tests/unit/test_smoke_import.py` |
| Tooling | `Makefile`, optional `.github/workflows/ci.yml` | CI runs `make check && make test` |
| Data seed | `data/intents.yaml`, `data/sentences.txt`; optional one-shot converter under `scripts/` | no domain tests in W0 |
| Docs | as-built W0 rows → Done; feature map scaffold row | — |
| Ignore | already mostly done; confirm Poetry/`poetry.lock` policy | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Engineer implementing W0 can read `/home/vigil/Downloads/intent_definitions.txt` **or** will be given the file | Commit converted `data/` in W0 PR; treat Downloads path as authoring source only (SF1) |
| A2 | Default branch remains `main` until gitflow/`develop` exists | INIT already allows `main` (L91) |
| A3 | W0 will not install torch/sentence-transformers | Keep deps minimal (V2); add ML deps in W2 |
| A4 | `ast.literal_eval` migration of legacy dict is sufficient | Confirmed in prior feasibility; source file is assignment RHS |

## Recommended spec edits

- Mark Downloads path as **authoring seed only**; W0 Definition of Done = committed `data/intents.yaml` + `data/sentences.txt` in-repo.
- Define `make check` (recommend: `ruff check` + `ruff format --check`) in INIT W0 table or 00-service-profile.
- Change CI stub from Optional → **Required minimal workflow** *or* explicitly say “local Makefile gate suffices; CI deferred.”
- Add one line: W0 Poetry deps = packaging/test/lint only; ML embedder deps start W2.
- Clarify whether `tests/fixtures/` is created in W0.

## PM questions

### Blocking

_None for starting W0._ (SF1–SF3 can be resolved by documented assumptions below if PM silent.)

### Defer

1. **Seed portability:** Confirm W0 must **commit** `data/intents.yaml` / `data/sentences.txt` so the repo is cloneable without `/home/vigil/Downloads/…`? *(Assumption if unanswered: **yes**.)*
2. **`make check` tool:** Approve **Ruff** for lint/format as the W0 `check` target? *(Assumption: **yes**.)*
3. **CI in W0:** Require a GitHub Actions workflow on `main` PRs, or Makefile-only until later? *(Assumption: **add minimal CI** in W0 so remote matches local gate.)*
4. **Fixtures dir:** Create empty `tests/fixtures/` in W0, or wait until W2 HF fixture verify? *(Assumption: **create empty dir + `.gitkeep` in W0** to match tests README.)*
5. **W0 dependency budget:** Confirm no `torch` / `sentence-transformers` until W2? *(Assumption: **yes** — aligns with W0 non-goals.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Snapshot recorded; pre-W0 empty tooling expected |
| F2 Spec → service map | FAIL (gap) | W0 `src/intentifier` absent — expected; tracked G1 |
| F3 Spec → verify map | PASS | W0 uses Makefile gate not named verify scripts; G2 noted |
| F4 Spec → unit map | FAIL (gap) | Smoke unit absent — expected; tracked G1 |
| F5 As-built drift | PASS | As-built “Not started” matches Spec “no src yet” |
| F6 Docs drift | FAIL | SF2, V1 (check undefined; fixtures timing) |
| F7 Overlap risk | PASS / N/A | No classify/HTTP journeys in W0 |
| F8 CI vs live boundary | FAIL | SF3 optional CI vs hard make gate; SF2 |
| F9 Cross-service touch | SKIPPED | N/A — CLI tool; no peer service contracts |
| F10 Assumptions | FAIL | SF1 host-absolute seed path |
| F11 Effort drivers | PASS | V2 dependency-scope driver called out |
| F12 PM questions | PASS | Defer Q1–Q5; zero blocking |

**W0 start recommendation:** **Go** — implement W0 under assumptions D1–D5 unless PM overrides.
