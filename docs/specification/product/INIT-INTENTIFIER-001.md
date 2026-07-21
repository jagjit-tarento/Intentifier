# INIT-INTENTIFIER-001 — Intent embedding benchmark

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-001` |
| **Status** | **Spec** — docs-only Spec PR; no `src/` yet |
| **delivery_model** | `waves` |
| **Meta PRD** | _None yet_ — this document is product SSOT for greenfield Intentifier; promote a thin meta PRD later with matching wave IDs |
| **Board** | Seed one issue per wave after Spec PR merge (`gh issue create` from plan §9) |

**Type:** Product CLI — modular pipeline to benchmark embedding models and comparison metrics for intent identification.

**Constraint:** **Do not** add initiative blocks to `AGENTS.md`. Spec PR must not include application `src/` (W0+ lands code).

---

## Goals

| Goal | Outcome |
|------|---------|
| **Structure** | Poetry project, `tests/unit/` + verify layout, Makefile `check`/`test`, SDD docs live |
| **Precompute** | Script builds per-intent **centroids** from example embeddings for the configured embedder/model |
| **Classify** | Probe string → embed → cosine distance to centroids → predicted intent + top-k |
| **Providers** | Pluggable `hf` (offline Hugging Face) and `openai_compat` (online); default HF MiniLM |
| **CLI UX** | Type / select-from-list / random-from-bank |
| **Benchmark logs** | Append-only TSV + Rich tables for model/run comparison |
| **Traceability** | Feature map in `tests/README.md` + as-built verification columns |

**As-built:** `## Testing harness` skeleton exists; fill verification rows per wave.

---

## As-delivered baseline (do not re-implement)

| Item | Evidence |
|------|----------|
| Empty greenfield workspace | Spec PR establishes docs + test dirs only |
| Example intent corpus (external) | `/home/vigil/Downloads/intent_definitions.txt` — migrate in W0 |
| Locked product decisions | Centroid-of-examples; cosine distance; Poetry; CLI; dual embedders |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Surface | Python CLI (Rich tables) |
| Intent prototype | Centroid of all **example** embeddings (description display-only) |
| Embedders | `hf` + `openai_compat` |
| Default | `EMBEDDER=hf`, `sentence-transformers/all-MiniLM-L6-v2` |
| Metric v1 | `cosine_distance` only (plugin seam for later) |
| Tooling | Poetry, Python 3.11+ |

Contracts: [03-data-contracts.md](03-data-contracts.md). ADRs: [ADR-001](../adr/ADR-001-pluggable-embedders.md), [ADR-002](../adr/ADR-002-centroid-cosine.md).

---

## Pipeline (normative)

```text
[before run]  intents.yaml → Embedder → centroids.npz + meta.json
[user picks]  probe string (type | select | random)
[classify]    Embedder(probe) → CosineDistanceEngine(centroids) → intent + scores
[log]         Rich table + results/runs.tsv
```

Classify **refuses** if artifact `meta.json` does not match current `EMBEDDER`, `EMBEDDING_MODEL`, and `intents_hash`.

---

## W0 scope (structure — no domain unit tests beyond smoke)

W0 is a single PR; required before W1.

| Deliverable | Detail |
|-------------|--------|
| Poetry | `pyproject.toml`, package `src/intentifier` shell, Python ≥3.11 |
| Makefile | `check`, `test` → pytest `tests/unit/` only |
| CI stub | Optional workflow: `make check && make test` |
| Data seed | Convert Downloads intent file → `data/intents.yaml`; seed `data/sentences.txt` from a subset of examples |
| `.gitignore` | `artifacts/`, `results/`, `.env`, model caches |
| Docs | Refresh as-built harness rows for W0; keep feature map |
| Smoke unit | Import package / version smoke only |

**W0 does not:** implement embedders, classify, or CLI behavior beyond package shell.

---

## Implementation waves

One board issue and one PR per wave, in order. Branch: `feature/INIT-INTENTIFIER-001-w<N>-<slug>` from `develop` (or `main` until gitflow exists).

**Wave PR gate (blocked until all pass):** feature-map rows for touched capabilities updated; `make check && make test` green; overlap audit passes; as-built verification columns updated; verify module headers updated where applicable.

