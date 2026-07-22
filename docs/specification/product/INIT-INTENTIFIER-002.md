# INIT-INTENTIFIER-002 — Textual TUI replaces CLI

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-002` |
| **Status** | **Done** — TUI-only; Typer removed (W5) |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-001`](INIT-INTENTIFIER-001.md) W0–W5 (**Done** on product path) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** Replace the **Typer CLI** with a **full-screen Textual TUI** as the **only** user-facing entrypoint. Domain library APIs (`classify`, `run_batch`, loaders) remain for the TUI and tests — **no** Typer/Click command surface after this initiative closes.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Core classify / embedder / TSV **contracts** stay unchanged unless a wave explicitly amends them.

---

## Goals

| Goal | Outcome |
|------|---------|
| **TUI-only UX** | All user flows (type / select / random / batch) live in Textual screens |
| **Parity** | Same classify + `results/runs.tsv` (+ batch summary) as INIT-001 CLI did |
| **No CLI** | Remove Typer `type` / `select` / `random` / `batch` / Rich one-shot tables |
| **Verify** | Scripted Textual Pilot / headless replaces CliRunner CLI verifies |
| **Observability** | Status bar shows embedder, model, artifacts health |
| **Traceability** | Feature map + as-built rows for TUI waves |

---

## As-delivered baseline (do not re-implement domain)

| Item | Evidence |
|------|----------|
| Classify + mismatch guards | `src/intentifier/classify.py` (INIT-001 W3) |
| TSV + batch + gold | `logging_tsv.py`, `batch.py`, `data/gold.py` (W4–W5) |
| Typer CLI (to be removed) | `cli.py` — temporary until INIT-002 W5 |
| Verify inventory W1–W5 | CLI-based scripts — migrate or replace in INIT-002 |
| TUI was out of scope in v1 | [00-service-profile](00-service-profile.md) |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| User surface | **Textual TUI only** — no Typer/Click CLI at closure |
| Framework | **Textual** (Rich-compatible; Pilot/headless testable) |
| Entrypoint | `intentifier` / `python -m intentifier` → runs the TUI app |
| Domain logic | Reuse `classify`, `run_batch`, `append_run` — **no duplicate** scoring paths |
| Automation / verify | Textual **Pilot / headless** (and direct library calls in units) — **not** a CLI |
| Web UI | Still **out of scope** |
| Contracts §5 | Unchanged (`input_mode` values unchanged) |

Canon: [03-data-contracts](03-data-contracts.md). ADR: [ADR-003](../adr/ADR-003-textual-tui.md) (W0).

---

## Pipeline (unchanged domain)

```text
[before run]  intents.yaml → Embedder → centroids.npz + meta.json
[user picks]  probe via TUI screens (type | select | random | batch)
[classify]    classify() / run_batch()
[log]         results/runs.tsv (+ summary_* for batch)
[present]     TUI widgets only
```

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-002-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs + ADR; `make check && make test` | none (docs) | Profile + ADR: TUI-only; this INIT |
| **W1** | `verify_tui_app_boots` | App mount / screen registry | Textual scaffold; entrypoint → App |
| **W2** | `verify_tui_type_classify` | Screen + mocked classify | Type screen + TSV |
| **W3** | `verify_tui_select_random` | List / seed helpers | Select + Random screens |
| **W4** | `verify_tui_batch_summary` | Progress callbacks | Batch progress + summary |
| **W5** | `verify_all` (TUI + domain; **no** CliRunner) | Entrypoint smoke | Remove Typer CLI; migrate verifies; polish |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| App boot | Screen IDs | Headless / Pilot | none |
| Type / select / random / batch UI | Pilot + mocked domain | Live HF mini or SKIP | `VERIFY_HF=0` |
| Domain (cosine, gold math) | Existing INIT-001 units | Unchanged domain verifies | as today |
| Typer CLI | **Delete** with CLI | **Retire** `verify_cli_*` / CLI-driven batch | — |

**Overlap rule:** Do not re-assert cosine/mismatch math in TUI verify.

---

## Success criteria

| ID | Criterion |
|----|-----------|
| S1 | `intentifier` opens a usable Textual app |
| S2 | Type / select / random in TUI append schema-valid `runs.tsv` rows |
| S3 | Batch in TUI writes summary + shows overall accuracy when gold present |
| S4 | No Typer CLI commands remain; README/docs are TUI-only |
| S5 | `verify_all` green without CliRunner CLI scripts (Pilot/headless + domain) |
| S6 | As-built + feature map list INIT-002 Done; no web UI; contracts unchanged |

---

## Constraints

- No initiative blocks in `AGENTS.md`
- Artifacts / results / `.env` stay gitignored
- No GitHub Actions required (local Makefile gate)
- Prefer thin UI over domain: call existing APIs

---

## Out of scope

- Browser / web dashboard
- Keeping Typer CLI “for scripts”
- Mouse-only workflows (keyboard-first OK; mouse optional)
- New comparison metrics or embedders

---

## Dev read order

1. This INIT + [00-service-profile](00-service-profile.md)
2. [ADR-003](../adr/ADR-003-textual-tui.md) (after W0)
3. [Implementation plan](../reports/Implementation-Plan-INIT-INTENTIFIER-002.md)
4. As-built + `tests/README.md`
5. INIT-001 domain baseline (do not reopen centroid/embedder math)

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-21 | Draft INIT — TUI alongside CLI |
| 0.2 | 2026-07-22 | **TUI-only** — remove Typer CLI; Pilot verify |
| 0.3 | 2026-07-22 | **W0 Spec accepted** — ADR-003 Accepted; service profile TUI-only |
| 0.4 | 2026-07-22 | **Done** — W5 remove Typer; library batch verify; Home status |
