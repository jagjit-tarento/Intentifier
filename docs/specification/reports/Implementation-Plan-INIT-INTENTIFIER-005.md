---
goal: INIT-INTENTIFIER-005 — W1 RuntimeSession + optional bundle=
initiative: INIT-INTENTIFIER-005
status: Planned
date_created: 2026-07-23
updated: 2026-07-23
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-005.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-005.md
---

# Implementation plan — INIT-INTENTIFIER-005

**Product lock:** W0–W1 **Done** (Spec; RuntimeSession + `bundle=`). TUI preload remains W2+.

**Active slice:** **W1 complete** — next expand W2 when starting Home preload.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `510bb5a` | Done — Spec Accepted |
| W1 | (this PR) | **Done** — RuntimeSession + `bundle=` |
| W2–W5 | — | Stub |

### W1 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Module path | `intentifier.runtime` — `RuntimeSession`, `load_runtime_session` |
| Session fields | `settings`, `embedder`, `bundle`, `artifacts_dir`, `intents_path` |
| Construction | `Settings` (arg or `Settings.load()`); `load_artifacts`; `assert_artifacts_match`; `build_embedder(settings)` |
| `bundle=` on classify | When set, **skip** `load_artifacts`; **still** call `assert_artifacts_match` |
| `embedder=` | Already live — unchanged; when set, skip `build_embedder` |
| Pass-through | `classify_and_log` + `run_batch` accept and forward `bundle=` |
| Reuse proof | Monkeypatch call-counts: with both `embedder` and `bundle` passed, `build_embedder` and `load_artifacts` **not** called |
| INIT-004 timings | **Unchanged** |
| TUI / preload | **Out of W1** |
| New verifies | **None** |
| As-built | Capability row note “library W1”; matrix `unit-tested=yes`, `live-verified=no` (TUI still Planned) |
| Required gate | `make check && make test` |
| Optional gate | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |
| Branch | `feature/INIT-INTENTIFIER-005-w1-runtime-session` from W0 tip `510bb5a` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0 | Spec W0 | Spec Accepted; as-built Planned | — | **Done** |
| REQ-W1-01 | S1 / SF3 | `load_runtime_session` returns full session via factory | SF3 | **Done** |
| REQ-W1-02 | S2 / G1 | `classify(..., bundle=, embedder=)` skips load + build; still asserts match | G1 | **Done** |
| REQ-W1-03 | Spec L44 | `classify_and_log` + `run_batch` pass through `bundle=` | Impact | **Done** |
| REQ-W1-04 | SF3 | Units prove zero extra `build_embedder` / `load_artifacts` calls | SF3 | **Done** |
| REQ-W1-05 | G2 | As-built library note + INIT W1 Done revision (not initiative Done) | G2 | **Done** |
| REQ-W1-06 | V1 | Gate green | V1 | **Done** |

---

## 2. Implementation phases

### Phase W0 — **DONE**

Spec Accepted @ `510bb5a`. Not re-executed.

---

### Phase W1 — RuntimeSession + optional `bundle=` (**DONE**)

**GOAL-W1:** Library can load one session from env/factory/artifacts and classify/batch can reuse `embedder` + `bundle` without reconstruction. Units prove S1–S2. **No** TUI.

**Branch:** `feature/INIT-INTENTIFIER-005-w1-runtime-session` (from `510bb5a`).

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01 | Cut branch from W0 tip | Branch exists @ `510bb5a`+ | w1 |
| TASK-W1-02 | Add `RuntimeSession` + `load_runtime_session` in `intentifier.runtime` | Importable; resolves paths; loads bundle; asserts match; builds embedder via factory | w1 |
| TASK-W1-03 | `classify`: optional `bundle: ArtifactBundle \| None = None`; skip `load_artifacts` when set; keep `assert_artifacts_match` | Behavior matches lock table | w1 |
| TASK-W1-04 | `classify_and_log` + `run_batch`: accept/forward `bundle=` | Call sites compile; batch uses one embedder + shared bundle when passed | w1 |
| TASK-W1-05 | Units: session load + classify reuse counters (FakeEmbedder) | Tests green; counters prove S2 | w1 |
| TASK-W1-06 | As-built: library unit-tested note; TUI still Planned | Matrix accurate | w1 |
| TASK-W1-07 | INIT: W1 Done revision; Status still open for W2+ | Docs accurate | w1 |
| TASK-W1-08 | Feature map: point session row at `test_runtime.py` | Aligned | w1 |
| TASK-W1-09 | Gate | Commands below green | w1 |
| TASK-W1-10 | WorkManifest W1 Done stub → done after land | Plan updated in PR | w1 |

#### API sketch

