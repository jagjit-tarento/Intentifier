# Feasibility report — INIT-INTENTIFIER-005 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-005 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-005.md](../product/INIT-INTENTIFIER-005.md) (wave **W1**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-005-w0-runtime-session-spec` @ `510bb5a` |
| Review scope | **W1 only** — `RuntimeSession` + `load_runtime_session`; optional `bundle=` on `classify` / `classify_and_log` / `run_batch`; FakeEmbedder units proving no second `build_embedder` / `load_artifacts` when both embedder and bundle are passed. **Not** TUI preload (W2), screen wiring (W3), verify scrub (W4), or initiative Done (W5) |
| Canon | INIT W1 row; S1–S2; locked session contents + construction API; INIT-004 timing scopes unchanged |
| Prior | W0 Accepted — Spec + as-built Planned @ `510bb5a` |

## Summary

**W1 is buildable** as a focused library slice: `embedder=` already exists on classify/pipeline/batch; the gap is optional `bundle=` (skip `load_artifacts`) plus a new `RuntimeSession` / `load_runtime_session` built from `Settings` + `build_embedder` + artifacts. Units with FakeEmbedder can prove reuse without HF. **0 Critical.** Main locks: (1) expand Implementation-Plan Phase W1 before coding; (2) module path (`intentifier.runtime` recommended); (3) how to assert “no second build/load” (monkeypatch counters); (4) whether `assert_artifacts_match` still runs when `bundle=` is provided (recommend yes).

