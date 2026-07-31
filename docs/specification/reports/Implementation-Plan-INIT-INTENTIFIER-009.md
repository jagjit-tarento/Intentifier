---
goal: INIT-INTENTIFIER-009 — optional spaCy extract backend
initiative: INIT-INTENTIFIER-009
status: Active
date_created: 2026-07-29
updated: 2026-07-30
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-009.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-009.md
adr: docs/specification/adr/ADR-008-optional-spacy-extract.md
---

# Implementation plan — INIT-INTENTIFIER-009

**Branch:** `feature/implementing-spaCy-basic`  
**W1 tip:** `a7af5c8` — Deliver INIT-INTENTIFIER-009 W1 optional spaCy extract wiring.  
**W2 tip:** `dd901e3` — dual-engine `verify_extract_bakeoff` + [Extract-Bakeoff-INIT-INTENTIFIER-009.md](Extract-Bakeoff-INIT-INTENTIFIER-009.md)  
**W3 tip:** `34971cf` — RuntimeSession soft-warm `nlp` + as-built/docs (S4 Met).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-008 |
| W1 | **Done** | Config + SpacyNlp + fillers + gated units @ `a7af5c8` |
| W2 | **Done** | Dual-engine extract bake-off; S3 Met @ `dd901e3` |
| W3 | **Done** | RuntimeSession spaCy soft-warm + as-built/docs; S4 Met |
| W4 | Planned | Ground-spec + promote-or-opt-in + close |

### W1 locked decisions (shipped)

| Topic | Decision |
|-------|----------|
| Engine default | `EXTRACT_ENGINE=regex` |
| Model | `en_core_web_sm` |
| Fillers | place, clock_or_datetime, contact — spaCy then regex |
| Strong rules | Unchanged (`_RULES` short-circuit) |
| Dep | Poetry group `spacy` + `srsly>=2.5`; python `>=3.11,<3.15` |

### W2 locked decisions (shipped)

See prior section in git history @ `dd901e3` — bake-off skip-or-pass; report-only latency; as-built deferred to W3.

### W3 locked decisions (from feasibility Defer — accepted as plan locks)

| Topic | Decision |
|-------|----------|
| Session field | `RuntimeSession.nlp: Any \| None = None` (frozen dataclass; default None) |
| When to warm | `load_runtime_session`: if `settings.extract_engine == "spacy"`, call `get_spacy_nlp()` |
| Missing model | **Soft** — catch `SpacyUnavailableError`; leave `nlp=None`; session still loads (TUI usable; extract soft-falls to regex as W1) |
| Pipeline thread | `args_result_for_prediction` / `classify_and_extract` / `classify_and_route` accept optional `nlp=` and pass `extract_engine` from `settings` + `nlp=` into `extract_args` |
| TUI / batch | Callers that already pass `settings` + session handles must pass `nlp=session.nlp` into classify_and_* (Type / Select / Random / Batch / `classify_and_log` if applicable) |
| Call-site churn | All `RuntimeSession(` constructors gain default `nlp=None` (`session_helpers`, `_fake_session` helpers) |
| Tests | **Unit-only** for S4: mock `get_spacy_nlp` in `test_runtime.py`; pipeline unit with fake nlp. **No** new live verify requiring spaCy |
| CI | `make check` / `make test` green without spaCy group |
| `.env.example` | One-line note: when `EXTRACT_ENGINE=spacy`, Home preload warms spaCy (soft if missing) |
| Contracts | One sentence: RuntimeSession may hold warm spaCy `nlp` when engine is `spacy` |
| As-built | **One** capability row spanning INIT-009 W1–W3 (wiring + bake-off + session preload) + verification matrix row (unit yes; bake-off skip-or-pass; session unit) |
| README | Touch feature-map note for session preload if needed (bake-off row already exists) |
| Promote | Still **W4** — do not flip default |

**Feasibility blockers:** none. SF1–SF4 absorbed by locks above.

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT W0 / S1 | Spec + ADR Accepted; contracts mention `EXTRACT_ENGINE` | Prior |
| REQ-W1 | INIT W1 / S2 | Opt-in spaCy fillers + regex default + gated units | Done |
| REQ-W2 | INIT W2 / S3 | Dual-run gold bake-off report | Done @ `dd901e3` |
| REQ-W3 | INIT W3 / S4; Goals Session | RuntimeSession preload when spaCy; `.env.example` + as-built (+ contracts polish) | SF1–SF4, V1–V2 |
| REQ-W4 | INIT W4 / S5 | Promote-or-opt-in; INIT Done | Deferred |

