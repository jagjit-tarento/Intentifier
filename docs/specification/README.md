# Intentifier specification

Product and engineering documentation for this repo. **Specs are truth**; as-built is what is live.

| Layer | Path | Purpose |
|-------|------|---------|
| **Product** | [`product/`](product/) | What Intentifier does, contracts, INIT slices |
| **As-built** | [`as-built/`](as-built/) | What is implemented today (ground truth) |
| **ADR** | [`adr/`](adr/) | Architecture decisions |
| **Reports** | [`reports/`](reports/) | Feasibility, implementation plans, ground reports |

## Product files

| File | Purpose |
|------|---------|
| [`product/00-service-profile.md`](product/00-service-profile.md) | Purpose, boundaries, runtime |
| [`product/02-api-contract.md`](product/02-api-contract.md) | HTTP API — N/A (local TUI / library) |
| [`product/03-data-contracts.md`](product/03-data-contracts.md) | Intents, sentences, env, artifacts, results schemas |
| [`product/INIT-INTENTIFIER-012.md`](product/INIT-INTENTIFIER-012.md) | India production NLU (hybrid on-device + soft-fail cloud) — waves W0–W5 (**Done** — S1–S6 Met) |
| [`product/INIT-INTENTIFIER-011.md`](product/INIT-INTENTIFIER-011.md) | Indian vernacular readiness (Latin Hinglish) — waves W0–W5 (**Done**) |
| [`product/INIT-INTENTIFIER-010.md`](product/INIT-INTENTIFIER-010.md) | Full-bank extract reliability — waves W0–W6 (**Done** — remain `regex`) |
| [`product/INIT-INTENTIFIER-009.md`](product/INIT-INTENTIFIER-009.md) | Optional spaCy extract backend — waves W0–W4 (**Done** — remain opt-in) |
| [`product/INIT-INTENTIFIER-008.md`](product/INIT-INTENTIFIER-008.md) | Assistant reliability (latency-aware) — waves W0–W6 (**Done**) |
| [`product/INIT-INTENTIFIER-007.md`](product/INIT-INTENTIFIER-007.md) | Confidence-gated tool workflow — waves W0–W6 (**Done**) |
| [`product/INIT-INTENTIFIER-006.md`](product/INIT-INTENTIFIER-006.md) | Arg schemas + extract + missing-required — waves W0–W5 (**Done**) |
| [`product/INIT-INTENTIFIER-005.md`](product/INIT-INTENTIFIER-005.md) | TUI runtime session preload — waves W0–W5 (**Done**) |
| [`product/INIT-INTENTIFIER-004.md`](product/INIT-INTENTIFIER-004.md) | Embed / classify latency observability — waves W0–W5 (**Done**) |
| [`product/INIT-INTENTIFIER-003.md`](product/INIT-INTENTIFIER-003.md) | Capability → intent hierarchy — waves W0–W5 (**Done**) |
| [`product/INIT-INTENTIFIER-002.md`](product/INIT-INTENTIFIER-002.md) | Textual TUI replaces CLI — waves W0–W5 (**Done**) |
| [`product/INIT-INTENTIFIER-001.md`](product/INIT-INTENTIFIER-001.md) | Intent embedding benchmark — waves W0–W5 (**Done** product path) |
| [`product/drafts/intents-v2-capabilities.yaml`](product/drafts/intents-v2-capabilities.yaml) | Draft v2 corpus (promoted in INIT-003 W1) |
| [`product/drafts/arg_schemas_v1.yaml`](product/drafts/arg_schemas_v1.yaml) | Draft arg schemas slice (promoted in INIT-006 W1) |
| [`product/drafts/arg_schemas_v2.yaml`](product/drafts/arg_schemas_v2.yaml) | Draft full-bank arg schemas (promoted in INIT-007 W1) |
| [`product/drafts/args_gold_v1.tsv`](product/drafts/args_gold_v1.tsv) | Draft args gold (promoted in INIT-006 W2) |

## Initiatives

| Initiative | Status | Reports |
|------------|--------|---------|
| [`INIT-INTENTIFIER-012`](product/INIT-INTENTIFIER-012.md) | **Done** (W0–W5; S1–S6 Met) | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-012.md) · [Open-Place Baseline W1](reports/Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md) · [Open-Place Progress W3](reports/Open-Place-Progress-INIT-INTENTIFIER-012-W3.md) · [Embedder Bakeoff W4](reports/Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md) · [Dual-Open Acceptance W5](reports/Dual-Open-Acceptance-INIT-INTENTIFIER-012-W5.md) · ADR-011 |
| [`INIT-INTENTIFIER-011`](product/INIT-INTENTIFIER-011.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-011.md) · [Dual-Acceptance W5](reports/Dual-Acceptance-INIT-INTENTIFIER-011-W5.md) · ADR-010 |
| [`INIT-INTENTIFIER-010`](product/INIT-INTENTIFIER-010.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-010.md) · ADR-009 · remain `regex` |
| [`INIT-INTENTIFIER-009`](product/INIT-INTENTIFIER-009.md) | **Done** (remain opt-in) | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-009.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-009.md) · [Bake-off](reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md) · ADR-008 applied |
| [`INIT-INTENTIFIER-008`](product/INIT-INTENTIFIER-008.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-008.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-008.md) · ADR-007 Accepted |
| [`INIT-INTENTIFIER-007`](product/INIT-INTENTIFIER-007.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-007.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-007.md) · ADR-006 Accepted |
| [`INIT-INTENTIFIER-006`](product/INIT-INTENTIFIER-006.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-006.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-006.md) · ADR-005 Accepted |
| [`INIT-INTENTIFIER-005`](product/INIT-INTENTIFIER-005.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-005.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-005.md) |
| [`INIT-INTENTIFIER-004`](product/INIT-INTENTIFIER-004.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-004.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-004.md) |
| [`INIT-INTENTIFIER-003`](product/INIT-INTENTIFIER-003.md) | **Done** | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-003.md) · [Feasibility W0](reports/Feasibility-Report-INIT-INTENTIFIER-003.md) · ADR-004 Accepted |
| [`INIT-INTENTIFIER-001`](product/INIT-INTENTIFIER-001.md) | Product path Done (W0–W5) | [Feasibility](reports/Initiative-Feasibility-Report-INIT-INTENTIFIER-001.md) · [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-001.md) |
| [`INIT-INTENTIFIER-002`](product/INIT-INTENTIFIER-002.md) | **Done** (TUI-only; Typer removed) | [Plan](reports/Implementation-Plan-INIT-INTENTIFIER-002.md) · [Feasibility](reports/Feasibility-Report-INIT-INTENTIFIER-002.md) · ADR-003 Accepted |

## Related

| Location | Role |
|----------|------|
| [`AGENTS.md`](../../AGENTS.md) | Agent router — pins, verify commands |
| [`tests/README.md`](../../tests/README.md) | Feature map + verify inventory |
| [launchpad playbook](https://github.com/0xbeefdead/launchpad/blob/main/playbook/sdd-workflow.md) | SDD workflow SSOT |
