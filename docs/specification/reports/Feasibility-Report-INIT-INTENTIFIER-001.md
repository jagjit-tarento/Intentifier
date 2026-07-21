# Feasibility report — INIT-INTENTIFIER-001 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-001 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) (wave **W2**) |
| Repo | `/home/vigil/Workspace/Intentifier` (`jagjit-tarento/Intentifier`) |
| Date | 2026-07-21 |
| Branch | `main` @ `033975c` |
| Review scope | **W2 only** — pluggable embedders + centroid precompute |
| Prior | W0–W1 **Done**; this file supersedes prior wave-scoped feasibility at same path |
| Canon | ADR-001, ADR-002 (centroid storage), [03-data-contracts](../product/03-data-contracts.md) §4/§6; plan Phase W2 (thin outline) |

## Summary

**W2 is buildable** on the W1 baseline (Settings, IntentBank, committed data, `.env` required). Expected gaps: no `embedders/`, `centroid.py`, `artifacts` IO, or `precompute_intent_embeddings.py`; no `numpy` / `torch` / `sentence-transformers` / HTTP client in Poetry yet. **0 Critical** product blockers if **`VERIFY_HF=0` skip** remains a valid W2 merge gate when live HF install/download fails. Main risk is **host fit**: Python **3.13** + **aarch64** (Pi) — torch/sentence-transformers wheels may be painful; treat as effort driver, not a Spec rewrite. Expand the thin W2 plan section before coding.

