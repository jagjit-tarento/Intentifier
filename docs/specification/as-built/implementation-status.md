# Implementation status (as-built)

**Ground truth** for what is live in this repo. Update in the **same PR** as code/test changes.

## Product capabilities

| Capability | Status | Wave |
|------------|--------|------|
| Poetry project + local Makefile gate | **Done** | INIT-001 W0 |
| Intent / sentence loaders + env config | **Done** | INIT-001 W1 |
| Pluggable embedders + precompute centroids | **Done** | INIT-001 W2 |
| Cosine-distance classify pipeline | **Done** | INIT-001 W3 |
| Typer CLI type / select / random + Rich + TSV | **Removed** (INIT-002 W5) | INIT-001 W4 → INIT-002 W5 |
| Batch benchmark + run comparison summary | **Done** (library + TUI) | INIT-001 W5 / INIT-002 W4 |
| Textual TUI replaces Typer CLI | **Done** | INIT-002 W1–W5 |
| TUI Type / Select / Random / Batch | **Done** | INIT-002 W2–W4 |
| Minimal Home status (embedder/model) | **Done** | INIT-002 W5 |
| Capability → intent hierarchy (v2 bank + two-stage classify) | **Done** | INIT-003 W1–W5 |
| Intent bank schema v2 (capabilities → intents) | **Done** | INIT-003 W1 |
| Dual capability + intent centroids (artifacts schema 2) | **Done** | INIT-003 W2 |
| Two-stage capability→intent classify + Prediction | **Done** | INIT-003 W3 |
| TSV + TUI predicted_capability | **Done** | INIT-003 W4 |
| Gold → capability derivation (`expected_capability`) | **Done** | INIT-003 W5 |
| Embed / classify latency on `Prediction` | **Done** | INIT-004 W1 |
| Latency columns on `runs.tsv` | **Done** | INIT-004 W2 |
| TUI Type / Select / Random show timings | **Done** | INIT-004 W3 |
| Batch rows carry timing columns | **Done** | INIT-004 W2 (shared append; W4 scrub) |
| TUI runtime session (preload embedder + artifacts) | **Done** | INIT-005 W1–W5 |
| Arg schema SSOT + loaders (3-intent slice) | **Done** | INIT-006 W1 |
| Rule `extract_args` → `ArgsResult` + gold | **Done** | INIT-006 W2 |
| `classify_and_extract` + `runs.tsv` args columns | **Done** | INIT-006 W3 |
| TUI Type / Select / Random show args + missing | **Done** | INIT-006 W4 |
| Arg extract slice (schemas + extract + TSV + TUI) | **Done** | INIT-006 W1–W5 |
| Full-bank arg schemas (all intents.yaml leaves) | **Done** | INIT-007 W1 |
| Extract coverage (no non-slice skip; expanded gold) | **Done** | INIT-007 W2 |
| Confidence scorer + RouteDecision + route TSV | **Done** | INIT-007 W3 |
| ToolPort + FakeToolPort high-conf invoke | **Done** | INIT-007 W4 |
| LlmPort fallback + response + TUI route/reply | **Done** | INIT-007 W5 |
| Confidence-gated tool workflow (INIT-007 close) | **Done** | INIT-007 W6 |
| Stratified assistant eval suite | **Done** | INIT-008 W1 |
| Latency-gated embedder bake-off | **Done** | INIT-008 W1 — keep MiniLM |
| Full-bank intent hygiene | **Done** | INIT-008 W2 — collision-first; suite 100%/100% |
| INIT-010 thin-list bank hygiene | **Done** | INIT-010 W2 — 11 thin leaves ≥3 examples; eval expanded; S3 Met |
| INIT-010 structured music / call schemas | **Done** | INIT-010 W3 — `music_play` track/artist/platform/query + xor; make_call gold; FakeToolPort keys; S4 Met |
| INIT-010 hybrid extract + enum validators | **Done** | INIT-010 W4 — `EXTRACT_ENGINE=hybrid` regex-first; enum clear; default remains `regex`; S5 Met |
| INIT-010 Type ask-merge | **Done** | INIT-010 W5 — sticky intent, merge C, 1 follow-up; Select deferred; S6 Met |
| Type-based extract platform | **Done** | INIT-008 W3 — fillers + S4 Met |
| Route boost + abstain | **Done** | INIT-008 W4 — boost + `abstain`; S5–S6 Met |
| Real LlmPort (env-gated) + knowledge phrase | **Done** | INIT-008 W5 — openai_compat; knowledge no-tool; S7 Met |
| Assistant reliability (INIT-008 close) | **Done** | INIT-008 W6 — Select/Type scroll; S8 Met |
| Optional spaCy extract + session preload | **Done** (opt-in) | INIT-009 W0–W4 — remain `EXTRACT_ENGINE=regex`; spaCy optional; S1–S5 Met |
| Full-bank extract reliability (ASR gold, structured slots, hybrid, ask-merge) | **Done** | INIT-010 W0–W6 (S1–S7 Met); W6 remain `regex` (RSS); acceptance report |
| Indian vernacular readiness (Latin Hinglish) | **Done** | INIT-011 W0–W5; S1–S6 Met — dual EN/IN acceptance; remain `regex` |
| INIT-011 IN extract gold + baseline | **Done** | INIT-011 W1 — `args_gold_in` / `args_gold_asr_in`; `verify_extract_baseline_in`; S2 Met |
| INIT-011 gazetteer + Hinglish filler frames | **Done** | INIT-011 W2 — `gazetteer_in` + place/contact/clock frames; progress report; S3 Met |
| INIT-011 strong-rule Hinglish frames | **Done** | INIT-011 W3 — nav/distance/reminder synonyms; strong-rule exact 100%; S4 Met |
| INIT-011 bank paraphrases + P0 Hinglish cues | **Done** | INIT-011 W4 — P0/P1 additive Hinglish; cues; re-precompute; EN floors hold; S5 Met |
| INIT-011 dual IN acceptance | **Done** | INIT-011 W5 — `assistant_eval_in`; music filler; IN floors; dual-acceptance report; S6 Met |
| India production NLU (hybrid PlaceResolve + soft-fail cloud) | **Done** | INIT-012 W0–W5; S1–S6 Met — remain MiniLM; `{intent,args}` repair; dual/open acceptance |
| INIT-012 open-place baseline | **Done** | INIT-012 W1 — `args_gold_open_place` / `assistant_eval_open_place`; baseline report; S2 Met |
| INIT-012 PlaceResolve + fat gazetteer | **Done** | INIT-012 W2 — `PlaceResolvePort` + Fake; ≥50 aliases; N→ask candidates; S3 Met |
| INIT-012 open-place bank/cues/frames | **Done** | INIT-012 W3 — bank/cues/`kahan hai` frames; ask-gold; progress report; S4 Met |
| INIT-012 multilingual encoder bake-off | **Done** | INIT-012 W4 — remain MiniLM (EN floors); S5 Met |
| INIT-012 LLM structured repair + acceptance | **Done** | INIT-012 W5 — `{intent,args}`; Fake scripted; dual/open acceptance; S6 Met |

