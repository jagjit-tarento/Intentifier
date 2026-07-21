# Feasibility report — INIT-INTENTIFIER-001 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-001 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) (wave **W3**) |
| Repo | `/home/vigil/Workspace/Intentifier` (`jagjit-tarento/Intentifier`) |
| Date | 2026-07-21 |
| Branch | `main` @ `37b519e` |
| Review scope | **W3 only** — cosine-distance classify + artifact/env mismatch guard |
| Prior | W0–W2 **Done**; this file supersedes prior wave feasibility at same path |
| Canon | ADR-002; ADR-001 mismatch rule; contracts §4 invalidation; plan Phase W3 (outline only) |

## Summary

**W3 is buildable** and comparatively low risk: W2 already ships L2-normalized centroids, `load_artifacts`, embedders, and `intents_hash` in `meta.json`. Expected gaps: no `compare/`, `classify.py`, or `verify_classify_fixture_intent`. **0 Critical**. Main process gap: implementation plan **Phase W3 is still an outline** — expand via `/spec-implementation-plan` before coding. Decide whether live verify needs HF (precompute mini + classify example) or may use in-process FakeEmbedder artifacts for a network-free verify.

**Findings:** 6 total (0 Critical, 2 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 19 — smoke, data, config, centroid, artifacts, mocked openai | `tests/unit/`; **no** classify/cosine tests |
| Live verify | W1 counts + W2 HF fixture (skip-or-pass) | `verify_all` REGISTERED; **no** `verify_classify_fixture_intent` |
| As-built | Classify **Not started** | [implementation-status.md](../as-built/implementation-status.md) L12, L23 |
| Source | config, data, embedders, centroid, artifacts | `NO_CLASSIFY`, `NO_COMPARE` |
| Artifacts API | `load_artifacts` / `save_artifacts` / `hash_intents_file` | [artifacts.py](../../../src/intentifier/artifacts.py) |
| Settings | `COMPARISON_METHOD` only `cosine_distance` | [config.py](../../../src/intentifier/config.py) |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| ADR-002 CosineDistanceEngine | \(d=1-\cos\); argmin; top-k | none | known vectors | — | **gap** |
| ADR-002 ComparisonEngine protocol | Plugin seam; only cosine in v1 | none | — | — | **gap** |
| Pipeline classify | Embed probe → compare to centroids | none | fake embedder + vectors | fixture string → intent | **gap** |
| Contracts §4 / S5 mismatch | Refuse if embedder/model/`intents_hash` ≠ meta | none | mismatch cases | optional smoke | **gap** |
| INIT W3 verify | `verify_classify_fixture_intent` | none | — | planned | **gap** |
| W2 prerequisite | Centroids + load + embedders | present | yes | yes | **exists** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 | Plan **Phase W3 is outline-only** (“Load artifacts; refuse mismatch; cosine top-k…”) — not executable TASK/FILE tables. Refresh `/spec-implementation-plan` W3 before implement. | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-001.md) L132–134; DEP still says “W2 (next)” L157 |
| SF2 | F3 / F8 | Spec does **not** define `VERIFY_HF` skip for W3 classify verify (unlike W2). Clarify: live HF required for verify, or allow FakeEmbedder end-to-end verify without network. | INIT L100, L113; W2 skip only on precompute verify |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Keep overlap clean: unit = distance matrix / mismatch on synthetic vectors; verify = one fixture string → expected intent (do not re-assert all cosine edge cases). | INIT L124; ownership table L113 |
| V2 | F10 | ADR-002: L2-normalize **probe** as well as centroids before distance — ensure classify does this (centroids already normalized at W2 write). | ADR-002 L24–28; [centroid.py](../../../src/intentifier/centroid.py) `l2_normalize` |

### Gap (informational)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No classify/compare modules — correct pre-W3. | F1 |
| G2 | F5 | As-built W3 Not started — **aligned**. | as-built L12, L23 |

## Impact surface (W3 implementation)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Compare | `src/intentifier/compare/base.py`, `cosine.py` | `test_cosine.py` |
| Classify | `src/intentifier/classify.py` — load artifacts, mismatch guard, embed probe, top-k | `test_classify.py` |
| Factory | comparison engine from `Settings.comparison_method` | thin unit |
| Verify | `verify_classify_fixture_intent.py`; register in `verify_all` | mini fixture + embedder |
| Docs | as-built W3; tests README feature map | same PR |

**Not in W3:** CLI, TSV logging (W4), batch (W5).

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Verify needs artifacts that match current embedder | Build from `intents_mini.yaml` in verify (precompute then classify) or inject FakeEmbedder |
| A2 | Default top-k = 3 (matches `top3_intents` in results contract) | Lock in plan; W4 logs later |
| A3 | Mismatch checks: `embedder`, `embedding_model`, `intents_hash` vs current Settings + intents file | Hard error with clear message (S5) |
| A4 | No new deps beyond NumPy (already present) | Effort low vs W2 |

## Recommended spec / plan edits

- Expand Phase W3 TASK/FILE/TEST in implementation plan (SF1).
- Document W3 verify strategy: HF live vs FakeEmbedder (SF2).
- State top-k default = 3 and probe L2-normalize (V2).

## PM questions

### Blocking

_None for starting W3 planning under FakeEmbedder-or-HF verify._

### Defer

1. **W3 verify network?** Prefer (A) live HF: precompute mini fixture then classify a known example string, or (B) network-free: FakeEmbedder + temp artifacts in verify? *(Assumption: **A** for realism, with optional **B**-style coverage only in unit tests.)*
2. **top-k default?** *(Assumption: **3**.)*
3. **Mismatch on `COMPARISON_METHOD`?** Meta has `comparison_method_default`; refuse if Settings method ≠ meta / ≠ cosine? *(Assumption: refuse if Settings ≠ `cosine_distance` or ≠ meta default when present.)*
4. Expand W3 plan before code? *(Assumption: **yes** — `/spec-implementation-plan` W3 next.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Post-W2 baseline recorded |
| F2 Spec → service map | FAIL (gap) | classify/compare absent — G1 |
| F3 Spec → verify map | FAIL (gap) | verify script absent — expected; SF2 |
| F4 Spec → unit map | FAIL (gap) | No cosine/classify units — expected |
| F5 As-built drift | PASS | W3 Not started matches reality |
| F6 Docs drift | FAIL | SF1 thin W3 plan; stale “W2 next” |
| F7 Overlap risk | PASS | V1 guidance clear |
| F8 CI vs live boundary | FAIL | SF2 W3 verify/HF policy unclear |
| F9 Cross-service touch | SKIPPED | N/A |
| F10 Assumptions | FAIL | V2 probe normalize; top-k; verify strategy |
| F11 Effort drivers | PASS | Pure NumPy + reuse W2 — low complexity |
| F12 PM questions | PASS | Defer Q1–Q4; zero blocking |

**W3 start recommendation:** **Go** after `/spec-implementation-plan` W3, under defer assumptions Q1–Q3.
