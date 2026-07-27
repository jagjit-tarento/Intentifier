# 03 — Data contracts

Canonical schemas for Intentifier. **Runtime (INIT-INTENTIFIER-003 W1+):** schema **version 2** only (`capabilities → intents`). Flat v1 banks are **rejected**. **Classify (W3+):** hard hierarchy — capability then intent. **Logging (W4+):** `runs.tsv` and Type/Select/Random TUI expose capability + intent. **Latency (INIT-INTENTIFIER-004):** `embed_ms` / `classify_ms` / `total_ms` on `Prediction` (**live** W1+) and `runs.tsv` (**live** W2+; contracts §5c). **Arg extract (INIT-INTENTIFIER-006):** per-intent arg schemas + `ArgsResult` (**live** W1–W2; contracts §7); `runs.tsv` `args_json` / `missing_required` (**live** W3+; §5d); TUI Type/Select/Random args + missing (**live** W4+).

Draft references: [`drafts/intents-v2-capabilities.yaml`](drafts/intents-v2-capabilities.yaml) (promoted in INIT-003 W1); [`drafts/arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml) + [`drafts/args_gold_v1.tsv`](drafts/args_gold_v1.tsv) (promoted in INIT-006 W1–W2).

---

## 1. Intents file — `data/intents.yaml`

Path override: `INTENTS_PATH` (default `data/intents.yaml`).

### 1a. Schema version 2 (INIT-003 target)

```yaml
version: 2
capabilities:
  navigation:
    description: "I want geographic navigation, travel time, traffic, or public-transit routing."
    intents:
      navigate_direct:
        description: "I want turn-by-turn navigation to a destination."
        examples:
          - "Navigate me to Marina Beach"
          - "Take me to the airport"
  vehicle_settings:
    description: "I want to open or refine in-vehicle settings screens (HMI)."
    intents:
      open_drive_settings:
        description: "I want the drive / ADAS settings page."
        examples:
          - "Take me to the page where I can refine drive settings"
```

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `version` | int | yes | **`2`** for hierarchical bank |
| `capabilities` | map | yes | Keys = capability ids (`snake_case`) |
| `capabilities.<id>.description` | string | yes | Human-readable; **not** embedded |
| `capabilities.<id>.intents` | map | yes | Non-empty; keys = intent ids |
| `…intents.<id>.description` | string | yes | Human-readable; **not** embedded |
| `…intents.<id>.examples` | string[] | yes | ≥1; used for intent **and** rolled into capability centroid |

**Validation rules (v2)**

- Capability id and intent id: `[a-z][a-z0-9_]*`
- Intent ids **globally unique** across all capabilities
- Each capability has ≥1 intent; each intent ≥1 non-empty example
- Duplicate examples within an intent: warn, keep one
- Loader **rejects** `version: 1` (hard cutover as of INIT-003 W1)

### 1b. Schema version 1 (current runtime — superseded by INIT-003)

```yaml
version: 1
intents:
  music_play:
    description: "I want to play, suggest, or start a song on Spotify or YouTube Music."
    examples:
      - "Can you suggest some songs from Arijit Singh?"
      - "Play any song by Arijit Singh"
```

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `version` | int | yes | `1` |
| `intents` | map | yes | Keys = intent ids |
| `intents.<id>.description` | string | yes | Not embedded |
| `intents.<id>.examples` | string[] | yes | Centroid inputs |

---


## 2. Sentences bank — `data/sentences.txt`

Path override: `SENTENCES_PATH` (default `data/sentences.txt`).

- Encoding: UTF-8
- One probe string per line
- Blank lines and lines starting with `#` ignored
- Used by TUI **select** (list) and **random**

Optional gold labels for batch eval: `data/sentences_gold.tsv`

```text
sentence<TAB>intent_id
How far is Mysore from here?	distance
```

If gold file absent, batch mode logs predictions only (no accuracy). Under INIT-003, gold remains **intent_id**; `predicted_capability` correctness is derived via the bank’s intent→capability map when needed.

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
| `TUI_PRELOAD` | `1` | `0` skips Home RuntimeSession warm load at TUI startup |

See repo root [`.env.example`](../../../.env.example).

---

## 4. Precompute artifacts — `artifacts/`

Gitignored. Produced by `scripts/precompute_intent_embeddings.py`.

### 4a. Historical (flat, schema_version 1 — superseded)

Pre-INIT-003-W2 artifacts used intent-only keys and `schema_version: 1`. **Runtime now requires schema 2** (refuse in `load_artifacts` / classify). Re-run precompute after upgrade.

#### Former `artifacts/intent_centroids.npz` (v1)

| Key | Shape / dtype | Content |
|-----|---------------|---------|
| `intent_ids` | `(N,)` unicode/object | Intent id per row |
| `centroids` | `(N, D)` float32 | L2-normalized intent centroids |
| `example_counts` | `(N,)` int32 | Examples averaged into each centroid |

#### Former `artifacts/meta.json` (v1)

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

### 4b. Live (hierarchical bank + dual centroids, schema_version 2)

Single file `artifacts/intent_centroids.npz` with both levels:

| Key | Content |
|-----|---------|
| `capability_ids` | `(C,)` | Capability id per row (YAML order) |
| `capability_centroids` | `(C, D)` float32 | L2-normalized capability centroids |
| `capability_example_counts` | `(C,)` int32 | Examples rolled into each capability |
| `intent_ids` | `(N,)` | Intent id per row |
| `centroids` | `(N, D)` | Intent centroids (stage-2 ranks a capability subset of these rows) |
| `intent_centroids` | `(N, D)` | Alias of `centroids` |
| `example_counts` | `(N,)` | Per-intent example counts |
| `intent_capability_ids` | `(N,)` | Capability id for each intent row |

`meta.json` includes: `schema_version: 2`, `capability_count`, `intent_count`, `example_count`, plus embedder / hash fields.

Capability centroid = **weighted mean** of child intent centroids by `example_counts`, then L2-normalize (ADR-004 example-union equivalence).

**Cache invalidation:** classify **must refuse** if embedder/model/`intents_hash` mismatch **or** `schema_version != 2`. User must re-run precompute.

---

## 5. Results log — `results/runs.tsv`

Append-only TSV (header on first write).

### 5a. Current columns (INIT-001/002)

| Column | Description |
|--------|-------------|
| `timestamp` | ISO-8601 UTC |
| `embedder` | `hf` / `openai_compat` |
| `embedding_model` | model id |
| `comparison_method` | e.g. `cosine_distance` |
| `input_mode` | `type` / `select` / `random` / `batch` |
| `input_text` | probe string (escape tabs/newlines) |
| `predicted_intent` | winning intent id |
| `distance` | cosine distance to winning **intent** centroid |
| `top3_intents` | `id:dist;id:dist;id:dist` |
| `gold_intent` | empty unless gold available |
| `correct` | `true`/`false`/empty |

### 5b. INIT-003 additions (W4) — **live**

| Column | Description |
|--------|-------------|
| `predicted_capability` | Winning capability id |
| `capability_distance` | Distance to winning capability centroid |
| `top3_capabilities` | `id:dist;…` |

Column order: after `input_text`, before `predicted_intent`. **Upgrade note:** delete or rename existing `results/runs.tsv` so the new header is written (append-only writer does not rewrite headers).

`distance` / `top3_intents` remain **intent-level** (stage-2, within selected capability). Library `Prediction.top_k` is within-capability.

Batch summary: keep per-**intent** rows + `__overall__`; optional per-capability accuracy remains a nice-to-have (not required for INIT-003 S-criteria). Gold labels stay **intent_id**; derive capability via `IntentBank.capability_of` / `batch.expected_capability` when needed.

**Hard hierarchy limit:** wrong stage-1 capability cascades to a wrong intent subset. Soft top-2 re-rank and abstain/weak-margin thresholds are **out of scope** for INIT-003 (see Deferred in as-built).

### 5c. INIT-004 additions (latency) — **live** (W2+)

| Column | Description |
|--------|-------------|
| `embed_ms` | Wall-clock milliseconds for probe `embed_texts` only |
| `classify_ms` | Wall-clock milliseconds for capability + intent ranking only |
| `total_ms` | `embed_ms + classify_ms` (derived; logged for analysis convenience) |

Column order: **after** `correct` (end of row). Clock: monotonic (`perf_counter`); values are non-negative floats serialized as decimal strings (`f"{ms}"`, same as distance fields).

**Not included** in these columns: artifact load, embedder factory / construction, TSV I/O, TUI render. Cold start / model warm-up that occurs inside `embed_texts` **is** included in `embed_ms`.

**Upgrade note:** delete or rename existing `results/runs.tsv` so the new header is written (append-only writer does not rewrite headers).

Library: `Prediction` gains the same three fields (**live** INIT-004 W1+). See [`INIT-INTENTIFIER-004`](INIT-INTENTIFIER-004.md).

### 5d. INIT-006 additions (arg extract) — **live** (W3+)

| Column | Description |
|--------|-------------|
| `args_json` | JSON object of filled arg name→value strings (compact; escape tabs/newlines in the cell if needed). Empty object `{}` when none filled |
| `missing_required` | `;`-joined list of missing / unresolved required arg names (empty string when complete) |

Column order: **after** `total_ms` (end of row). Sibling to `Prediction` — extract does **not** alter centroid fields on `Prediction`; library returns `ArgsResult` alongside (see §7).

**Upgrade note:** delete or rename existing `results/runs.tsv` so the new header is written (append-only writer does not rewrite headers).

See [`INIT-INTENTIFIER-006`](INIT-INTENTIFIER-006.md).

---

## 6. Centroid computation (normative)

### Intent (ADR-002)

For intent \(i\) with example embeddings \(e_{i1},\ldots,e_{in}\):

\[
\bar{e}_i = \frac{1}{n}\sum_{j=1}^{n} e_{ij}
\]

### Capability (ADR-004 / INIT-003 W2)

For capability \(c\) with child intents having example counts \(n_i\) and intent centroids \(\bar{e}_i\):

\[
\bar{e}_c = \frac{\sum_{i \in c} n_i \bar{e}_i}{\sum_{i \in c} n_i}
\]

then L2-normalize \(\bar{e}_c\). Equivalent to the mean of all child example embeddings when each \(\bar{e}_i\) is the arithmetic mean of its examples.

**Description text is not embedded** into either prototype.

---

## 7. Arg schemas + ArgsResult (INIT-006) — schema load **live** (W1+); extract **live** (W2+); TSV **live** (W3+); TUI **live** (W4+)

Path: `data/arg_schemas.yaml` (override later via env if needed). Canon draft: [`drafts/arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml). Library: `intentifier.args.load_arg_schemas` / `extract_args` / `ArgsResult`. Gold: `tests/fixtures/args_gold.tsv`.

Arg schemas are **separate** from `intents.yaml`. Classify still uses the intent bank only; extract loads this SSOT by `intent_id`.

### 7a. Arg schema YAML

```yaml
version: 1
intents:
  navigate_direct:
    cara_action: navigation.navigate
    args:
      destination:
        type: place
        required: true
      origin:
        type: place
        required: false
        omit: true
    constraints: []
  distance:
    cara_action: navigation.distance
    args:
      destination:
        type: place
        required: true
      origin:
        type: place
        required: false
      mode:
        type: enum
        required: false
        values: [drive, walk, cycle, transit]
    constraints: []
  set_reminder:
    cara_action: reminders.set
    args:
      task:
        type: text
        required: true
      time:
        type: clock_or_datetime
        required: false
      delay:
        type: duration
        required: false
    constraints:
      - xor: [time, delay]
```

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `version` | int | yes | `1` for INIT-006 |
| `intents` | map | yes | Keys = intent ids (must exist in bank when used) |
| `intents.<id>.cara_action` | string | yes | Cara `capability.action` map string — **not** executed in INIT-006 |
| `intents.<id>.args` | map | yes | Arg definitions |
| `…args.<name>.type` | string | yes | `place` \| `text` \| `enum` \| `clock_or_datetime` \| `duration` |
| `…args.<name>.required` | bool | yes | Schema-level required (XOR handled in `constraints`) |
| `…args.<name>.omit` | bool | no | When true, extractor must not fill this arg |
| `…args.<name>.values` | string[] | for `enum` | Allowed values |
| `intents.<id>.constraints` | list | no | e.g. `{xor: [time, delay]}` — exactly one of the named args must be filled |

**XOR rule:** For `xor: [a, b]`, completeness requires exactly one of `a`/`b` filled. If neither or both → both names appear in `missing_required`; conflicting filled values are dropped.

**INIT-006 slice:** only `navigate_direct`, `distance`, `set_reminder` are required in the SSOT. Other bank intents may be absent until a later INIT.

### 7b. ArgsResult (library)

Sibling to `Prediction` — extract does **not** mutate centroid fields.

| Field | Type | Notes |
|-------|------|-------|
| `intent_id` | string | Intent the schema was applied for |
| `cara_action` | string | From schema |
| `args` | `dict[str, str]` | Filled slots only (string values in v1) |
| `missing_required` | `list[str]` | Required gaps + unresolved XOR members |
| `unused_spans` | `list[str]` | Optional; may be empty in v1 |

API: `extract_args(text: str, intent_id: str, schema: …) -> ArgsResult`. Orchestration (**live** W3+): `classify_and_extract` → `(Prediction, ArgsResult)`; non-slice predicted intents skip extract (`args={}`, empty missing). `classify_and_log` → `(Prediction, ArgsResult)` and writes §5d columns. TUI (**live** W4+): Type/Select/Random show `#result-args` / `#result-missing`.

### 7c. Args gold fixture

Draft: [`drafts/args_gold_v1.tsv`](drafts/args_gold_v1.tsv). Promote to `tests/fixtures/args_gold.tsv` in W1.

```text
utterance<TAB>intent_id<TAB>args_json<TAB>missing_required
Navigate me to Marina Beach	navigate_direct	{"destination":"Marina Beach"}	
Remind me to drink water	set_reminder	{"task":"drink water"}	time;delay
```

| Column | Description |
|--------|-------------|
| `utterance` | Probe string |
| `intent_id` | Gold intent (extractor is given this id — gold does not re-test classify) |
| `args_json` | Expected filled args as JSON object |
| `missing_required` | `;`-joined expected missing names (empty if complete) |

~20 rows per slice intent. S2: **all** rows must pass unit extract.
