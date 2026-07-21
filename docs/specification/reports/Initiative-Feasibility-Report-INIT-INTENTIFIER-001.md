# Initiative Feasibility Report — INIT-INTENTIFIER-001

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-001` |
| **Date** | 2026-07-21 |
| **Verdict** | **Buildable** — proceed with Spec PR merge after plan review |
| **Spec** | [INIT-INTENTIFIER-001.md](../product/INIT-INTENTIFIER-001.md) |
| **Host note** | Target workstation includes Raspberry Pi (aarch64) — default model chosen for CPU |

---

## 1. Summary

Intentifier is a Poetry Python CLI that (1) precomputes per-intent **centroids** from example embeddings, (2) embeds a user-selected probe, (3) picks the intent by **cosine distance**, and (4) logs runs in TSV for model comparison. Dual embedders (`hf` offline, `openai_compat` online) are feasible with a thin protocol. No blocking unknowns for W0–W5 if HF verify remains skippable and artifacts stay local.

---

## 2. Four-lane triage

| Lane | Finding | Blocks merge? |
|------|---------|---------------|
| **Product** | Centroid-of-examples + cosine distance + CLI modes locked | No |
| **Engineering** | ADRs 001–002 accepted; data contracts defined | No |
| **Domain** | Intent bank from Downloads file (~45 / ~215) | No — W0 migration |
| **Impact** | Local tool; no multi-service contracts | No |

---

## 3. Technical feasibility

### 3.1 Hugging Face offline (`hf`)

| Topic | Assessment |
|-------|------------|
| Default model | `sentence-transformers/all-MiniLM-L6-v2` (~80MB), 384-d |
| RPi / CPU | Suitable; first run downloads + caches under HF home |
| Dependencies | `sentence-transformers`, `torch` (CPU wheel) — Poetry pins in W0/W2 |
| Risk | Slow cold start; disk; optional `VERIFY_HF=0` for environments without model cache |
| Mitigation | Document cache; fixture intents for verify; unit tests never call HF |

### 3.2 Online OpenAI-compatible (`openai_compat`)

| Topic | Assessment |
|-------|------------|
| API | Standard `/v1/embeddings` body `{model, input}` |
| Risk | Cost, latency, key leakage via `.env` |
| Mitigation | `.env` gitignored; verify skips without `OPENAI_API_KEY`; httpx/openai client mockable |

### 3.3 Centroid + cosine

| Topic | Assessment |
|-------|------------|
| Math | Trivial NumPy; fully unit-testable with fake embedder |
| Dim mismatch | Impossible if single embedder per artifact; meta enforces model id |
| Empty examples | Schema rejects at load (W1) |

### 3.4 Artifact schema

Defined in [03-data-contracts.md](../product/03-data-contracts.md) §4 (`npz` + `meta.json` + `intents_hash`). Feasible with `numpy.savez` / `json`. Classify mismatch → hard error (clear UX).

### 3.5 Data migration

Source file is a Python assignment `intent_definitions = { ... }` (not JSON). Options:

1. `ast.literal_eval` on the RHS after strip (preferred — no `exec`)
2. Manual one-shot YAML commit in W0

**Feasible.** W0 owns conversion script or checked-in YAML.

### 3.6 CLI + logging

Rich tables + TSV append are standard. Select/random need a non-empty `sentences.txt` (seed from examples in W0).

---

## 4. Risks and mitigations

| ID | Risk | Severity | Mitigation |
|----|------|----------|------------|
| R1 | Torch/sentence-transformers install heavy on Pi | Med | Pin CPU torch; document; default MiniLM |
| R2 | Centroid blurs multi-sense intents | Low | Accept for v1; nearest-example later |
| R3 | Online/offline quality not comparable if dims differ | N/A | Separate runs; never mix artifacts |
| R4 | No meta PRD / board yet | Low | INIT is SSOT; board seed after Spec merge |
| R5 | Gold labels missing for accuracy | Low | Optional `sentences_gold.tsv`; predictions-only OK |

---

## 5. Wave feasibility

| Wave | Feasible? | Notes |
|------|-----------|-------|
| W0 | Yes | Scaffold only |
| W1 | Yes | Pure IO/config |
| W2 | Yes | Fake embedder units; HF verify skippable |
| W3 | Yes | Pure NumPy classify |
| W4 | Yes | Typer/Click + Rich |
| W5 | Yes | Batch loop over bank |

---

## 6. Open questions (non-blocking)

| ID | Question | Default until answered |
|----|----------|------------------------|
| Q1 | Exact CLI framework? | Typer |
| Q2 | L2-normalize centroids always? | Yes (ADR-002) |
| Q3 | Git remote / org for board? | Local issues or defer |

---

## 7. Recommendation

**Approve Spec PR** and proceed to `/spec-implementation-plan` §9 → merge → board seed → W0.

No NEW-ADR beyond 001–002 required for v1. Re-run this report if product changes prototype (e.g. nearest-example) or adds metrics before W3.
