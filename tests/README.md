# Tests

Feature map and verify inventory for Intentifier. Must stay aligned with [as-built](../docs/specification/as-built/implementation-status.md).

**Initiatives:** [INIT-INTENTIFIER-001](../docs/specification/product/INIT-INTENTIFIER-001.md) (domain — **Done**) · [INIT-INTENTIFIER-002](../docs/specification/product/INIT-INTENTIFIER-002.md) (TUI — **Done**) · [INIT-INTENTIFIER-003](../docs/specification/product/INIT-INTENTIFIER-003.md) (capability→intent — **Done**) · [INIT-INTENTIFIER-004](../docs/specification/product/INIT-INTENTIFIER-004.md) (latency — **Done**) · [INIT-INTENTIFIER-005](../docs/specification/product/INIT-INTENTIFIER-005.md) (runtime session — **Done**) · [INIT-INTENTIFIER-006](../docs/specification/product/INIT-INTENTIFIER-006.md) (arg extract — **Done**) · [INIT-INTENTIFIER-007](../docs/specification/product/INIT-INTENTIFIER-007.md) (confidence-gated tool path — **Done**) · [INIT-INTENTIFIER-008](../docs/specification/product/INIT-INTENTIFIER-008.md) (assistant reliability — **Done**) · [INIT-INTENTIFIER-009](../docs/specification/product/INIT-INTENTIFIER-009.md) (optional spaCy extract — **Done**, remain opt-in) · [INIT-INTENTIFIER-010](../docs/specification/product/INIT-INTENTIFIER-010.md) (extract reliability — **Done**, remain `regex`) · [INIT-INTENTIFIER-011](../docs/specification/product/INIT-INTENTIFIER-011.md) (Indian vernacular — **Done**) · [INIT-INTENTIFIER-012](../docs/specification/product/INIT-INTENTIFIER-012.md) (India production NLU — **Accepted**, W0–W2 Done)

## Layout

| Path | Role |
|------|------|
| `tests/unit/` | Mocked unit tests — collected by `make test` (includes async Textual Pilot) |
| `tests/verify/` | Live / scripted verify — **not** pytest-collected |
| `tests/fixtures/` | Mini intent banks / sentences / gold / `assistant_eval.tsv` + `assistant_eval_in.tsv` + open-place suites (INIT-008/011/012) |

## Prerequisites

```bash
cp -n .env.example .env
poetry install
```

## Commands

```bash
make check
make test
poetry run python -m tests.verify.verify_tui_app_boots
poetry run python -m tests.verify.verify_tui_type_classify
poetry run python -m tests.verify.verify_tui_select_random
poetry run python -m tests.verify.verify_tui_batch_summary
poetry run python -m tests.verify.verify_data_load_counts
VERIFY_HF=0 poetry run python -m tests.verify.verify_precompute_hf_fixture
VERIFY_HF=0 poetry run python -m tests.verify.verify_classify_fixture_intent
VERIFY_HF=0 poetry run python -m tests.verify.verify_batch_benchmark_tsv
VERIFY_HF=0 poetry run python -m tests.verify.verify_embedder_bakeoff
VERIFY_HF=0 poetry run python -m tests.verify.verify_encoder_bakeoff_012
VERIFY_HF=0 poetry run python -m tests.verify.verify_dual_open_acceptance_012
VERIFY_HF=0 poetry run python -m tests.verify.verify_assistant_eval
poetry run python -m tests.verify.verify_extract_bakeoff
VERIFY_SPACY=0 poetry run python -m tests.verify.verify_extract_bakeoff
poetry run python -m tests.verify.verify_extract_baseline_in
poetry run python -m tests.verify.verify_extract_baseline_open_place
VERIFY_HF=0 poetry run python -m tests.verify.verify_assistant_eval_open_place
VERIFY_HF=0 poetry run python -m tests.verify.verify_all
poetry run python -m tests.verify.verify_all
```