**Findings:** 7 total (0 Critical, 3 Should fix, 1 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 72 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED` | `tests/verify/verify_all.py` |
| `embedder=` optional | Live on classify / pipeline / batch | `classify.py` L86, L124; `pipeline.py` L30; `batch.py` L159–L170 |
| `bundle=` optional | **Absent** — always `load_artifacts` | `classify.py` L101–104 |
| `RuntimeSession` / `load_runtime_session` | **Absent** | no `src/intentifier/runtime.py` |
| Factory modularity | `build_embedder(settings)` from `.env` | `embedders/factory.py` |
| As-built | Runtime session **Planned** W1+; matrix unit/live = no | `implementation-status.md` L28, L52 |
| Feature map | INIT-005 W0 Accepted; Planned W1+ | `tests/README.md` L5 |
| Plan INIT-005 | **Missing** | no `Implementation-Plan-INIT-INTENTIFIER-005.md` |
| Branch tip | W0 only; W1 not cut | `feature/INIT-INTENTIFIER-005-w0-runtime-session-spec` @ `510bb5a` |
| Contracts | No new TSV cols required | INIT-005 L55; §5c unchanged |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 / S1 | `load_runtime_session` → settings + embedder + bundle | — | planned FakeEmbedder | — | **gap** |
| W1 / S2 | `classify(..., bundle=, embedder=)` skips load + build | embedder skip exists; bundle always loaded | planned counters | — | **partial** |
| W1 / pipeline + batch | Pass through `bundle=` | pipeline/batch pass embedder only | planned | — | **gap** |
| Locked / factory | Session via `build_embedder(settings)` | factory live | — | — | **aligned** |
| INIT-004 timings | Unchanged scopes | `classify.py` L93–95, L126–128 | existing | — | **aligned** |
| S3–S4 TUI | Preload + screen reuse | Home status names only | — | — | **out of W1** |
| S5–S6 | Docs + Done | — | — | — | **out of W1** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W1** (TASK/FILE/TEST/WorkManifest) before coding. No INIT-005 plan file exists yet. | Spec W1 L79; missing `Implementation-Plan-INIT-INTENTIFIER-005.md` |
| SF2 | F2 | **Cut `feature/INIT-INTENTIFIER-005-w1-runtime-session`** from W0 tip `510bb5a`. | INIT L74; branch still W0 |
| SF3 | F10 | **Lock module path + reuse proof.** Recommend `intentifier.runtime.RuntimeSession` / `load_runtime_session`. Units: monkeypatch `build_embedder` and `load_artifacts` call counters — assert zero extra calls when both `embedder` and `bundle` are passed. | Spec L43–45, L79; `classify.py` always loads |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | **No new verify script in W1.** Required gate: `make check && make test` (+ optional `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` for no-regression). Live session evidence deferred to W4. | INIT W1 verify focus “—” L79; overlap L94 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F10 | Spec says skip `load_artifacts` when `bundle=` set; silent on `assert_artifacts_match`. Recommend **still assert** (cheap; keeps mismatch refuse). | Spec L44; `classify.py` L121 |
| G2 | F5 | As-built stays Planned until TUI, or flip a library row to unit-tested in W1? Recommend note “library W1 unit-tested; TUI Planned W2+”. | as-built L28, L52 |
| G3 | F2 / F6 | TUI Home/screens, `preload=True`, verify inject — explicitly **out of W1** per wave table. | INIT L80–82 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Runtime session | `src/intentifier/runtime.py` (create) | `tests/unit/test_runtime.py` |
| Classify API | `src/intentifier/classify.py` — optional `bundle=` | extend `test_classify.py` and/or runtime tests |
| Pipeline pass-through | `src/intentifier/pipeline.py` | `test_pipeline.py` if needed |
| Batch pass-through | `src/intentifier/batch.py` | `test_batch_summary.py` optional |
| Docs | INIT W1 Done revision; as-built note; Implementation-Plan | docs |
| TUI / verifies | **Out of W1** | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Scope creep into Home preload / screens | Wave table; W2–W3 own TUI |
| R2 | Changing timing to include construction | Forbidden — INIT-004 lock |
| R3 | Session load pulls real HF in unit tests | FakeEmbedder + monkeypatch factory |
| A1 | `embedder=` path already correct | Only add `bundle=` + session |
| A2 | Batch already reuses one embedder per `run_batch` | Still needs `bundle=` to skip per-probe artifact load |
| A3 | No contracts amend | INIT L55 |

## Recommended spec / plan edits

- Create `Implementation-Plan-INIT-INTENTIFIER-005.md` with Phase W1 TASK/FILE/TEST (this feasibility’s locks).
- Optional INIT note under W1: “when `bundle=` provided, still `assert_artifacts_match`.”
- Do **not** change product timing locks or ADR set.

## PM questions

### Blocking

1. Expand Implementation-Plan Phase W1 (TASK/FILE/TEST) **before** coding?
2. Confirm module path **`intentifier.runtime`**?
3. Prove reuse via **monkeypatch call-counts** on `build_embedder` and `load_artifacts`?
4. When `bundle=` is passed, **still** call `assert_artifacts_match`?

### Defer

1. As-built: partial “library unit-tested” flip in W1, or leave Planned until TUI waves?
2. Any live verify in W1, or units + toolchain only until W4?
3. W1 branch tip = W0 `510bb5a`?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Tip `510bb5a`; 72 units; embedder live; bundle/session gap |
| F2 Spec → service map | PASS→SF2/G3 | Library map clear; branch cut; TUI out |
| F3 Spec → verify map | PASS→V1 | No new verify in W1 |
| F4 Spec → unit map | PASS→SF1 | Plan expand; FakeEmbedder units |
| F5 As-built drift | PASS→G2 | Planned aligned until W1 PR decides flip |
| F6 Docs drift | PASS | Active INIT-005; feature map Planned W1+ |
| F7 Overlap risk | PASS | Units only; no live duplicate |
| F8 CI vs live boundary | PASS | No GHA; HF not required for W1 |
| F9 Cross-service touch | PASS / N/A | No contracts change |
| F10 Assumptions | PASS→SF3/G1 | Path + assert lock needed |
| F11 Effort drivers | PASS | Small API + new module + units |
| F12 PM questions | PASS | Blocking 1–4; Defer 1–3 |
