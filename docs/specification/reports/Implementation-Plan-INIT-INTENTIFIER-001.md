---
goal: INIT-INTENTIFIER-001 — implementation plan (W1 executable slice)
initiative: INIT-INTENTIFIER-001
status: Planned
date_created: 2026-07-21
updated: 2026-07-21
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-001.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-001.md
---

# Implementation plan — INIT-INTENTIFIER-001

**Base branch:** `main`.  
**PR rule:** one wave = one branch = one PR. Update as-built + `tests/README.md` in the **same PR** as code.

**Active slice:** **W1** (W0 delivered on `main` @ `4fa4661`).

## Locked decisions

| Topic | Decision |
|-------|----------|
| GitHub Actions | **Not required** — local `make check && make test` |
| `make check` | **Ruff** |
| **`.env` file** | **Required** — `Settings.load()` fails if project `.env` is missing (not env-vars-only) |
| Duplicate examples | **Dedupe + warn** (keep first; log warning); do not hard-fail |
| `verify_all` | Run **only scripts that exist** / are registered; no fail on future waves |
| `OPENAI_API_KEY` | **Not required** when `EMBEDDER=hf`; **required** when `EMBEDDER=openai_compat` |
| W1 deps | Add `pyyaml`, `python-dotenv` (no torch / sentence-transformers) |
| Default embedder | `hf` + MiniLM (W2+ runtime) |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Status |
|----|---------------|---------|--------|
| REQ-W0 | INIT § W0 | Poetry shell, Makefile, data seed, smoke | **Done** |
| REQ-W1 | INIT W1; contracts §1–3 | IntentBank, SentenceBank, Settings (`.env` required) | **Active** |
| REQ-W2 | INIT W2; ADR-001 | Embedders + precompute | Planned |
| REQ-W3 | INIT W3; ADR-002 | Cosine classify | Planned |
| REQ-W4 | INIT W4 | CLI + TSV | Planned |
| REQ-W5 | INIT W5 | Batch benchmark | Planned |

---

## 2. Implementation phases

### Phase W0 — Scaffold — **DONE**

Delivered: Poetry package, Makefile, `data/intents.yaml` (45), `data/sentences.txt` (40), smoke unit, no GHA. Verify: `make check && make test`.

---

### Phase W1 — Data + config — **EXECUTE NEXT**

**GOAL-W1:** Validated intent/sentence loaders + Settings that **require** a `.env` file; first live verify script + `verify_all` stub.

**Branch:** `feature/INIT-INTENTIFIER-001-w1-data-config`

| Task | Description | Done when |
|------|-------------|-----------|
| TASK-W1-01 | Add Poetry deps `pyyaml`, `python-dotenv`; `poetry lock && poetry install` | Imports succeed; lockfile updated |
| TASK-W1-02 | `IntentBank` load/validate per [03-data-contracts](../product/03-data-contracts.md) §1: `version==1`, intent id `[a-z][a-z0-9_]*`, non-empty description, ≥1 example; **dedupe duplicate examples + warn** | Bad fixtures raise; duplicates trimmed with warning |
| TASK-W1-03 | `SentenceBank` load §2: UTF-8; skip blank and `#` lines | Returns list of probe strings |
| TASK-W1-04 | `Settings` via `python-dotenv`: **require** `.env` path (default repo-root `.env`); load keys from contracts §3; reject unknown/`bad` `EMBEDDER` (`hf`\|`openai_compat`) and `COMPARISON_METHOD` (only `cosine_distance`); if `embedder==hf` do **not** require `OPENAI_API_KEY`; if `openai_compat` require non-empty key | Missing `.env` → clear error; hf settings OK with empty key |
| TASK-W1-05 | Unit tests: intents / sentences / config (tmp `.env` + tmp YAML/TXT) | `make test` covers happy + error paths |
| TASK-W1-06 | `tests/verify/verify_data_load_counts.py`: require `.env` (document `cp .env.example .env`); load banks via Settings paths; print intent count + sentence count; exit 0 | Exit 0 on committed data |
| TASK-W1-07 | `tests/verify/verify_all.py`: register existing verify modules only; run each; summary pass/fail | Runs W1 script only until later waves land |
| TASK-W1-08 | As-built W1 Done + verification matrix; `tests/README.md` feature map + verify prereq `.env`; README note `cp .env.example .env` | Docs match behavior |
| TASK-W1-09 | Record duplicate-example policy in as-built | One line under W1 / Deferred |

