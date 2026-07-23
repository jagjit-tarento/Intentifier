# Feasibility report — INIT-INTENTIFIER-004 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-004 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-004.md](../product/INIT-INTENTIFIER-004.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-004-w4-batch-verify` @ `8a2a25b` |
| Review scope | **W5 only** — Close-out / ground-spec: INIT Status **Done**; as-built marks INIT-004 Done; S1–S6 checklist; optional README cold-start note; confirm `summary_*.tsv` latency aggregates **skipped**. **Not** new product timing features |
| Canon | INIT W5 row; S1–S6; Ground-spec paragraph; Locked “Batch summary / Cold start”; as-built Deferred latency aggregates |
| Prior | W0–W4 Done — Prediction, `runs.tsv`, TUI display, verify presence asserts @ `8a2a25b` |

## Summary

**W5 is buildable** as a **docs / ground-spec close** with no required `src/` work: S1–S5 product paths and W4 live presence asserts already ship. Remaining work is flipping Status → **Done**, aligning as-built / feature map / router docs / profile, running the gate, documenting S1–S6 Met, and optionally adding a README cold-start one-liner while confirming summary latency aggregates stay deferred. **0 Critical.** Main locks: (1) expand Implementation-Plan Phase W5 before coding; (2) whether cold-start README is required for Done or optional; (3) confirm skip of `summary_*.tsv` latency polish; (4) cut `feature/INIT-INTENTIFIER-004-w5-close` from W4 tip.

