# Feasibility report — INIT-INTENTIFIER-005 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-005 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-005.md](../product/INIT-INTENTIFIER-005.md) (wave **W4**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-005-w3-screen-session` @ `9fef100` |
| Review scope | **W4 only** — scrub live TUI verifies to inject a warm `RuntimeSession` (reuse precompute `HfEmbedder` + loaded artifacts) so HF is not constructed twice; `verify_all` live or SKIP green; as-built live-verified flip for session preload. **Not** initiative Done / ground-spec / README startup note (W5); no new unit math; no INIT-004 timer changes |
| Canon | INIT W4 row L82; unit vs verify “Live type/select/batch with injected session” L91; overlap rule L94; S6 partial (verify_all green; Done stays W5) |
| Prior | W0–W3 Done — RuntimeSession; Home preload; screens pass session @ `9fef100` |

## Summary

**W4 is buildable** on the W3 tip: screens already consume `app.session`, but live TUI verifies still construct `HfEmbedder` for fixture precompute then start bare `IntentifierApp()`, so classify rebuilds the model. Fix is to build a `RuntimeSession` from the **same** embedder + `load_artifacts(temp)` + reloaded Settings and pass `IntentifierApp(session=…)`. Prefer **inject** over `preload=True` + wait-for-ready (that would call `build_embedder` again). **0 Critical.** Main locks: (1) expand Implementation-Plan Phase W4; (2) cut W4 branch from `9fef100`; (3) inject shape + which verifies; (4) keep `verify_tui_app_boots` HF-free.

