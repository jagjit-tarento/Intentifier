---
goal: INIT-INTENTIFIER-009 — optional spaCy extract backend
initiative: INIT-INTENTIFIER-009
status: Active
date_created: 2026-07-29
updated: 2026-07-30
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-009.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-009.md
adr: docs/specification/adr/ADR-008-optional-spacy-extract.md
---

# Implementation plan — INIT-INTENTIFIER-009

**Branch:** `feature/implementing-spaCy-basic`  
**W1 tip:** `a7af5c8` — Deliver INIT-INTENTIFIER-009 W1 optional spaCy extract wiring.  
**W2 tip:** `dd901e3` — dual-engine `verify_extract_bakeoff` + [Extract-Bakeoff-INIT-INTENTIFIER-009.md](Extract-Bakeoff-INIT-INTENTIFIER-009.md)

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-008 |
| W1 | **Done** | Config + SpacyNlp + fillers + gated units @ `a7af5c8` |
| W2 | **Done** | Dual-engine extract bake-off; S3 Met @ `dd901e3` |
| W3 | Planned | RuntimeSession preload + as-built |
| W4 | Planned | Ground-spec + promote-or-opt-in + close |

### W1 locked decisions (shipped)

| Topic | Decision |
|-------|----------|
| Engine default | `EXTRACT_ENGINE=regex` |
| Model | `en_core_web_sm` |
| Fillers | place, clock_or_datetime, contact — spaCy then regex |
| Strong rules | Unchanged (`_RULES` short-circuit) |
| Dep | Poetry group `spacy` + `srsly>=2.5`; python `>=3.11,<3.15` |

### W2 locked decisions (from feasibility Defer — accepted as plan locks)

| Topic | Decision |
|-------|----------|
| Script | `tests/verify/verify_extract_bakeoff.py` |
| Aggregator | Append to `tests/verify/verify_all.py` REGISTERED |
| Gold | `tests/fixtures/args_gold.tsv` (dual-run regex vs spacy) |
| Skip | **Auto SKIP** if spaCy or `en_core_web_sm` unavailable (`SpacyUnavailableError` / import fail). Exit 0. Optional override: `VERIFY_SPACY=0` forces SKIP even if installed. |
| CI | **Not** in `make test`. Core CI stays green without spaCy. |
| Timing | Warm `get_spacy_nlp()` **once** before timed loop; harness-side `time.perf_counter` around each `extract_args` → `extract_ms`. Do **not** add field to `ArgsResult` this wave. |
| Strict spaCy | Bake-off must **not** soft-fallback to regex for the spaCy leg. If warm load fails → SKIP. Pass `nlp=` + `extract_engine="spacy"` so `_resolve_engine` does not degrade. |
| Exact match | Row exact = `result.args == gold.args_json` **and** `result.missing_required` == gold `missing_required` (semicolon-split, order-insensitive set compare OK). |
| Completeness | Among rows with non-empty gold `args_json`: fraction where exact match **and** gold had empty `missing_required` (same definition as INIT-008 S4 `test_s4_gold_completeness`). Also report exact-match rate on **all** rows. |
| Slices | Report three slices for each engine: **overall**, **place/clock-bearing** (schema has `place` or `clock_or_datetime`), **strong-rule** (`navigate_direct` / `distance` / `set_reminder`). |
| Latency | **Report-only** in W2: mean / p50 / p95 `extract_ms` per engine. No numeric promote gate this wave (W4). |
| RSS | **Out of W2** — defer to W4 promote decision. |
| Report | `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md` (overwrite on each successful run) |
| Raw (optional) | `results/extract_bakeoff_raw.json` (gitignored dir OK) |
| Promote text | Report states **no default change**; W4 decides promote-or-opt-in using this data. |
| As-built | **Not** W2 — INIT S4 / W3. W2 updates `tests/README.md` only. |
| Contact | Note thin gold (~2 rows); do not gate on contact-only delta. |

**Feasibility blockers:** none. SF1–SF5 addressed by locks above + TASK-W2-04 docs.

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT W0 / S1 | Spec + ADR Accepted; contracts mention `EXTRACT_ENGINE` | Prior W0 |
| REQ-W1 | INIT W1 / S2 | Opt-in spaCy fillers + regex default + gated units | Prior W1 Done |
| REQ-W2 | INIT W2 / S3; Goals Bake-off | Dual-run gold; completeness / exact / `extract_ms`; bake-off report vs regex baseline | SF1–SF5, V1, R1–R3 |
| REQ-W3 | INIT W3 / S4 | RuntimeSession preload; `.env.example` polish; as-built | Deferred (not this wave) |
| REQ-W4 | INIT W4 / S5 | Promote-or-opt-in doc; INIT Done; `make check` + `make test` | Deferred |

