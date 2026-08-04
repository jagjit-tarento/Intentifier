# INIT-INTENTIFIER-012 — India production NLU (hybrid on-device + soft-fail cloud)

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-012` |
| **Status** | **Done** — W0–W5 complete (S1–S6 Met) |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-011`](INIT-INTENTIFIER-011.md) (**Done** — Latin Hinglish vernacular; tiny gazetteer; dual IN suites; remain MiniLM + `regex`), [`INIT-INTENTIFIER-008`](INIT-INTENTIFIER-008.md) (**Done** — assistant suite + real LlmPort), [`INIT-INTENTIFIER-007`](INIT-INTENTIFIER-007.md) (**Done** — confidence gate `direct`/`ask`/`llm`) |
| **Board** | One issue / tip per wave after W0 |

**Type:** Raise Intentifier from **vernacular hygiene** (INIT-011) to **India production NLU**: on-device constrained fast path (small multilingual encoder candidate + fat place/name resolve) with **cloud structured LLM repair only on soft fails** — so open Indian place/name queries (e.g. `where is Gandhi Nagar?`) fill correct intent + destination without always-on LLM or Devanagari scope explosion.

**Constraint:** **Do not** add initiative-specific blocks to `AGENTS.md` (router row only). Keep Textual as the only user surface. **No** always-on LLM classify. **No** Indic NER / spaCy-as-India-NER default. Default `EXTRACT_ENGINE` remains **`regex`**. Core `make test` stays green **without** spaCy and **without** live cloud. Ask/clarify copy stays **English** this INIT (place-picker English labels OK). Cloud geocode/LLM are **opt-in** via env — Fake ports satisfy CI Done.

---

## Problem

INIT-011 closed Latin-Hinglish frames + tiny `gazetteer_in` + dual IN suites while remaining MiniLM + `regex`. Production Indian use still fails on **open place/name** queries that are outside authored synonym lists:

| Fault | Symptom |
|-------|---------|
| **Open place phrasing** | `where is Gandhi Nagar?` → wrong intent (`navigate_with_stops`), empty args, tiny top-3 margins (~0.63) |
| **Thin place graph** | Locality aliases / multi-city ambiguity not resolved; tiny gazetteer ≠ Maps-grade POI |
| **Encoder capacity** | English MiniLM weak on novel India-entity / code-mix paraphrases outside bank |
| **Soft-fail underused** | `route=llm` exists but production India path does not systematically repair structured `{intent,args}` on low margin / missing place |
| **Eval gap** | `assistant_eval_in` / IN gold prove Hinglish **frames**, not open POI / ambiguous locality / resolve accuracy |
| **Efficiency risk** | Naïve “always LLM / always cloud geocode” breaks Pi latency, cost, offline |

Demo miss is a **symptom**. Spec targets measurable open-place India readiness with a **hybrid** deployment posture.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Hybrid posture** | On-device constrained NLU default; cloud geocode/LLM **only** on soft fails / opt-in SKU |
| **PlaceResolve** | Port + fat gazetteer/local cache; optional cloud geocode; ambiguity → `ask` candidates |
| **Open-place hygiene** | Bank + cues + extract frames for `where is …?` / POI lookup → correct leaf + filled place |
| **Encoder bake-off** | Evaluate multilingual candidate(s) vs MiniLM; promote **only** if EN+IN floors + latency/RSS pass |
| **LLM structured repair** | Real `openai_compat` path returns schema-validated `{intent, args}` on `route=llm`; Fake remains CI |
| **India open suite** | Additive gold/eval for open places / ambiguity / contacts; EN + INIT-011 IN floors hold |
| **Traceability** | Spec / ADR-011 / contracts / as-built / tests / AGENTS Active aligned |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Surface | Textual only; no Typer; no initiative blocks in `AGENTS.md` |
| Deployment | **Hybrid** — on-device fast path; cloud repair/resolve **opt-in** (soft fail / connected SKU) |
| Fast path | Cues → classify → regex extract → PlaceResolve (local gazetteer/cache) → confidence gate |
| Soft path | Low margin / missing place → optional structured LLM repair; **abstain offline** (no LLM); PlaceResolve N → ask (no silent city) |
| Script | **Latin / romanized** remain primary; Devanagari **OOS** this INIT |
| Classify math | Unchanged hierarchy + cosine; encoder **may** promote after bake-off; no soft re-rank head |
| Extract | Default **`regex`**; grow frames + PlaceResolve; no Indic NER promote; spaCy stays opt-in |
| Place resolve | Alias → canonical; multi-match → `ask` (picker); optional `PLACE_RESOLVE_PORT` cloud/geocode |
| LLM repair | Structured JSON `{intent, args}` only; validate against bank leaf + arg schema before tool; no free-form execute — **W5 live** |
| Always-on LLM classify | **Forbidden** this INIT (ADR-007/011) |
| Ask / LLM system copy | **English remain** |
| Eval | Additive India **open-place** fixtures; do **not** replace EN or INIT-011 IN suites |
| EN floors | Hold intent ≥90% / capability ≥92% |
| INIT-011 IN floors | Hold classify ≥80%/≥85%; extract overall ≥90%; strong-rule exact 100% |
| Open-place floors | **W5 locked** — classify intent ≥90% excl. `navigate_with_stops`; extract exact ≥95%; wrong-tool ≤5% |
| Encoder promote | Only if bake-off clears floors **and** embed_ms/RSS budget (Pi report); else remain MiniLM — **W4 remain** (`paraphrase-multilingual-MiniLM-L12-v2` failed EN ≥90%) |
| Gazetteer | Grow beyond INIT-011 tiny table; still **not** full GeoNames in git — local cache + optional remote |
| Cara HTTP | Optional; FakeToolPort Done |
| ADR | [ADR-011](../adr/ADR-011-india-production-nlu.md) |