**Findings:** 8 total (0 Critical, 3 Should fix, 3 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 13 tests — smoke, intents, sentences, config | `tests/unit/`; no centroid/embedder tests |
| Live verify | `verify_data_load_counts` + `verify_all` (W1 only) | `tests/verify/`; no `verify_precompute_hf_fixture` |
| As-built | Embedders/precompute **Not started** | [implementation-status.md](../as-built/implementation-status.md) L11, L22 |
| Source | `config.py`, `data/*` only | `NO_PRECOMPUTE`; no `src/intentifier/embedders/` |
| Deps | pyyaml, python-dotenv; **no** ML stack | `pyproject.toml` / lock — no torch/st/numpy |
| Host | Python 3.13.5, aarch64, ~8 GiB RAM | `uname -m`, `free` |
| Fixtures | Empty `.gitkeep` | `tests/fixtures/` |
| Artifacts | Gitignored; none produced | `.gitignore` `artifacts/` |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| ADR-001 Embedder protocol | `embed_texts` → float32 ndarray | none | mocked encode | — | **gap** |
| ADR-001 HfEmbedder | sentence-transformers MiniLM default | none | mock | `verify_precompute_hf_fixture` | **gap** |
| ADR-001 OpenAICompatEmbedder | HTTP embeddings | none | mocked HTTP | optional / skip no key | **gap** |
| Contracts §6 Centroid | Mean of **examples only**; L2-normalize | none | fake embedder math | — | **gap** |
| Contracts §4 Artifacts | `intent_centroids.npz` + `meta.json` + `intents_hash` | none | save/load roundtrip | HF fixture precompute | **gap** |
| INIT W2 verify | `verify_precompute_hf_fixture` + `VERIFY_HF=0` skip | none | — | planned | **gap** |
| W1 prerequisite | Settings + IntentBank | `config.py`, `data/intents.py` | yes | yes | **exists** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None (skip path keeps wave mergeable without live HF) | INIT W2 skip: `VERIFY_HF=0` → exit 0 |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F11 / F10 | **Py3.13 + aarch64** may lack easy CPU torch / sentence-transformers wheels. W2 plan must pin an install strategy (version pins, `pip` extra index, or document “verify skip until wheel available”) before implement. | Host: Python 3.13.5, `aarch64`; as-built defers torch to W2 |
| SF2 | P / F6 | Implementation plan **Phase W2 is only an outline** (“unchanged outline”) after W1 rewrite — not executable TASK/FILE tables. Re-expand W2 in `/spec-implementation-plan` before coding. | [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-001.md) L113–115; DEP still says “W1 (next)” L142 |
| SF3 | F8 | Clarify W2 **Done** criteria: (A) units + `VERIFY_HF=0` skip sufficient to merge, or (B) live MiniLM precompute required on this Pi. Spec allows skip; eng should lock before PR. | INIT W2 verify focus + `VERIFY_HF=0`; ADR-001 download risk |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | `verify_all` REGISTERED list must gain `verify_precompute_hf_fixture` in W2 (exists-only policy already set). | `tests/verify/verify_all.py` REGISTERED = W1 only |
| V2 | F7 | Keep overlap clean: unit = fake embedder centroid + meta hash; verify = real HF on `tests/fixtures/intents_mini.yaml` (or skip). Do not assert full 45-intent HF encode in unit. | INIT unit/verify ownership; contracts §4 |
| V3 | F10 | OpenAI live verify in W2: unit-mock only vs optional live call when key present. Settings already require key for `openai_compat`. | ADR-001; W1 ConfigError for empty key |

### Gap (informational)

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2–F4 | No embedder/centroid/precompute modules — correct pre-W2. | F1 snapshot |
| G2 | F5 | As-built W2 Not started / `—` — **aligned**. | as-built L11, L22 |

## Impact surface (W2 implementation)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Deps | `pyproject.toml`: `numpy`, `sentence-transformers`, torch CPU (or documented alt), `httpx` | poetry install on Pi |
| Protocol | `src/intentifier/embedders/base.py` | protocol typing |
| HF / OpenAI | `embedders/hf.py`, `openai_compat.py` + factory | `test_embedders.py` (mocked) |
| Centroid | `centroid.py` | `test_centroid.py` (fake vectors) |
| Artifacts | `artifacts.py` save/load npz+meta; sha256 intents | unit roundtrip |
| Script | `scripts/precompute_intent_embeddings.py` | uses Settings + IntentBank |
| Fixture | `tests/fixtures/intents_mini.yaml` (2–3 intents) | HF verify input |
| Verify | `verify_precompute_hf_fixture.py`; update `verify_all` | `VERIFY_HF=0` skip |
| Docs | as-built W2 rows; tests README; README precompute | same PR |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Live HF verify may fail to install/download on this host | `VERIFY_HF=0` → exit 0; document in tests README (SF3) |
| A2 | Full corpus (~215 examples) slow on Pi CPU | Fixture mini bank for verify; full precompute is manual/script |
| A3 | L2-normalize centroids at write time | ADR-002; unit-test norms |
| A4 | `intents_hash` = sha256 of intents file bytes | Contracts §4; mismatch refused in W3 (W2 only writes) |
| A5 | No GHA | Local make + verify before push |

## Recommended spec / plan edits

- Re-expand **Phase W2** TASK/FILE/TEST tables in the implementation plan (SF2).
- Lock W2 merge gate: units green + verify skip-or-pass (SF3).
- Document torch/`sentence-transformers` pin for aarch64/py3.13 in README once chosen (SF1).
- Optional: note cosine engine stays W3 — W2 only stores L2-normalized centroids.

## PM questions

### Blocking

_None for starting W2 planning/implementation under skip-allowed gate._

### Defer

1. **W2 merge without live HF?** If MiniLM cannot install/run on this Pi, is **`VERIFY_HF=0` skip + green units** enough to merge W2? *(Assumption: **yes** — matches Spec skip.)*
2. **HF stack:** Prefer **`sentence-transformers`** (ADR-001) vs lighter `transformers`+manual mean pooling if ST fails on 3.13/aarch64? *(Assumption: try ST first; fall back only if install blocked — document in as-built.)*
3. **OpenAI in W2 verify:** Unit-mock only, or also optional live call when `EMBEDDER=openai_compat` + key? *(Assumption: **unit-mock only** in W2; live optional later.)*
4. **Precompute default path:** Script writes under `ARTIFACTS_DIR` from `.env` (`artifacts/`), using full `data/intents.yaml` for manual runs and **mini fixture** for verify? *(Assumption: **yes**.)*

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Post-W1 baseline recorded |
| F2 Spec → service map | FAIL (gap) | Embedders/centroid/precompute absent — G1; expected |
| F3 Spec → verify map | FAIL (gap) | `verify_precompute_hf_fixture` absent — expected; V1 |
| F4 Spec → unit map | FAIL (gap) | No centroid/embedder units — expected |
| F5 As-built drift | PASS | W2 Not started matches reality |
| F6 Docs drift | FAIL | SF2 thin W2 plan; DEP “W1 next” stale |
| F7 Overlap risk | PASS | V2 guidance — fake vs live HF split clear |
| F8 CI vs live boundary | FAIL | SF3 merge-vs-skip clarity; no GHA (locked) |
| F9 Cross-service touch | SKIPPED | N/A — CLI; OpenAI is external API not peer service contract |
| F10 Assumptions | FAIL | SF1 host/wheels; V3 openai verify scope |
| F11 Effort drivers | PASS | SF1 install complexity primary driver |
| F12 PM questions | PASS | Defer Q1–Q4; zero blocking |

**W2 start recommendation:** **Go** after a short `/spec-implementation-plan` W2 refresh (SF2), under defer assumptions Q1–Q4.
