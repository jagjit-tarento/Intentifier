# INIT-INTENTIFIER-009 — Optional spaCy extract backend

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-009` |
| **Status** | **Done** — remain opt-in (`EXTRACT_ENGINE=regex` default); W0–W4 on `feature/implementing-spaCy-basic` |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-008`](INIT-INTENTIFIER-008.md) (**Done** — type extract platform + assistant reliability) |
| **Board** | Single long-lived branch for trial; wave tips recorded in plan |

**Type:** Add an **opt-in spaCy** backend for type fillers (`place`, `clock_or_datetime`, `contact`) to raise extract completeness on messy utterances **without** changing centroid classify. Default remains **regex**. Promote default only after bake-off gates.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Keep Textual as the only user surface. **No** classify math change. **No** `md`/`lg`/`trf` spaCy models this INIT. Core CI (`make test`) must stay green **without** spaCy installed. Multi-turn ask-merge and live Cara remain out of scope.

---

## Problem

INIT-008 delivered type-based regex fillers. Place/time/contact slots still fail on ASR-ish or cue-light phrasing (lowercase places, missing `to`, mid-sentence entities). Per-intent strong rules cover only three intents. Expanding regex sprawl is costly; LLM extract remains only on `route=llm`.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Opt-in engine** | `EXTRACT_ENGINE=regex \| spacy` (default **regex**) |
| **Model** | `en_core_web_sm` only |
| **Fillers** | spaCy-first for place / clock / contact with **regex fallback** |
| **Strong rules** | `navigate_direct`, `distance`, `set_reminder` unchanged |
| **Bake-off** | Dual-run gold + `extract_ms`; report vs regex baseline |
| **Session** | Warm-load spaCy with RuntimeSession when engine is `spacy` |
| **Promote** | Default stays regex unless completeness↑ **and** latency/RAM gates pass |
| **Traceability** | Spec / ADR / as-built / tests aligned |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Classify | Unchanged (MiniLM + centroids) |
| Default engine | `regex` |
| spaCy model | `en_core_web_sm` |
| Dependency | Optional Poetry group / extra `spacy`; model via `python -m spacy download en_core_web_sm` |
| Fallback | If spaCy miss or unavailable → existing regex filler |
| Strong rules | Keep; spaCy does not replace W1 |
| ADR | [ADR-008](../adr/ADR-008-optional-spacy-extract.md) |

---

## Success criteria

| ID | Criterion | Wave |
|----|-----------|------|
| S1 | Spec + ADR Accepted; contracts mention `EXTRACT_ENGINE` | W0 |
| S2 | `EXTRACT_ENGINE=spacy` fills place/clock/contact via spaCy+fallback; regex default unchanged | W1 |
| S3 | Bake-off report on `args_gold` (completeness / exact match / extract_ms) — **Met**; see [Extract-Bakeoff-INIT-INTENTIFIER-009.md](../reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md) | W2 |
| S4 | RuntimeSession preload when spaCy; `.env.example` + as-built — **Met** | W3 |
| S5 | Promote-or-opt-in decision documented; INIT Done; `make check` + `make test` green — **Met** (remain opt-in; see [Extract-Bakeoff](../reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md)) | W4 |

**Promote-default gate (optional):** spaCy beats regex on place/clock-bearing gold completeness **and** p95 `extract_ms` / RSS within Spec budget on target hardware; no regress on strong-rule gold under both engines.

---

## Out of scope

- spaCy for classify or soft re-rank
- Larger spaCy models
- Replacing intent-specific extract rules
- Requiring spaCy for CI Done
- Multi-turn ask-merge; live Cara HTTP

---

## Waves

| Wave | Scope |
|------|-------|
| W0 | Spec + ADR + plan/feasibility |
| W1 | Config + SpacyNlp + filler wiring + gated units |
| W2 | Dual-engine bake-off harness — **Done** (S3 Met) |
| W3 | RuntimeSession preload + docs/contracts/as-built — **Done** (S4 Met) |
| W4 | Ground-spec + promote decision + close — **Done** (remain opt-in; S5 Met) |

**Branch:** `feature/implementing-spaCy-basic`
