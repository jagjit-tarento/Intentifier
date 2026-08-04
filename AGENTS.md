# Agent guide (Intentifier)

## Constitution (how to code)

Shared rules: **`.cursor/rules/*.mdc`** when a harness rules submodule is pinned.

Agent skills (when harness-seeded): **`.agents/skills/`** — `/spec-draft`, `/initiative-feasibility`, `/spec-technical-review`, `/spec-implementation-plan`, `/pre-implement`, `/loop-spec`, `/ground-spec`, `/verify`.

**Do not** add initiative-specific blocks to this file. Product truth lives under `docs/specification/`.

---

## Process

Playbook SSOT: **launchpad** `playbook/` ([sdd-workflow](https://github.com/0xbeefdead/launchpad/blob/main/playbook/sdd-workflow.md), [delivery-workflow](https://github.com/0xbeefdead/launchpad/blob/main/playbook/delivery-workflow.md), [delivery-model](https://github.com/0xbeefdead/launchpad/blob/main/playbook/delivery-model.md)).

| Topic | Where |
|-------|--------|
| Spec layout | `docs/specification/` — product / as-built / adr |
| Active INIT | [INIT-012](docs/specification/product/INIT-INTENTIFIER-012.md) **Accepted** (W0–W2 Done; W3–W5 Planned) — prior: [INIT-011](docs/specification/product/INIT-INTENTIFIER-011.md) Done, [INIT-010](docs/specification/product/INIT-INTENTIFIER-010.md) Done, [INIT-009](docs/specification/product/INIT-INTENTIFIER-009.md) Done, [INIT-008](docs/specification/product/INIT-INTENTIFIER-008.md) Done, [INIT-007](docs/specification/product/INIT-INTENTIFIER-007.md) Done, [INIT-006](docs/specification/product/INIT-INTENTIFIER-006.md) Done, [INIT-005](docs/specification/product/INIT-INTENTIFIER-005.md) Done, [INIT-004](docs/specification/product/INIT-INTENTIFIER-004.md) Done, [INIT-003](docs/specification/product/INIT-INTENTIFIER-003.md) Done, [INIT-002](docs/specification/product/INIT-INTENTIFIER-002.md) Done, [INIT-001](docs/specification/product/INIT-INTENTIFIER-001.md) Done) |
| As-built | [`docs/specification/as-built/implementation-status.md`](docs/specification/as-built/implementation-status.md) |

**PRs:** Initiative id, Spec path, Verify command.

---

## Product (what to build)

Start here: [`docs/specification/README.md`](docs/specification/README.md)

| Layer | Entry point | Purpose |
|-------|-------------|---------|
| **Product specs** | [`docs/specification/product/`](docs/specification/product/) | What this tool does |
| **As-built** | [`docs/specification/as-built/implementation-status.md`](docs/specification/as-built/implementation-status.md) | Live vs deferred; verification matrix |
| **ADRs** | [`docs/specification/adr/`](docs/specification/adr/) | Architecture decisions |

---

## Run and verify

- Setup and run: [`README.md`](README.md) (added in W0)
- Feature map: [`tests/README.md`](tests/README.md)

```bash
make check
make test
# Live verify (after W1+): poetry run python -m tests.verify.verify_all
```

---

## Before changing behavior

1. Read this file and the relevant **product** spec (and **ADR** if architecture changes).
2. Read **as-built** — do not assume a feature exists without checking.
3. `/pre-implement` before coding — gate check + pre-flight.
4. `/loop-spec` during implementation — verify after each task.
5. `/ground-spec` when a wave is complete.
6. Update spec, tests, and as-built in the **same PR**.
