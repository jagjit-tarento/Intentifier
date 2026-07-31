# Feasibility report — INIT-INTENTIFIER-009 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-009 |
| Spec | `docs/specification/product/INIT-INTENTIFIER-009.md` |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/implementing-spaCy-basic` |
| Review scope | **W3** — RuntimeSession spaCy preload + docs/contracts/as-built (S4) |
| Prior | W2 Done @ `dd901e3`; bake-off report live; plan `active_wave: W3` |

## Summary

W3 is **buildable**. `RuntimeSession` / `load_runtime_session` already warm embedder+artifacts; W1 already provides `get_spacy_nlp()` and `extract_args(..., nlp=)`. The gap is **plumbing**: session has no `nlp` field, and `pipeline.args_result_for_prediction` / `classify_and_extract` never pass session NLP — so TUI/batch still cold-load (or soft-fallback) per extract despite Goal “Warm-load spaCy with RuntimeSession.” Docs/as-built lag is expected and in-scope for S4. No Critical blockers if preload failure policy is locked (soft vs hard).

**Findings:** 8 total (0 Critical, 4 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | `test_runtime.py` covers session load + classify reuse; spaCy units gated/faked; **no** session.`nlp` tests | `tests/unit/test_runtime.py`, `test_spacy_extract.py` |
| Live verify | Extract bake-off Done; TUI verifies inject `RuntimeSession` via `session_helpers` (no nlp) | `verify_extract_bakeoff`; `tests/verify/session_helpers.py` |
| As-built | INIT-008 closed; **no** INIT-009 / spaCy / bake-off rows (deferred from W2) | `docs/specification/as-built/implementation-status.md` |
| Session API | `RuntimeSession(settings, embedder, bundle, artifacts_dir, intents_path)` only | `src/intentifier/runtime.py` |
| Pipeline extract | `extract_args(text, intent_id)` — Settings soft path; no `nlp=` | `src/intentifier/pipeline.py` `args_result_for_prediction` |
| `.env.example` | `EXTRACT_ENGINE=regex` already documented | `.env.example` L37–38 |
| Contracts | `EXTRACT_ENGINE` row exists; no RuntimeSession preload note for spaCy | `03-data-contracts.md` § env table |

## Traceability matrix

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| S4 / W3 | RuntimeSession preload when spaCy | No `nlp` on session; load does not call `get_spacy_nlp` | gap | gap | **gap** |
| S4 / W3 | `.env.example` | Present for `EXTRACT_ENGINE` | — | — | **partial** (polish only) |
| S4 / W3 | as-built | No INIT-009 rows | — | — | **gap** (planned) |
| Goals Session | Warm-load with RuntimeSession | Process cache in `spacy_nlp.py` exists but **not** session-owned / not threaded to pipeline | partial | — | **partial** |
| S2 / W1 | spaCy fillers + fallback | fillers + soft `_resolve_engine` | `test_spacy_extract` | — | **exists** |
| S3 / W2 | Bake-off report | `verify_extract_bakeoff` + report | — | live | **exists** |
| ADR-008 | Optional dep; CI without spaCy | Poetry group; soft fallback | yes | SKIP bake-off | **exists** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 / F10 | **Session ↔ extract not wired.** Adding `nlp` to `RuntimeSession` alone does not satisfy Goal/S4 unless `classify_and_extract` / `args_result_for_prediction` (and thus TUI Type/Select/Random/Batch) pass `nlp=` + engine from `session.settings`. | INIT Goal “Warm-load spaCy with RuntimeSession”; `pipeline.py` L45–47; `runtime.py` L21–29 |
| SF2 | F10 | **Preload failure policy unset.** If `EXTRACT_ENGINE=spacy` but model missing: fail `load_runtime_session` (hard), or set `nlp=None` and keep soft extract fallback (soft)? Hard breaks TUI boot without spaCy; soft matches W1 interactive behavior but weakens “preload” claim. | INIT constraint CI without spaCy; `SpacyUnavailableError` in `spacy_nlp.py`; ADR-008 optional dep |
| SF3 | F4 / F7 | **Unit coverage plan needed; avoid verify overlap.** Prefer `test_runtime.py` with mocked `get_spacy_nlp` (engine=spacy → session.nlp set; engine=regex → nlp is None). Do not add live spaCy requirement to TUI verify / `make test`. | Overlap policy in as-built Testing harness; existing FakeEmbedder pattern in `test_runtime.py` |
| SF4 | F5 / F6 | **As-built + contracts polish are the other half of S4.** Update capability + verification matrix for spaCy extract + bake-off; optionally note session preload in contracts env/`RuntimeSession` prose. Plan stub only lists TASK-W3-01/02 — lock FILE list in implementation plan. | INIT S4; as-built ends INIT-008; plan Phase W3 stub |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | No new live verify **required** for W3 if units prove preload; optional assert session.nlp non-None when `EXTRACT_ENGINE=spacy` in an existing TUI inject path is nice-to-have but risks spaCy in verify_all. Prefer unit-only for S4. | `verify_all` already heavy; bake-off covers extract quality |
| V2 | F11 | Call sites constructing `RuntimeSession(` must gain optional `nlp=None` default — frozen dataclass field addition touches production + 4 unit helpers + `session_helpers`. | Grep: `runtime.py`, `test_tui_*.py`, `session_helpers.py` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F8 | CI boundary unchanged: preload must not make `make test` need spaCy (mock load). | INIT constraint |
| G2 | F9 | No cross-service; contracts polish local only. | INIT OOS Cara |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Session | `src/intentifier/runtime.py` — optional `nlp`; warm in `load_runtime_session` | `tests/unit/test_runtime.py` |
| Pipeline | `src/intentifier/pipeline.py` — thread `nlp` / `extract_engine` from settings+session | `test_pipeline.py` (mocked) |
| Callers | TUI screens already pass session settings/embedder/bundle — ensure extract path gets nlp | existing TUI units if signatures change |
| Helpers | `tests/verify/session_helpers.py`, `_fake_session` helpers | compile defaults `nlp=None` |
| Docs | as-built capability + matrix; contracts optional sentence; `.env.example` one-liner on preload | — |
| Plan | Expand W3 locked decisions + FILE/TEST tables | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Double-load: session warms NLP and extract also calls `get_spacy_nlp()` | Process cache already singleton — pass `session.nlp` explicitly anyway |
| R2 | Hard fail on missing model breaks regex-default users who set spacy by mistake | Soft preload + log/status, or clear ConfigError at load |
| R3 | Frozen dataclass breaks tests missing new field | Default `nlp: Any \| None = None` |
| A1 | W3 Done = S4 Met; promote decision remains W4 | Matches INIT waves |
| A2 | `.env.example` already sufficient except preload note | Polish only |

## Recommended spec / plan edits

- Expand Implementation Plan Phase W3 with locked decisions: soft vs hard preload fail; pipeline threading; unit-only gate; as-built row text.
- Optionally clarify INIT S4: “preload attempts when `EXTRACT_ENGINE=spacy`; unavailable → documented soft/hard behavior.”
- Contracts: one line that RuntimeSession may hold warm spaCy `nlp` when engine is `spacy`.

## PM questions

### Blocking

*(none — W3 can start under documented assumptions)*

### Defer

1. **Missing model when `EXTRACT_ENGINE=spacy`:** soft (`nlp=None`, extract falls back) vs hard (`load_runtime_session` raises)? Recommendation: **soft** + Home status hint if easy; keep TUI usable.
2. **Pipeline API:** add optional `nlp=` to `classify_and_extract` / `classify_and_route` only, or also plumb through a session-aware helper?
3. **Live verify for preload:** unit-only OK for S4, or require skip-or-pass TUI check?
4. **As-built wording:** single capability row “Optional spaCy extract + session preload (INIT-009 W1–W3)” vs separate bake-off / preload rows?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Session/pipeline/as-built inventoried |
| F2 Spec → service map | FAIL | Preload + pipeline thread **gap** — SF1 |
| F3 Spec → verify map | PASS | No mandatory new verify (V1) |
| F4 Spec → unit map | FAIL | Need runtime/pipeline units — SF3 |
| F5 As-built drift | FAIL | Expected; in W3 scope — SF4 |
| F6 Docs drift | FAIL | Contracts/as-built polish — SF4 |
| F7 Overlap risk | PASS | Prefer units over live spaCy TUI assert |
| F8 CI vs live boundary | PASS | Must keep spaCy out of `make test` — G1 |
| F9 Cross-service | PASS / N/A | — |
| F10 Assumptions | FAIL | Soft/hard preload — SF2 |
| F11 Effort drivers | PASS | Small surface; dataclass call-site churn — V2 |
| F12 PM questions | PASS | Defer Q1–Q4 |

**Verdict:** **Buildable** — lock soft-vs-hard preload, then implement session field + pipeline thread + as-built/docs.