---

## 2. Implementation phases

### Phase W0 — Spec — **Done**

### Phase W1 — Wiring — **Done** @ `a7af5c8`

### Phase W2 — Bake-off — **Done** @ `dd901e3`

**S3 Met** — see [Extract-Bakeoff-INIT-INTENTIFIER-009.md](Extract-Bakeoff-INIT-INTENTIFIER-009.md).

### Phase W3 — Session + docs — **Done**

**GOAL-W3:** When `EXTRACT_ENGINE=spacy`, `load_runtime_session` warms spaCy onto `RuntimeSession.nlp` (soft if unavailable); pipeline/TUI extract reuse that handle; as-built + `.env.example` + contracts note S4; core gates green without spaCy.

| Task | Status |
|------|--------|
| TASK-W3-01 | **Done** — `RuntimeSession.nlp` + soft warm |
| TASK-W3-02 | **Done** — pipeline `nlp=` thread |
| TASK-W3-03 | **Done** — TUI Type/Select/Random/Batch + `run_batch` |
| TASK-W3-04 | **Done** — constructors default `nlp=None` |
| TASK-W3-05 | **Done** — runtime + pipeline units |
| TASK-W3-06 | **Done** — as-built / contracts / `.env.example` / README / INIT S4 |
| TASK-W3-07 | **Done** — `make check` + `make test` |

**S4 Met** — soft preload; docs aligned; promote remains W4.

### Phase W4 — Close — Planned (stub)

**GOAL-W4:** Promote-or-opt-in using W2 report (+ optional RSS); ground-spec; Status Done (INIT S5).

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W4-01 | Document promote vs remain-opt-in; lock numeric budgets if promoting | Decision recorded; default stays regex unless gates pass |
| TASK-W4-02 | Ground-spec; INIT Status Done | As-built + INIT closed; `make check` + `make test` green |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W1 `get_spacy_nlp` / `extract_args(..., nlp=)` | W3 warm + thread |
| DEP-2 | W2 tip `dd901e3` (as-built may cite bake-off) | W3 docs |
| DEP-3 | W3 session + pipeline | Fair TUI extract latency vs cold load |
| DEP-4 | W2 report + W3 as-built | W4 promote decision |

**Wave order:** W0 → W1 → W2 → **W3** → W4. W2 tip recorded; start W3 now.

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W3-1 | Soft preload hides misconfigured spaCy | `.env.example` + as-built note; optional Home status later (OOS if costly) |
| RISK-W3-2 | Miss a classify_and_* caller → still cold-loads via `get_spacy_nlp` cache | Grep all `classify_and_` / `extract_args` call sites; pass session.nlp |
| RISK-W3-3 | Frozen dataclass breaks constructors | Default `nlp=None` on field |
| RISK-W3-4 | Accidental spaCy import in unit path | Mock `get_spacy_nlp`; never call real load in CI units |

---

## 5. Out of scope (W3)

- Flipping default `EXTRACT_ENGINE` to `spacy` (W4)
- RSS / numeric promote gates (W4)
- New live verify script for preload
- Hard-fail TUI boot when spaCy missing
- Classify changes; larger models; replacing strong rules
- Live Cara HTTP; multi-turn ask-merge
- Adding `extract_ms` to `ArgsResult` / `runs.tsv`

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS |
| P3 Every TASK has FILE paths or docs | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name unit/verify commands | PASS (TEST-W3-*) |
| P6 No scope beyond INIT | PASS |
| P7 Feasibility blockers addressed | PASS — soft preload + pipeline thread + unit-only + as-built |
| P8 Wave order / deps documented | PASS |
| P9 As-built / README in same PR as code | PASS — TASK-W3-06 with code tasks |
| P10 Self-contained for fresh agent on W3 | PASS |

**Next action:** Execute TASK-W4-01 … TASK-W4-02 (promote-or-opt-in + close).
