# INIT-INTENTIFIER-011 — Indian vernacular readiness (Latin Hinglish)

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-011` |
| **Status** | **Done** — W0–W5; S1–S6 Met |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-010`](INIT-INTENTIFIER-010.md) (**Done** — extract reliability; default `regex`), [`INIT-INTENTIFIER-008`](INIT-INTENTIFIER-008.md) (**Done** — assistant suite + cues) |
| **Board** | One issue / tip per wave after W0 |

**Type:** Make Intentifier **Latin / romanized Hinglish–friendly** for Indian **names**, **places**, and common vernacular frames on the vehicle-assistant path: dual IN gold + classify suite, tiny gazetteer/alias normalize, regex synonym frames (fillers + strong rules), bank paraphrases + high-precision cues — **without** a new embedder, Indic NER, Devanagari, or flipping default `EXTRACT_ENGINE`.

**Constraint:** **Do not** add initiative-specific blocks to `AGENTS.md` (router row only). Keep Textual as the only user surface. **No** soft ML re-rank / always-on LLM classify. **No** new spaCy / Indic NER / multilingual embedder in this INIT. Core `make test` stays green **without** spaCy. Default `EXTRACT_ENGINE` remains **`regex`**. Ask/clarify / LLM system prompts stay **English**.

---

## Problem

INIT-006–010 delivered schemas, type fillers, hybrid extract, ask-merge, and full-bank acceptance. The bank is **India-entity flavored English** (cities/POIs in examples) but **not vernacular-ready**. Production faults for Indian voice:

| Fault | Symptom |
|-------|---------|
| **English-only extract frames** | `le chalo Indiranagar`, `Neha ko call karo`, `Cubbon Park ke paas`, `mysore se bangalore` → empty / wrong args |
| **No place alias layer** | Bangalore↔Bengaluru, Bombay↔Mumbai, locality spelling drift — raw span only |
| **Contact honorifics / frames** | `Neha ji`, kinship (`papa`/`bhai`) miss or leak into contact value |
| **Clock vernacular** | `kal subah`, `shaam ko 5 baje`, 24h / spaced ASR times miss on regex path |
| **Classify cascade** | Hinglish paraphrases absent → wrong intent → wrong schema |
| **English-only cues** | High-precision escape hatch does not cover vernacular P0 phrases |
| **Measurement gap** | `args_gold` / `assistant_eval` prove EN(+entity), not Hinglish |
| **spaCy India NER** | `en_core_web_sm` often mis-tags Indian GPEs/names — must not be the IN path |

Demo asks in Hinglish are **symptoms**. Spec targets **measurable** Latin-Hinglish readiness on P0/P1 leaves with dual EN/IN gates.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Fair IN gold** | Separate clean + ASR IN extract fixtures; baseline then improve; EN gold still green |
| **Gazetteer path** | Tiny IN place/contact alias + honorific strip on **regex** default path |
| **Vernacular frames** | Place / contact / clock fillers + nav/distance/reminder strong-rule synonyms |
| **Classify hygiene** | Romanized Hinglish paraphrases on P0/P1; re-precompute; cues for high-precision P0 |
| **Dual suites** | EN `assistant_eval` floors hold; new `assistant_eval_in` + IN extract floors |
| **No model churn** | Remain MiniLM + `regex` default; hybrid opt-in unchanged; no Indic NER promote |
| **Traceability** | Spec / ADR-010 / contracts / as-built / tests / AGENTS Active aligned |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Surface | Textual only; no Typer; no initiative blocks in `AGENTS.md` |
| Script | **Latin / romanized Hinglish only** — Devanagari **OOS** this INIT |
| Classify | Unchanged math (MiniLM + hard hierarchy); bank paraphrases + cues in-scope |
| Extract mechanism | **Regex + tiny gazetteer/aliases** on default path; no new NER/embedder |
| Place normalize | Post-capture alias → **canonical** form (documented table); gold expects canonical |
| Contact normalize | Strip honorifics (`ji`, `sir`, `madam`); phones opaque (`+91…`) |
| Strong rules | `navigate_direct`, `distance`, `set_reminder` stay regex SSOT; gain synonym frames |
| `EXTRACT_ENGINE` | Unchanged: default `regex`; `hybrid` / `spacy` opt-in; gazetteer runs for regex path |
| Hybrid policy | Gazetteer / regex **before** spaCy; do not treat spaCy as India NER |
| Ask / LLM copy | **English remain** this INIT |
| Eval | Dual suites — do **not** replace EN `assistant_eval` / clean `args_gold` |
| EN floors | Hold intent ≥90% / capability ≥92% (no EN floor raise this INIT) |
| IN floors | Classify intent ≥80% / capability ≥85%; extract overall ≥90% both suites; strong-rule exact 100% (Implementation Plan W5) |
| Priority leaves | **P0:** `navigate_direct`, `distance`, `set_reminder`. **P1:** traffic/transit, places search, `music_play`, `make_call`, current/rain weather. **P2** if budget: short vehicle/media/climate |
| Gazetteer size | Cap ~100–300 place alias rows + small honorific/kinship lists — **not** full GeoNames |
| Cara HTTP | Optional; FakeToolPort Done |
| ADR | [ADR-010](../adr/ADR-010-indian-vernacular.md) |

