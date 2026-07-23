---
goal: INIT-INTENTIFIER-005 — W4 verify_all scrub / warm session inject
initiative: INIT-INTENTIFIER-005
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-005.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-005.md
---

# Implementation plan — INIT-INTENTIFIER-005

**Product lock:** W0–W4 **Done** (Spec; RuntimeSession; Home; screens; live verify inject). Close-out remains W5.

**Active slice:** **W4 complete** — next expand W5 for ground-spec / Done.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `510bb5a` | Done — Spec Accepted |
| W1 | `6478c89` | Done — RuntimeSession + `bundle=` |
| W2 | `c3c0155` | Done — App/Home preload UX |
| W3 | `9fef100` | Done — screens pass session |
| W4 | (this PR) | **Done** — verify inject |
| W5 | — | Stub |

### W4 locked decisions (feasibility defaults)

Feasibility blocking Qs accepted as defaults for this plan (SF3 + G2/V1).

| Topic | Decision |
|-------|----------|
| Inject vs preload-wait | **Inject** — reuse verify’s precompute `HfEmbedder` + `load_artifacts(artifacts)`; **not** `preload=True` (would `build_embedder` again) |
| Session construction | After env overrides + precompute: reload `Settings.load(env_path)`; `bundle = load_artifacts(artifacts)`; `RuntimeSession(settings=…, embedder=embedder, bundle=bundle, artifacts_dir=artifacts, intents_path=fixture)` |
| App entry | `IntentifierApp(session=session)` (preload auto-off) |
| Scripts in scope | `verify_tui_type_classify`, `verify_tui_select_random`, `verify_tui_batch_summary` |
| Out / unchanged | `verify_tui_app_boots` stays bare no-HF; library `verify_batch_benchmark_tsv` already passes `embedder=` (optional `bundle=` polish — defer) |
| Live asserts (new) | After Home mount: `#home-status` starts with `ready ·` **and/or** `app.session_ready` is True |
| Live asserts (keep) | Existing Done / TSV / timing **presence** asserts (INIT-002/003/004) |
| Live asserts (forbid) | No new cosine / hierarchy / absolute ms numeric checks |
| Helper | Prefer small shared helper in `tests/verify/` (e.g. `session_from_fixture`) to avoid triple copy; inline OK if shorter |
| As-built | Session preload `live-verified` → **skip-or-pass**; capability row stays Planned until W5 Done |
| Docs | INIT W4 Done revision; feature map live inject rows; plan WorkManifest |
| Required gate | `make check && make test` |
| Live gate | `poetry run python -m tests.verify.verify_all` (or per-script); also `VERIFY_HF=0 … verify_all` still SKIP-green |
| Branch | `feature/INIT-INTENTIFIER-005-w4-verify-scrub` from W3 tip `9fef100` |
| Product `src/` | **No changes expected** |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0–W3 | — | Spec + library + Home + screen kwargs | — | **Done** |
| REQ-W4-01 | Spec L82 / SF3 | Type verify injects warm session (single HF) | SF3 | W4 |
| REQ-W4-02 | Spec L91 / SF3 | Select + Random verify injects warm session | SF3 | W4 |
| REQ-W4-03 | Spec L91 / SF3 | Batch TUI verify injects warm session | SF3 | W4 |
| REQ-W4-04 | Spec L90 | Boot verify remains no-HF | — | W4 |
| REQ-W4-05 | G2 / L94 | Light ready / `session_ready` assert; no cosine overlap | G2 | W4 |
| REQ-W4-06 | V1 | `verify_all` PASS or SKIP green | V1 | W4 |
| REQ-W4-07 | G3 / G4 | As-built live column + feature map + INIT W4 Done | G3 / G4 | W4 |
| REQ-W4-08 | V1 | Gate green (`make check && make test`) | V1 | W4 |

---

## 2. Implementation phases

### Phase W0–W3 — **DONE**

Not re-executed. W3 tip `9fef100`: screens pass `embedder`/`bundle` when `app.session` set.

---

### Phase W4 — verify_all scrub / warm session inject (**DONE**)

**GOAL-W4:** Live TUI verifies exercise the warm-session path with one HF construction (precompute only). `verify_all` remains green under live HF and `VERIFY_HF=0` SKIP. As-built marks session preload live-verified as skip-or-pass.