## Verification matrix

| Capability | unit-tested | live-verified | Notes |
|------------|-------------|---------------|-------|
| repo scaffold / local make gate | yes | n/a | **no GitHub Actions** |
| data + config load | yes | yes | INIT-001 W1 |
| v2 intent bank load | yes | yes | INIT-003 W1; `verify_data_load_counts` |
| Dual centroid precompute (schema 2) | yes | skip-or-pass | INIT-003 W2; `verify_precompute_hf_fixture` |
| embedders + precompute | yes | skip-or-pass | INIT-001 W2 / INIT-003 W2 |
| classify cosine (hierarchical) | yes | skip-or-pass | INIT-003 W3; `verify_classify_fixture_intent` asserts capability + intent |
| batch benchmark (library) | yes | skip-or-pass | `verify_batch_benchmark_tsv` calls `run_batch` (no CliRunner) |
| TUI scaffold (Textual Home) | yes | yes | INIT-002 W1 |
| TUI Type classify + TSV | yes | skip-or-pass | INIT-002 W2 / INIT-003 W4 capability columns |
| TUI Select + Random + TSV | yes | skip-or-pass | INIT-002 W3 / INIT-003 W4 capability columns |
| TUI Batch progress + summary | yes | skip-or-pass | INIT-002 W4; batch `runs.tsv` has capability cols (INIT-003 W4) |
| TSV predicted_capability | yes | skip-or-pass | INIT-003 W4; recreate old `runs.tsv` |
| Gold → capability (`expected_capability`) | yes | n/a | INIT-003 W5; wraps `IntentBank.capability_of` |
| S6 settings paraphrase (documented fixture) | yes | n/a | INIT-003 W5; cascade unit + bank examples (no live full-bank HF) |
| Home status embedder/model | yes | yes | INIT-002 W5 |
| Embed / classify latency (`Prediction`) | yes | no | INIT-004 W1; FakeEmbedder units |
| `runs.tsv` embed_ms / classify_ms / total_ms | yes | skip-or-pass | INIT-004 W2/W4; live header asserts in batch + TUI verifies |
| TUI timing display | yes | skip-or-pass | INIT-004 W3/W4; live label asserts in type/select/random verifies |
| TUI runtime session preload | yes | skip-or-pass | INIT-005 Done; library + Home + screens + live inject (W1–W4); ground-spec W5 |
| Arg schema load (slice) | yes | n/a | INIT-006 W1; superseded by full-bank |
| Arg schema load (full bank) | yes | n/a | INIT-007 W1; `test_arg_schema.py` parity vs `intents.yaml` |
| Arg extract (full bank + rule_strength) | yes | n/a | INIT-007 W2; gold + strength units; no HF |
| Type-based extract platform (INIT-008) | yes | n/a | INIT-008 W3; `test_arg_fillers` / `test_extract_s4_floors`; no HF |
| Confidence / route + TSV §5e | yes | n/a (optional header) | INIT-007 W3; `test_route_score` / `test_route_pipeline`; no cosine re-assert |
| Route boost + abstain (INIT-008) | yes | n/a | INIT-008 W4; `test_route_s5_s6_floors`; histogram report; no HF |
| Real LlmPort + knowledge phrase (INIT-008) | yes | skip-or-pass | INIT-008 W5; `test_llm_openai_compat` / knowledge pipeline; `verify_llm_openai_compat` |
| TUI Select/Type no-clip results (INIT-008) | yes | skip-or-pass | INIT-008 W6; `VerticalScroll` + capped OptionList; Select Pilot `response:`; reuse Type/Select verify |
| ToolPort direct invoke | yes | n/a | INIT-007 W4; FakeToolPort call counts; live Cara OOS |
| LlmPort + response + TUI route/reply | yes | yes | INIT-007 W5; FakeLlmPort; Pilot labels; live Type/Select PASS (`VERIFY_HF=1`); live LLM OOS |
| classify→extract + TSV args cols | yes | skip-or-pass | INIT-006 W3/W4; units + live header asserts |
| TUI args + missing display | yes | skip-or-pass | INIT-006 W4; Pilot + type/select/random label prefixes |
| Assistant eval suite (§5f) | yes | skip-or-pass | INIT-008 W1/W2; `test_assistant_eval_*`; `verify_assistant_eval` floors |
| Embedder bake-off | yes (W4 gate math) | skip-or-pass | INIT-008 W1 keep MiniLM; INIT-012 W4 `verify_encoder_bakeoff_012` **remain** MiniLM |
| Bank collision hygiene | yes | skip-or-pass | INIT-008 W2; `test_bank_collisions`; suite remeasure |
| Optional spaCy extract + session preload | yes | skip-or-pass | INIT-009 W0–W4 Done; `test_spacy_extract` / `test_runtime` / `test_pipeline`; `verify_extract_bakeoff`; remain opt-in |
| Full-bank extract reliability (INIT-010) | yes (W1–W6) | skip-or-pass | W6 hybrid bake-off + acceptance (`verify_extract_bakeoff` / `verify_full_bank_acceptance`); remain `regex` |
| Indian vernacular (INIT-011) | yes (W1–W5) | skip-or-pass | extract floors; `verify_assistant_eval` + `verify_assistant_eval_in`; dual-acceptance W5 |
| India production NLU (INIT-012) | yes (W1–W5) | yes (W1 extract; W3 progress; W5 acceptance); skip-or-pass (classify HF + W4 bake-off) | W1–W4 Done; W5 Dual-Open-Acceptance; INIT Done |