Profile: [00-service-profile](00-service-profile.md). Contracts: [03-data-contracts](03-data-contracts.md) §3 env, §7 gold/resolve, assistant eval.

---

## Target flow (India production path)

```text
[probe]   Latin utterance (Hinglish or EN + Indian place/name)
[have]    optional lexical cue → sticky intent escape
[have]    embed → classify (MiniLM or promoted multilingual after W4)
[have]    extract_args (regex default + open-place frames)
[have]    PlaceResolve (local gazetteer/cache; optional cloud geocode)
            → 0 match: leave missing / soft
            → 1 match: canonical place
            → N match: ask candidates (city bias if GPS/env set)
[have]    score → route
            → direct → ToolPort
            → ask → one clarify / place picker
            → llm → structured repair (cloud opt-in) → re-validate → tool or ask
[measure] EN + INIT-011 IN hold; open-place India suite reported separately
```

---

## Success criteria

| ID | Criterion | Wave |
|----|-----------|------|
| S1 | Spec + ADR-011 Accepted; contracts/profile/README/AGENTS/as-built Planned; Implementation-Plan stub | **W0** |
| S2 | Open-place India gold/eval + baseline miss report (Gandhi-Nagar-class); EN + INIT-011 IN suites still green | **W1 — Met** — see [Open-Place-Baseline W1](../reports/Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md) |
| S3 | PlaceResolve port + fat local gazetteer/cache; ambiguity → ask; units + Fake port green | **W2 — Met** |
| S4 | Open-place bank/cues/frames; destination/place fill on P0 open queries; regress suites hold | **W3 — Met** — ask-gold for ambiguous; `query`/`place_type` fill; see [Open-Place-Progress W3](../reports/Open-Place-Progress-INIT-INTENTIFIER-012-W3.md) |
| S5 | Multilingual encoder bake-off report; remain **or** promote with floors + latency/RSS | **W4 — Met** — remain MiniLM; see [Embedder-Bakeoff W4](../reports/Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md) |
| S6 | LLM structured repair on soft fails; dual/open acceptance; INIT Done; `make check` + `make test` green | **W5 — Met** — `{intent,args}` Fake+openai_compat; see [Dual-Open-Acceptance W5](../reports/Dual-Open-Acceptance-INIT-INTENTIFIER-012-W5.md) |

---

## Waves

| Wave | Scope |
|------|-------|
| **W0** | Spec + ADR-011 + contracts/profile/README/AGENTS/as-built Planned + Implementation-Plan stub |
| **W1** | Open-place India fixtures + baseline miss report (measure before fix) — **Done** (S2 Met) |
| **W2** | `PlaceResolve` port + fat gazetteer/local cache; ask-on-ambiguity — **Done** (S3 Met) |
| **W3** | `where is` / POI bank + cues + extract frames — **Done** (S4 Met; PlaceResolve assumed live from W2) |
| **W4** | Multilingual encoder bake-off vs MiniLM; remain or promote — **Done** (S5 Met; remain MiniLM) |
| **W5** | Structured LLM repair path + acceptance reports + ground-spec close — **Done** (S6 Met; INIT Done) |

**Suggested branch:** `feature/india-production-nlu-012`

---

## Out of scope

- Devanagari / multi-script TTS / Indic ASR packs
- Always-on LLM classify or always-on cloud geocode
- Indic NER / Hindi spaCy / transformer extract as default
- Full GeoNames dump committed to git
- Localized Hindi ask-merge / abstain / LLM system prompts
- Soft ML re-rank / fine-tune
- Flipping default `EXTRACT_ENGINE` to `hybrid` or `spacy`
- Web UI / HTTP multi-tenant service
- Live Cara **required** for Done

---

## Testing (Done bar per wave)

| Layer | Expectation |
|-------|-------------|
| Unit | PlaceResolve Fake; gazetteer grow; open-place frames; LLM repair JSON validate; FakeEmbedder where needed |
| Fixtures | EN + INIT-011 IN unchanged as regress; open-place fixtures additive |
| Live verify | Skip-or-pass HF/LLM/geocode when env off; `VERIFY_SPACY=0` must not fail core |
| Gate | `make check` && `make test` green before wave Done |

Feature map: [`tests/README.md`](../../../tests/README.md) — update each wave.

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-08-04 | **W0 Accepted** — India production NLU hybrid INIT; ADR-011 Accepted |
| 0.2 | 2026-08-04 | **W1 Done** — open-place gold/eval + baseline report; S2 Met |
| 0.3 | 2026-08-04 | **W2 Done** — PlaceResolvePort + fat aliases + thin ask hook; S3 Met |
| 0.4 | 2026-08-04 | **W3 Done** — open-place bank/cues/`kahan hai` frames; ask-gold; S4 Met |
| 0.5 | 2026-08-04 | **W4 Done** — multilingual bake-off remain MiniLM (EN floors); S5 Met |
| 0.6 | 2026-08-04 | **W5 Done** — `{intent,args}` repair; dual/open acceptance; INIT Done |