**CI:** none — local Makefile gate only.  
**Async:** `pytest-asyncio` with `asyncio_mode = auto` (Textual Pilot).  
**No CliRunner / Typer** in verify inventory (INIT-002 W5).

## Feature map

| Capability | Unit | Verify | Skip policy |
|------------|------|--------|-------------|
| Scaffold / local make gate | `test_smoke_import.py` | none | none |
| Intents + sentences load | `test_intents.py`, `test_sentences.py` | `verify_data_load_counts` | none |
| Intent bank schema v2 | `test_intents.py` | `verify_data_load_counts` | none (INIT-003 W1) |
| Dual centroids schema 2 | `test_artifacts.py`, `test_centroid.py` | `verify_precompute_hf_fixture` | `VERIFY_HF=0` SKIP (INIT-003 W2) |
| Env config | `test_config.py` | via Settings in verify | none |
| Centroid math | `test_centroid.py` | — | — |
| Artifacts IO | `test_artifacts.py` | part of HF verifies | — |
| HF embedder | — | `verify_precompute_hf_fixture` | `VERIFY_HF=0` SKIP |
| OpenAI-compat embedder | `test_embedders.py` mocked | none | — |
| Cosine classify (hierarchical) | `test_cosine.py`, `test_classify.py` | `verify_classify_fixture_intent` | `VERIFY_HF=0` SKIP (INIT-003 W3) |
| Shared classify+log | `test_pipeline.py` | via TUI verifies | — |
| Probe pick helpers | `test_probes.py` | — | — |
| TSV logging | `test_logging_tsv.py` | via TUI / batch verifies | — |
| Batch + gold + summary | `test_gold.py`, `test_batch_summary.py` | `verify_batch_benchmark_tsv` (library `run_batch`) | `VERIFY_HF=0` SKIP |
| TUI scaffold + Home status | `test_tui_app.py` | `verify_tui_app_boots` | none (no HF) |
| TUI Type classify + TSV | `test_tui_type.py` | `verify_tui_type_classify` | `VERIFY_HF=0` SKIP (INIT-003 W4 capability) |
| TUI Select + Random + TSV | `test_tui_select_random.py` | `verify_tui_select_random` | `VERIFY_HF=0` SKIP (INIT-003 W4 capability) |
| TUI Batch progress + summary | `test_tui_batch.py` | `verify_tui_batch_summary` | `VERIFY_HF=0` SKIP |
| TSV predicted_capability | `test_logging_tsv.py`, `test_pipeline.py` | via TUI / batch verifies | none (INIT-003 W4) |
| TSV embed/classify/total_ms | `test_logging_tsv.py`, `test_pipeline.py` | `verify_batch_benchmark_tsv`, `verify_tui_type_classify`, `verify_tui_select_random` | `VERIFY_HF=0` SKIP (INIT-004 W2/W4) |
| TUI embed/classify timing display | `test_format_latency.py`, `test_tui_type.py`, `test_tui_select_random.py` | `verify_tui_type_classify`, `verify_tui_select_random` | `VERIFY_HF=0` SKIP (INIT-004 W3/W4) |
| RuntimeSession + bundle reuse | `test_runtime.py` | via TUI verifies (injected session) | none (INIT-005 W1/W4) |
| TUI Home preload UX | `test_tui_app.py` | `verify_tui_app_boots` (preload off) | none (INIT-005 W2) |
| TUI screens pass session | `test_tui_type.py`, `test_tui_select_random.py`, `test_tui_batch.py` | `verify_tui_type_classify`, `verify_tui_select_random`, `verify_tui_batch_summary` (injected session) | `VERIFY_HF=0` SKIP (INIT-005 W3/W4) |
| Gold → capability | `test_batch_summary.py` (`expected_capability`) | — | none (INIT-003 W5) |
| Arg schema load (slice) | `test_arg_schema.py` | — | none (INIT-006 W1; superseded) |
| Arg schema load (full bank) | `test_arg_schema.py` | — | none (INIT-007 W1) |
| Rule extract vs args gold | `test_extract_args.py` | — | none (INIT-006 W2; superseded by full-bank W2) |
| Extract coverage (full bank + rule_strength) | `test_extract_args.py`, `test_pipeline.py` | — | none (INIT-007 W2) |
| Confidence / route | `test_route_score.py`, `test_route_pipeline.py` | — | none (INIT-007 W3) |
| ToolPort direct | `test_tool_port.py`, `test_route_pipeline.py` | — | none (INIT-007 W4; live Cara OOS) |
| LlmPort + ask/response | `test_llm_port.py`, `test_response.py`, `test_route_pipeline.py`, `test_format_route.py` | — | none (INIT-007 W5; live LLM OOS) |
| classify→extract + TSV args/route/tool/llm cols | `test_pipeline.py`, `test_logging_tsv.py`, `test_batch_summary.py` | `verify_batch_benchmark_tsv`, `verify_tui_type_classify`, `verify_tui_select_random` (header) | `VERIFY_HF=0` SKIP (INIT-006 W3/W4; INIT-007 W3–W5) |
| TUI args + missing display | `test_format_args.py`, `test_tui_type.py`, `test_tui_select_random.py` | `verify_tui_type_classify`, `verify_tui_select_random` (label prefixes) | `VERIFY_HF=0` SKIP (INIT-006 W4) |
| TUI confidence/route/outcome/response | `test_format_route.py`, `test_tui_type.py`, `test_tui_select_random.py` | `verify_tui_type_classify`, `verify_tui_select_random` (label prefixes) | `VERIFY_HF=0` SKIP (INIT-007 W5) |
| Assistant eval suite load + metrics | `test_assistant_eval_suite.py`, `test_assistant_eval_metrics.py` | `verify_assistant_eval` | `VERIFY_HF=0` SKIP (INIT-008 W1/W2) |
| Embedder bake-off (MiniLM vs bge/gte) | — | `verify_embedder_bakeoff` | `VERIFY_HF=0` SKIP (INIT-008 W1) |
| INIT-012 W4 multilingual encoder bake-off | `test_encoder_promote.py` | `verify_encoder_bakeoff_012` | MiniLM vs `paraphrase-multilingual-MiniLM-L12-v2`; EN+IN+open-place; remain MiniLM; `VERIFY_HF=0` SKIP |
| Bank collision hygiene | `test_bank_collisions.py` | `verify_assistant_eval` (floors) | `VERIFY_HF=0` SKIP (INIT-008 W2) |
| Type-based extract platform | `test_arg_fillers.py`, `test_extract_args.py`, `test_extract_s4_floors.py` | — | none (INIT-008 W3; no HF) |
| Route boost / abstain (§8d) | `test_route_score.py`, `test_route_pipeline.py`, `test_route_s5_s6_floors.py` | — | none (INIT-008 W4; no HF) |
| Real LlmPort + knowledge phrase | `test_llm_port.py`, `test_llm_openai_compat.py`, `test_route_pipeline.py` | `verify_llm_openai_compat` | skip-or-pass (INIT-008 W5) |
| TUI Select/Type no-clip results | `test_tui_select_random.py`, `test_tui_type.py` | `verify_tui_type_classify`, `verify_tui_select_random` | `VERIFY_HF=0` SKIP (INIT-008 W6) |
| Optional spaCy extract (INIT-009) | `test_spacy_extract.py`, `test_config.py`, `test_runtime.py`, `test_pipeline.py` | `verify_extract_bakeoff` | auto SKIP spaCy leg if model missing / `VERIFY_SPACY=0`; regex always runs (INIT-010 W1) |
| Full-bank extract reliability (INIT-010 W1) | `test_gold_metrics.py`, `test_format_args.py` | `verify_extract_bakeoff` | ASR gold `args_gold_asr.tsv`; false-complete report-only; TUI `(zero-arg)` |
| INIT-010 W2 bank hygiene | `test_bank_collisions.py`, `test_assistant_eval_*` | `verify_assistant_eval` | thin-list paraphrases; floors ≥90%/≥92%; measured 100%/100% |
| INIT-010 W3 structured music/call | `test_arg_fillers.py`, `test_extract_args.py`, `test_tool_port.py` | `verify_extract_bakeoff` (optional) | `music_play` track/artist/platform/query xor; make_call gold; FakeToolPort keys |
| INIT-010 W4 hybrid + validators | `test_hybrid_extract.py`, `test_arg_validators.py`, `test_config.py`, `test_runtime.py` | `verify_extract_bakeoff` (optional; no hybrid leg required) | `EXTRACT_ENGINE=hybrid` regex-first; enum clear; default `regex`; unused_spans empty |
| INIT-010 W5 ask-merge | `test_ask_merge.py`, `test_tui_type.py` | — | Type sticky merge C, 1 follow-up, clarify/stop; Select deferred |
| INIT-010 W6 acceptance + bake-off | `test_extract_promote.py`, `test_assistant_eval_metrics.py` | `verify_extract_bakeoff`, `verify_full_bank_acceptance` | Pi hybrid vs regex; remain `regex` (RSS); per-cap acceptance; `VERIFY_SPACY=0` does not clobber W6 Decision report |
| INIT-011 W1 IN gold + baseline | `test_args_gold_in.py` | `verify_extract_baseline_in` | W1 surface-form baseline report; load-smoke; EN bake-off untouched |
| INIT-011 W2 gazetteer + filler frames | `test_gazetteer_in.py`, `test_arg_fillers.py`, `test_args_gold_in.py` | `verify_extract_baseline_in` | canonical IN gold; honorific strip; Hinglish place/contact/clock; W2 progress via `INIT011_IN_REPORT=w2` |
| INIT-011 W3 strong-rule Hinglish frames | `test_rules_in.py`, `test_extract_args.py`, `test_args_gold_in.py` | `verify_extract_baseline_in` | nav/distance/reminder synonyms; surface reminder time; strong-rule 100%; W3 progress; `INIT011_IN_REPORT=w1\|w2` for prior |
| INIT-011 W4 bank + P0 Hinglish cues | `test_cues.py`, `test_bank_collisions.py`, `test_intents.py` | `verify_assistant_eval`, `verify_precompute_hf_fixture` | P0/P1 additive Hinglish paraphrases; P0 cues; re-precompute; EN floors ≥90%/≥92% |
| INIT-011 W5 dual IN acceptance | `test_assistant_eval_in.py`, `test_arg_fillers.py`, `test_cues.py` | `verify_assistant_eval_in`, `verify_extract_baseline_in`, `verify_assistant_eval` | `assistant_eval_in` ≥20; IN classify ≥80%/≥85%; extract ≥90% + strong-rule 100%; music `gaana chalao`; dual-acceptance report |
| INIT-012 W1 open-place baseline | `test_args_gold_open_place.py`, `test_assistant_eval_open_place.py` | `verify_extract_baseline_open_place`, `verify_assistant_eval_open_place` | surface-form gold ≥16; classify suite ≥15; baseline report; load-smoke; no floors; INIT-011 reports untouched |
| INIT-012 W2 PlaceResolve | `test_place_resolve_port.py`, `test_gazetteer_in.py`, `test_response.py`, `test_config.py` | — (optional open-place extract remeasure) | Fake 0/1/N; ≥50 aliases; N→ask candidates; honorific→resolve; EN city gold hold |
| INIT-012 W3 open-place bank/cues/frames | `test_cues.py`, `test_arg_fillers.py`, `test_args_gold_open_place.py`, `test_bank_collisions.py` | `verify_extract_baseline_open_place` (W3 progress default), `verify_assistant_eval_open_place`, `verify_assistant_eval`, `verify_assistant_eval_in`, `verify_precompute_hf_fixture` | bank + where-is/`kahan hai` cues; ask-gold; extract 100% on open-place gold; EN/IN floors hold; `INIT012_OPEN_PLACE_REPORT=w1` only for historical baseline rewrite |
| INIT-012 W4 multilingual encoder bake-off | `test_encoder_promote.py` | `verify_encoder_bakeoff_012` | remain MiniLM (EN 89.5% < 90%); report `Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md`; 008 report untouched |
| INIT-012 W5 structured LLM repair + acceptance | `test_structured_repair.py`, `test_llm_port.py`, `test_llm_openai_compat.py`, `test_route_pipeline.py` | `verify_dual_open_acceptance_012` | `{intent,args}` Fake+openai_compat; place_candidates→ask; dual/open floors; Dual-Open-Acceptance W5 |

