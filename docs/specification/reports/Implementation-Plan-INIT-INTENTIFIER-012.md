---
goal: INIT-INTENTIFIER-012 — W5 Done (S6 Met); INIT Done
initiative: INIT-INTENTIFIER-012
status: Done
date_created: 2026-08-04
updated: 2026-08-04
active_wave: —
source_spec: docs/specification/product/INIT-INTENTIFIER-012.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-012.md
adr: docs/specification/adr/ADR-011-india-production-nlu.md
---

# Implementation plan — INIT-INTENTIFIER-012

**Branch:** `feature/india-production-nlu-012`  
**Status:** **Done** — W0–W5 complete (S1–S6 Met).  
**W0 tip:** `7b687c0`  
**W1 tip:** `a71e6ae`  
**W2 tip:** `9532a6f`  
**W3 tip:** `8319823`  
**W4 tip:** `b57e8d9`  
**W5 tip:** _(deliver commit — structured repair + dual/open acceptance)_

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-011 @ `7b687c0` |
| W1 | **Done** | Open-place baseline @ `a71e6ae` |
| W2 | **Done** | PlaceResolve @ `9532a6f` |
| W3 | **Done** | Bank/cues/frames @ `8319823` |
| W4 | **Done** | Remain MiniLM @ `b57e8d9` |
| W5 | **Done** | `{intent,args}` repair + Dual-Open-Acceptance; INIT Done |

---

## W5 outcome (applied)

| Topic | Outcome |
|-------|---------|
| JSON | `{intent, args}` validated via `validate_structured_repair` |
| Fake | Scripted `play believer` / `where is whitefield?`; else incomplete→ask |
| Pipeline | `place_candidates` → ask (no LLM); Prediction update on ready repair |
| openai_compat | Prompt/parse `{intent,args}`; live-optional |
| Acceptance | [`Dual-Open-Acceptance-INIT-INTENTIFIER-012-W5.md`](Dual-Open-Acceptance-INIT-INTENTIFIER-012-W5.md) |
| ASR gold | Canonical Cubbon Park (PlaceResolve align) |

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 1.0 | 2026-08-04 | W5 executable plan |
| 1.1 | 2026-08-04 | **W5 Done** — S6 Met; INIT-012 Done |
