# Feasibility report — INIT-INTENTIFIER-001 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-001 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) (wave **W1**) |
| Repo | `/home/vigil/Workspace/Intentifier` (`jagjit-tarento/Intentifier`) |
| Date | 2026-07-21 |
| Branch | `main` |
| Review scope | **W1 only** — intents/sentences loaders + env config |
| Prior | W0 delivered (`4fa4661`); [prior W0 feasibility](Feasibility-Report-INIT-INTENTIFIER-001.md) superseded by this W1 review at same path |
| Canon | [03-data-contracts.md](../product/03-data-contracts.md) §1–3; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-001.md) Phase W1 |

## Summary

**W1 is buildable** on the post-W0 baseline. Committed `data/intents.yaml` (45 intents, ids match contract regex) and `data/sentences.txt` (40 probes) unblock loaders; `.env.example` defines Settings defaults. Expected gaps: no `config.py` / `data/*.py`, no PyYAML/`python-dotenv` deps, no `verify_data_load_counts` / `verify_all`. **0 Critical** blockers. Clarify whether Settings requires a physical `.env` file or env-vars-only with `.env.example` defaults (defer assumption: env-vars + optional dotenv file).

**Findings:** 6 total (0 Critical, 2 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | Smoke only (`test_smoke_import.py`); `testpaths=["tests/unit"]` | `tests/unit/`; [pyproject.toml](../../../pyproject.toml) |
| Live verify | Empty dir; inventory planned W1+ | `tests/verify/.gitkeep`; [tests/README.md](../../../tests/README.md) |
| As-built | W0 Done; W1 loaders **Not started** | [implementation-status.md](../as-built/implementation-status.md) |
| Source | Package shell only | `src/intentifier/__init__.py` — no `config.py` / `data/` |
| Data files | Present and schema-shaped | `data/intents.yaml`, `data/sentences.txt` |
| Config contract | `.env.example` present; no `python-dotenv` / PyYAML in Poetry | [.env.example](../../../.env.example); `NO_YAML_DOTENV_DEPS` |
| Local gate | `make check && make test` (no GHA) | as-built Testing harness |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 IntentBank | Load/validate YAML per contracts §1 | none | planned `test_intents.py` | counts only | **gap** (expected) |
| W1 SentenceBank | Load TXT; ignore blank/`#` | none | planned `test_sentences.py` | counts | **gap** (expected) |
| W1 Settings | Env / `.env`; reject bad `EMBEDDER` / `COMPARISON_METHOD` | none | planned `test_config.py` | defaults from `.env.example` | **gap** (expected) |
| W1 verify | `verify_data_load_counts` | none | — | planned | **gap** (expected) |
| W1 verify_all | Aggregator stub (plan) | none | — | planned | **gap** (expected) |
| W0 data seed | Committed intents/sentences | `data/*` | — | — | **exists** (prerequisite met) |
| Deps | PyYAML + python-dotenv (plan dotenv; YAML implied) | not in `pyproject.toml` | — | — | **gap** (W1 must add) |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F2 | W1 needs **PyYAML** (and plan’s **python-dotenv**) but neither is declared in Poetry yet — add in W1 PR, not W2. | Plan TASK-W1-03; `pyproject.toml` has only pytest/ruff; contracts §1 is YAML |
| SF2 | F6 | Contracts §1 says duplicate examples “warn, keep one (implementation choice documented in as-built)” — W1 must pick warn-vs-reject and record in as-built, or Spec stays ambiguous for unit expectations. | [03-data-contracts.md](../product/03-data-contracts.md) L38–39; as-built has no W1 note yet |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | INIT unit/verify table: Config verify = “Load defaults from `.env.example`”. Confirm verify may run **without** a copied `.env` (read example file or rely on code defaults matching example). | INIT L109; plan TEST-W1-V only mentions counts — slight plan/spec wording drift |
| V2 | F3 | `verify_all` first appears in W1 plan — should run only landed scripts (W1 count verify) and not fail on missing W2–W5 scripts. | Plan TASK-W1-05; tests README inventory W2+ still planned |

### Gap (informational)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No loaders, Settings, or W1 unit/verify modules — correct pre-W1 state. | F1 snapshot |
| G2 | F5 | As-built W1 = Not started / `—` — **aligned** with Spec (not drift). | as-built L10, L21 |

## Impact surface (W1 implementation)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Intents load | `src/intentifier/data/intents.py` (+ `__init__.py`) | `tests/unit/test_intents.py` (tmp_path bad YAML, empty examples, id regex) |
| Sentences load | `src/intentifier/data/sentences.py` | `tests/unit/test_sentences.py` |
| Settings | `src/intentifier/config.py` | `tests/unit/test_config.py` (bad EMBEDDER/COMPARISON_METHOD) |
| Deps | `pyproject.toml` / `poetry.lock` — `pyyaml`, `python-dotenv` | — |
| Verify | `tests/verify/verify_data_load_counts.py`, `verify_all.py` | print counts from `data/`; exit 0 |
| Docs | as-built W1 rows; `tests/README.md` feature map | same PR |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Settings work with process env + optional `.env`; `.env.example` is documentation + verify baseline, not required on disk as `.env` | Document in as-built; verify uses code defaults or parses `.env.example` |
| A2 | Committed `data/intents.yaml` already validates under contract rules | Spot-check: 45 ids, 0 regex failures |
| A3 | Gold TSV / batch accuracy out of W1 | Defer to W5 per Spec |
| A4 | No GHA — verify run is local/manual | PR checklist includes verify command |

## Recommended spec edits

- Optional: align INIT Config verify row with plan (“print counts” vs “load `.env.example`”) — both OK if verify does counts **and** asserts Settings defaults match `.env.example` keys.
- Optional: state duplicate-example policy as **dedupe with warning** (or reject) so unit tests are unambiguous.
- Contracts L5 Downloads path is historical after W0 — mark as authoring-only (non-blocking).

## PM questions

### Blocking

_None for starting W1._

### Defer

1. **`.env` required?** May Settings load from environment variables alone when `.env` is absent, with defaults equal to `.env.example`? *(Assumption: **yes**.)*
2. **Duplicate examples:** Dedupe+warn, or hard-fail validation? *(Assumption: **dedupe + warn** per contracts wording.)*
3. **`verify_all` in W1:** Only invoke scripts that exist (W1), skip/omit future waves? *(Assumption: **yes** — fail only on registered-and-present failures.)*
4. **Settings validate `OPENAI_API_KEY` when `EMBEDDER=openai_compat` in W1?** *(Assumption: **warn or soft-check in W1; hard-require at embed time in W2** — keeps W1 offline-friendly.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Post-W0 baseline recorded |
| F2 Spec → service map | FAIL (gap) | Loaders absent — expected G1; SF1 deps |
| F3 Spec → verify map | FAIL (gap) | Scripts absent — expected; V1–V2 wording |
| F4 Spec → unit map | FAIL (gap) | W1 unit modules absent — expected G1 |
| F5 As-built drift | PASS | W1 Not started matches reality |
| F6 Docs drift | FAIL | SF2 duplicate-example policy |
| F7 Overlap risk | PASS | Unit=schema edges; verify=counts — no overlap if followed |
| F8 CI vs live boundary | PASS | Local make + manual verify; no GHA (locked) |
| F9 Cross-service touch | SKIPPED | N/A — CLI, no peer services |
| F10 Assumptions | FAIL | SF1 missing YAML/dotenv deps until W1 |
| F11 Effort drivers | PASS | Small pure-Python wave; deps add is main driver |
| F12 PM questions | PASS | Defer Q1–Q4; zero blocking |

**W1 start recommendation:** **Go** under defer assumptions Q1–Q4.
