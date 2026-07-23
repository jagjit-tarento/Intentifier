# Feasibility report — INIT-INTENTIFIER-003 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-003 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-003.md](../product/INIT-INTENTIFIER-003.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-003-w4-tsv-tui-capability` @ `f647e6e` |
| Review scope | **W5 only** — Close initiative: S6 evidence, gold→capability derivation (optional summary cols), `verify_all` scrub, as-built **Done**, `/ground-spec`; optional weak-margin / abstain docs polish. **Not** soft re-rank or ML heads |
| Canon | INIT W5 row; S6–S7; contracts §5 batch summary note; Deferred live S6; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-003.md) Phase W5 stub |
| Prior | W1–W4 Done — v2 bank, dual centroids, hierarchical classify, TSV/TUI capability |

## Summary

**W5 is buildable** as a **close-out / docs + light verification** wave: product runtime for hierarchy is already live through W4. Remaining work is proving S6 (or documenting the W3 FakeEmbedder cascade as the gold fixture), optional `capability_of(gold_intent)` helpers / summary polish, scrubbing `verify_all` + as-built to mark INIT-003 **Done**, and `/ground-spec`. **0 Critical.** Main locks: (1) S6 acceptance bar — live full-bank HF vs document existing cascade; (2) whether “gold capability derivation” means a unit helper only or per-capability summary rows; (3) how much optional polish (abstain / weak-margin) belongs in this PR. Plan Phase W5 is outline-only — expand before coding.