## Verify inventory

| Script | Wave | Status |
|--------|------|--------|
| `verify_data_load_counts` | INIT-001 W1 | **live** |
| `verify_precompute_hf_fixture` | INIT-001 W2 | **live** (PASS or SKIP) |
| `verify_classify_fixture_intent` | INIT-001 W3 / INIT-003 W3 | **live** (PASS or SKIP; asserts capability + intent) |
| `verify_batch_benchmark_tsv` | INIT-001 W5 / INIT-002 W5 / INIT-003 W4 / INIT-004 W4 / INIT-006 W4 | **live** (PASS or SKIP; library `run_batch`; capability + timing + args header) |
| `verify_tui_app_boots` | INIT-002 W1 | **live** (headless Pilot) |
| `verify_tui_type_classify` | INIT-002 W2 / INIT-003 W4 / INIT-004 W4 / INIT-005 W4 / INIT-006 W4 | **live** (PASS or SKIP; capability + intent + timing + args labels; warm session) |
| `verify_tui_select_random` | INIT-002 W3 / INIT-003 W4 / INIT-004 W4 / INIT-005 W4 / INIT-006 W4 | **live** (PASS or SKIP; capability + intent + timing + args labels; warm session) |
| `verify_tui_batch_summary` | INIT-002 W4 / INIT-005 W4 | **live** (PASS or SKIP; warm session) |
| `verify_embedder_bakeoff` | INIT-008 W1 | **live** (PASS or SKIP; suite accuracy + embed_ms; decision report) |
| `verify_encoder_bakeoff_012` | INIT-012 W4 | **live** (PASS or SKIP; EN+IN+open-place; RSS; remain MiniLM; W4 report) |
| `verify_dual_open_acceptance_012` | INIT-012 W5 | **live** (PASS or SKIP classify if `VERIFY_HF=0`; extract always; dual/open floors; W5 report) |
| `verify_assistant_eval` | INIT-008 W2 | **live** (PASS or SKIP; suite intent/cap floors ≥90%/≥92%) |
| `verify_assistant_eval_in` | INIT-011 W5 | **live** (PASS or SKIP; IN suite floors ≥80%/≥85%; writes Dual-Acceptance W5) |
| `verify_llm_openai_compat` | INIT-008 W5 | **live** (PASS or SKIP; needs `LLM_PORT=openai_compat` + key) |
| `verify_extract_bakeoff` | INIT-010 W6 (extends W1) | **live** (PASS; regex always; hybrid+spacy when model present; W6 Decision report; `VERIFY_SPACY=0` → results-only nospacy artifact) |
| `verify_extract_baseline_in` | INIT-011 W1–W5 | **live** (PASS; regex-only on IN gold; default W5 acceptance floors overall ≥90% + strong-rule 100%, no W1–W3 clobber; `INIT011_IN_REPORT=w1\|w2\|w3` → prior reports) |
| `verify_extract_baseline_open_place` | INIT-012 W1/W3 | **live** (PASS; regex-only; default writes Open-Place-Progress W3; `INIT012_OPEN_PLACE_REPORT=w1` for baseline rewrite) |
| `verify_assistant_eval_open_place` | INIT-012 W1 | **live** (PASS or SKIP; MiniLM measure; fills classify section of Open-Place-Baseline W1; no floor) |
| `verify_full_bank_acceptance` | INIT-010 W6 | **live** (PASS or SKIP classify if `VERIFY_HF=0`; writes Full-Bank-Acceptance W6 report) |
| `verify_all` aggregator | all | **live** |
