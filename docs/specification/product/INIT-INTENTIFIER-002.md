# INIT-INTENTIFIER-002 — Terminal UI (TUI) surface

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-002` |
| **Status** | **Planned** — wave plan drafted; no code until W0 Spec/ADR lands |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-001`](INIT-INTENTIFIER-001.md) W0–W5 (**Done** on product path) |
| **Board** | One issue per wave after Spec acceptance |

**Type:** Evolve Intentifier from a **command-oriented Typer CLI** to a **full-screen Textual TUI** for interactive classify/batch, while **keeping the Typer CLI** for scripts and live verify.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Core classify / embedder / TSV contracts stay unchanged unless a wave explicitly amends them.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Interactive UX** | Keyboard-driven TUI for type / select / random / batch |
| **Parity** | Same classify + `results/runs.tsv` (+ batch summary) as CLI |
| **Automation** | Existing Typer commands remain for non-TTY / verify / CI-like runs |
| **Observability** | Status bar shows embedder, model, artifacts health |
| **Traceability** | Feature map + as-built rows for TUI waves |

---

## As-delivered baseline (do not re-implement)

| Item | Evidence |
|------|----------|
| Classify + mismatch guards | `src/intentifier/classify.py` (INIT-001 W3) |
| Typer CLI + Rich tables + TSV | `cli.py`, `logging_tsv.py` (W4) |
| Batch + gold + summary | `batch.py`, `data/gold.py` (W5) |
| Verify inventory W1–W5 | `tests/verify/verify_*.py` |
| TUI was out of scope in v1 | [00-service-profile](00-service-profile.md) |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| TUI framework | **Textual** (Rich-compatible; headless/Pilot testable) |
| CLI retention | **Keep** Typer `type` / `select` / `random` / `batch` for automation |
| TUI entry (interim) | `intentifier tui` |
| TUI entry (final) | W5 may make bare `intentifier` open TUI when stdin is a TTY; CLI subcommands always work |
| Domain logic | Reuse `classify`, `run_batch`, `append_run` — **no duplicate** scoring paths |
| Web UI | Still **out of scope** |
| Contracts §5 | Unchanged (same TSV columns / `input_mode` values) |

Canon: [03-data-contracts](03-data-contracts.md). New ADR: `ADR-003-textual-tui.md` (W0).

---

## Pipeline (unchanged domain)

```text
[before run]  intents.yaml → Embedder → centroids.npz + meta.json
[user picks]  probe (TUI screens OR CLI flags)
[classify]    classify() / run_batch()
[log]         results/runs.tsv (+ summary_* for batch)
[present]     TUI widgets  |  CLI Rich tables
```

---

## Implementation waves

One PR per wave. Branch: `feature/INIT-INTENTIFIER-002-w<N>-<slug>`.

| Wave | Verify focus | Unit focus | Target |
|------|--------------|------------|--------|
| **W0** | Docs + ADR exist; `make check && make test` green | none (docs) | Service profile; ADR-003; this INIT |
| **W1** | `verify_tui_app_boots` (headless) | App mount / screen registry | Textual scaffold + `tui` command |
| **W2** | `verify_tui_type_classify` (Pilot or SKIP) | Screen actions with mocked classify | Type input + result + TSV |
| **W3** | `verify_tui_select_random` | List selection / seed random helpers | Select + Random screens |
| **W4** | `verify_tui_batch_summary` | Progress callbacks; no HF in unit | Batch progress + summary view |
| **W5** | `verify_tui_default_entry` + full `verify_all` | TTY detection helper | Default entry, polish, docs, as-built closure |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify | Skip |
|------|---------------|--------|------|
| App boot | Screen IDs registered | Headless `App.run` / Pilot | none |
| Type screen | Submit → mocked `classify` → widgets | Live HF mini probe or SKIP | `VERIFY_HF=0` |
| Select/random | Index/seed → text resolution | Scripted Pilot keys | `VERIFY_HF=0` if classify live |
| Batch UI | Progress events + summary bind | Mini bank + gold | `VERIFY_HF=0` |
| CLI regression | Existing CLI units | Existing `verify_cli_*` / `verify_batch_*` | unchanged |

**Overlap rule:** Do not re-assert cosine/mismatch math in TUI verify (already INIT-001).

---

## Success criteria

| ID | Criterion |
|----|-----------|
| S1 | `intentifier tui` opens a usable Textual app |
| S2 | Type / select / random in TUI append schema-valid `runs.tsv` rows |
| S3 | Batch in TUI writes summary + shows overall accuracy when gold present |
| S4 | Typer CLI paths still pass INIT-001 verifies |
| S5 | As-built + feature map list INIT-002 waves Done |
| S6 | No web UI; domain contracts unchanged |

---

## Constraints

- No initiative blocks in `AGENTS.md`
- Artifacts / results / `.env` stay gitignored
- No GitHub Actions required (local Makefile gate)
- Prefer thin UI over domain: call existing APIs

---

## Out of scope

- Browser / web dashboard
- Mouse-only workflows (keyboard-first OK; mouse optional)
- New comparison metrics or embedders
- Removing Typer CLI in this initiative (may soft-deprecate interactive-only docs)

---

## Dev read order

1. This INIT + [00-service-profile](00-service-profile.md)
2. [ADR-003](../adr/ADR-003-textual-tui.md) (after W0)
3. [Implementation plan](../reports/Implementation-Plan-INIT-INTENTIFIER-002.md)
4. As-built + `tests/README.md`
5. INIT-001 as baseline (do not reopen W0–W5 domain work)

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-21 | Draft INIT + wave plan for CLI → TUI |
