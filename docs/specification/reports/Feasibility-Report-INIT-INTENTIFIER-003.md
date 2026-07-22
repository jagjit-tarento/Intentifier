# Feasibility report — INIT-INTENTIFIER-003 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-003 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-003.md](../product/INIT-INTENTIFIER-003.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-003-w1-intent-bank-v2` @ `e736f1b` |
| Review scope | **W2 only** — Dual capability + intent centroids; `intent_capability_ids`; `meta.schema_version: 2`; precompute + artifact load/save; **not** two-stage classify (W3) |
| Canon | INIT W2 row; S2 (partial — write refuse stale); contracts §4b; ADR-004 capability prototype; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-003.md) Phase W2 |
| Prior | W1 Done — v2 `IntentBank` + `capability_id` on every intent; flat classify still live |

## Summary

**W2 is buildable** on the W1 bank: extend `compute_centroids` (or sibling) to emit capability centroids per ADR-004, extend `save_artifacts` / `load_artifacts` / `ArtifactBundle` for contracts §4b keys, bump `meta.schema_version` to **2**, update `scripts/precompute_intent_embeddings.py` and `verify_precompute_hf_fixture`. **0 Critical.** Main design locks: (1) single `.npz` vs split files; (2) capability centroid = re-embed all child examples vs **weighted mean of intent centroids** (mathematically equivalent if intent means are example-means); (3) keep writing intent matrix under key `centroids` (and optionally also `intent_centroids`) so **current flat `classify`** keeps working until W3. W0/W1 still not on `main` — stack or merge before landing W2 alone.

