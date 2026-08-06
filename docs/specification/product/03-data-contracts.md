# 03 — Data contracts

Canonical schemas for Intentifier. **Runtime (INIT-INTENTIFIER-003 W1+):** schema **version 2** only (`capabilities → intents`). Flat v1 banks are **rejected**. **Classify (W3+):** hard hierarchy — capability then intent. **Logging (W4+):** `runs.tsv` and Type/Select/Random TUI expose capability + intent. **Latency (INIT-INTENTIFIER-004):** `embed_ms` / `classify_ms` / `total_ms` on `Prediction` (**live** W1+) and `runs.tsv` (**live** W2+; contracts §5c). **Arg extract (INIT-INTENTIFIER-006):** per-intent arg schemas + `ArgsResult` (**live** W1–W2; contracts §7); `runs.tsv` `args_json` / `missing_required` (**live** W3+; §5d); TUI Type/Select/Random args + missing (**live** W4+). **Confidence-gated tool path (INIT-INTENTIFIER-007):** full-bank schemas (**live** W1; contracts §7); `RouteDecision` score+route (**live** W3; §8a–§8b); ToolPort (**live** W4; §8c); LlmPort (**live** W5; §8c); `runs.tsv` route/tool/llm cols (**live** W3–W5; §5e). **Assistant reliability (INIT-INTENTIFIER-008):** stratified eval (§5f **live** W1); routing boost + `abstain` (§8d **live** W4); real LlmPort **live-optional** W5. **Extract reliability (INIT-INTENTIFIER-010):** ASR gold + false-complete (**live** W1); structured music/call schemas (**live** W3); `EXTRACT_ENGINE=hybrid` (**live** W4); ask-merge (§8e **live** W5 Type) — see [INIT-INTENTIFIER-010](INIT-INTENTIFIER-010.md) / [ADR-009](../adr/ADR-009-extract-reliability.md).