## Testing harness

Domain: [`INIT-INTENTIFIER-001`](../product/INIT-INTENTIFIER-001.md). Surface: [`INIT-INTENTIFIER-002`](../product/INIT-INTENTIFIER-002.md) (**Done** on `main`). Hierarchy: [`INIT-INTENTIFIER-003`](../product/INIT-INTENTIFIER-003.md) (**Done**). Latency: [`INIT-INTENTIFIER-004`](../product/INIT-INTENTIFIER-004.md) (**Done**). Runtime session: [`INIT-INTENTIFIER-005`](../product/INIT-INTENTIFIER-005.md) (**Done**). Arg extract: [`INIT-INTENTIFIER-006`](../product/INIT-INTENTIFIER-006.md) (**Done**). Confidence-gated tool path: [`INIT-INTENTIFIER-007`](../product/INIT-INTENTIFIER-007.md) (**Done**). Assistant reliability: [`INIT-INTENTIFIER-008`](../product/INIT-INTENTIFIER-008.md) (**Done** — W0–W6; S1–S8 Met). Optional spaCy extract: [`INIT-INTENTIFIER-009`](../product/INIT-INTENTIFIER-009.md) (**Done** — W0–W4; S1–S5 Met; remain opt-in). Extract reliability: [`INIT-INTENTIFIER-010`](../product/INIT-INTENTIFIER-010.md) (**Done** — W0–W6; S1–S7 Met; remain `regex`). Indian vernacular: [`INIT-INTENTIFIER-011`](../product/INIT-INTENTIFIER-011.md) (**Done** — W0–W5; S1–S6 Met). Feature map: [`tests/README.md`](../../../tests/README.md).

