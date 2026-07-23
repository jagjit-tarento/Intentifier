# Feasibility report — INIT-INTENTIFIER-005 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-005 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-005.md](../product/INIT-INTENTIFIER-005.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-005-w4-verify-scrub` @ `70cd24b` |
| Review scope | **W5 only** — close-out: as-built capability **Done**; INIT Status **Done**; S1–S6 Met table; `/ground-spec` alignment (spec ↔ as-built ↔ `tests/README.md`); README startup / model-switch note (S5). **Not** new product features, HF math, or INIT-004 timer changes |
| Canon | INIT W5 row L83; Success criteria S1–S6 L100–107; Ground-spec L109–111; Constraints L117 (no initiative blocks in AGENTS) |
| Prior | W0–W4 Done — library, Home preload, screen kwargs, live verify inject @ `70cd24b` |

## Summary

**W5 is buildable as a docs/close-out wave.** Product code for S1–S4 already landed in W1–W4; live verify inject (W4) and gates were green. Remaining gaps are documentation and status flips: INIT **Done**, as-built capability **Done**, stale Problem / index / profile / AGENTS wording, README note that startup preloads once and `.env` model changes need re-precompute + **TUI restart** (S5), expand Implementation-Plan Phase W5, then confirm `make check && make test && verify_all`. **0 Critical.** No `src/` work expected.

