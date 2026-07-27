# Feasibility report — INIT-INTENTIFIER-007 (W0)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W0**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-007-w0-spec` (from INIT-006 W5 tip) |
| Review scope | **W0 only** — Spec Accepted package: INIT, ADR-006, contracts §7–§8, draft full-bank schemas, as-built Planned, Active INIT trackers, Implementation-Plan + this feasibility. **Not** product `src/` / W1+ |
| Canon | Plan locks 1A (Fake ToolPort/LlmPort) + 2A (full-bank schemas); waves W0–W6; S1–S7 |
| Prior | INIT-006 **Done** — three-intent extract + TSV + TUI; Cara/LLM/full-bank were OOS |

## Summary

**W0 is buildable as docs-only.** Baseline already has classify + `ArgsResult` + slice schemas. The new INIT extends to full-bank schemas, engineered confidence routing, and pluggable fake ports for tool/LLM — all design-locked without requiring live Cara or production LLM for Done. **0 Critical.** Main locks already confirmed by PM: ports=fakes (1A), schemas=all 63 intents (2A).

**Findings:** 6 total (0 Critical, 2 Should fix at W1+, 2 Verify, 2 Gap for later waves)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | ~171+ collected (post INIT-006) | `tests/unit/` |
| Arg extract | Live for 3 intents; non-slice skip | `intentifier.args`; `pipeline.args_result_for_prediction` |
| Schemas | `data/arg_schemas.yaml` slice only | 3 intents |
| Tool / LLM | None | ADR-005 execute OOS (superseded for gated path by ADR-006) |
| Prediction margins | `top_k` / `capability_top_k` available | `classify.Prediction` |
| Active INIT | Was none after INIT-006 close | Flip to 007 in this W0 |

## Traceability matrix (W0)

| Spec ref | Spec claim | Docs evidence | Code | Status |
|----------|------------|---------------|------|--------|
| W0 | INIT Accepted; ADR-006; contracts; drafts; Planned | INIT-007; ADR-006; §7–§8; `arg_schemas_v2.yaml` | none | **this wave** |
| S1–S7 | Planned W1–W6 | INIT success table | — | **aligned** (deferred) |
| 1A / 2A | Fake ports; full bank | Locked decisions | — | **locked** |
| OOS | Live Cara/LLM required; multi-turn ask-merge | INIT OOS | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix (W1+)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | W1 | Loader must enforce **exact set parity** between `intents.yaml` leaves and `arg_schemas.yaml` keys | contracts §7; draft has 63 stubs |
| SF2 | W2 | Remove non-slice skip; add `rule_strength` on `ArgsResult`; expand gold beyond slice | INIT W2; pipeline today skips |

### Verify (later)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | W3–W5 | Route / port units use FakeEmbedder + FakeToolPort + FakeLlmPort only | INIT unit/verify table |
| V2 | W6 | S7 gate: `VERIFY_HF=0` acceptable (prior closes) unless PM requires live HF | INIT-006 W5 pattern |

### Gap (acknowledged)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | W2 | Full-bank **rules** quality varies — weak intents rely on low-conf → LLM; not all 63 need strong regex in W2 | INIT locked decisions |
| G2 | W4 | `cara_action` strings in draft are Intentifier maps — may need Cara rename table when real adapter lands | draft header note |

## Impact surface (W0)

| Area | Files | Test touch |
|------|-------|------------|
| INIT / ADR | `INIT-INTENTIFIER-007.md`, `ADR-006-…`, ADR-005 status note | none |
| Contracts / profile | `03-data-contracts.md`, `00-service-profile.md` | none |
| Drafts | `drafts/arg_schemas_v2.yaml` (63 intents) | none |
| Trackers | `AGENTS.md`, spec README, as-built, `tests/README.md` | none |
| Reports | Feasibility + Implementation-Plan | none |
| Product `src/` | **None** | gate optional |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Threshold τ untuned → over/under LLM use | Lock defaults in contracts; gold route fixtures in W3 |
| A2 | Wrong intent + complete args still auto-tools | Margin floors in hard gate |
| A3 | 63 schema stubs ≠ 63 good extractors | W2: strong caps + zero-arg + weak→LLM |
| A4 | Unmerged prior INIT-006 branches vs `main` | Process; W0 docs branch independent |

## Recommended next wave

Cut `feature/INIT-INTENTIFIER-007-w1-full-schemas` from W0 tip after merge/accept: promote `arg_schemas_v2.yaml` → `data/arg_schemas.yaml`; parity unit tests (S1).

## Verdict

**Proceed — W0 Accepted package is feasible and complete as docs-only.** Product implementation starts at W1 under locked 1A/2A.
