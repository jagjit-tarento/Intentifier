# Feasibility report — INIT-INTENTIFIER-005 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-005 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-005.md](../product/INIT-INTENTIFIER-005.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-005-w2-tui-preload` @ `c3c0155` |
| Review scope | **W3 only** — Type / Select / Random / Batch pass `session.embedder` + `session.bundle` (and session settings/paths) into `classify_and_log` / `run_batch`; fallback when `preload=False` and no session; Pilot units assert kwargs. **Not** live verify inject (W4), initiative Done / ground-spec (W5), or INIT-004 timer changes |
| Canon | INIT W3 row; S4; locked “Embedder reuse” + “Fallback”; unit ownership “Pilot + mocked classify/batch; assert kwargs include embedder” |
| Prior | W0–W2 Done — Spec; RuntimeSession + `bundle=`; Home preload UX @ `c3c0155` |

## Summary

**W3 is buildable** on the W2 tip: App already holds `session`; library already accepts `embedder=` / `bundle=` on `classify_and_log` / `run_batch`. The remaining gap is that all four probe screens still call `Settings.load()` and invoke the pipeline **without** session kwargs, so production still rebuilds the HF model after Home shows ready. Work is localized screen edits + Pilot kwargs asserts + expand Implementation-Plan Phase W3. **0 Critical.** Main locks: (1) expand plan before coding; (2) cut W3 branch from `c3c0155`; (3) prefer `session.settings` / `session.artifacts_dir` / `session.intents_path` when session is set; (4) keep existing Pilot/verify paths green via fallback when `app.session is None`.