**Findings:** 9 total (0 Critical, 3 Should fix, 1 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 83 collected | `pytest --collect-only` |
| Live verify | 8 scripts; TUI inject live | `verify_all.REGISTERED`; W4 @ `70cd24b` |
| S1–S4 code | Live | `runtime.py`; Home preload; screen kwargs; units + live inject |
| S5 docs | Partial — README says re-precompute on model change; **no** startup-preload / restart TUI note | `README.md` Launch/Precompute |
| S6 as-built Done | Capability still **Planned** | `implementation-status.md` L28 |
| INIT Status | Accepted; W1–W4 Done; close Planned W5 | INIT L6 |
| Plan W5 | Stub only | Implementation-Plan “Phase W5 — STUB” |
| Spec Problem | Stale (“each classify without shared embedder”) | INIT L17–21 |
| Spec index / profile | Still say Planned / Accepted W0 | `docs/specification/README.md` L23, L30; `00-service-profile.md` L43 |
| AGENTS Active INIT | Points at 005 close Planned W5 | `AGENTS.md` L20 |
| Branch tip | W4 Done; W5 not cut | `feature/INIT-INTENTIFIER-005-w4-verify-scrub` @ `70cd24b` |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S1 | `load_runtime_session` → settings+embedder+bundle | `runtime.py`; `test_runtime.py` | yes | — | **exists** |
| S2 | `bundle=`+`embedder=` skip load/build | classify/pipeline/batch; reuse units | yes | — | **exists** |
| S3 | Production preload; Home ready/fail | `run()` preload=True; Home worker | yes | boot no-HF | **exists** |
| S4 | Screens pass session | type/select/random/batch | yes | live inject | **exists** |
| S5 | `.env` switch via factory after restart — **documented** | Locked L50; README missing restart/preload note | — | — | **gap** (docs) |
| S6 | Gates green; as-built INIT-005 **Done** | Gates OK; as-built Planned | — | skip-or-pass | **partial** |
| W5 / ground-spec | Spec ↔ as-built ↔ feature map | Stale Problem; index/profile lag | — | — | **gap** |
| W5 / README | Startup note | Launch text still “first probe warm-up” era | — | — | **gap** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W5** (REQ/TASK/FILE/TEST + WorkManifest) before coding — currently stub. | Plan L146–150; WorkManifest W5 `status: stub` |
| SF2 | F2 | **Cut `feature/INIT-INTENTIFIER-005-w5-close`** from W4 tip `70cd24b`. | INIT L74; WorkManifest L217–220 |
| SF3 | F5 / F6 / F10 | **Close-out doc pack:** INIT Status → **Done**; as-built capability → **Done**; S-criteria Met table (or revision note); README startup preload + S5 restart note; refresh Problem (past tense / as-built); align `tests/README.md`, `AGENTS.md` Active INIT (→ none / prior closed), `docs/specification/README.md`, `00-service-profile.md`. No initiative **blocks** in AGENTS. | Spec L83, L105–111, L117; as-built L28; README Launch; AGENTS L20; spec README L23/L30 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Gate: `make check && make test` + `VERIFY_HF=0 verify_all` (and live `verify_all` if HF available). No new verify scripts required. | Spec S6 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F10 | README still implies first-probe warm-up dominates; should note Home preloads embedder+artifacts once, then probes reuse session. | `README.md` Launch paragraph |
| G2 | F5 | Spec Problem section contradicts shipped behavior — rewrite for ground-spec. | INIT L17–21 vs W1–W4 |
| G3 | F6 | Spec index + service profile lag (“Planned W1–W5” / “Accepted W0”). | `docs/specification/README.md`; `00-service-profile.md` L43 |
| G4 | F11 | Optional polish only — no required `src/` changes; avoid scope creep (hot-reload, sentence bank in session). | Spec out of scope L126–133 |
| G5 | F7 | Ground-spec must not add overlapping unit/verify asserts for S1–S6. | Spec overlap L94 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| INIT close | `docs/specification/product/INIT-INTENTIFIER-005.md` | Status Done; W5 Done; S Met; Problem refresh |
| As-built | `docs/specification/as-built/implementation-status.md` | capability **Done** |
| Feature map | `tests/README.md` | INIT-005 Done |
| README | `README.md` | startup preload + `.env` → re-precompute → restart |
| AGENTS | `AGENTS.md` | Active INIT → none / closed 005 |
| Spec index / profile | `docs/specification/README.md`, `00-service-profile.md` | Done wording |
| Plan | `Implementation-Plan-INIT-INTENTIFIER-005.md` | Phase W5 expand → done |
| Product `src/` | **None expected** | regression gate only |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Scope creep into new features under “optional polish” | Lock polish = docs only unless tiny bugfix |
| R2 | AGENTS gains initiative block | Status-line only; Spec L117 |
| R3 | Leaving Problem stale fails ground-spec | G2 rewrite |
| A1 | S1–S4 already Met by W1–W4 evidence | Docs cite existing tests/verifies |
| A2 | W4 tip `70cd24b` is merge base | Cut W5 from there |
| A3 | Live HF verify already proven in W4 | Re-run gate; no new scripts |

## Recommended spec / plan edits

- Expand Phase W5 TASK/FILE/TEST; WorkManifest `active_wave: W5`.
- INIT Status **Done**; revision 0.6 W5 close.
- Rewrite Problem to past tense / “before INIT-005” framing.
- README: startup loads session once; change embedder/model → re-precompute → **restart TUI**.
- As-built capability **Done**; harness Active INIT cleared.

## PM questions

### Blocking

1. **Confirm S5 documentation home:** README (and optionally locked-decisions reminder) stating `.env` embedder/model change → re-precompute if needed → **restart TUI** — sufficient for S5 Met?
2. **Confirm Problem rewrite:** update INIT Problem to historical “before W1–W4” wording as part of ground-spec (not leave contradictory present tense)?

### Defer

1. Any optional code polish (shared screen helper, library `bundle=` in batch verify) — out of W5 unless tiny bug.
2. Whether to list explicit “S1–S6 Met” checklist table in INIT vs Status **Done** + revision note only.
3. Clearing Active INIT in AGENTS to “none” vs “latest closed: INIT-005”.

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 83 units; W4 tip `70cd24b`; docs lag for Done |
| F2 Spec → service map | PASS | S1–S4 code exists; W5 is docs (SF2 branch) |
| F3 Spec → verify map | PASS | No new scripts; V1 re-run gates |
| F4 Spec → unit map | PASS | No new units; SF1 plan expand |
| F5 As-built drift | FAIL | SF3 / G2 — Planned vs Done; Problem stale |
| F6 Docs drift | FAIL | SF3 / G1 / G3 — README, AGENTS, index, profile |
| F7 Overlap risk | PASS | G5 — docs only |
| F8 CI vs live boundary | PASS | Local make + verify_all (V1) |
| F9 Cross-service touch | SKIPPED | Local only |
| F10 Assumptions | FAIL | SF3 S5 docs + Done pack |
| F11 Effort drivers | PASS | Docs/status; G4 no src |
| F12 PM questions | PASS | Blocking Q1–Q2 cover S5 + Problem |