**Explicitly out of W1:** embedders, precompute, classify, CLI, torch, gold TSV.

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `pyproject.toml` / `poetry.lock` | edit — add pyyaml, python-dotenv |
| FILE-W1-02 | `src/intentifier/config.py` | create — Settings + `.env` required |
| FILE-W1-03 | `src/intentifier/data/__init__.py` | create |
| FILE-W1-04 | `src/intentifier/data/intents.py` | create — IntentBank |
| FILE-W1-05 | `src/intentifier/data/sentences.py` | create — SentenceBank |
| FILE-W1-06 | `tests/unit/test_intents.py` | create |
| FILE-W1-07 | `tests/unit/test_sentences.py` | create |
| FILE-W1-08 | `tests/unit/test_config.py` | create |
| FILE-W1-09 | `tests/verify/verify_data_load_counts.py` | create |
| FILE-W1-10 | `tests/verify/verify_all.py` | create |
| FILE-W1-11 | `docs/specification/as-built/implementation-status.md` | edit |
| FILE-W1-12 | `tests/README.md` | edit |
| FILE-W1-13 | `README.md` | edit — require `.env` |

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U | unit | `make check && make test` | Schema edges; missing `.env`; bad EMBEDDER; hf without API key OK; openai_compat without key fails; duplicate example dedupe |
| TEST-W1-V | verify | `cp -n .env.example .env` then `poetry run python -m tests.verify.verify_data_load_counts` | Prints counts from committed data; exit 0 |
| TEST-W1-ALL | verify | `poetry run python -m tests.verify.verify_all` | Runs registered scripts (W1 only for now) |

#### Settings validation matrix (normative for W1)

| Condition | Expected |
|-----------|----------|
| No `.env` file | Error (fail load) |
| `EMBEDDER=hf`, empty `OPENAI_API_KEY` | OK |
| `EMBEDDER=openai_compat`, empty `OPENAI_API_KEY` | Error |
| `EMBEDDER=foo` or `COMPARISON_METHOD=euclidean` | Error |
| Paths from `.env` point at missing files | Error at bank load (verify/unit as applicable) |

---

### Phase W2 — Embedders + precompute (unchanged outline)

See prior plan tasks TASK-W2-01…07. **Note:** `OpenAICompatEmbedder` construction must enforce API key (Settings already requires it when `openai_compat`). HF path never needs the key.

### Phase W3 — Cosine classify (unchanged outline)

TASK-W3-01…05 as previously planned.

### Phase W4 — CLI + TSV (unchanged outline)

TASK-W4-01…05 as previously planned. CLI startup uses required `.env`.

### Phase W5 — Batch benchmark (unchanged outline)

TASK-W5-01…05 as previously planned.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0 **Done** | — |
| DEP-02 | W1 loaders + Settings | W2 |
| DEP-03 | W2 artifacts + embedders | W3 |
| DEP-04 | W3 classify | W4 / W5 |
| DEP-05 | Developer has run `cp .env.example .env` | W1 verify / local runs |

```text
W0 (done) → W1 (next) → W2 → W3 → W4 → W5
```

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Forgetting `.env` breaks verify | Document in README + tests/README; verify fails with clear message |
| RISK-02 | Unit tests need writable tmp `.env` | Use `tmp_path` / monkeypatch cwd or explicit path arg on `Settings.load(path)` |
| RISK-03 | No GHA | Local `make check && make test` + verify before push |
| RISK-04 | Warn-only duplicates easy to miss | Unit asserts dedupe count; as-built notes policy |

---

## 5. Out of scope (W1)

- GitHub Actions
- Embedders / precompute / classify / CLI
- Requiring `OPENAI_API_KEY` for `hf`
- Loading Settings without a `.env` file
- Gold TSV / batch accuracy (W5)

---

## 6. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-001
delivery_model: waves
codebase: Intentifier
spec: docs/specification/product/INIT-INTENTIFIER-001.md
work:
  - id: W0
    status: done
    verify: "make check && make test"
  - id: W1
    title: "[W1] Intents/sentences loaders and required .env config"
    branch: feature/INIT-INTENTIFIER-001-w1-data-config
    verify: "make check && make test && poetry run python -m tests.verify.verify_data_load_counts"
  - id: W2
    title: "[W2] Pluggable embedders and centroid precompute"
    branch: feature/INIT-INTENTIFIER-001-w2-embed-precompute
    verify: "make check && make test && poetry run python -m tests.verify.verify_precompute_hf_fixture"
  - id: W3
    title: "[W3] Cosine-distance classify pipeline"
    branch: feature/INIT-INTENTIFIER-001-w3-classify
    verify: "make check && make test && poetry run python -m tests.verify.verify_classify_fixture_intent"
  - id: W4
    title: "[W4] CLI type/select/random and TSV logging"
    branch: feature/INIT-INTENTIFIER-001-w4-cli-logging
    verify: "make check && make test && poetry run python -m tests.verify.verify_cli_classify_paths"
  - id: W5
    title: "[W5] Batch benchmark and run comparison summary"
    branch: feature/INIT-INTENTIFIER-001-w5-batch-benchmark
    verify: "make check && make test && poetry run python -m tests.verify.verify_batch_benchmark_tsv"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave has ≥1 REQ | PASS |
| P2 Every REQ has ≥1 TASK | PASS (W1 detailed; W2–W5 retained by reference) |
| P3 Every TASK has FILE paths | PASS for W1 |
| P4 Every TASK has done when | PASS |
| P5 Test commands named | PASS |
| P6 No scope beyond INIT | PASS |
| P7 Feasibility addressed | PASS — `.env` required; dedupe+warn; verify_all exists-only; API key only for openai_compat |
| P8 Wave order documented | PASS |
| P9 As-built/README in same PR | PASS (TASK-W1-08/09) |
| P10 Self-contained for W1 | PASS |

**Next action:** `/pre-implement` W1 → implement TASK-W1-01…09 on `feature/INIT-INTENTIFIER-001-w1-data-config`.