**Findings:** 9 total (0 Critical, 3 Should fix, 1 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 79 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED` | `tests/verify/verify_all.py` |
| Library session | Live — `RuntimeSession` / `load_runtime_session`; optional `bundle=` | `src/intentifier/runtime.py`; `pipeline.py` L31–32; `batch.py` L160–161 |
| App / Home | Live — `preload` / `session` / gate / ready status | `tui/app.py`; `tui/screens/home.py` |
| Type / Select / Random | `Settings.load()` + `classify_and_log(...)` **no** embedder/bundle | `type.py` L68–69; `select.py` L99–100; `random.py` L121–122 |
| Batch | `Settings.load()` + `run_batch(...)` **no** embedder/bundle | `batch.py` L78–103 |
| TUI units | Mock classify/batch; do **not** assert session kwargs | `test_tui_type.py` L73–101; `test_tui_select_random.py`; `test_tui_batch.py` |
| Live TUI verifies | `IntentifierApp()` (preload off); rebuild embedder inside screen workers | `verify_tui_type_classify.py` L79; select/random/batch verifies |
| As-built | W0–W2 Done; screen wiring Planned W3; live no until W4 | `implementation-status.md` L28, L52 |
| Plan W3 | Stub only | Implementation-Plan “Phase W3–W5 — STUB” L138–142 |
| Branch tip | W2 Done; W3 not cut | `feature/INIT-INTENTIFIER-005-w2-tui-preload` @ `c3c0155` |
| CI | none — local Makefile only | as-built L61; `tests/README.md` |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 / S1–S2 | Session + `bundle=` reuse | Live library | yes | — | **exists** |
| W2 / S3 | Home preload + gate | Live App/Home | yes | boot no-HF | **exists** |
| W3 / S4 | Type/Select/Random/Batch use session embedder + bundle when session set | Screens omit kwargs | Pilot kwargs planned | live inject W4 | **gap** |
| W3 / Fallback | `preload=False` + no session → Settings.load + per-call build | Today always this path | existing Pilot | boot/type verifies | **partial** — keep as else-branch |
| Locked L45 | TUI **must** pass session embedder after preload | Not wired | planned | W4 | **gap** |
| Pipeline L64 | `classify(..., embedder=, bundle=)` | API ready; screens unused | — | — | **aligned** (library) |
| Spec L91 | Screen reuse units assert kwargs include embedder | Not asserted | planned | — | **gap** |
| W4 | Live type/select/batch with injected session | Still bare `IntentifierApp()` | — | planned W4 | **out of W3** |
| W5 / S5–S6 | Docs + Done | — | — | — | **out of W3** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W3** (REQ/TASK/FILE/TEST + WorkManifest) before coding — currently stub. | Plan L138–142; WorkManifest W3 `status: stub` |
| SF2 | F2 | **Cut `feature/INIT-INTENTIFIER-005-w3-screen-session`** from W2 tip `c3c0155`. | INIT L74; WorkManifest L201–205 |
| SF3 | F10 | **Lock call shape when `app.session` is set:** use `session.settings`, pass `embedder=session.embedder`, `bundle=session.bundle`, and prefer `artifacts_dir=session.artifacts_dir` / `intents_path=session.intents_path` into `classify_and_log` / `run_batch`. When `app.session is None`, keep today’s `Settings.load()` path (Pilot/verify). | Spec L45–49, L64; `RuntimeSession` fields `runtime.py` L25–29; screens still L68–69 / L99–100 / L121–122 / batch L78–103 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | W3 gate: `make check && make test` (+ optional `VERIFY_HF=0 verify_all`). **Do not** require live session inject in W3 — Spec assigns that to W4. Existing HF verifies with bare `IntentifierApp()` must remain green via fallback. | Spec L81–82, L91; `verify_tui_*.py` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Four screens still rebuild embedder after Home ready — **the felt-latency bug** until W3 wires kwargs. | Spec problem L19–21; type/select/random/batch workers |
| G2 | F4 | Extend Pilot fakes to **assert** `kwargs["embedder"] is session.embedder` and `kwargs.get("bundle") is session.bundle` when session injected; keep fallback tests without session. | Spec L91; `test_tui_type.py` fake ignores kwargs |
| G3 | F5 | As-built: after W3, mark screen wiring unit-tested; live-verified stays **no** until W4. | as-built L28, L52 |
| G4 | F6 | `AGENTS.md` Active INIT still says “runtime Planned” while as-built/feature map say W0–W2 Done — light status refresh (no initiative block). | `AGENTS.md` Active INIT row vs as-built L56 |
| G5 | F7 | Overlap OK if W3 units only assert kwargs/session wiring and do not re-assert cosine / INIT-004 format math; live session presence stays W4. | Spec overlap rule L94 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Type screen | `src/intentifier/tui/screens/type.py` | `tests/unit/test_tui_type.py` |
| Select screen | `src/intentifier/tui/screens/select.py` | `tests/unit/test_tui_select_random.py` |
| Random screen | `src/intentifier/tui/screens/random.py` | `tests/unit/test_tui_select_random.py` |
| Batch screen | `src/intentifier/tui/screens/batch.py` | `tests/unit/test_tui_batch.py` |
| Docs | INIT W3 Done revision; as-built; feature map; plan Phase W3 | docs |
| Live verify inject | **Out of W3** | W4 |
| `runtime.py` / classify API | Unchanged unless helper added | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Screens pass embedder but forget `bundle=` → still reload artifacts each classify | SF3: require both kwargs |
| R2 | Batch keeps building embedder if only Type wired | All four screens in same wave |
| R3 | Injected-session Pilot breaks Home gate (`preload and session is None`) | Use `IntentifierApp(session=…)` — preload auto-off (`app.py` L32) |
| R4 | Live verifies still slow (double HF: verify fixture + screen build) until W4 | Accept interim; V1 |
| A1 | Sentence bank stays screen-local (not in session) | Spec L52 |
| A2 | No shared helper required — inline `app.session` read is enough; optional small helper OK | Prefer minimal diff |
| A3 | W2 tip `c3c0155` is the merge base for W3 | Cut branch from there |

## Recommended spec / plan edits

- Expand Phase W3 TASK/FILE/TEST; set WorkManifest `active_wave: W3`, W3 `status` in progress then done after PR.
- Optional INIT Problem blurb refresh: Home preload Done; screens still rebuild until W3 (accuracy only).
- Do **not** change INIT-004 timing scopes or add absolute ms asserts.
- Feature map: add “TUI screens pass session” row under W3 when landing.

## PM questions

### Blocking

1. **Confirm SF3 call shape:** when `app.session` is set, must screens use `session.settings` (not a fresh `Settings.load()`) and pass both `embedder=` and `bundle=` (plus session `artifacts_dir` / `intents_path`)?
2. **Confirm W3 vs W4 verify boundary:** W3 ships unit kwargs asserts only; live verifies keep bare `IntentifierApp()` until W4 injects a warm session — OK?

### Defer

1. Shared `_pipeline_kwargs(app)` helper vs copy-paste in four screens — eng preference; either fine for S4.
2. Whether Select/Random `on_mount` `Settings.load()` for sentence paths should switch to `session.settings` when present (sentences still not in session) — defer polish if paths identical.
3. `AGENTS.md` Active INIT wording refresh — non-blocking docs drift (G4).

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 79 units; 8 verifies; W2 tip `c3c0155`; screens unwired |
| F2 Spec → service map | FAIL | G1/SF2/SF3 — screens lack session kwargs; cut W3 branch |
| F3 Spec → verify map | PASS | Named verifies exist; W3 does not add scripts; live inject = W4 (V1) |
| F4 Spec → unit map | FAIL | SF1 plan stub; G2 kwargs asserts missing |
| F5 As-built drift | PASS | Planned W3 accurately; G3 notes post-W3 flip |
| F6 Docs drift | FAIL | G4 AGENTS lag vs as-built/feature map |
| F7 Overlap risk | PASS | G5 — kwargs-only units; live session W4 |
| F8 CI vs live boundary | PASS | No GHA; local make + optional VERIFY_HF=0 (V1) |
| F9 Cross-service touch | SKIPPED | No external service contracts; local Textual + library only |
| F10 Assumptions | FAIL | SF3 locks session call shape |
| F11 Effort drivers | PASS | Four screen workers + Pilot asserts; plan expand; no API change |
| F12 PM questions | PASS | Blocking Q1–Q2 cover SF3 + V1 |