**Findings:** 9 total (0 Critical, 3 Should fix, 3 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| W1 bank | v2; 17 caps / 63 intents; `capability_id` set | `IntentBank.load(data/intents.yaml)`; `intents.py` |
| Intent centroids | `compute_centroids(bank)` intent-only | `centroid.py` L16–42 |
| Artifacts | schema_version **1**; keys `intent_ids`, `centroids`, `example_counts` | `artifacts.py` L47–65, L70–88 |
| Precompute script | Intent-only save | `scripts/precompute_intent_embeddings.py` L39–50 |
| Classify | Flat rank on `bundle.centroids` / `intent_ids` | `classify.py` + `load_artifacts` |
| HF verify | Asserts intent rows only; schema 1 roundtrip | `verify_precompute_hf_fixture.py` L56–79 |
| Unit artifacts | Expects `meta["schema_version"] == 1` | `test_artifacts.py` L42 |
| Contracts §4b | Dual keys + `intent_capability_ids`; single or split npz | `03-data-contracts.md` L145–161 |
| As-built | Dual capability centroids **Deferred** / Planned | `implementation-status.md` Deferred row |
| Plan W2 | Outline only (“TASK-W2-01…03”) | Implementation-Plan L165–173 |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W2 / S2 (write half) | Precompute writes capability + intent centroids | Intent-only today | `test_artifacts` / new centroid tests | `verify_precompute_hf_fixture` | **gap** |
| W2 | `intent_capability_ids` parallel to intents | Not in npz | assert alignment with bank | — | **gap** |
| W2 | `meta.schema_version: 2` + capability_count | meta still 1 | update | update | **gap** |
| S2 refuse stale | Classify refuses schema 1 when runtime expects 2 | No schema_version check in `assert_artifacts_match` | add in W2 or W3 | — | **partial** — lock wave |
| W3 | Two-stage classify | Out of W2 | — | — | **deferred** |
| ADR-004 | Capability = mean of all child examples | Not computed | unit FakeEmbedder | — | **gap** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock packaging:** prefer **one** `intent_centroids.npz` with both levels (contracts allow split). Avoid two files unless PM requires. | contracts §4b L147 |
| SF2 | F10 | **Lock capability math:** (A) weighted average of intent centroids by `example_counts` (no extra embeds; ≡ example-union mean), or (B) re-embed all examples under capability. Recommend **A** for speed/determinism with FakeEmbedder tests. | ADR-004; `centroid.py` |
| SF3 | F2 / F7 | **Keep flat classify alive in W2:** continue populating `centroids` (intent matrix) and/or teach `load_artifacts` to expose `.centroids` from `intent_centroids`. Do **not** require W3 in the same PR. Optionally add `assert_artifacts_match` refuse if `schema_version != 2` once writers only emit 2. | `classify.py`; ArtifactBundle L23–27 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Extend `verify_precompute_hf_fixture` for schema 2: capability rows, `intent_capability_ids` length == N, meta `capability_count`. Keep SKIP on `VERIFY_HF=0`. | INIT W2 verify focus; verify script L71–79 |
| V2 | F7 | Shape/map consistency in **units** (FakeEmbedder); HF verify only smoke live embed + roundtrip — no cosine quality asserts. | INIT overlap rule |
| V3 | F8 | Users must **re-precompute** after W2 (schema 1 artifacts invalid). Document in README/as-built (same as W1 hash note). | contracts L161 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Plan Phase W2 is **outline-only** — expand TASK/FILE/TEST before coding (`/spec-implementation-plan W2`). | Implementation-Plan L165–173 |
| G2 | F5 | As-built must flip “dual centroids” from Deferred to Done in W2 PR; hierarchy classify stays Planned. | as-built Deferred |
| G3 | F9 | W0+W1 not merged to `main` (`main` @ INIT-002). W2 PR stacks on W1 tip — merge order W0→W1→W2 or single stack PR. | `git`; branches |

## Impact surface (W2)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Centroid | `src/intentifier/centroid.py` — add `compute_capability_centroids` or extend return | `test_centroid.py` |
| Artifacts | `src/intentifier/artifacts.py` — save/load/bundle schema 2 | `test_artifacts.py` rewrite |
| Precompute | `scripts/precompute_intent_embeddings.py` | prints capability_count |
| Classify guards | `classify.assert_artifacts_match` — optional schema_version==2 | `test_classify.py` mismatch case |
| Verify | `tests/verify/verify_precompute_hf_fixture.py` | schema 2 asserts |
| Call sites of `save_artifacts` | classify/batch unit helpers writing fake artifacts | `test_classify.py`, `test_batch_summary.py` — emit schema 2 or dual-write |
| Docs | contracts §4a mark historical; as-built; README | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Rename-only `centroids` → `intent_centroids` breaks classify mid-wave | Keep `centroids` alias or update classify load in W2 minimally |
| R2 | Capability from intent means ≠ re-embed if embedder non-linear batching quirks | Prefer A; document equivalence assumption |
| R3 | Fake unit tests still write schema 1 → false greens | Update all `save_artifacts` call sites in W2 |
| R4 | Large bank (63 intents) HF precompute slower | Unchanged order; capability adds cheap aggregation if A |
| A1 | W2 does not change Prediction / TUI / TSV | Matches INIT wave split |
| A2 | `intent_capability_ids[i]` must equal `bank.intents[intent_ids[i]].capability_id` | Unit assert |

## Recommended plan edits (flag only)

1. Expand Phase W2 with full TASK/FILE/TEST (implementation-plan skill).
2. Record SF1–SF3 locks in plan “W2 locked decisions”.
3. List every `save_artifacts` caller to migrate.

## PM questions

### Blocking

1. **Capability centroid computation:** weighted mean of intent centroids **(A)** vs re-embed all child examples **(B)**?
2. **Artifact packaging:** single `intent_centroids.npz` with both levels (recommended) vs split files?
3. In W2, should `classify` **refuse** `schema_version != 2`, or accept schema 2 files while still flat-ranking intents until W3?

### Defer

1. Also write duplicate key `intent_centroids` alongside `centroids` for clarity?
2. Store capability order = `bank.capability_ids` insertion order from YAML?
3. Merge W0+W1 to `main` before opening W2 PR, or continue stacked feature branches?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W1 bank ready; artifacts still v1 |
| F2 Spec → service map | PASS | centroid/artifacts/precompute/classify mapped |
| F3 Spec → verify map | PASS | precompute verify exists; needs schema 2 asserts |
| F4 Spec → unit map | PASS / G1 | Need expanded plan + test_artifacts rewrite |
| F5 As-built drift | PASS / G2 | Planned/Deferred expected pre-W2 |
| F6 Docs drift | PASS | contracts §4b ready; §4a historical |
| F7 Overlap risk | PASS | V2 guidance |
| F8 CI vs live | PASS | VERIFY_HF skip; re-precompute note |
| F9 Cross-service | PASS / G3 | Merge stack |
| F10 Assumptions | FAIL→SF1–SF3 | Math/packaging/classify compat |
| F11 Effort drivers | PASS | See below |
| F12 PM questions | PASS | Numbered |

### F11 Effort drivers (W2)

| Driver | Why |
|--------|-----|
| ArtifactBundle API break | All save/load call sites |
| Equivalence of capability aggregation | Test carefully with FakeEmbedder |
| Backward compat with flat classify | Alias or dual keys |
| Verify + unit schema assertions | Prevent shipping schema 1 writers |

---

**Merge recommendation:** **Buildable — proceed after Blocking Q1–Q3** (or adopt defaults: **A**, **single npz**, **refuse schema≠2 in assert_artifacts_match while flat-ranking intents**). Expand implementation plan before coding. Do not implement two-stage classify in W2.