Profile: [00-service-profile](00-service-profile.md). Contracts: [03-data-contracts](03-data-contracts.md) §3, §7 gold/gazetteer, assistant eval.

---

## Target flow (IN path)

```text
[probe]   Latin Hinglish utterance
[have]    optional lexical cue (P0 high-precision) → sticky intent escape
[have]    embed → classify (bank includes Hinglish paraphrases)
[have]    extract_args:
            strong-rule intents → EN + Hinglish synonym regex
            else type fillers → EN + Hinglish frames
            post-clean → gazetteer alias / honorific strip (canonical)
            validators unchanged (enum clear, etc.)
[have]    score → route (ask-merge English copy unchanged)
[measure] EN suites hold; IN extract + assistant_eval_in reported separately
```

---

## Success criteria

| ID | Criterion | Wave |
|----|-----------|------|
| S1 | Spec + ADR-010 Accepted; contracts/profile/README/AGENTS/as-built Planned; Implementation-Plan stub | **W0** |
| S2 | IN extract gold (clean + ASR) + baseline miss report; EN clean gold still green | **W1 — Met** — see [Extract-Baseline-IN W1](../reports/Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md) |
| S3 | Gazetteer + place/contact/clock Hinglish frames on regex path; units green | **W2 — Met** — see [Extract-Progress-IN W2](../reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W2.md) |
| S4 | Strong-rule nav/distance/reminder synonym frames; EN + IN strong-rule exact hold | **W3 — Met** — see [Extract-Progress-IN W3](../reports/Extract-Progress-IN-INIT-INTENTIFIER-011-W3.md) |
| S5 | P0/P1 bank paraphrases + Hinglish cues; re-precompute; EN assistant_eval floors hold | **W4 — Met** — EN eval intent 96.5% / capability 98.2% (floors ≥90%/≥92%) |
| S6 | `assistant_eval_in` + IN extract floors Met; hygiene/bake-off reports; INIT Done; `make check` + `make test` green | **W5 — Met** — see [Dual-Acceptance W5](../reports/Dual-Acceptance-INIT-INTENTIFIER-011-W5.md) |

---

## Waves

| Wave | Scope |
|------|-------|
| **W0** | Spec + ADR-010 + contracts/profile/README/AGENTS/as-built Planned + Implementation-Plan stub |
| **W1** | `args_gold_in.tsv` + `args_gold_asr_in.tsv` + baseline miss report — **Done** (S2 Met) |
| **W2** | `gazetteer_in` + filler frames (place/contact/clock) on regex path — **Done** (S3 Met) |
| **W3** | Strong-rule synonym frames (navigate / distance / reminder) — **Done** (S4 Met) |
| **W4** | Bank paraphrases P0/P1 + Hinglish cues + re-precompute; EN eval remeasure — **Done** (S5 Met) |
| **W5** | `assistant_eval_in` + dual acceptance reports + ground-spec close — **Done** (S6 Met) |

**Suggested branch:** `feature/indian-vernacular-011`

---

## Out of scope

- Devanagari / multi-script TTS
- Localized ask-merge / abstain / LLM system prompts
- Indic transformers, fine-tune, soft re-rank, always-on LLM classify
- Multilingual embedder swap (follow-on INIT only if W5 still fails hard)
- Indic NER / larger spaCy models / spaCy-for-classify
- Full GeoNames dump; all 63 intents vernacular-complete
- Flipping default `EXTRACT_ENGINE` to `hybrid`
- Web UI / HTTP multi-tenant service

---

## Testing (Done bar per wave)

| Layer | Expectation |
|-------|-------------|
| Unit | Gazetteer normalize; filler/strong-rule Hinglish frames; cue precision; FakeEmbedder where classify units need it |
| Fixtures | EN gold/eval unchanged as regress; IN fixtures additive |
| Live verify | Extend bake-off / assistant_eval paths for IN fixtures as waves land; `VERIFY_SPACY=0` must not fail core |
| Gate | `make check` && `make test` green before wave Done |

Feature map: [`tests/README.md`](../../../tests/README.md) — update each wave.

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-08-03 | **W0 Accepted** — Indian vernacular (Latin Hinglish) INIT; ADR-010 Accepted |
| 0.2 | 2026-08-03 | **W1 Done** — IN gold + regex baseline report; surface-form gold; S2 Met |
| 0.3 | 2026-08-03 | **W2 Done** — gazetteer + Hinglish filler frames; canonical IN gold (EN-aligned cities); S3 Met |
| 0.4 | 2026-08-03 | **W3 Done** — strong-rule Hinglish frames; IN strong-rule exact 100%; S4 Met |
| 0.5 | 2026-08-03 | **W4 Done** — P0/P1 Hinglish bank + P0 cues; re-precompute; EN floors hold; S5 Met |
