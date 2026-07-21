# 03 — Data contracts

Canonical schemas for Intentifier v1. Implementation (W0–W5) must match these contracts.

Seed corpus (examples only): `/home/vigil/Downloads/intent_definitions.txt` (~45 intents, ~215 examples) — convert to `data/intents.yaml` in **W0**.

---

## 1. Intents file — `data/intents.yaml`

Path override: `INTENTS_PATH` (default `data/intents.yaml`).

```yaml
version: 1
intents:
  music_play:
    description: "I want to play, suggest, or start a song on Spotify or YouTube Music."
    examples:
      - "Can you suggest some songs from Arijit Singh?"
      - "Play any song by Arijit Singh"
  distance:
    description: "I want to know how far a place is or how long it would take to reach a destination."
    examples:
      - "How far is Lal Bagh from here?"
```

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `version` | int | yes | Schema version; v1 = `1` |
| `intents` | map | yes | Keys = intent ids (`snake_case`) |
| `intents.<id>.description` | string | yes | Human-readable; **not** embedded into the centroid |
| `intents.<id>.examples` | string[] | yes | ≥1 non-empty string; used for centroid |

**Validation rules**

- Intent id: non-empty, unique, `[a-z][a-z0-9_]*`
- Each example trimmed; empty strings rejected
- Duplicate examples within an intent: warn, keep one (implementation choice documented in as-built)

**Legacy migration:** Python dict form `intent_definitions = { ... }` in `.txt` → this YAML (one-shot converter in W0).

---

## 2. Sentences bank — `data/sentences.txt`

Path override: `SENTENCES_PATH` (default `data/sentences.txt`).

- Encoding: UTF-8
- One probe string per line
- Blank lines and lines starting with `#` ignored
- Used by CLI **select** (list) and **random**

Optional gold labels for batch eval (W5): `data/sentences_gold.tsv`

```text
sentence<TAB>intent_id
How far is Mysore from here?	distance
```

If gold file absent, batch mode logs predictions only (no accuracy).

---

## 3. Environment — `.env` / `.env.example`

| Variable | Default | Description |
|----------|---------|-------------|
| `EMBEDDER` | `hf` | `hf` \| `openai_compat` |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Model id (HF hub id or online model name) |
| `COMPARISON_METHOD` | `cosine_distance` | v1: only `cosine_distance` accepted |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | Used when `EMBEDDER=openai_compat` |
| `OPENAI_API_KEY` | _(empty)_ | Required for `openai_compat` |
| `INTENTS_PATH` | `data/intents.yaml` | Intents file |
| `SENTENCES_PATH` | `data/sentences.txt` | Sentence bank |
| `ARTIFACTS_DIR` | `artifacts` | Precompute output dir |
| `RESULTS_DIR` | `results` | Run log dir |
| `VERIFY_HF` | `1` | `0` skips live HF verify |

See repo root [`.env.example`](../../../.env.example).

---

## 4. Precompute artifacts — `artifacts/`

Gitignored. Produced by `scripts/precompute_intent_embeddings.py` (W2).

### `artifacts/intent_centroids.npz`

NumPy archive:

| Key | Shape / dtype | Content |
|-----|---------------|---------|
| `intent_ids` | `(N,)` unicode/object | Intent id per row |
| `centroids` | `(N, D)` float32 | L2-normalized centroids (recommended) |
| `example_counts` | `(N,)` int32 | Examples averaged into each centroid |

### `artifacts/meta.json`

```json
{
  "schema_version": 1,
  "embedder": "hf",
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "embedding_dim": 384,
  "comparison_method_default": "cosine_distance",
  "intents_path": "data/intents.yaml",
  "intents_hash": "<sha256 of canonical intents file bytes>",
  "created_at": "2026-07-21T10:00:00+00:00",
  "intent_count": 45,
  "example_count": 215
}
```

**Cache invalidation:** classify **must refuse** if `.env` `EMBEDDER` / `EMBEDDING_MODEL` or current `intents_hash` ≠ `meta.json`. User must re-run precompute.

---

## 5. Results log — `results/runs.tsv`

Append-only TSV (header on first write). Columns:

| Column | Description |
|--------|-------------|
| `timestamp` | ISO-8601 UTC |
| `embedder` | `hf` / `openai_compat` |
| `embedding_model` | model id |
| `comparison_method` | e.g. `cosine_distance` |
| `input_mode` | `type` / `select` / `random` / `batch` |
| `input_text` | probe string (escape tabs/newlines) |
| `predicted_intent` | winning intent id |
| `distance` | cosine distance to winning centroid |
| `top3_intents` | `id:dist;id:dist;id:dist` |
| `gold_intent` | empty unless gold available |
| `correct` | `true`/`false`/empty |

Batch summary (W5): `results/summary_<run_id>.tsv` with per-intent counts and overall accuracy when gold present.

---

## 6. Centroid computation (normative)

For intent \(i\) with example embeddings \(e_{i1},\ldots,e_{in}\) from the configured embedder:

\[
\bar{e}_i = \frac{1}{n}\sum_{j=1}^{n} e_{ij}
\]

Optionally L2-normalize \(\bar{e}_i\) before storage (required if using cosine distance for numerical stability — see ADR-002).

**Description text is not embedded** into \(\bar{e}_i\).
