---
goal: INIT-INTENTIFIER-005 — W2 App preload + Home UX
initiative: INIT-INTENTIFIER-005
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-005.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-005.md
---

# Implementation plan — INIT-INTENTIFIER-005

**Product lock:** W0–W2 **Done** (Spec; RuntimeSession; Home preload UX). Screen wiring remains W3+.

**Active slice:** **W2 complete** — next expand W3 when wiring screens.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `510bb5a` | Done — Spec Accepted |
| W1 | `6478c89` | Done — RuntimeSession + `bundle=` |
| W2 | (this PR) | **Done** — App/Home preload UX |
| W3–W5 | — | Stub |

### W2 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| App constructor | `IntentifierApp(*, preload: bool = False, session: RuntimeSession \| None = None)` |
| Production entry | `run()` → `IntentifierApp(preload=True).run()` |
| Injected session | If `session` passed at construct, treat as ready; **skip** preload worker (`preload` forced off when session set) |
| Home worker | `@work(thread=True)` calls `load_runtime_session()` when `app.preload` |
| Status copy | `Loading embedder + artifacts…` → `ready · embedder={e} model={m}` / `load failed: {msg}` |
| Preload off (tests) | Show `embedder=… model=… (preload off)` from Settings (preserve today’s name display) |
| Navigation gate | When `preload=True` and no session yet: notify + refuse push; if `session_error`: notify failure; if session set or `preload=False`: allow |
| Screens | **Unchanged** in W2 (still rebuild embedder until W3) |
| Boot verify | Keep `IntentifierApp()` (= preload False); no HF |
| Pilot tests | Mock `load_runtime_session` for ready/fail paths; gate tests |
| As-built | Home preload `unit-tested=yes`, `live-verified=no` |
| Required gate | `make check && make test` |
| Optional | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |
| Branch | `feature/INIT-INTENTIFIER-005-w2-tui-preload` from W1 tip `6478c89` |
| Note | Felt classify latency still slow until W3 wires session — acceptable interim |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W1 | — | Spec + RuntimeSession + `bundle=` | — | **Done** |
| REQ-W2-01 | S3 / SF3 | App holds `preload` / `session` / `session_error`; `run()` uses `preload=True` | SF3 | W2 |
| REQ-W2-02 | S3 / G1 | Home worker loads session; status Loading → ready / load failed | G1 | W2 |
| REQ-W2-03 | Spec L48 / G2 | Gate Type/Select/Random/Batch until ready when `preload=True` | G2 | W2 |
| REQ-W2-04 | Spec L49 | `preload=False` fallback status (no worker / no HF) | SF3 | W2 |
| REQ-W2-05 | V1 | Boot verify + Pilot stay no-HF | V1 | W2 |
| REQ-W2-06 | G4 | As-built + INIT W2 Done revision (not initiative Done) | G4 | W2 |
| REQ-W2-07 | V1 | Gate green | V1 | W2 |

---

## 2. Implementation phases

### Phase W0–W1 — **DONE**

Not re-executed. W1 tip `6478c89`: `intentifier.runtime` + optional `bundle=` on classify/pipeline/batch.

---

### Phase W2 — App preload + Home UX (**DONE**)

**GOAL-W2:** Production TUI loads one session at Home before probes are offered; status shows ready or fail; navigation gated while loading. Screens still use legacy classify path until W3.

