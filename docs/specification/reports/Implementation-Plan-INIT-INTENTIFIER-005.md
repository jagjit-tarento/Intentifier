---
goal: INIT-INTENTIFIER-005 — W3 Screens use session
initiative: INIT-INTENTIFIER-005
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-005.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-005.md
---

# Implementation plan — INIT-INTENTIFIER-005

**Product lock:** W0–W3 **Done** (Spec; RuntimeSession; Home preload; screens pass session). Live verify inject remains W4+.

**Active slice:** **W3 complete** — next expand W4 when scrubbing verifies.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `510bb5a` | Done — Spec Accepted |
| W1 | `6478c89` | Done — RuntimeSession + `bundle=` |
| W2 | `c3c0155` | Done — App/Home preload UX |
| W3 | (this PR) | **Done** — screen session kwargs |
| W4–W5 | — | Stub |

### W3 locked decisions (feasibility defaults)

Feasibility blocking Qs accepted as defaults for this plan (SF3 + V1).

| Topic | Decision |
|-------|----------|
| When `app.session` is set | Use `session.settings`; call pipeline with `embedder=session.embedder`, `bundle=session.bundle`, `artifacts_dir=session.artifacts_dir`, `intents_path=session.intents_path` |
| When `app.session is None` | Keep today’s `Settings.load()` + per-call build (Pilot / bare verify) |
| Type / Select / Random | `classify_and_log(text, mode, settings, embedder=…, bundle=…, artifacts_dir=…, intents_path=…)` when session set |
| Batch | `run_batch(..., settings, embedder=…, bundle=…, artifacts_dir=…, intents_path=…)` when session set; sentence bank still loaded on screen from settings paths |
| Helper | Optional — prefer inline `session = app.session` in each worker; no new module required |
| Pilot pattern | `IntentifierApp(session=fake_session)` (preload auto-off); monkeypatch classify/batch; **assert** `kwargs["embedder"] is session.embedder` and `kwargs["bundle"] is session.bundle` |
| Fallback tests | Existing no-session Pilot tests remain green (do not require session kwargs) |
| Live verify | **Unchanged** in W3 — bare `IntentifierApp()`; warm inject = **W4** |
| As-built | Screen wiring `unit-tested=yes`, `live-verified=no` until W4 |
| Docs | INIT W3 Done revision; feature map row; optional light `AGENTS.md` Active INIT refresh (no initiative block) |
| Required gate | `make check && make test` |
| Optional | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |
| Branch | `feature/INIT-INTENTIFIER-005-w3-screen-session` from W2 tip `c3c0155` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W2 | — | Spec + RuntimeSession + Home preload | — | **Done** |
| REQ-W3-01 | S4 / SF3 | Type passes session embedder + bundle (+ settings/paths) when session set | SF3 | W3 |
| REQ-W3-02 | S4 / SF3 | Select + Random same as Type | SF3 | W3 |
| REQ-W3-03 | S4 / SF3 | Batch passes session embedder + bundle (+ settings/paths) when session set | SF3 / R2 | W3 |
| REQ-W3-04 | Spec L49 | Fallback: no session → `Settings.load` path unchanged | SF3 | W3 |
| REQ-W3-05 | Spec L91 / G2 | Pilot asserts kwargs identity for embedder + bundle with injected session | G2 | W3 |
| REQ-W3-06 | V1 | Live verifies unchanged / still green via fallback; no W3 inject | V1 | W3 |
| REQ-W3-07 | G3 / G4 | As-built + feature map + INIT W3 Done; optional AGENTS status refresh | G3 / G4 | W3 |
| REQ-W3-08 | V1 | Gate green | V1 | W3 |

---

## 2. Implementation phases

### Phase W0–W2 — **DONE**

Not re-executed.

- W1 tip `6478c89`: `intentifier.runtime` + optional `bundle=`
- W2 tip `c3c0155`: `IntentifierApp(preload=…)` + Home worker/gate

---

### Phase W3 — Screens use session (**DONE**)

**GOAL-W3:** After Home preload (or injected session), Type / Select / Random / Batch reuse session embedder + artifacts bundle so classify no longer rebuilds the model. Felt latency ≈ displayed timings. Fallback path keeps tests/verifies HF-free when no session.

