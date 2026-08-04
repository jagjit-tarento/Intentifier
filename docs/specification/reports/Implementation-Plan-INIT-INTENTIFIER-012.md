---
goal: INIT-INTENTIFIER-012 — W4 multilingual encoder bake-off (S5) Done; W5 next
initiative: INIT-INTENTIFIER-012
status: Active
date_created: 2026-08-04
updated: 2026-08-04
active_wave: W5
source_spec: docs/specification/product/INIT-INTENTIFIER-012.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-012.md
adr: docs/specification/adr/ADR-011-india-production-nlu.md
---

# Implementation plan — INIT-INTENTIFIER-012

**Branch:** `feature/india-production-nlu-012`  
**Active slice:** **W5** — LLM structured repair + acceptance close (after W4 remain MiniLM).  
**W0 tip:** `7b687c0`  
**W1 tip:** `a71e6ae`  
**W2 tip:** `9532a6f`  
**W3 tip:** `8319823`  
**W4 tip:** _(deliver commit — remain MiniLM; S5 Met)_

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-011 @ `7b687c0` |
| W1 | **Done** | Open-place baseline @ `a71e6ae` |
| W2 | **Done** | PlaceResolve @ `9532a6f` |
| W3 | **Done** | Bank/cues/frames @ `8319823` |
| W4 | **Done** | Encoder bake-off **remain** MiniLM — EN candidate 89.5% < 90%; report W4 |
| W5 | **Planned** | LLM structured repair + acceptance close |

---

## W4 locked decisions (applied) — summary

| Topic | Lock / outcome |
|-------|----------------|
| Candidate | `paraphrase-multilingual-MiniLM-L12-v2` only |
| Suites | EN + IN + open-place |
| Decision | **remain** MiniLM — EN floors failed (intent 89.5% / cap 94.7%); latency would also fail (mean 2.2×; p95 2.0×); peak RSS 1624.9 MiB > 512 |
| Default | unchanged `.env.example` / artifacts |
| Verify | `verify_encoder_bakeoff_012` (008 untouched) |
| Report | [`Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md`](Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md) |

### W4 procedure — **Done**

```text
[gate]    encoder_promote + units
[verify]  verify_encoder_bakeoff_012; VERIFY_HF=0 SKIP; VERIFY_HF=1 remain
[docs]    Spec S5 Met; contracts live; as-built; tests/README; tip
[gate]    make check && make test
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Status |
|----|---------------|---------|--------|
| REQ-W0–W3 | S1–S4 | Spec through open-place hygiene | **Done** |
| REQ-W4-01…06 | S5 | Multilingual bake-off remain or promote | **Done** — remain |
| REQ-W5-* | S6 | LLM structured repair + acceptance | **Planned** (stub) |

---

## 2. Implementation phases

### Phase W0–W4 — **Done**

| Wave | Tip | Outcome |
|------|-----|---------|
| W0 | `7b687c0` | Spec + ADR-011 |
| W1 | `a71e6ae` | Open-place baseline |
| W2 | `9532a6f` | PlaceResolve + ask |
| W3 | `8319823` | Bank/cues/frames; S4 Met |
| W4 | _(deliver)_ | Bake-off remain MiniLM; S5 Met |

**GOAL-W4:** Met S5 — Pi report MiniLM vs multilingual; remain (EN floors); CI SKIP path; no 008 clobber.

| Task | Status |
|------|--------|
| TASK-W4-01…08 | **Done** |

#### Files (W4) — delivered

| Path | Action |
|------|--------|
| `src/intentifier/eval/encoder_promote.py` | created |
| `tests/unit/test_encoder_promote.py` | created |
| `tests/verify/verify_encoder_bakeoff_012.py` | created |
| `tests/verify/verify_all.py` | registered |
| `docs/specification/reports/Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md` | created |
| Spec / contracts / as-built / AGENTS / profile / README / tests/README / plan | edited |

### Phase W5 — stub

| Wave | Outcome |
|------|---------|
| W5 | LLM structured repair; open-place numeric floors; INIT Done |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W5-01 | W4 Done (remain MiniLM) | Soft-fail LLM repair on known encoder |
| DEP-W5-02 | INIT-008 openai_compat LlmPort | Structured repair path |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W4-* | (closed) Candidate failed EN + latency + RSS | Remain documented |
| RISK-W5-01 | Structured LLM schema drift | Hard validate before tool |

---

## 5. Out of scope

**W4 closed:** LLM repair deferred to W5; no promote; no PlaceResolve redesign.

**Initiative later / never:** Always-on LLM classify; Indic NER default; full GeoNames in git; always-on cloud geocode.

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1–P10 (W4 plan) | **PASS** at v0.8; W4 execution complete |
| W5 | Stub only — expand before implement |

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1–0.7 | 2026-08-04 | W0–W3 through active_wave W4 |
| 0.8 | 2026-08-04 | W4 executable plan — silent defaults |
| 0.9 | 2026-08-04 | **W4 Done** — remain MiniLM; S5 Met; active_wave W5 |