| Wave | Verify focus | Unit focus | Target / canon |
|------|--------------|------------|----------------|
| **W0** | Docs + layout exist; `make check && make test` | Package smoke | This INIT W0 scope; [00-service-profile](00-service-profile.md) |
| **W1** | `verify_data_load_counts` | YAML/TXT parse + env validation | [03-data-contracts](03-data-contracts.md) |
| **W2** | `verify_precompute_hf_fixture` (`VERIFY_HF=0` skip) | Fake embedder centroid; meta hash | ADR-001; data contracts §4 |
| **W3** | `verify_classify_fixture_intent` | Cosine + argmin on known vectors | ADR-002 |
| **W4** | `verify_cli_classify_paths` | CLI arg parsing; TSV row writer | 00-service-profile; data contracts §5 |
| **W5** | `verify_batch_benchmark_tsv` | Summary aggregation / accuracy when gold | data contracts §2 gold + §5 |

### Unit vs verify ownership

| Area | Unit (mocked) | Verify (live/scripted) | Skip |
|------|---------------|------------------------|------|
| Data load | Schema errors, empty examples | Print intent/sentence counts | none |
| Config | Missing key / bad `EMBEDDER` | Load defaults from `.env.example` | none |
| HF embedder | Mocked `encode` | Precompute fixture MiniLM | `VERIFY_HF=0` → exit 0 skip |
| OpenAI-compat | Mocked HTTP client | Optional live call | no API key → skip |
| Centroid | Mean + normalize math | — | — |
| Cosine classify | Distance matrix → intent | Fixture string → expected intent | none |
| CLI | Mode dispatch | Scripted type/select/random | none |
| Batch | Accuracy math | Fixture bank → TSV + summary | none |

---

## Wave PR checklist

- [ ] Feature-map rows for touched capabilities complete
- [ ] `make check && make test` green
- [ ] As-built verification columns updated
- [ ] No full classify journey duplicated in both unit and verify
- [ ] Verify script headers / inventory updated in `tests/README.md`
- [ ] Ground report (after `/ground-spec`) on wave branch when harness skills available

---

## Dev read order

1. [`AGENTS.md`](../../../AGENTS.md)
2. This INIT + [00-service-profile](00-service-profile.md) + [03-data-contracts](03-data-contracts.md)
3. ADRs 001–002
4. [as-built](../as-built/implementation-status.md)
5. [tests/README.md](../../../tests/README.md)
6. Feasibility + Implementation plan under [`../reports/`](../reports/)

---

## Verify commands

| Gate | Command |
|------|---------|
| CI / local unit | `make check && make test` |
| Live verify | `poetry run python -m tests.verify.verify_all` |
| Closure | All W0–W5 Done; verify_all pass (HF skip allowed only when documented); success criteria below |

---

## Success criteria

| ID | Criterion |
|----|-----------|
| S1 | Precompute produces valid `intent_centroids.npz` + `meta.json` for default HF model |
| S2 | Classify returns an intent id for a typed probe when artifacts match env |
| S3 | CLI supports type, select, and random modes |
| S4 | Each classify appends a schema-valid row to `results/runs.tsv` |
| S5 | Switching `EMBEDDER`/`EMBEDDING_MODEL` requires re-precompute (mismatch refused) |
| S6 | Batch mode produces a summary table; accuracy when gold TSV present |
| S7 | Feature map + as-built list W0–W5 as unit-tested / live-verified per wave gates |

---

## Constraints

- No initiative blocks in `AGENTS.md`
- Spec PR: **no** product `src/` implementation (this Spec delivery)
- Artifacts and results stay gitignored
- v1 comparison method: `cosine_distance` only
- Do not embed `description` into centroids

---

## Appendix — corpus note

Source: `/home/vigil/Downloads/intent_definitions.txt` — Python dict `intent_definitions` with ~45 intents and ~215 examples. W0 migrates to [03-data-contracts](03-data-contracts.md) YAML.

---

## Changelog

| Version | Date | Notes |
|---------|------|-------|
| 0.1 | 2026-07-21 | Spec PR draft — INIT + waves W0–W5 |