```python
# runtime.py
@dataclass(frozen=True)
class RuntimeSession:
    settings: Settings
    embedder: Embedder
    bundle: ArtifactBundle
    artifacts_dir: Path
    intents_path: Path

def load_runtime_session(settings: Settings | None = None) -> RuntimeSession:
    ...

# classify.py
def classify(..., embedder=None, bundle: ArtifactBundle | None = None) -> Prediction:
    if bundle is None:
        bundle = load_artifacts(artifacts_dir)
    # resolve intents_path as today
    assert_artifacts_match(settings, bundle.meta, resolved_intents)
    active = embedder if embedder is not None else build_embedder(settings)
    # timed embed_texts + ranks unchanged
```

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `src/intentifier/runtime.py` | create |
| FILE-W1-02 | `src/intentifier/classify.py` | edit — `bundle=` |
| FILE-W1-03 | `src/intentifier/pipeline.py` | edit — pass-through |
| FILE-W1-04 | `src/intentifier/batch.py` | edit — pass-through |
| FILE-W1-05 | `tests/unit/test_runtime.py` | create — session + reuse counters |
| FILE-W1-06 | `tests/unit/test_classify.py` | edit — optional bundle path (if not covered in test_runtime) |
| FILE-W1-07 | `docs/specification/as-built/implementation-status.md` | edit — W1 library note |
| FILE-W1-08 | `docs/specification/product/INIT-INTENTIFIER-005.md` | edit — W1 Done revision |
| FILE-W1-09 | `tests/README.md` | edit — feature map |
| FILE-W1-10 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-005.md` | edit — this wave |

**Out of W1:** TUI `app.py` / Home preload; Type/Select/Random/Batch session wiring; new verify scripts; contracts; INIT Status **Done**; absolute ms asserts.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_runtime.py -v` | S1 session load (FakeEmbedder monkeypatch) |
| TEST-W1-U2 | unit | `poetry run pytest tests/unit/test_runtime.py tests/unit/test_classify.py -v` | S2 counters: no `load_artifacts` / `build_embedder` when both passed |
| TEST-W1-U | unit | `make test` | no regressions |
| TEST-W1-G | gate | `make check && make test` | REQ-W1-06 |
| TEST-W1-V-opt | verify optional | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | no-regression SKIP/PASS |

**Overlap:** Do not re-assert cosine / hierarchy / latency format. Assert session fields and call-count reuse only.

**PR checklist:** Initiative `INIT-INTENTIFIER-005`; Spec `docs/specification/product/INIT-INTENTIFIER-005.md`; Verify: `make check && make test`.

---

### Phase W2–W5 — STUB

| Wave | Goal |
|------|------|
| W2 | App preload + Home ready/fail UX |
| W3 | Screens pass session into pipeline |
| W4 | verify_all scrub / inject warm session |
| W5 | Close-out / ground-spec / README |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W0 | Spec @ `510bb5a` | W1 coding |
| DEP-branch | `feature/INIT-INTENTIFIER-005-w1-runtime-session` | Clean W1 PR |
| DEP-W2 | W1 library session + `bundle=` | TUI preload |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Scope creep to Home/screens | Out-of-W1 table |
| RISK-02 | HF pulled in unit session load | Monkeypatch `build_embedder` → FakeEmbedder |
| RISK-03 | Timing scope creep | Forbidden; leave perf_counter windows alone |
| RISK-04 | Skipping assert with bundle | Locked: still assert |

---

## 5. Out of scope (W1)

- TUI preload / navigation gate
- Screen session wiring
- New verify modules
- Hot-reload without restart
- Contracts / TSV schema changes
- INIT Status **Done** / ground-spec
- Absolute latency SLOs

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-005
delivery_model: waves
codebase: Intentifier
status: planned
active_wave: W2
waves:
  - id: W0
    tip: "510bb5a"
    branch: feature/INIT-INTENTIFIER-005-w0-runtime-session-spec
    status: done
  - id: W1
    title: "[W1] RuntimeSession + optional bundle="
    branch: feature/INIT-INTENTIFIER-005-w1-runtime-session
    status: done
    depends_on: [W0]
  - id: W2
    title: "[W2] App preload + Home UX"
    branch: feature/INIT-INTENTIFIER-005-w2-tui-preload
    status: stub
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
| P1 Every wave/section ≥1 REQ | PASS | REQ-W0 Done; REQ-W1-01…06 |
| P2 Every REQ ≥1 TASK | PASS | TASK-W1-01…10 |
| P3 Every TASK has FILE paths | PASS | FILE-W1-01…10 |
| P4 Every TASK has done when | PASS | Observable criteria |
| P5 Test TASKs name commands | PASS | TEST-W1-U1/U2/U/G (+ opt verify) |
| P6 No scope beyond INIT | PASS | TUI deferred W2+ |
| P7 Feasibility blockers addressed | PASS | Plan expanded; path runtime; counters; assert yes; branch tip |
| P8 Wave order / deps | PASS | DEP + WorkManifest |
| P9 As-built in same PR | PASS | TASK-W1-06 |
| P10 Self-contained for fresh agent | PASS | Locks + API sketch + gate |