Draft references: [`drafts/intents-v2-capabilities.yaml`](drafts/intents-v2-capabilities.yaml) (promoted in INIT-003 W1); [`drafts/arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml) + [`drafts/args_gold_v1.tsv`](drafts/args_gold_v1.tsv) (promoted in INIT-006 W1–W2); [`drafts/arg_schemas_v2.yaml`](drafts/arg_schemas_v2.yaml) (full bank — **promoted** INIT-007 W1).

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
| `EXTRACT_ENGINE` | `regex` | `regex` \| `hybrid` \| `spacy` — type fillers for place/clock/contact (INIT-009/010). **`regex`** (default): regex only. **`hybrid`** (**live** INIT-010 W4): regex first, spaCy only on **per-arg miss** for place/clock/contact. **`spacy`**: legacy spaCy-first then regex (INIT-009; bake-off/debug). spaCy needs optional dep + `en_core_web_sm`. When engine is `hybrid` or `spacy`, `RuntimeSession` soft-warms `nlp` at preload. Default remains `regex` after INIT-010 W6 Pi gate (**remain** — RSS over budget; `hybrid` opt-in) |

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

### 5e. INIT-007 additions (route / tool / LLM) — **live** (W3–W5)

| Column | Description | Wave |
|--------|-------------|------|
| `extract_confidence` | Engineered confidence `[0,1]` as decimal string | **live** W3 |
| `route` | `direct` \| `llm` \| `ask` \| `abstain` (INIT-008) | **live** W3 (`ask` **live** W5); `abstain` **live** INIT-008 W4 |
| `tool_action` | `cara_action` invoked (empty if no tool) | **live** W4 |
| `llm_used` | `true` / `false` | **live** W5 |
| `response_text` | User-facing response (escape tabs/newlines) | **live** W5 |

Column order: **after** `missing_required` (end of row).

**Upgrade note:** delete or rename existing `results/runs.tsv` so the new header is written.

See [`INIT-INTENTIFIER-007`](INIT-INTENTIFIER-007.md) and §8. INIT-008 routing extensions: §8d.

### 5f. INIT-008 additions (assistant eval) — **live** (W1)

Stratified eval fixture: `tests/fixtures/assistant_eval.tsv`

```text
utterance<TAB>expected_capability<TAB>expected_intent<TAB>args_json<TAB>missing_required<TAB>route_class
```

| Column | Description |
|--------|-------------|
| `utterance` | Probe string |
| `expected_capability` | Gold capability id |
| `expected_intent` | Gold intent id |
| `args_json` | Expected filled args (may be empty `{}`; scored from W3) |
| `missing_required` | `;`-joined expected missing names (`-` / blank until W3) |
| `route_class` | `direct` \| `llm_tool` \| `ask` \| `abstain` (`-` / blank until W4) |

Suite **must** include ≥1 row family per capability in `intents.yaml` plus regression anchors. Metrics: capability/intent top-1, extract completeness (W3+), route class match (W4+), `embed_ms`/`classify_ms` p50/p95. Loader: `intentifier.eval.assistant_suite`. Bake-off: `tests.verify.verify_embedder_bakeoff`. See [`INIT-INTENTIFIER-008`](INIT-INTENTIFIER-008.md).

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

## 7. Arg schemas + ArgsResult (INIT-006 live; INIT-007 full-bank **Planned** W1+)

Path: `data/arg_schemas.yaml` (override later via env if needed). Canon drafts: [`drafts/arg_schemas_v1.yaml`](drafts/arg_schemas_v1.yaml) (slice — promoted INIT-006); [`drafts/arg_schemas_v2.yaml`](drafts/arg_schemas_v2.yaml) (full bank — promote INIT-007 **W1**). Library: `intentifier.args.load_arg_schemas` / `extract_args` / `ArgsResult`. Gold: `tests/fixtures/args_gold.tsv` (clean regress); ASR-style gold **live** INIT-010 W1 (`tests/fixtures/args_gold_asr.tsv`).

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
| `intents.<id>.cara_action` | string | yes | Cara `capability.action` map string — invoked via `ToolPort` when routed (INIT-007) |
| `intents.<id>.args` | map | yes | Arg definitions (may be empty `{}` for zero-arg intents) |
| `…args.<name>.type` | string | yes | `place` \| `text` \| `enum` \| `clock_or_datetime` \| `duration` \| `number` |
| `…args.<name>.required` | bool | yes | Schema-level required (XOR handled in `constraints`) |
| `…args.<name>.omit` | bool | no | When true, extractor must not fill this arg |
| `…args.<name>.values` | string[] | for `enum` | Allowed values |
| `intents.<id>.constraints` | list | no | e.g. `{xor: [time, delay]}` — exactly one of the named args must be filled |

**XOR rule:** For `xor: [a, b]`, completeness requires exactly one of `a`/`b` filled. If neither or both → both names appear in `missing_required`; conflicting filled values are dropped.

**INIT-006 slice (historical):** only `navigate_direct`, `distance`, `set_reminder` were required. **INIT-007 W1+:** SSOT **must** include every leaf intent id from `intents.yaml` (exact set parity — loaders reject missing or unknown ids).

### 7b. ArgsResult (library)

Sibling to `Prediction` — extract does **not** mutate centroid fields.

| Field | Type | Notes |
|-------|------|-------|
| `intent_id` | string | Intent the schema was applied for |
| `cara_action` | string | From schema |
| `args` | `dict[str, str]` | Filled slots only (string values in v1) |
| `missing_required` | `list[str]` | Required gaps + unresolved XOR members |
| `unused_spans` | `list[str]` | Optional; **empty in INIT-010 W4** (S5 Met via enum clear + `rule_strength` / `missing_required`; populate deferred) |
| `rule_strength` | float | **live** INIT-007 W2 — extractor confidence contribution `[0,1]` (default `1.0` for zero-arg; strong 0.9/0.5; weak 0.3) |

**INIT-010 W4 validators (live):** after schema constraints, enum args whose filled value is not in schema `values` (case-insensitive) are cleared and constraints recomputed; surviving values normalize to canonical spelling. No open-ended place/contact garbage heuristics in W4.

API: `extract_args(text: str, intent_id: str, schema: …) -> ArgsResult`. Orchestration (**live** INIT-006 W3+): `classify_and_extract` → `(Prediction, ArgsResult)`; INIT-006 non-slice skip **removed** in INIT-007 **W2**. `classify_and_log` / `classify_and_route` → `RouteDecision` and write §5d + §5e (INIT-007 W5). TUI (**live** INIT-006 W4+): args/missing; INIT-007 **W5** adds confidence/route/outcome/response.

### 7c. Args gold fixture

Draft: [`drafts/args_gold_v1.tsv`](drafts/args_gold_v1.tsv) (slice — promoted INIT-006). Expand in INIT-007 **W2** for zero-arg + representative weak intents.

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

INIT-006: ~20 rows per slice intent. INIT-007 S2: expanded gold must all pass unit extract.

**INIT-010 W1+ metrics (normative for bake-off reports) — live W1:**

| Metric | Definition |
|--------|------------|
| Exact | Filled `args` + `missing_required` match gold |
| Completeness | Exact on gold rows that expect no missing |
| False-complete | Required slots filled but value ≠ gold (wrong fill); report-only in W1 |
| `extract_ms` | Harness timing (report; Pi budgets locked at W6 promote) |

Clean gold remains the CI regress suite. ASR gold is additional; do not replace clean rows. Library helpers: `intentifier.args.gold_metrics.is_exact` / `is_false_complete`.

**INIT-010 W3 — `music_play` structured args (live):** `track` / `artist` / `platform` / `query` (all `text`); `artist` and `platform` optional; completeness via **`xor: [track, query]`** (exactly one). Filler exclusivity: if a concrete track is matched, `query` is not set. Vague play requests (`some`/`any`/bare `song`) fill `query` only. `platform` is free-text with alias normalize (`spotify`, `youtube music`, …). `make_call` remains single required `contact: text` with expanded dial/`call` patterns + gold (digit + name).

**TUI display (INIT-010 W1 live):** `format_args_display(result, schema=…)` — zero-arg schemas show `args: (zero-arg)`; otherwise empty fills show `args: (none)` (with `missing_required` as applicable).

**INIT-011 — Indian vernacular gold / gazetteer:**

| Item | Status | Notes |
|------|--------|-------|
| `tests/fixtures/args_gold_in.tsv` | **live** W2 | Latin Hinglish clean extract gold (≥20); same columns as §7c; **canonical** city forms where gazetteer applies (Bangalore/Mysore/Mumbai/Chennai/Kolkata/Gurugram — EN-gold aligned); localities identity |
| `tests/fixtures/args_gold_asr_in.tsv` | **live** W2 | ASR-style IN rows (≥12); additive — do not replace `args_gold_asr.tsv`; canonical where normalize applies |
| IN baseline report | **live** W1 | [`Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md`](../reports/Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md) — W1 surface-form baseline (do not overwrite) |
| IN progress report | **live** W2–W3 | [`Extract-Progress-IN W2`](../reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md) / [W3](../reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md); `INIT011_IN_REPORT=w1\|w2\|w3` to rewrite; default W5 acceptance (no clobber) |
| `tests/fixtures/assistant_eval_in.tsv` | **live** W5 | Dual classify suite (≥20; P0+P1); floors intent ≥80% / capability ≥85%; EN `assistant_eval.tsv` remains CI regress |
| Dual acceptance report | **live** W5 | [`Dual-Acceptance-INIT-INTENTIFIER-011-W5.md`](../reports/Dual-Acceptance-INIT-INTENTIFIER-011-W5.md) |
| IN gazetteer / aliases | **live** W2 | `src/intentifier/args/gazetteer_in.py` — city aliases + trailing honorific strip (`ji`/`sir`/`madam`); hooked from `_finalize_filled`; phones opaque; cap documented inline |
| Script | Locked | Latin / romanized Hinglish only; Devanagari OOS (ADR-010) |

EN clean/ASR gold remain the regress suites. IN fixtures are additive. Metrics (exact / completeness / false-complete / `extract_ms`) reuse INIT-010 W1 definitions. Unit CI on IN gold remains **load-smoke** (no full IN exact parametrize); gazetteer + Hinglish filler units cover W2.

**INIT-012 — India production NLU / PlaceResolve (W1–W5 live; INIT Done):**

| Item | Status | Notes |
|------|--------|-------|
| `tests/fixtures/args_gold_open_place.tsv` | **live** W1+W3 | ≥16 rows; §7c; unique surface fill; ambiguous N-match → empty args + missing required (ask); `where is` / `kahan hai` |
| `tests/fixtures/assistant_eval_open_place.tsv` | **live** W1 | ≥15 rows; §5f; places + nav confusable; EN + INIT-011 IN remain regress |
| Open-place baseline report | **live** W1 | [`Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md`](../reports/Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md) — extract 75% / classify intent 33.3%; no floors |
| `PlaceResolvePort` + Fake | **live** W2 | `src/intentifier/place_resolve/`; `PLACE_RESOLVE_PORT=fake`; ≥50 unique aliases + multi-city ambiguity; N-match → ask candidates; honorific then resolve in `_finalize_filled` |
| Fat local place aliases | **live** W2 | `place_resolve/aliases.py` — EN-aligned city canons; not GeoNames |
| Open-place bank + cues + frames | **live** W3 | `where is` / `kahan hai` cues + bank paraphrases; `X kahan hai` → `query`; ambiguous Gandhi Nagar → missing + ask candidates; progress report W3 |
| Multilingual encoder bake-off | **live** W4 | vs `paraphrase-multilingual-MiniLM-L12-v2`; **remain** MiniLM (EN floors); report [`Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md`](../reports/Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md); `verify_encoder_bakeoff_012` |
| LLM structured repair contract | **live** W5 | `route=llm` → schema-validated `{intent, args}`; Fake scripted CI; `openai_compat` live-optional; `place_candidates` → ask before LLM; see Dual-Open-Acceptance W5 |
| Deployment | Locked | Hybrid on-device fast path; cloud opt-in soft fail (ADR-011) |
| Script | Locked | Latin / romanized primary; Devanagari OOS (ADR-011) |

---

## 8. RouteDecision + ports (INIT-007 live; INIT-008 extensions live; INIT-010 ask-merge **live** W5 Type)

### 8a. Env / thresholds

| Variable | Default | Notes |
|----------|---------|-------|
| `ROUTE_CONFIDENCE_TAU` | `0.75` | Min score for `direct` when complete — **live** INIT-007 W3 |
| `ROUTE_INTENT_MARGIN_MIN` | `0.05` | Min intent top-1 vs top-2 distance gap for `direct` — **live** INIT-007 W3 |
| `ROUTE_CAPABILITY_MARGIN_MIN` | `0.05` | Min capability margin for `direct` — **live** INIT-007 W3 |
| `ROUTE_STRONG_COMPLETE_BOOST` | `0.15` | Added to score when complete and `rule_strength ≥ 0.9` — **live** INIT-008 W4 |
| `ROUTE_ABSTAIN_DISTANCE_MAX` | `0.55` | If margins &lt; floors and top-1 distance &gt; this → `abstain` — **live** INIT-008 W4 |
| `TOOL_PORT` | `fake` | `fake` \| later `cara_http` (env-gated; not required for Done) — **live** INIT-007 W4 |
| `LLM_PORT` | `fake` | `fake` \| `openai_compat` (env-gated; not required for Done) — Fake **live** INIT-007 W5; real adapter **live-optional** INIT-008 W5 |
| `LLM_MODEL` | `gpt-4o-mini` | Chat model when `LLM_PORT=openai_compat` — **live** INIT-008 W5 |
| `PLACE_RESOLVE_PORT` | `fake` | `fake` (local alias table) — **live** INIT-012 W2; cloud geocode later (not required for Done) |

### 8b. RouteDecision (library)

| Field | Type | Notes |
|-------|------|-------|
| `prediction` | `Prediction` | Unchanged classify result — **live** W3 |
| `args_result` | `ArgsResult` | After extract (and optional LLM repair) — **live** W3 |
| `extract_confidence` | `float` | Engineered `[0,1]` — **live** W3 |
| `route` | `str` | `direct` \| `llm` \| `ask` \| `abstain` — `ask` **live** INIT-007 W5; `abstain` **live** INIT-008 W4 |
| `tool_result` | `dict \| None` | Structured tool payload when invoked — **live** W4 on `direct`; W5 also on llm-ready |
| `response_text` | `str` | User-facing string — **live** W5 |
| `llm_used` | `bool` | True if `LlmPort` was called — **live** W5 |

API (**live** W3+): `classify_and_route(...) -> RouteDecision` (W4 invokes `ToolPort` when `route=direct`; W5 LlmPort → ask or tool). Logging writes §5d + §5e (`extract_confidence`, `route`, `tool_action`, `llm_used`, `response_text`).

### 8c. ToolPort / LlmPort / PlaceResolvePort

```text
ToolPort.invoke(cara_action: str, args: dict[str, str]) -> dict
LlmPort.repair_or_decide(text, prediction, args_result) -> RepairDecision
  # RepairDecision: updated args_result, ready: bool, ask_message: str | None
LlmPort.phrase(cara_action, args, tool_result) -> str
LlmPort.phrase_knowledge(text, prediction, args_result) -> str  # INIT-008 W5; no tool
PlaceResolvePort.resolve(raw: str) -> PlaceResolveResult
  # status none|unique|ambiguous; canonical?; candidates? (city-qualified)
```

**FakeToolPort** is **live** (INIT-007 W4). **FakeLlmPort** is **live** (INIT-007 W5). **OpenAICompatLlmPort** is **live-optional** (INIT-008 W5). **FakePlaceResolvePort** is **live** (INIT-012 W2). Knowledge intents `live_data` / `trivia` phrase via `LlmPort.phrase_knowledge` and **never** invoke `ToolPort`. Live adapters must not be required by `make test` / default `VERIFY_HF=0 verify_all`.

FakeToolPort Done payload: `{ "ok": true, "cara_action": <str>, "args": <dict> }`.

**PlaceResolve (INIT-012 W2):** honorific strip then resolve on place-like args in extract finalize. Unique → canonical; ambiguous → clear arg + `ArgsResult.place_candidates` → ask message lists candidates (never silent pick).
### 8d. INIT-008 routing extensions — **live** W4

Normative score (extends INIT-007):

```text
score = clamp01(
  0.40 * norm_margin(intent_margin)
+ 0.20 * norm_margin(capability_margin)
+ 0.40 * rule_strength
+ (ROUTE_STRONG_COMPLETE_BOOST if complete and rule_strength >= 0.9 else 0)
)

if not complete:
  route = llm
elif margins < floors and d(intent_1) > ROUTE_ABSTAIN_DISTANCE_MAX:
  route = abstain
elif score >= τ and margins ≥ floors:
  route = direct
else:
  route = llm
```

`abstain`: no `ToolPort` invoke; `response_text` clarifies weak match; `llm_used=false` unless Spec later routes abstain through LlmPort (default: **no**).

See [`INIT-INTENTIFIER-008`](INIT-INTENTIFIER-008.md) and [ADR-007](../adr/ADR-007-assistant-reliability.md).

### 8e. Ask-merge dialogue (INIT-010 **live** W5 — Type)

When `route=ask` (or llm yields ask), the **Type** screen **accepts one follow-up utterance**, merges fills (**C**: prior ⊕ follow-up extract; if still incomplete, ⊕ concat `original + " " + follow_up` extract), **re-runs score/route** for the same `intent_id` (**no** re-classify), then re-branches. Select ask-merge is **deferred**. Batch/Random stay single-shot.

| Rule | Choice |
|------|--------|
| Max turns | **1** follow-up merge (initial extract + one merge) — **live** |
| Intent sticky | Keep predicted `intent_id` — **live** (`ask_merge.continue_ask_merge`) |
| Still missing after merge | Clarify/stop (`Still missing after follow-up…`); route stays `ask`; **never** `direct`; no second merge — **live** |
| LLM residual | LlmPort repair still runs after merge when incomplete — **live** |
| TSV | Follow-up appends a second `runs.tsv` row (`input_mode=type`, `input_text`=follow-up) — **live** |
| FakeLlmPort | Exercises ask path in units without network — **live** |

API: `sticky_merge_extract` / `continue_ask_merge` / `continue_ask_merge_and_log`. See [`INIT-INTENTIFIER-010`](INIT-INTENTIFIER-010.md) and [ADR-009](../adr/ADR-009-extract-reliability.md).
