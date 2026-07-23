# INIT-INTENTIFIER-005 — TUI runtime session preload

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-005` |
| **Status** | **Done** — W0–W5 landed; TUI loads one RuntimeSession at startup; probes reuse embedder + artifacts |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-004`](INIT-INTENTIFIER-004.md) (**Done** — latency fields live) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** Load **settings**, **artifacts**, and the **env-selected embedder** once at TUI startup into a reusable **runtime session**, so Type / Select / Random / Batch probes do **not** reconstruct the model (or reload centroids) on every classify. Probe `embed_ms` / `classify_ms` then reflect near-steady-state work (~tens–hundreds of ms), matching what INIT-004 already measures.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Keep Textual as the only user surface. **No** change to ranking math, hierarchy, centroid formulas, or embedder plug-in *interfaces*. Model / backend switches remain **configuration-only** via `.env` (`EMBEDDER`, `EMBEDDING_MODEL`, …) and the existing `build_embedder(settings)` factory. **No** change to INIT-004 timing scopes (`embed_ms` = probe `embed_texts` only; construction stays outside the clock).

---

## Problem

**Before INIT-005**, each TUI classify path called `classify()` / `classify_and_log` **without** a shared embedder. That triggered `build_embedder(settings)` → for HF, `SentenceTransformer(model_id)` plus a dimension probe **before** the timed `embed_texts`. Home only displayed embedder/model **names** from Settings; it did not warm the model or load artifacts.

Users saw **50–150 ms** on result panes (correct for the timed slice) while **felt** latency was **multi-second** (often 6–7 s on Raspberry Pi) because construction was paid **per prompt**. Batch already reused one embedder across probes inside `run_batch`, but Type / Select / Random rebuilt every time, and Batch still built a new embedder when the TUI did not pass one.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Startup warm** | TUI loads one `RuntimeSession` (settings + artifacts bundle + embedder) before probes are offered |
| **Reuse** | Type / Select / Random / Batch pass session `embedder` + `bundle` into classify / batch |
| **Env modularity** | Session still built from `Settings` + `build_embedder` — swap models via `.env` + re-precompute + restart |
| **Honest UX** | Home status shows loading → ready (or load failed); navigation blocked (or clearly refused) until ready when preload is enabled |
| **Timing honesty** | INIT-004 scopes unchanged; felt probe time ≈ displayed `embed_ms` + `classify_ms` after warm start |
| **Traceability** | As-built + feature map + verifies for session preload |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Session contents | `settings`, `embedder`, `ArtifactBundle`, resolved `artifacts_dir`, `intents_path` |
| Construction API | `load_runtime_session(settings | None)` — uses `Settings.load()` when omitted; `build_embedder(settings)`; `load_artifacts` + `assert_artifacts_match` |
| Library classify | Optional `bundle: ArtifactBundle \| None` on `classify` / `classify_and_log` / `run_batch` (when set, skip `load_artifacts`) |
| Embedder reuse | Optional `embedder=` already exists — TUI **must** pass session embedder after preload |
| TUI entry | Production `run()` uses `IntentifierApp(preload=True)`; Pilot/unit default `preload=False` to avoid HF I/O |
| Preload UX | Home background worker; status `Loading…` → `ready · embedder=… model=…` or `load failed: …` |
| Gate before probes | With `preload=True`, refuse Type/Select/Random/Batch until `session` is set (notify if still loading / failed) |
| Fallback | When `preload=False` and no session (tests): keep today’s Settings.load + per-call build path |
| Model switch | Change `.env` → re-precompute if model/bank changed → **restart TUI** (no hot-reload required in v1) |
| INIT-004 timings | **Unchanged** — construction / artifact load remain outside `embed_ms` / `classify_ms` |
| Sentence bank | **Not** required in session for v1 (Select/Random/Batch may still load sentences on screen as today) |
| ADR | **None** — INIT + as-built suffice (factory already ADR-001) |

Profile: [00-service-profile](00-service-profile.md). Contracts: no new TSV columns (INIT-004 §5c stands).

---

## Pipeline (after cutover)