**Findings:** 9 total (0 Critical, 3 Should fix, 1 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 83 collected | `pytest --collect-only` |
| Live verify | 8 scripts in `verify_all.REGISTERED` | `tests/verify/verify_all.py` |
| Library + screens | Session + kwargs live | `runtime.py`; type/select/random/batch screens |
| `verify_tui_type_classify` | `HfEmbedder` precompute → `IntentifierApp()` bare | L56–79 |
| `verify_tui_select_random` | Same pattern | L56–86 area |
| `verify_tui_batch_summary` | Same pattern | L59–83 |
| `verify_batch_benchmark_tsv` | Library `run_batch(..., embedder=embedder)` — **already** single HF | L84–92 |
| `verify_tui_app_boots` | `IntentifierApp()` no HF | `verify_tui_app_boots.py` |
| As-built | Session unit yes / live **no** | `implementation-status.md` L28, L52 |
| Plan W4 | Stub only | Implementation-Plan “Phase W4–W5 — STUB” |
| Branch tip | W3 Done; W4 not cut | `feature/INIT-INTENTIFIER-005-w3-screen-session` @ `9fef100` |
| CI | none — local Makefile | as-built; `tests/README.md` |

## Traceability matrix (W4)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1–W3 / S1–S4 | Session + Home + screen kwargs | Live | yes | — | **exists** |
| W4 / L82 | Inject warm session (or wait ready); HF not twice | TUI verifies bare App | — | planned | **gap** |
| W4 / L91 | Live type/select/batch with injected session | Bare `IntentifierApp()` | kwargs unit Done | planned | **gap** |
| W4 / L90 | Boot verify remains no-HF | `IntentifierApp()` | — | boots | **aligned** — keep |
| Library batch | Single HF for `run_batch` | Already passes `embedder=` | — | live | **exists** (optional `bundle=` polish) |
| Overlap L94 | Assert session ready / no cosine re-assert | Existing Done/TSV/timing asserts | — | add light ready | **partial** |
| W5 / S5–S6 Done | Initiative Done + ground-spec | — | — | — | **out of W4** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W4** (REQ/TASK/FILE/TEST + WorkManifest) before coding — currently stub. | Plan L152–156; WorkManifest W4 `status: stub` |
| SF2 | F2 | **Cut `feature/INIT-INTENTIFIER-005-w4-verify-scrub`** from W3 tip `9fef100`. | INIT L74; WorkManifest L223–226 |
| SF3 | F10 | **Lock inject shape:** after fixture precompute, `bundle = load_artifacts(artifacts)`; `session = RuntimeSession(settings=Settings.load(…), embedder=embedder, bundle=bundle, artifacts_dir=artifacts, intents_path=FIXTURE)`; `IntentifierApp(session=session)`. **Do not** use `preload=True` alone (would `build_embedder` again). Apply to `verify_tui_type_classify`, `verify_tui_select_random`, `verify_tui_batch_summary`. | Spec L82, L91; type verify L56–79; `load_runtime_session` L69 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Gate: `make check && make test` + `poetry run python -m tests.verify.verify_all` (live when `VERIFY_HF` on; SKIP path with `VERIFY_HF=0`). Optional shared helper under `tests/verify/` for session construction. Keep boot verify unchanged. | Spec L82; `VERIFY_HF` pattern in existing verifies |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Three TUI verifies still double-load HF after W3 screen wiring — **W4’s product gap**. | type/select/batch verifies |
| G2 | F3 | Minimal live assert: e.g. Home `#home-status` starts with `ready ·` and/or `app.session_ready` — do **not** re-assert cosine / INIT-004 format beyond existing labels. | Spec L94; Home ready copy from W2 |
| G3 | F5 | As-built: flip session preload `live-verified` to skip-or-pass; capability remains Planned until W5 Done. | as-built L28, L52 |
| G4 | F6 | Feature map rows still say “live inject W4” — update when landing. | `tests/README.md` L68–70 |
| G5 | F10 | Optional: pass `bundle=` in `verify_batch_benchmark_tsv` (already has `embedder=`) — artifact reload avoidance, not required for “HF twice” claim. | `verify_batch_benchmark_tsv.py` L84–92 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Type live verify | `tests/verify/verify_tui_type_classify.py` | inject session |
| Select/Random live | `tests/verify/verify_tui_select_random.py` | inject session |
| Batch TUI live | `tests/verify/verify_tui_batch_summary.py` | inject session |
| Optional helper | `tests/verify/` shared util (new) or inline | — |
| Optional library | `verify_batch_benchmark_tsv.py` `bundle=` | polish |
| Boot | `verify_tui_app_boots.py` | **unchanged** |
| Docs | INIT W4 Done; as-built live column; feature map; plan Phase W4 | docs |
| Product `src/` | **None expected** | — |
| W5 close | **Out of W4** | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | `preload=True` wait-for-ready still builds second HF | SF3: inject reuse precompute embedder |
| R2 | Settings stale after env overrides | Reload `Settings.load(env)` like batch verify L79–80 |
| R3 | Live assert duplicates unit kwargs | Assert ready/session_ready only (G2) |
| R4 | Scope creep to initiative Done | Out-of-W4 (W5) |
| A1 | `RuntimeSession` can be constructed manually (not only via `load_runtime_session`) | Dataclass public; used in Pilot already |
| A2 | W3 tip `9fef100` is merge base | Cut branch from there |
| A3 | `VERIFY_HF=0` path unchanged (early SKIP) | No session needed when skipped |

## Recommended spec / plan edits

- Expand Phase W4 TASK/FILE/TEST; WorkManifest `active_wave: W4`.
- Optional INIT note: prefer inject over preload-wait for verifies that already own an `HfEmbedder`.
- Do not mark initiative Status **Done** in W4 (S6 Done / ground-spec = W5).

## PM questions

### Blocking

1. **Confirm SF3:** W4 uses **injected** `RuntimeSession` reusing the verify’s precompute `HfEmbedder` + `load_artifacts` (not `preload=True` + wait), for type / select_random / batch_summary — OK?
2. **Confirm live assert minimum:** Home `ready ·` and/or `app.session_ready`, plus keep existing Done/TSV/timing presence asserts — no new cosine/ms numeric checks?

### Defer

1. Shared `tests/verify` helper vs copy-paste session build in three scripts.
2. Adding `bundle=` to library `verify_batch_benchmark_tsv` (G5).
3. Whether W4 as-built capability row stays **Planned** (live skip-or-pass) vs partial Done wording until W5.

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 83 units; 8 verifies; W3 tip `9fef100`; TUI verifies bare App |
| F2 Spec → service map | FAIL | G1/SF2/SF3 — inject missing; cut branch; lock shape |
| F3 Spec → verify map | FAIL | Scripts exist but unwired; G2 assert; V1 gate |
| F4 Spec → unit map | PASS | No new units required for W4 (verify-focused); SF1 plan expand |
| F5 As-built drift | PASS | live=no accurate; G3 post-W4 flip |
| F6 Docs drift | PASS | Feature map correctly points to W4 (G4 update on land) |
| F7 Overlap risk | PASS | G2 / R3 — ready only; keep existing live asserts |
| F8 CI vs live boundary | PASS | No GHA; VERIFY_HF SKIP/PASS (V1) |
| F9 Cross-service touch | SKIPPED | Local Textual + library only |
| F10 Assumptions | FAIL | SF3 inject lock; G5 optional bundle |
| F11 Effort drivers | PASS | Three verify scripts (+ optional helper); docs; no src change |
| F12 PM questions | PASS | Blocking Q1–Q2 cover SF3 + G2 |
