---
goal: INIT-INTENTIFIER-008 — W6 Select visibility + close-out / S8
initiative: INIT-INTENTIFIER-008
status: Closed
date_created: 2026-07-29
updated: 2026-07-29
active_wave: null
source_spec: docs/specification/product/INIT-INTENTIFIER-008.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-008.md
adr: docs/specification/adr/ADR-007-assistant-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-008

**Product lock:** W0–W6 **Done**. Initiative **closed**. Live Cara/LLM HTTP and multi-turn ask-merge remain out of scope (deferred). `user_manual` knowledge set remains deferred.

**Active slice:** none — latest tip W6 close-out.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec / ADR-007 |
| W1 | **Done** | Suite + bake-off @ `8355c78` |
| W2 | **Done** | Bank hygiene @ `0ed8ddd` |
| W3 | **Done** | Type extract @ `dfe3aca` |
| W4 | **Done** | Boost + abstain @ `652f98e` |
| W5 | **Done** | Real LlmPort + knowledge @ `fe6403f`; S7 Met |
| W6 | **Done** | Select/Type scroll + ground-spec / S8 |

### W6 locked decisions (executed)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-008-w6-close` from W5 tip `fe6403f` |
| Select no-clip | Cap `#sentence-list` height; wrap results in `VerticalScroll#select-results` |
| Type | Wrap results in `VerticalScroll#type-results` |
| Random | Out of layout scope |
| Pilot | Select asserts `response:` on `#result-response` |
| S8 Done bar | `VERIFY_HF=0 verify_all` (SKIP = pass) |
| Ground report file | Skipped |
| `user_manual` | Out of INIT-008 |

### W5 locked decisions (executed — archive)

| Topic | Decision |
|-------|----------|
| Knowledge set | `live_data` + `trivia` only; never ToolPort |
| Protocol | `phrase_knowledge` on LlmPort |
| Repair | Fill `missing_required` keys only |
| Env | `LLM_PORT=fake \| openai_compat` + `LLM_MODEL` |
| Tip | `fe6403f` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Wave |
|----|--------|---------|------|
| REQ-W0…W5 | Spec | Product path S1–S7 | **Done** |
| REQ-W6-01…06 | Goal L45; S8; ground-spec | Select/Type UX; Status Done; trackers; gate | **Done** |

---

## 2. Implementation phases

### Phase W0–W5 — **Done**

Product path complete. S1–S7 Met.

### Phase W6 — Select visibility + close-out — **Done**

**GOAL-W6:** Type/Select results reachable without clipping; Select Pilot response assert; S8 Met; INIT Status **Done**; Active INIT → none.

Executed: TASK-W6-01…09 (Select/Type `VerticalScroll` + CSS; Pilot; docs scrub; gate).

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W5 tip `fe6403f` | W6 — **satisfied** |
| DEP-2 | W6 Done | Initiative closed — **satisfied** |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W6-1 | Nested scroll breaks Pilot ids | Kept `#result-*` ids — **mitigated** |
| RISK-W6-2 | Stale Planned/Accepted pointers | Grep scrub in W6 PR — **mitigated** |

---

## 5. Out of scope (closed deferred)

- `user_manual` in knowledge no-tool set
- Live Cara HTTP / production LLM **required** for Done
- Multi-turn ask-merge
- Random / Batch layout redesign
- Soft ML classify heads / always-on LLM classify

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-008
status: closed
active_wave: null
waves:
  - id: W0
    status: done
  - id: W1
    status: done
  - id: W2
    status: done
  - id: W3
    status: done
  - id: W4
    status: done
  - id: W5
    status: done
    tip: fe6403f
  - id: W6
    status: done
    title: "[W6] Select visibility + close-out / S8"
    branch: feature/INIT-INTENTIFIER-008-w6-close
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1–P10 | **PASS** — W6 executed (UX + docs + gate) |

**Fresh-agent entry:** Initiative closed. Do not reopen W6 unless a regression is filed.