**Findings:** 8 total (0 Critical, 3 Should fix, 1 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 72 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED`; timing presence asserts in batch + type + select/random | `verify_all.py`; W4 @ `8a2a25b` |
| As-built product | Latency Prediction / TSV / TUI / batch cols all **Done** | `implementation-status.md` L24–27 |
| As-built matrix | TSV + TUI `live-verified=skip-or-pass`; Prediction `live-verified=no` (units only) | L48–50 |
| As-built harness | “W0–W4 Done; close Planned W5” | L54 |
| Contracts §5c | **live** (W2+) | `03-data-contracts.md` §5c |
| Summary TSV | Accuracy-only (`intent_id`, counts); **no** latency cols | `batch.py` `SummaryRow` / `aggregate_summary` |
| README | No cold-start / warm-up note; Launch blurb omits timing labels | `README.md` L26–38 |
| AGENTS Active INIT | Still “Accepted W0; runtime Planned” | `AGENTS.md` L20 |
| Spec index | INIT-004 “Accepted; runtime Planned W1–W5” | `docs/specification/README.md` L22, L29 |
| Profile | Purpose mentions latency; Active INIT line stale | `00-service-profile.md` L7, L42 |
| Plan W5 | Stub only | Implementation-Plan “Phase W5 — STUB” |
| Branch tip | W4 Done; W5 not cut | `feature/INIT-INTENTIFIER-004-w4-batch-verify` @ `8a2a25b` |
| Ground report file | None historically for INIT-003/004 | `docs/specification/reports/` |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| S1 | Prediction timings on success | `classify.py` / `Prediction` | yes | via TSV/TUI presence | **exists** |
| S2 | `total_ms ≈ embed + classify` | units | yes | — | **exists** |
| S3 | TUI embed + classify display | type/select/random widgets | Pilot yes | label asserts W4 | **exists** |
| S4–S5 | `runs.tsv` timing cols all modes | `append_run` + batch | yes | header asserts W4 | **exists** |
| S6 | gate green + as-built INIT-004 **Done** | gate green under HF=0; as-built not yet initiative Done | — | W4 scrub | **partial** — Status/docs flip gap |
| W5 / cold start | Document warm-up in TUI/help or README one-liner | contracts §5c documents inclusion; README silent | — | — | **gap** (optional per INIT) |
| W5 / batch summary | No required latency aggregates | `SummaryRow` has none; Deferred row | — | — | **aligned** if skip confirmed |
| Ground-spec | Spec ↔ as-built ↔ `tests/README` for S1–S6 | Feature map already W4-aligned; Status/AGENTS/README index stale | — | — | **gap** — W5 docs |
| Batch TUI per-probe timings | Out of INIT / not W5 target | Batch screen summary-only | — | — | **out of scope** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W5** before coding: TASK/FILE/TEST for Status Done, S1–S6 Met table, as-built initiative Done, AGENTS / spec README / profile flips, optional cold-start README, summary-skip confirm, gate, WorkManifest. | Plan L133–137 stub; WorkManifest W5 `status: stub` |
| SF2 | F5 / F6 | **Router + index docs drift.** W5 must flip `AGENTS.md` Active INIT, `docs/specification/README.md` Active initiative / product table, and `00-service-profile.md` INIT-004 line to **Done** (no initiative *block* in AGENTS — pointer only). | `AGENTS.md` L20; spec README L22, L29; profile L42 vs INIT Status still Accepted |
| SF3 | F2 | **Cut `feature/INIT-INTENTIFIER-004-w5-close`** from W4 tip `8a2a25b`. | INIT L77; plan WorkManifest L200–204 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | **No new verify scripts required.** Re-run W4 gate for S6: `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all`. Optional HF live. Do not add absolute ms asserts. | INIT S6 L110; overlap L97; as-built “no GitHub Actions” L59 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F10 | Cold-start README one-liner is **optional** in W5 target — decide required vs skip-for-Done. Contracts already state warm-up inside `embed_texts` counts toward `embed_ms`. | INIT L51, L86; contracts §5c; README has no note |
| G2 | F10 | Summary latency aggregates remain **Deferred** / optional polish — W5 should **confirm skip** (no `SummaryRow` latency fields) unless PM wants cheap polish. | INIT L52; as-built Deferred L86; `batch.py` SummaryRow |
| G3 | F5 | Prediction matrix `live-verified=no` is consistent with unit-only ownership; ground-spec may leave as-is or annotate `n/a` — not a product gap. | as-built L48; INIT unit/verify table L92 |
| G4 | F6 | Root `README.md` Launch paragraph still omits embed/classify timing labels (and cold-start). Cheap W5 polish if cold-start lands in same edit. | README L26 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| INIT Status Done + S1–S6 Met | `docs/specification/product/INIT-INTENTIFIER-004.md` | docs |
| As-built initiative Done | `docs/specification/as-built/implementation-status.md` | docs |
| Feature map / Active INIT | `tests/README.md`, `AGENTS.md`, `docs/specification/README.md`, `00-service-profile.md` | docs |
| Optional cold-start | `README.md` (and/or TUI help if exists — prefer README) | docs |
| Summary skip confirm | as-built Deferred row retained / INIT revision note | docs |
| Plan W5 expand | `Implementation-Plan-INIT-INTENTIFIER-004.md` | docs |
| Product `src/` | **None required** | gate only |
| New verifies | **None** | re-run `verify_all` |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Scope creep into summary latency cols or Batch TUI timings | Spec: optional / out of scope; lock skip in plan |
| R2 | Absolute ms budgets sneak into close PR | Forbidden; presence-only already in W4 |
| R3 | Stale Active INIT pointers left after Done | SF2 checklist in plan TASK list |
| A1 | S1–S5 already Met by W1–W4 code + verifies | Ground-spec documents Met; no re-implementation |
| A2 | `VERIFY_HF=0` gate suffices for S6 (same as W4) | Optional HF; no CI |
| A3 | `/ground-spec` = inline S1–S6 alignment in INIT + as-built + tests README (no separate Ground-*.md required; none for INIT-003) | Match prior close pattern |

## Recommended spec / plan edits

- Expand Phase W5 TASK/FILE/TEST + WorkManifest `active_wave: W5` / branch tip.
- INIT W5 Done revision: Status **Done**; S1–S6 **Met** table (mirror INIT-003 close); revision 0.6.
- As-built: harness line INIT-004 **Done**; keep Deferred summary latency / OTel / SLOs.
- Flip AGENTS / specification README / profile Active INIT to Done (pointer only).
- Optional: README one-liner — first `embed_texts` may include model warm-up in `embed_ms`; Type/Select/Random show timings.
- Do **not** amend contracts unless drift found (§5c already live).

## PM questions

### Blocking

1. Expand Implementation-Plan Phase W5 (TASK/FILE/TEST) **before** coding the close PR?
2. Is the **cold-start README one-liner required** for W5 Done, or optional (contracts-only already documents inclusion)?
3. Confirm **skip** `summary_*.tsv` latency aggregates for this INIT (leave Deferred)?
4. Required gate still **`VERIFY_HF=0 verify_all`** (+ `make check` / `make test`), with HF optional?

### Defer

1. Leave Prediction matrix `live-verified=no`, or annotate `n/a` (unit-owned)?
2. Any Batch TUI per-probe timing display still explicitly **out** (yes recommended)?
3. Produce a separate `Ground-Report-INIT-INTENTIFIER-004.md`, or inline Met table only (INIT-003 style)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Tip `8a2a25b`; 72 units; 8 verifies; product Done / close docs open |
| F2 Spec → service map | PASS | No new `src/` required; SF3 branch cut |
| F3 Spec → verify map | PASS | Existing scripts cover S3–S5; V1 re-gate only |
| F4 Spec → unit map | PASS | No new units required; SF1 expand plan |
| F5 As-built drift | FAIL→SF2/G3 | Initiative not Done yet; Prediction live=no OK |
| F6 Docs drift | FAIL→SF2/G1/G4 | AGENTS / spec README / profile / README cold-start |
| F7 Overlap risk | PASS | Do not re-assert cosine/ms budgets in close |
| F8 CI vs live boundary | PASS | No GHA; VERIFY_HF=0 gate |
| F9 Cross-service touch | PASS / N/A | Contracts §5c already live; no HTTP |
| F10 Assumptions | PASS→G1/G2 | Optional cold-start + summary skip need lock |
| F11 Effort drivers | PASS | Docs scrub + gate; optional one README line |
| F12 PM questions | PASS | Blocking 1–4; Defer 1–3 |