| Item | Value |
|------|-------|
| Unit layout | `tests/unit/` (async Textual Pilot via pytest-asyncio) |
| Local gate | `make check` + `make test` — **no GitHub Actions** |
| Live verify | `poetry run python -m tests.verify.verify_all` — no CliRunner; TUI Pilot + domain library |
| Overlap policy | Domain units: FakeEmbedder / gold / summary math; TUI: Pilot + mocked domain; no cosine/summary-formula re-assert in TUI verify |
| Classify | `intentifier.classify.classify` — capability then intent; top-k=3 each; mismatch refuse; `embed_ms` / `classify_ms` / `total_ms`; optional `bundle=` (INIT-005 W1) |
| Shared pipeline | `intentifier.pipeline.classify_and_log` / `classify_and_route` → `RouteDecision` (INIT-007 W5) |
| Arg schema load | **Done** (INIT-007 W1) — full-bank `data/arg_schemas.yaml` (63); parity vs intents; empty args + `number` |
| Arg extract | **Done** (INIT-007 W2) — all schema ids extract; zero-arg + default weak; `rule_strength`; gold expanded |
| Args TSV | **Done** (INIT-006 W3) — `args_json` / `missing_required` on `runs.tsv`; non-slice skip **removed** INIT-007 W2 |
| Route score + TSV | **Done** (INIT-007 W3) — `intentifier.route`; `extract_confidence` / `route` on `runs.tsv`; `ROUTE_*` settings |
| ToolPort | **Done** (INIT-007 W4) — `intentifier.tools`; FakeToolPort; invoke on `direct`; TSV `tool_action`; `TOOL_PORT` |
| LlmPort + response | **Done** (INIT-007 W5) — `intentifier.llm`; FakeLlmPort; ask/llm→tool; templates; TSV `llm_used` / `response_text`; TUI widgets |
| TUI args display | **Done** (W4) — `#result-args` / `#result-missing` on Type/Select/Random |
| Full-bank schemas / route / ports | Schemas **Done** W1; extract **Done** W2; route **Done** W3; ToolPort **Done** W4; LlmPort **Done** W5; close **Done** W6 |
| Batch | `run_batch` + optional `on_progress`; optional gold; `summary_<run_id>.tsv` |
| Probe helpers | `intentifier.probes.pick_by_index` / `pick_random` |
| Entrypoint | `intentifier` → Textual `IntentifierApp(preload=True)` |
| TUI | Home (startup load) + Type + Select + Random + Batch |
| Runtime session | `intentifier.runtime.RuntimeSession` / `load_runtime_session` (W1); Home preload (W2); screens pass embedder/bundle (W3); optional spaCy `nlp` when `EXTRACT_ENGINE` is `hybrid` or `spacy` (INIT-009/010; soft if model missing) |
| HF stack | sentence-transformers + MiniLM |
| `.env` | Required for classify/batch; not committed |
| Artifacts / results | gitignored |