**Branch:** `feature/INIT-INTENTIFIER-005-w2-tui-preload` (from `6478c89`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W2-01 | Cut branch from W1 tip | Branch @ `6478c89`+ | w2 |
| TASK-W2-02 | `IntentifierApp`: `preload`, `session`, `session_error`; `session_ready` property; `run()` → `preload=True` | Construct + run match locks | w2 |
| TASK-W2-03 | Home: if session set → ready; elif not preload → Settings status “(preload off)”; else Loading + worker | Status strings match lock table | w2 |
| TASK-W2-04 | Home worker success/fail sets `app.session` / `app.session_error` | Ready or load failed visible | w2 |
| TASK-W2-05 | Gate all open_* / button handlers when preload and not ready | Notify + no push | w2 |
| TASK-W2-06 | Pilot: mock `load_runtime_session` — ready, fail, gate refuse, preload-off status | Tests green | w2 |
| TASK-W2-07 | Confirm `verify_tui_app_boots` still no HF (`IntentifierApp()`) | Exit 0 | w2 |
| TASK-W2-08 | As-built + feature map + INIT W2 Done revision | Docs accurate | w2 |
| TASK-W2-09 | Gate | Commands below green | w2 |
| TASK-W2-10 | WorkManifest W2 done | Plan updated | w2 |

#### UX sketch

```text
on_mount:
  if app.session: show ready; return
  if not app.preload: show "embedder=… model=… (preload off)"; return
  show "Loading embedder + artifacts…"
  worker → load_runtime_session()
    ok  → app.session = s; "ready · embedder=… model=…"
    err → app.session_error = msg; "load failed: …"

open_type (and s/r/b):
  if app.preload and app.session is None:
    if app.session_error: notify fail; return
    notify "Still loading…"; return
  push screen
```

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/tui/app.py` | edit — preload/session; `run()` |
| FILE-W2-02 | `src/intentifier/tui/screens/home.py` | edit — worker + gate + status |
| FILE-W2-03 | `tests/unit/test_tui_app.py` | edit — preload off / ready / fail / gate |
| FILE-W2-04 | `tests/verify/verify_tui_app_boots.py` | edit only if needed (keep no HF) |
| FILE-W2-05 | `docs/specification/as-built/implementation-status.md` | edit |
| FILE-W2-06 | `docs/specification/product/INIT-INTENTIFIER-005.md` | edit — W2 Done |
| FILE-W2-07 | `tests/README.md` | edit — feature map |
| FILE-W2-08 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-005.md` | edit — this phase |

**Out of W2:** Type/Select/Random/Batch `classify_and_log` / `run_batch` session kwargs; new HF verifies; INIT Status **Done**; absolute ms; changing INIT-004 timers.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U | unit | `poetry run pytest tests/unit/test_tui_app.py -v` | ready/fail/gate/preload-off |
| TEST-W2-U-all | unit | `make test` | no regressions |
| TEST-W2-V-boot | verify | `poetry run python -m tests.verify.verify_tui_app_boots` | no HF; Home boots |
| TEST-W2-G | gate | `make check && make test` | REQ-W2-07 |
| TEST-W2-V-opt | verify optional | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | no-regression |

**Overlap:** Assert status substrings and gate behavior only. Do not re-assert classify/timing math.

**PR checklist:** Initiative `INIT-INTENTIFIER-005`; Spec `docs/specification/product/INIT-INTENTIFIER-005.md`; Verify: `make check && make test`.

---

### Phase W3–W5 — STUB

| Wave | Goal |
|------|------|
| W3 | Screens pass session into pipeline; fallback when no session |
| W4 | verify_all scrub / inject warm session |
| W5 | Close-out / ground-spec / README |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W1 | RuntimeSession @ `6478c89` | Home worker call |
| DEP-branch | `feature/INIT-INTENTIFIER-005-w2-tui-preload` | Clean W2 PR |
| DEP-W3 | Home session on App | Screen wiring |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Pilot/boot pulls real HF | Default preload=False; mock load in tests |
| RISK-02 | Scope creep to screen kwargs | Out-of-W2 |
| RISK-03 | Users expect fast classify after ready | Document interim; W3 owns felt fix |
| RISK-04 | Gate race (open before worker finishes) | Refuse + notify until session set |

---

## 5. Out of scope (W2)

- Passing `embedder`/`bundle` from screens (W3)
- New live HF verifies (W4)
- INIT Status **Done** / ground-spec (W5)
- Hot-reload without restart
- Absolute latency SLOs
- Changing INIT-004 timing scopes

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-005
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W3
waves:
  - id: W0
    tip: "510bb5a"
    status: done
  - id: W1
    tip: "6478c89"
    branch: feature/INIT-INTENTIFIER-005-w1-runtime-session
    status: done
  - id: W2
    title: "[W2] App preload + Home UX"
    branch: feature/INIT-INTENTIFIER-005-w2-tui-preload
    status: done
    depends_on: [W1]
  - id: W3
    title: "[W3] Screens use session"
    branch: feature/INIT-INTENTIFIER-005-w3-screen-session
    status: stub
    depends_on: [W2]
  - id: W4
    title: "[W4] verify_all scrub"
    branch: feature/INIT-INTENTIFIER-005-w4-verify-scrub
    status: stub
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-005-w5-close
    status: stub
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 Every wave/section ≥1 REQ | PASS | REQ-W2-01…07; W0–W1 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W2-01…10 |
| P3 Every TASK has FILE paths | PASS | FILE-W2-01…08 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W2-U/V-boot/G |
| P6 No scope beyond INIT | PASS | Screens deferred W3 |
| P7 Feasibility blockers addressed | PASS | Plan expanded; defaults; status copy; gate; branch |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W2-08 |
| P10 Self-contained for fresh agent | PASS | UX sketch + locks + gate |
