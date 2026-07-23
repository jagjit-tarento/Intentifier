# Feasibility report — INIT-INTENTIFIER-005 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-005 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-005.md](../product/INIT-INTENTIFIER-005.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-005-w1-runtime-session` @ `6478c89` |
| Review scope | **W2 only** — `IntentifierApp(preload=…, session=…)`; Home preload worker + ready/fail status; gate navigation while preloading / on failure. **Not** screen classify wiring (W3), verify inject (W4), or initiative Done (W5) |
| Canon | INIT W2 row; S3; locked TUI entry / Preload UX / Gate before probes / Fallback; unit ownership “Pilot + mocked `load_runtime_session`” |
| Prior | W0–W1 Done — Spec; `RuntimeSession` + `bundle=` @ `6478c89` |

## Summary

**W2 is buildable** on top of W1’s library session: the TUI still has no `preload`/`session` fields and Home only prints Settings names. Remaining work is wiring App + Home to call `load_runtime_session` in a background worker, surface ready/fail, refuse navigation until ready when `preload=True`, keep Pilot defaults HF-free (`preload=False` or injected session), and expand Implementation-Plan Phase W2. **0 Critical.** Main locks: (1) expand plan before coding; (2) `run()` → `preload=True`, constructors default `False` for tests; (3) exact status copy + navigation gate behavior; (4) cut W2 branch from `6478c89`.

**Findings:** 8 total (0 Critical, 3 Should fix, 1 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 75 collected | `pytest --collect-only` |
| Library session | Live — `RuntimeSession` / `load_runtime_session` | `src/intentifier/runtime.py` |
| `IntentifierApp` | No `preload` / `session`; `run()` bare | `tui/app.py` L11–26 |
| Home | Settings names only; no worker; nav ungated | `tui/screens/home.py` L45–63 |
| Screens | Still `Settings.load` + classify without session | type/select/random/batch (W3) |
| Boot verify | `IntentifierApp()` headless, no HF | `verify_tui_app_boots.py`; `test_tui_app.py` |
| As-built | Library unit-tested; TUI Planned W2+ | `implementation-status.md` |
| Plan W2 | Stub only | Implementation-Plan “Phase W2–W5 — STUB” |
| Branch tip | W1 Done; W2 not cut | `feature/INIT-INTENTIFIER-005-w1-runtime-session` @ `6478c89` |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 / S1–S2 | Session + bundle reuse | Live library | yes | — | **exists** |
| W2 / S3 | Production preload; Home ready or fail | App/Home lack preload | Pilot planned | boot no-HF | **gap** |
| W2 / Gate | Refuse Type/Select/Random/Batch until session | Nav always pushes | Pilot planned | — | **gap** |
| W2 / Fallback | `preload=False` keeps today’s path | Default today = always old path | — | boot | **partial** — need explicit flags |
| W2 / TUI entry | `run()` → `preload=True` | `run()` uses bare App | — | — | **gap** |
| W3 / S4 | Screens pass session | Not wired | — | — | **out of W2** |
| W4–W5 | verify scrub / Done | — | — | — | **out of W2** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W2** (TASK/FILE/TEST) before coding — currently stub. | Plan L144–148 |
| SF2 | F2 | **Cut `feature/INIT-INTENTIFIER-005-w2-tui-preload`** from W1 tip `6478c89`. | INIT L74; WorkManifest L206–208 |
| SF3 | F10 | **Lock App constructor defaults:** `IntentifierApp(preload=False, session=None)` for Pilot/verify; `run()` uses `IntentifierApp(preload=True)`. Injected `session` implies ready (skip worker). Mock `load_runtime_session` in Home Pilot tests. | Spec L46–49; `app.py` L24–26; boot verify must stay no-HF |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Gate: `make check && make test` (+ optional `VERIFY_HF=0 verify_all`). Update `verify_tui_app_boots` only if needed to keep `preload=False` (or assert status with preload off). **No** HF load in boot verify. New live session asserts stay W4. | Spec L90; `verify_tui_app_boots.py` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F10 | Exact Home status strings — recommend `Loading embedder + artifacts…` → `ready · embedder=… model=…` / `load failed: …` (match Spec L47). | Spec L47 |
| G2 | F10 | On gate refuse: notify “Still loading…” vs “Startup load failed: …” — Spec L48. | Spec L48 |
| G3 | F2 | Screen classify still without session after W2 — **expected**; W3 owns wiring. Users may still feel slow until W3 if they navigate after ready but screens rebuild embedder. | Spec L81 vs L80 |
| G4 | F5 | As-built: flip TUI preload row toward unit-tested Pilot in W2; live remains no until W4. | as-built matrix |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| App preload/session | `src/intentifier/tui/app.py` | `test_tui_app.py` |
| Home worker + gate | `src/intentifier/tui/screens/home.py` | Pilot ready/fail/gate tests |
| Production entry | `run()` → `preload=True` | — |
| Boot verify | `tests/verify/verify_tui_app_boots.py` | ensure no HF |
| Docs | INIT W2 Done; as-built; plan Phase W2 | docs |
| Screens / classify kwargs | **Out of W2** | W3 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Boot/Pilot accidentally call real HF preload | Default `preload=False`; mock `load_runtime_session` |
| R2 | Scope creep into screen session wiring | Out-of-W2; W3 |
| R3 | Ready Home but slow classify until W3 | Document; G3 |
| A1 | W1 `load_runtime_session` is the only loader to call | Reuse; don’t duplicate factory in Home |
| A2 | Textual `@work(thread=True)` already used on classify screens | Same pattern for preload |

## Recommended spec / plan edits

- Expand Phase W2 TASK/FILE/TEST + WorkManifest active_wave W2.
- Optional INIT note: after W2, felt latency improves only once W3 passes session (or document interim).
- Do not change INIT-004 timing scopes.

## PM questions

### Blocking

1. Expand Implementation-Plan Phase W2 before coding?
2. Confirm `IntentifierApp(preload=False)` default and `run()` → `preload=True`?
3. Lock Home status strings to Spec examples (`Loading…` / `ready · …` / `load failed: …`)?
4. Navigation gate: notify + refuse until ready when `preload=True`?

### Defer

1. As-built matrix: `unit-tested=yes` for Home preload in W2, live=no until W4?
2. `verify_tui_app_boots`: any new status assert, or only ensure no HF?
3. Accept that classify stays slow until W3 even after Home shows ready?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Tip `6478c89`; library live; TUI ungated |
| F2 Spec → service map | PASS→SF2/G3 | App/Home map clear; screens out |
| F3 Spec → verify map | PASS→V1 | Boot stays no-HF |
| F4 Spec → unit map | PASS→SF1 | Plan expand; Pilot + mock load |
| F5 As-built drift | PASS→G4 | Planned TUI until W2 PR |
| F6 Docs drift | PASS | INIT W1 Done; W2 Planned |
| F7 Overlap risk | PASS | Pilot UX ≠ live HF |
| F8 CI vs live boundary | PASS | No GHA; no HF in boot |
| F9 Cross-service touch | PASS / N/A | No contracts |
| F10 Assumptions | PASS→SF3/G1/G2 | Defaults + copy + gate |
| F11 Effort drivers | PASS | Small App/Home + Pilot tests |
| F12 PM questions | PASS | Blocking 1–4; Defer 1–3 |