```text
[startup]   Settings.load → load_artifacts → assert_match → build_embedder
            → RuntimeSession on IntentifierApp
[probe]     classify(..., embedder=session.embedder, bundle=session.bundle)
[time A]    embed_texts only                         → embed_ms
[time B]    capability + intent rank                 → classify_ms
[present]   TUI shows timings (steady-state-ish)
```

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-005-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs gate | none (docs) | **Done (this wave)** — INIT Accepted; as-built Planned; README / AGENTS / profile Active INIT |
| **W1** | — | FakeEmbedder session + classify with `bundle=` | **Done (this wave)** — `RuntimeSession` + `load_runtime_session`; `classify` / pipeline / batch accept optional `bundle=`; units prove no second build/load |
| **W2** | TUI boot / Home | Pilot + mocked `load_runtime_session` | **Done (this wave)** — `IntentifierApp(preload=…)`; Home worker + ready/fail; nav gated while loading |
| **W3** | Type / Select / Random / Batch | Pilot mocked classify/batch | **Done (this wave)** — screens pass session embedder/bundle; fallback when no session |
| **W4** | `verify_all` scrub | — | **Done (this wave)** — live TUI verifies inject warm session (single HF); boot stays no-HF |
| **W5** | Close-out | optional polish | **Done (this wave)** — as-built **Done**; S1–S6 Met; `/ground-spec`; README startup note |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| Session load / bundle path | FakeEmbedder + temp artifacts | — | — |
| Home preload UX | Pilot + mocked `load_runtime_session` | Boot verify remains no-HF (`preload=False` or injected session) | — |
| Screen reuse | Pilot + mocked classify/batch; assert kwargs include embedder | Live type/select/batch with injected session | `VERIFY_HF=0` |
| Absolute ms | **Do not** assert felt ≈ displayed numerically | — | flaky |

**Overlap rule:** Do not re-assert cosine / hierarchy / INIT-004 format math. Assert session fields present and screens pass embedder/bundle (or status ready).

---

## Success criteria

| ID | Criterion | Status (W5) |
|----|-----------|-------------|
| S1 | `load_runtime_session` returns settings + embedder + bundle from env/factory + artifacts | **Met** — `runtime.py` + `tests/unit/test_runtime.py` |
| S2 | `classify(..., bundle=, embedder=)` does not call `load_artifacts` / `build_embedder` when both provided | **Met** — FakeEmbedder reuse units in `test_runtime.py` |
| S3 | Production TUI preload completes before probes; Home shows ready (or explicit failure) | **Met** — `run()` `preload=True`; Home worker + Pilot (`test_tui_app.py`) |
| S4 | Type / Select / Random / Batch use session embedder + bundle when session is set | **Met** — screen kwargs Pilot + live inject verifies |
| S5 | Changing `EMBEDDER` / `EMBEDDING_MODEL` in `.env` still selects backend via factory after restart (documented) | **Met** — locked decision + README startup / restart note |
| S6 | `make check && make test && verify_all` green; as-built marks INIT-005 Done | **Met** in W5 close PR |

### Ground-spec (W5)

Spec ↔ as-built ↔ `tests/README.md` aligned for S1–S6. Runtime session preload closed; hot-reload without restart remains out of scope.

---

## Constraints

- No initiative blocks in `AGENTS.md`
- No Typer CLI revival
- Artifacts / results / `.env` stay gitignored
- No change to hard hierarchy, centroids, or `COMPARISON_METHOD`
- No absolute latency SLOs in CI
- No hot-reload of embedder without restart (v1)

---

## Out of scope

- Moving model load into timed `embed_ms` (would break INIT-004 comparability)
- Precompute / corpus embedding latency
- Caching embedder across **process** restarts
- Hot-swap model without restart
- Soft re-rank / ML heads / abstain
- Latency aggregates in `summary_*.tsv`

---

## Dev read order

1. This INIT
2. [`INIT-INTENTIFIER-004`](INIT-INTENTIFIER-004.md) (timing scopes — do not alter)
3. As-built + `tests/README.md`
4. `classify.py` / `embedders/factory.py` / TUI `app.py` · `home.py` · Type·Select·Random·Batch

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-23 | **W0 Accepted** — runtime session preload INIT; waves W1–W5 Planned |
| 0.2 | 2026-07-23 | **W1 Done** — `RuntimeSession` / `load_runtime_session`; optional `bundle=`; FakeEmbedder reuse units |
| 0.3 | 2026-07-23 | **W2 Done** — App/Home preload UX; nav gate; Pilot mocked load |
| 0.4 | 2026-07-23 | **W3 Done** — Type/Select/Random/Batch pass session; Pilot kwargs asserts |
| 0.5 | 2026-07-23 | **W4 Done** — TUI verifies inject warm RuntimeSession; ready assert |
| 0.6 | 2026-07-23 | **W5 Done** — Status Done; ground-spec S1–S6; README startup preload + restart note |