**Branch:** `feature/INIT-INTENTIFIER-005-w3-screen-session` (from `c3c0155`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01 | Cut branch from W2 tip | Branch @ `c3c0155`+ | w3 |
| TASK-W3-02 | Type `_classify_worker`: session → kwargs; else Settings.load | Matches call-shape lock | w3 |
| TASK-W3-03 | Select + Random `_classify_worker`: same pattern | Same | w3 |
| TASK-W3-04 | Batch `_run_batch_worker`: session → kwargs on `run_batch`; else Settings.load | Same; sentences still from settings paths | w3 |
| TASK-W3-05 | Pilot: injected session + assert embedder/bundle kwargs (type, select, random, batch) | Assertions fire; tests green | w3 |
| TASK-W3-06 | Confirm existing no-session Pilot tests still pass | Fallback green | w3 |
| TASK-W3-07 | Confirm boot + `VERIFY_HF=0 verify_all` still OK (no verify edits required) | Exit 0 | w3 |
| TASK-W3-08 | As-built + feature map + INIT W3 Done; optional AGENTS Active INIT wording | Docs accurate; live still no | w3 |
| TASK-W3-09 | Gate | Commands below green | w3 |
| TASK-W3-10 | WorkManifest W3 done | Plan updated | w3 |

#### Call-shape sketch

```text
# inside screen worker (type / select / random / batch)
from intentifier.tui.app import IntentifierApp
app = self.app
assert isinstance(app, IntentifierApp)
session = app.session
if session is not None:
    settings = session.settings
    # classify_and_log / run_batch:
    #   settings=settings,
    #   embedder=session.embedder,
    #   bundle=session.bundle,
    #   artifacts_dir=session.artifacts_dir,
    #   intents_path=session.intents_path,
else:
    settings = Settings.load()
    # classify_and_log / run_batch(settings) as today (no embedder/bundle)
```

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01 | `src/intentifier/tui/screens/type.py` | edit — session kwargs |
| FILE-W3-02 | `src/intentifier/tui/screens/select.py` | edit — session kwargs |
| FILE-W3-03 | `src/intentifier/tui/screens/random.py` | edit — session kwargs |
| FILE-W3-04 | `src/intentifier/tui/screens/batch.py` | edit — session kwargs |
| FILE-W3-05 | `tests/unit/test_tui_type.py` | edit — injected-session kwargs assert |
| FILE-W3-06 | `tests/unit/test_tui_select_random.py` | edit — same |
| FILE-W3-07 | `tests/unit/test_tui_batch.py` | edit — same |
| FILE-W3-08 | `docs/specification/as-built/implementation-status.md` | edit |
| FILE-W3-09 | `docs/specification/product/INIT-INTENTIFIER-005.md` | edit — W3 Done |
| FILE-W3-10 | `tests/README.md` | edit — feature map |
| FILE-W3-11 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-005.md` | edit — this phase |
| FILE-W3-12 | `AGENTS.md` | edit optional — Active INIT status only |

**Out of W3:** Live verify session inject; new HF asserts; INIT Status **Done**; absolute ms; INIT-004 timer changes; hot-reload; putting sentence bank into session.

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U-type | unit | `poetry run pytest tests/unit/test_tui_type.py -v` | kwargs when session; fallback |
| TEST-W3-U-sel | unit | `poetry run pytest tests/unit/test_tui_select_random.py -v` | select/random kwargs |
| TEST-W3-U-batch | unit | `poetry run pytest tests/unit/test_tui_batch.py -v` | batch kwargs |
| TEST-W3-U-all | unit | `make test` | no regressions |
| TEST-W3-V-boot | verify | `poetry run python -m tests.verify.verify_tui_app_boots` | no HF |
| TEST-W3-G | gate | `make check && make test` | REQ-W3-08 |
| TEST-W3-V-opt | verify optional | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | fallback no-regression |

**Overlap:** Assert session kwargs identity only. Do not re-assert cosine / hierarchy / INIT-004 format math. Do not add live session presence asserts (W4).

**PR checklist:** Initiative `INIT-INTENTIFIER-005`; Spec `docs/specification/product/INIT-INTENTIFIER-005.md`; Verify: `make check && make test`.

---

### Phase W4–W5 — STUB

| Wave | Goal |
|------|------|
| W4 | verify_all scrub / inject warm session so HF not loaded twice |
| W5 | Close-out / ground-spec / README startup note |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W2 | App `session` @ `c3c0155` | Screens read `app.session` |
| DEP-W1 | `bundle=` on pipeline/batch | Screens pass kwargs |
| DEP-branch | `feature/INIT-INTENTIFIER-005-w3-screen-session` | Clean W3 PR |
| DEP-W4 | Screen kwargs live | Verify inject useful |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Pass embedder but forget bundle → artifact reload | Lock both kwargs; Pilot asserts both |
| RISK-02 | Batch left unwired | TASK-W3-04 required same PR |
| RISK-03 | Injected session + Home gate confusion | `IntentifierApp(session=…)` forces preload off |
| RISK-04 | Live verifies still slow until W4 | Documented; V1 / out of W3 |
| RISK-05 | Scope creep to verify inject | Out-of-W3 |

---

## 5. Out of scope (W3)

- Live verify warm-session inject (W4)
- INIT Status **Done** / ground-spec (W5)
- Sentence bank inside `RuntimeSession`
- Hot-reload without restart
- Absolute latency SLOs
- Changing INIT-004 timing scopes
- Shared helper module (optional inline only)

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-005
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W4
waves:
  - id: W0
    tip: "510bb5a"
    status: done
  - id: W1
    tip: "6478c89"
    branch: feature/INIT-INTENTIFIER-005-w1-runtime-session
    status: done
  - id: W2
    tip: "c3c0155"
    title: "[W2] App preload + Home UX"
    branch: feature/INIT-INTENTIFIER-005-w2-tui-preload
    status: done
    depends_on: [W1]
  - id: W3
    title: "[W3] Screens use session"
    branch: feature/INIT-INTENTIFIER-005-w3-screen-session
    status: done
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
| P1 Every wave/section ≥1 REQ | PASS | REQ-W3-01…08; W0–W2 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W3-01…10 |
| P3 Every TASK has FILE paths | PASS | FILE-W3-01…12 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W3-U-* / V-boot / G |
| P6 No scope beyond INIT | PASS | Verify inject deferred W4 |
| P7 Feasibility blockers addressed | PASS | SF3/V1 locked as defaults; SF1 this plan; SF2 branch task |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W3-08 |
| P10 Self-contained for fresh agent | PASS | Call-shape sketch + locks + gate |