**Branch:** `feature/INIT-INTENTIFIER-005-w4-verify-scrub` (from `9fef100`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W4-01 | Cut branch from W3 tip | Branch @ `9fef100`+ | w4 |
| TASK-W4-02 | Optional shared helper: build `RuntimeSession` from settings + embedder + artifacts dir + intents path | Helper importable or skip if inline | w4 |
| TASK-W4-03 | `verify_tui_type_classify`: inject session; assert ready; keep Done/TSV/timing | Live PASS or SKIP | w4 |
| TASK-W4-04 | `verify_tui_select_random`: same | Live PASS or SKIP | w4 |
| TASK-W4-05 | `verify_tui_batch_summary`: same | Live PASS or SKIP | w4 |
| TASK-W4-06 | Confirm `verify_tui_app_boots` unchanged / no HF | Exit 0 | w4 |
| TASK-W4-07 | As-built + feature map + INIT W4 Done (not initiative Done) | Docs accurate | w4 |
| TASK-W4-08 | Gate + verify_all (SKIP and/or live) | Commands below green | w4 |
| TASK-W4-09 | WorkManifest W4 done | Plan updated | w4 |

#### Inject sketch

```text
# after save_artifacts_from_bank(...) and env overrides:
batch_settings = Settings.load(env_path)   # pick up ARTIFACTS_DIR etc.
bundle = load_artifacts(artifacts)
session = RuntimeSession(
    settings=batch_settings,
    embedder=embedder,          # same HfEmbedder used for precompute
    bundle=bundle,
    artifacts_dir=artifacts,
    intents_path=FIXTURE,       # or FIXTURE_INTENTS
)
app = IntentifierApp(session=session)
# on Home: status.startswith("ready ·") or app.session_ready
# then navigate + classify as today
```

#### Files (W4)

| ID | Path | Action |
|----|------|--------|
| FILE-W4-01 | `tests/verify/verify_tui_type_classify.py` | edit — inject + ready assert |
| FILE-W4-02 | `tests/verify/verify_tui_select_random.py` | edit — inject + ready assert |
| FILE-W4-03 | `tests/verify/verify_tui_batch_summary.py` | edit — inject + ready assert |
| FILE-W4-04 | `tests/verify/_session_helpers.py` (or similar) | create optional — shared session builder |
| FILE-W4-05 | `tests/verify/verify_tui_app_boots.py` | touch only if needed — keep no HF |
| FILE-W4-06 | `docs/specification/as-built/implementation-status.md` | edit — live skip-or-pass |
| FILE-W4-07 | `docs/specification/product/INIT-INTENTIFIER-005.md` | edit — W4 Done |
| FILE-W4-08 | `tests/README.md` | edit — feature map / inventory |
| FILE-W4-09 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-005.md` | edit — this phase |

**Out of W4:** Product `src/` changes; initiative Status **Done**; ground-spec; README startup note; `bundle=` on library batch verify (optional defer); absolute ms; INIT-004 timer changes.

#### Tests (W4)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W4-U | unit | `make test` | no regressions (no new units required) |
| TEST-W4-V-boot | verify | `poetry run python -m tests.verify.verify_tui_app_boots` | no HF |
| TEST-W4-V-type | verify | `poetry run python -m tests.verify.verify_tui_type_classify` | inject + ready (or SKIP) |
| TEST-W4-V-sel | verify | `poetry run python -m tests.verify.verify_tui_select_random` | inject + ready (or SKIP) |
| TEST-W4-V-batch | verify | `poetry run python -m tests.verify.verify_tui_batch_summary` | inject + ready (or SKIP) |
| TEST-W4-V-all | verify | `poetry run python -m tests.verify.verify_all` | live aggregate |
| TEST-W4-V-skip | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | SKIP path green |
| TEST-W4-G | gate | `make check && make test` | REQ-W4-08 |

**Overlap:** New live asserts = ready / `session_ready` only. Do not re-assert kwargs identity (units) or cosine / INIT-004 format math beyond existing presence checks.

**PR checklist:** Initiative `INIT-INTENTIFIER-005`; Spec `docs/specification/product/INIT-INTENTIFIER-005.md`; Verify: `make check && make test` (+ `verify_all` when HF available).

---

### Phase W5 — STUB

| Wave | Goal |
|------|------|
| W5 | Close-out / ground-spec / README startup note; as-built capability **Done**; S1–S6 Met |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W3 | Screen kwargs @ `9fef100` | Injected session actually used |
| DEP-branch | `feature/INIT-INTENTIFIER-005-w4-verify-scrub` | Clean W4 PR |
| DEP-W5 | Live skip-or-pass row | Initiative Done / ground-spec |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | preload=True still double-loads HF | Lock inject (SF3) |
| RISK-02 | Stale Settings after env overrides | Reload Settings after setting ARTIFACTS_DIR etc. |
| RISK-03 | Live assert overlaps units | Ready only (G2) |
| RISK-04 | Scope creep to Done/ground-spec | Out-of-W4 |
| RISK-05 | Helper vs inline bikeshed | Prefer helper; allow inline |

---

## 5. Out of scope (W4)

- Product `src/` changes (unless a verify bug forces a tiny fix)
- INIT Status **Done** / `/ground-spec` / README startup note (W5)
- Absolute latency SLOs / felt≈displayed numeric asserts
- Changing INIT-004 timing scopes
- Required `bundle=` on library `verify_batch_benchmark_tsv`

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-005
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W5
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
    branch: feature/INIT-INTENTIFIER-005-w2-tui-preload
    status: done
  - id: W3
    tip: "9fef100"
    title: "[W3] Screens use session"
    branch: feature/INIT-INTENTIFIER-005-w3-screen-session
    status: done
    depends_on: [W2]
  - id: W4
    title: "[W4] verify_all scrub"
    branch: feature/INIT-INTENTIFIER-005-w4-verify-scrub
    status: done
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
| P1 Every wave/section ≥1 REQ | PASS | REQ-W4-01…08; W0–W3 Done |
| P2 Every REQ ≥1 TASK | PASS | TASK-W4-01…09 |
| P3 Every TASK has FILE paths | PASS | FILE-W4-01…09 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W4-V-* / G |
| P6 No scope beyond INIT | PASS | Done deferred W5 |
| P7 Feasibility blockers addressed | PASS | SF3/G2 locked as defaults; SF1 this plan; SF2 branch task |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W4-07 |
| P10 Self-contained for fresh agent | PASS | Inject sketch + locks + gate |