**Findings:** 9 total (0 Critical, 3 Should fix, 2 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 69 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED`; HF SKIP on `VERIFY_HF=0` | `verify_all.py` L8–17 |
| As-built | Hierarchy row still **Planned** (close W5); W1–W4 pieces **Done**; live S6 Deferred | `implementation-status.md` L18–22, L74 |
| Runtime | Hard hierarchy + dual Prediction + TSV/TUI capability | `classify.py`; `logging_tsv.py`; TUI screens |
| S6 corpus | Examples under `vehicle_settings.open_drive_settings` in `data/intents.yaml` | L391–397 |
| S6 unit evidence | FakeEmbedder cascade → `vehicle_settings` / `open_drive_settings` | `test_classify.py` `test_hierarchy_cascade_differs_from_flat` |
| Gold | Intent-level only; `IntentBank.capability_of` exists | `intents.py` L54; contracts gold note |
| Summary | Per-intent + `__overall__` only | `batch.aggregate_summary` L84–118; contracts L202 |
| Plan W5 | Stub only | Implementation-Plan L183–185 |
| Feature map | Still says INIT-003 “runtime Planned” | `tests/README.md` L5 |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W5 / S6 | “refine drive settings” → `vehicle_settings` | Examples in bank; FakeEmbedder cascade exists; no live full-bank verify | cascade unit | optional new / docs | **partial** — lock acceptance |
| W5 / S7 | `make check && make test && verify_all`; as-built Done | Gate green today under SKIP; as-built still Planned | — | `verify_all` | **gap** (docs close) |
| W5 | Gold capability derivation | `capability_of` exists; unused in batch summary | optional unit | — | **gap** / optional |
| W5 | Summary optional cols | Intent-only summary | optional | — | **nice-to-have** (contracts) |
| W5 | Polish / weak-margin note | Abstain out of S-criteria | docs | — | **optional** |
| Soft re-rank | Out of INIT | Deferred | — | — | **out of scope** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock S6 bar.** Spec allows “verify **or** documented gold fixture.” W3 cascade unit already proves hierarchy picks `vehicle_settings` when centroids are crafted; bank contains the paraphrase example. Recommend **(A)** treat cascade + bank examples + as-built note as S6 Done, **or (B)** add `verify_classify_settings_paraphrase` on full `data/intents.yaml` under `VERIFY_HF` (flaky / heavy). Prefer **A** unless PM wants live MiniLM proof. | INIT S6; as-built Deferred L74; `test_hierarchy_cascade_differs_from_flat`; `data/intents.yaml` |
| SF2 | F10 | **Lock gold capability scope.** “Gold capability derivation” = derive expected capability via `bank.capability_of(gold_intent)` for asserts / optional accuracy splits. Per-capability summary TSV rows remain **optional** (contracts L202) — do not block S7 on them. | INIT W5 row; `capability_of`; `aggregate_summary` |
| SF3 | F2 / F6 | **Close-out doc pack in same PR:** INIT Status Done; as-built hierarchy **Done**; remove Deferred live-S6 row (or mark Satisfied-by-cascade); `tests/README.md` + `AGENTS.md` active INIT; optional weak-margin note in contracts/ADR. No classify math changes. | S7; as-built L18; tests/README L5 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | W5 gate should run `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` (all REGISTERED scripts already present — scrub for green SKIP/PASS). Optional: register a new S6 live script only if SF1=B. | INIT W5 / S7; `verify_all.py` |
| V2 | F7 | If adding live S6 verify, assert **capability_id == vehicle_settings` only** — do not re-prove cosine formula or MiniLM quality beyond that smoke. Cascade math stays in units. | INIT overlap rule |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Plan Phase W5 is **outline-only** — expand TASK/FILE/TEST (`/spec-implementation-plan W5`). | Implementation-Plan L183–185 |
| G2 | F5 | As-built still marks overall hierarchy **Planned** until W5 close. | as-built L18 |
| G3 | F6 | Feature map / INIT status still “close W5” / “runtime Planned” wording drift. | tests/README L5; INIT Status L6 |
| G4 | F9 | W0–W4 not on `main`. W5 stacks on W4 tip `f647e6e`. | `git` |

## Impact surface (W5)

| Area | Likely files | Test touch |
|------|--------------|------------|
| S6 (if A) | Docs / as-built only | Point at existing cascade unit |
| S6 (if B) | New `tests/verify/verify_*.py` + maybe fixture | `VERIFY_HF` smoke |
| Gold helper (optional) | `batch.py` or small util + unit | `test_batch_summary.py` / new |
| Summary capability cols (optional) | `aggregate_summary` / `SUMMARY_HEADER` | summary units + batch verify |
| Docs close | INIT, as-built, tests/README, AGENTS, plan WorkManifest | — |
| Ground-spec | Spec/as-built alignment pass | checklist |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Live MiniLM S6 flaky on full 63-intent bank | Prefer SF1 A; or isolate small settings fixture |
| R2 | Scope creep into abstain thresholds / soft re-rank | Spec: optional polish not required for S-criteria; soft re-rank out of INIT |
| R3 | Per-capability summary changes break TUI batch display | Keep optional; default leave intent-only summary |
| A1 | W1–W4 product complete for S1–S5 | As-built + prior waves |
| A2 | `verify_all` inventory complete for S7 | REGISTERED already lists all landed verifies |

## Recommended plan edits (flag only)

1. Expand Phase W5 with TASK/FILE/TEST and locked SF1–SF3 defaults.
2. Explicit S6 evidence pointer (cascade test name + bank path) if choosing A.
3. List doc files for Done flip + `/ground-spec` checklist.

## PM questions

### Blocking

1. **S6 acceptance:** (A) document W3 FakeEmbedder cascade + bank examples as the gold fixture (recommended), or (B) add live HF verify on full/production bank paraphrase?
2. **Gold capability derivation:** unit helper / docs only, or also emit optional per-capability rows in `summary_*.tsv`?
3. **Polish in W5:** docs-only close (recommended), or also implement abstain / weak-margin runtime behavior?

### Defer

1. Merge W0–W4 to `main` before W5 PR, or stack one more wave?
2. Weak-margin note: contracts vs ADR-004 appendix vs skip?
3. Keep INIT-003 as Active in `AGENTS.md` until merge, or point to next INIT immediately after Done?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W4 tip ready; close remaining |
| F2 Spec → service map | PASS | mostly docs; optional batch/verify |
| F3 Spec → verify map | PASS / V1 | `verify_all` exists; optional S6 script |
| F4 Spec → unit map | PASS / G1 | cascade exists; plan expand |
| F5 As-built drift | PASS / G2 | Planned until W5 expected |
| F6 Docs drift | PASS / G3 / SF3 | README / INIT status |
| F7 Overlap risk | PASS / V2 | S6 live = capability smoke only |
| F8 CI vs live | PASS | No CI; VERIFY_HF skip for gate |
| F9 Cross-service | PASS / G4 | Stack merge |
| F10 Assumptions | FAIL→SF1–SF3 | S6 / gold / polish locks |
| F11 Effort drivers | PASS | See below |
| F12 PM questions | PASS | Numbered |

### F11 Effort drivers (W5)

| Driver | Why |
|--------|-----|
| S6 evidence choice | Docs-only vs new HF verify |
| Optional summary schema | Touches batch + TUI display if enabled |
| Close-out doc consistency | Many small status flips |
| Ground-spec discipline | Spec ↔ as-built ↔ tests alignment |

---

**Merge recommendation:** **Buildable — proceed after Blocking Q1–Q3** (or adopt defaults: **S6=A** document cascade; **gold=helper/docs only**; **polish=docs-only close**). Expand implementation plan before coding. Do **not** reopen classify/TSV schema unless optional summary cols are explicitly chosen.
