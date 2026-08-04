---
goal: INIT-INTENTIFIER-012 — India production NLU (hybrid on-device + soft-fail cloud)
initiative: INIT-INTENTIFIER-012
status: Active
date_created: 2026-08-04
updated: 2026-08-04
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-012.md
feasibility_report: (per-wave before implement; W0 Spec Accepted)
adr: docs/specification/adr/ADR-011-india-production-nlu.md
---

# Implementation plan — INIT-INTENTIFIER-012

**Branch:** `feature/india-production-nlu-012`  
**Active slice:** **W1** — open-place India gold/eval + baseline miss report (after W0 Spec Accept).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-011 Accepted (this commit) |
| W1 | **Planned** | Open-place fixtures + baseline report (measure before fix) |
| W2 | **Planned** | PlaceResolve port + fat gazetteer/local cache |
| W3 | **Planned** | Open-place bank/cues/frames + wire resolve |
| W4 | **Planned** | Multilingual encoder bake-off; remain or promote |
| W5 | **Planned** | LLM structured repair + acceptance close |

---

## Locked product posture (W0)

| Topic | Lock |
|-------|------|
| Deployment | **Hybrid** — on-device fast path; cloud geocode/LLM **opt-in** on soft fails |
| Default extract | Remain `regex` |
| Default classify | Remain MiniLM until W4 promote gate |
| Always-on LLM classify | Forbidden |
| Devanagari / Indic NER | OOS |
| CI Done | Fakes + local gazetteer; no live cloud required |

---

## Wave stubs (detail at wave start / feasibility)

### W1 — Measure open-place baseline

```text
[fixtures] Additive open-place India extract + classify rows (EN+IN place names; where-is; ambiguity).
[baseline] Report miss classes vs current MiniLM + regex + tiny gazetteer_in.
[regress]  EN assistant_eval + INIT-011 IN suites still green (load/floors unchanged).
[docs]     Contracts Planned→live for fixtures; do not change extract/resolve code except harness.
[gate]     make check && make test
```

**W1 locks (default until feasibility amends):**
- Gold `args_json` for places: **surface / today’s capture** where resolve absent (same chicken-egg pattern as INIT-011 W1); canonicalization lands W2+.
- Sibling verify script preferred over clobbering INIT-011 baseline reports.
- Unit bar: load-smoke only for new fixtures (no full exact CI until W2+).

### W2 — PlaceResolve + fat local entity layer

- `PlaceResolvePort` + Fake; grow local alias/canonical beyond INIT-011 tiny table.
- Hook post-extract finalize; N-match → ask candidates.
- Optional cloud geocode behind env (no-op / skip when unset).

### W3 — Open-place classify + extract hygiene

- Bank paraphrases + high-precision cues for `where is` / POI / places leaves.
- Regex/filler frames so destination/place fills after resolve.
- Re-precompute if bank changes; EN + INIT-011 IN floors hold.

### W4 — Encoder bake-off

- Candidates: current MiniLM baseline + 1–2 multilingual sentence models (size suitable for Pi trial).
- Metrics: EN floors, INIT-011 IN floors, open-place intent accuracy, embed_ms / RSS.
- Decision: **remain** or **promote** default `EMBEDDING_MODEL` with report.

### W5 — LLM structured repair + close

- Soft-fail path: schema-validated `{intent, args}` via `LLM_PORT=openai_compat` (Fake CI).
- Acceptance: open-place floors (locked post-W1) + EN + INIT-011 IN hold + wrong-tool rate.
- Ground-spec: Spec Done; as-built; AGENTS Active → none.

---

## 1. Requirements (REQ) — W0/W1

| ID | Source (spec) | Summary | Wave |
|----|---------------|---------|------|
| REQ-W0-01 | S1 | Spec + ADR-011 + tracker Planned rows | W0 |
| REQ-W1-01 | S2 | Open-place extract fixture(s) + classify/eval rows | W1 |
| REQ-W1-02 | S2 | Baseline miss report committed | W1 |
| REQ-W1-03 | S2 | EN + INIT-011 IN regress still green | W1 |

---

## 2. Tasks — W0

| ID | Task | Done when |
|----|------|-----------|
| TASK-W0-01 | Author INIT-012 Spec | Status Accepted; S1 waves listed |
| TASK-W0-02 | Author ADR-011 | Accepted; indexed |
| TASK-W0-03 | Implementation-Plan stub | Active W1 |
| TASK-W0-04 | Contracts / profile / README / AGENTS / as-built Planned | Router Active INIT-012 |

---

## 3. Tasks — W1 (implement next)

| ID | Task | Done when |
|----|------|-----------|
| TASK-W1-01 | Feasibility gather for open-place harness reuse | Report or plan locks |
| TASK-W1-02 | Author open-place fixtures (sizes locked in feasibility) | Files + load-smoke units |
| TASK-W1-03 | Baseline verify + `Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md` | Miss classes quantified |
| TASK-W1-04 | Contracts live for fixtures; as-built W1 row | Docs aligned |
| TASK-W1-05 | `make check && make test` | Green |

---

## 4. Risks

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Scope explodes into Devanagari / full maps | Hard OOS; PlaceResolve port not Maps rewrite |
| RISK-02 | Encoder promote regresses EN | Dual floors + remain default if fail |
| RISK-03 | Cloud required for CI | Fakes only for Done |
| RISK-04 | Ambiguous localities | Ask candidates; do not pick silently |
| RISK-05 | Clobber INIT-011 reports | Separate open-place baseline/acceptance files |

---

## 5. Out of initiative (reminders)

- Devanagari / Indic ASR
- Always-on LLM classify
- Indic NER default
- Full GeoNames in git
- Default extract engine flip
- Hindi localized ask copy

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-08-04 | W0 Accepted; W1 Planned stub |