---

## 2. Implementation phases

### Phase W0 — Spec — **Done**

**GOAL-W0:** Accepted INIT + ADR-008 + feasibility + plan scaffold.

### Phase W1 — Wiring — **Done** @ `a7af5c8`

**GOAL-W1:** `EXTRACT_ENGINE` + SpacyNlp + filler hooks; CI without spaCy.

### Phase W2 — Bake-off — **Done**

**GOAL-W2:** Skip-or-pass dual-engine extract bake-off on `args_gold.tsv` producing a committed report artifact when spaCy is available; inventory docs updated; `make check` / `make test` unchanged-green.

| Task | Status |
|------|--------|
| TASK-W2-01 | **Done** — `tests/verify/verify_extract_bakeoff.py` |
| TASK-W2-02 | **Done** — registered in `verify_all` |
| TASK-W2-03 | **Done** — `tests/README.md` |
| TASK-W2-04 | **Done** — [Extract-Bakeoff-INIT-INTENTIFIER-009.md](Extract-Bakeoff-INIT-INTENTIFIER-009.md) |
| TASK-W2-05 | **Done** — `make check` + `make test` green |

**S3 Met** — dual-run completeness / exact / `extract_ms`; default remains `regex`.

### Phase W3 — Session + docs — Planned (stub)

**GOAL-W3:** Warm-load spaCy on `RuntimeSession` when engine is `spacy`; as-built + contracts polish (INIT S4).

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W3-01 | RuntimeSession optional `nlp` preload | Session exposes nlp when `EXTRACT_ENGINE=spacy` |
| TASK-W3-02 | As-built + contracts rows for INIT-009 | `implementation-status.md` lists spaCy extract + bake-off |

### Phase W4 — Close — Planned (stub)

**GOAL-W4:** Promote-or-opt-in using W2 report (+ optional RSS); ground-spec; Status Done (INIT S5).

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W4-01 | Document promote vs remain-opt-in; lock numeric budgets if promoting | Decision in report/INIT; default stays regex unless gates pass |
| TASK-W4-02 | Ground-spec; INIT Status Done | As-built + INIT closed; `make check` + `make test` green |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W1 Done (`extract_engine` / `nlp=` / `get_spacy_nlp`) | W2 harness |
| DEP-2 | `tests/fixtures/args_gold.tsv` + `data/arg_schemas.yaml` | Metric slices |
| DEP-3 | Operator: `poetry install --with spacy` + `en_core_web_sm` | PASS path (not SKIP) |
| DEP-4 | W2 report artifact | W4 promote decision |
| DEP-5 | W3 preload | Fair latency story vs cold start (W2 already warms once) |

**Wave order:** W0 → W1 → **W2** → W3 → W4. Do not start W3 until W2 tip recorded.

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-1 | Soft-fallback disguises spaCy as regex | Strict warm + pass `nlp=`; SKIP if unavailable (feasibility R1) |
| RISK-2 | Cold load inflates `extract_ms` | Warm once; time extract only (R2) |
| RISK-3 | Strong-rule majority hides filler gains | Three slices in report (R3) |
| RISK-4 | Contact gold too thin | Informational only; no contact gate |
| RISK-5 | Report not regenerated on Pi vs laptop | Record host/platform in report header (mirror embedder bake-off) |

---

## 5. Out of scope (W2)

- Changing default `EXTRACT_ENGINE` to `spacy`
- RSS / numeric latency promote gates (W4)
- RuntimeSession preload (W3)
- As-built capability rows (W3)
- New unit floors duplicating gold (overlap policy)
- Classify / larger spaCy models / replacing strong rules
- Live Cara HTTP; multi-turn ask-merge
- Adding `extract_ms` to `ArgsResult` or `runs.tsv`

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS (W2 detailed; W3/W4 stub tasks) |
| P3 Every TASK has FILE paths or docs | PASS |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name verify/unit commands | PASS (TEST-W2-*) |
| P6 No scope beyond INIT | PASS |
| P7 Feasibility blockers addressed or deferred | PASS — locks absorb SF1–SF5; RSS→W4 |
| P8 Wave order / deps documented | PASS |
| P9 As-built / README in same PR as code | PASS — README in W2; as-built deferred to W3 (INIT S4) explicitly |
| P10 Self-contained for fresh agent on W2 | PASS |

**Next action:** Execute TASK-W2-01 … TASK-W2-05 on `feature/implementing-spaCy-basic`.