## Deferred

| Item | Reason |
|------|--------|
| GitHub Actions CI | Eng decision |
| Live OpenAI verify | deferred |
| Additional comparison metrics | v1 non-goal |
| Description in centroid | ADR-002 |
| Full artifacts-health status dashboard | polish beyond W5 minimal status |
| Mid-batch cancel | deferred |
| Committed `data/sentences_gold.tsv` | optional; fixture gold used in verify |
| Abstain / weak-margin thresholds | **Done** INIT-008 W4 (`route=abstain`; defaults confirmed) |
| Soft capability re-rank / ML classifier heads | Deferred past INIT-008 (hard hierarchy only unless Spec expands) |
| Live full-bank MiniLM S6 paraphrase | Not required — S6 satisfied by FakeEmbedder cascade gold fixture (W3/W5) |
| Latency aggregates in `summary_*.tsv` | Confirmed skip in INIT-004 W5; not required for S-criteria |
| Separate timing log file / OTel | Out of INIT-004 — timings live on `runs.tsv` only |
| Absolute latency SLOs in CI | Out of INIT-004 |
| Hot-reload embedder without TUI restart | Out of INIT-005 v1 — change `.env`, re-precompute, restart |
| Live Cara tool execute / HTTP adapter | Optional behind `TOOL_PORT`; FakeToolPort for Done (INIT-007/008) |
| LLM slot-fill / repair | Fake **live**; real `openai_compat` **live-optional**; INIT-012 W5 structured `{intent, args}` |
| Arg schemas for full intent bank | **Delivered** INIT-007 W1 (was OOS INIT-006) |
| Ask-for-missing → merge → re-check dialogue | **Done** INIT-010 W5 (Type; sticky + merge C; Select deferred) |
| ASR-style args gold + false-complete metric | **Done** INIT-010 W1 (`args_gold_asr.tsv`; bake-off report-only false-complete) |
| TUI zero-arg vs miss args display | **Done** INIT-010 W1 (`args: (zero-arg)`) |
| `EXTRACT_ENGINE=hybrid` (regex-first, spaCy-on-miss) | **Done** INIT-010 W4 (opt-in); W6 Pi bake-off **remain** default `regex` (RSS over 512 MiB) |
| Full-bank acceptance report (per-capability) | **Done** INIT-010 W6 (`Full-Bank-Acceptance-INIT-INTENTIFIER-010-W6.md`) |
| Structured music / call arg schemas | **Done** INIT-010 W3 (`music_play` xor track/query; `make_call` contact gold) |
| Pipe-delimited Cara formatter that invokes tools | **Deferred** — live Cara HTTP still optional |
| Live Cara/LLM required for Done | Out of INIT-007/008/010 — fakes satisfy CI Done |
| Devanagari / Indic NER as default | **Deferred** past INIT-012 (ADR-011); Latin primary; PlaceResolve not NER |
| Multilingual embedder promote | **Done** INIT-012 W4 bake-off — **remain** MiniLM (`paraphrase-multilingual-MiniLM-L12-v2` EN intent 89.5% < 90%) |
| PlaceResolve + soft-fail cloud LLM repair | PlaceResolve **Done** INIT-012 W2; structured `{intent,args}` repair **Done** W5 (Fake CI; openai_compat optional) |
| Localized ask-merge / abstain copy | **Deferred** past INIT-011/012 (English remain) |
