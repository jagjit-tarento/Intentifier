# INIT-INTENTIFIER-010 — Full-bank extract reliability (production path)

| Field | Value |
|-------|-------|
| **Initiative** | `INIT-INTENTIFIER-010` |
| **Status** | **Done** — W0–W6 (S1–S7 Met); default `EXTRACT_ENGINE` remains **`regex`** (W6 remain — RSS over budget) |
| **delivery_model** | `waves` |
| **Depends on** | [`INIT-INTENTIFIER-009`](INIT-INTENTIFIER-009.md) (**Done** — spaCy opt-in; default `regex`), [`INIT-INTENTIFIER-008`](INIT-INTENTIFIER-008.md) (**Done** — assistant suite + type platform) |
| **Board** | One issue / tip per wave after W0 |

**Type:** Make Intentifier a **well-rounded** vehicle-assistant probe across **all** capabilities and leaves: fair extract measurement (incl. ASR-style gold + false-complete), bank hygiene, **structured** slots for tool-critical free-text intents, **regex-first** extract with optional spaCy-on-miss (`hybrid`), validators, multi-turn ask-merge, and a full-bank acceptance bar — without promoting spaCy-first or always-on LLM classify.

**Constraint:** **Do not** add initiative-specific blocks to `AGENTS.md` (router row only). Keep Textual as the only user surface. **No** soft ML re-rank / always-on LLM classify. **No** `md`/`lg`/`trf` spaCy models. Core `make test` stays green **without** spaCy installed. Live Cara HTTP remains optional (FakeToolPort = CI Done). Default `EXTRACT_ENGINE` remains **`regex`** after W6 Pi gate (**remain** — see [Extract-Bakeoff W6](../reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md)); `hybrid` stays opt-in.

---

## Problem

INIT-006–009 delivered schemas, type fillers, confidence routing, and opt-in spaCy-first extract. Product faults remain for production:

| Fault | Symptom |
|-------|---------|
| **Measurement bias** | `args_gold.tsv` is regex-aligned / clean-text; no ASR-style gold; no **false-complete** metric |
| **spaCy-first short-circuit** | Opt-in spaCy returns wrong entity → regex never runs; bake-off lost vs regex |
| **Blob schemas** | e.g. `music_play` only `query: text` — cannot emit track / artist / platform |
| **`args: (none)` confusion** | Zero-arg intents (26) correctly empty vs extract-miss empty look the same in TUI |
| **Uneven depth** | Strong rules rich for 3 intents; ~15 single-text stubs; thin gold on most leaves |
| **Classify → extract cascade** | Thin paraphrases / collisions → wrong schema → empty or wrong args |
| **Single-shot ask** | Incomplete slots do not merge a follow-up turn |
| **Unsafe complete** | Filled-but-wrong can still look “complete” and reach `direct` |

Demo ask (“play X by Y on Spotify”) and empty args on controls are **symptoms**. Spec targets **full bank** readiness with production extract order and recovery.

---

## Goals

| Goal | Outcome |
|------|---------|
| **Fair gold** | Clean regression gold kept; **ASR-style** gold added; report exact / completeness / **false-complete** / `extract_ms` |
| **Engine order** | Production path = **regex-first**; spaCy only on **miss** (`hybrid`); keep legacy `spacy` (spaCy-first) for bake-off only |
| **Structured slots** | Tool-critical free-text intents (music first, then prioritized stubs) get schema fields matching tool needs |
| **Validators** | Reject garbage fills → `missing_required` / lower strength (never confident wrong `direct`) |
| **Ask-merge** | Incomplete → ask → user reply merges → re-extract → re-route |
| **Full-bank bar** | Per-capability classify + extract floors; zero-arg documented OK; TUI distinguishes zero-arg vs miss |
| **spaCy promote** | Default stays `regex` unless **hybrid** beats regex on ASR completeness **and** Pi p95/RSS gates; no regress on clean strong-rule gold |
| **Traceability** | Spec / ADR-009 / contracts / as-built / tests / AGENTS Active aligned |

---

## Locked decisions (product)

| Decision | Choice |
|----------|--------|
| Surface | Textual only; no Typer; no initiative blocks in `AGENTS.md` |
| Classify | Unchanged math (MiniLM + hard hierarchy); hygiene + paraphrases in-scope |
| Strong rules | `navigate_direct`, `distance`, `set_reminder` stay regex SSOT |
| `EXTRACT_ENGINE` | `regex` (default) \| `hybrid` (regex then spaCy-on-miss) \| `spacy` (legacy spaCy-first; bake-off / debug) |
| spaCy model | `en_core_web_sm` only; optional dep; CI without spaCy |
| spaCy scope | place / clock_or_datetime / contact fillers only (not `text` query blobs) |
| Music (W3 minimum) | `music_play`: add `track` (required unless `query` filled), `artist` optional, `platform` optional; keep `query` as vague-request fallback — exact constraint group locked in contracts §7 |
| Other stubs | Prioritize by tool criticality after music: at least `make_call` (contact), then podcast/live_data as Spec wave notes; not all 15 must split in W3 |
| Incomplete | `missing_required` ⇒ never `direct` (ADR-006) |
| Ask-merge | **In scope** this INIT (supersedes INIT-008 OOS for this item) |
| Cara HTTP | Optional; FakeToolPort Done; arg keys documented for live align |
| Default flip | Only after W6 gate on **Pi**; Mac timings informative only |
| ADR | [ADR-009](../adr/ADR-009-extract-reliability.md) |

Profile: [00-service-profile](00-service-profile.md). Contracts: [03-data-contracts](03-data-contracts.md) §3 env, §7 schemas/gold, §8 route/ask-merge.

---

## Target extract + route flow

```text
[probe]   utterance
[have]    embed → classify → Prediction
[have]    extract_args(intent_id):
            if strong-rule intent → regex rules
            else type fillers:
              regex first
              if miss and EXTRACT_ENGINE in {hybrid, spacy}:
                hybrid → spaCy on miss only
                spacy  → spaCy first then regex (legacy)
              validators → may clear bad fills / mark missing
[have]    score → route ∈ {direct, llm, ask, abstain}
[branch]  missing_required → llm (may ask)
          ask → wait user reply → merge into utterance/slots → re-extract → re-route (W5)
          direct → ToolPort
          abstain → clarify; no tool
[present] TUI: args line distinguishes zero-arg vs filled vs miss
```

---

## Success criteria

| ID | Criterion | Wave |
|----|-----------|------|
| S1 | Spec + ADR-009 Accepted; contracts/env/`EXTRACT_ENGINE` values documented; trackers list Active INIT-010 | **W0** |
| S2 | ASR-style gold fixture + false-complete in bake-off/report; clean `args_gold` still green; TUI zero-arg vs miss display | **W1 — Met** |
| S3 | Bank hygiene: thin/collision leaves paraphrased; assistant_eval capability floors Met (floors locked in W2 plan: intent ≥90% / capability ≥92%) | **W2 — Met** — see [Bank-Hygiene-INIT-INTENTIFIER-010-W2.md](../reports/Bank-Hygiene-INIT-INTENTIFIER-010-W2.md) |
| S4 | `music_play` structured schema + regex-first fill + gold; ≥1 other high-value stub improved (default: `make_call`); FakeToolPort asserts keys | **W3 — Met** |
| S5 | Validators + strength/unused_spans policy; `hybrid` engine wired; units without spaCy still pass | **W4 — Met** |
| S6 | Ask-merge multi-turn on Type (and Select if shared session path); llm repair still for residual missing | **W5 — Met** (Type-only; Select deferred) |
| S7 | Full-bank acceptance report (per-capability); hybrid vs regex bake-off on Pi; default remain-or-promote documented; INIT Done; `make check` + `make test` green | **W6 — Met** — remain `regex` ([bake-off](../reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md); [acceptance](../reports/Full-Bank-Acceptance-INIT-INTENTIFIER-010-W6.md)) |

**Hybrid promote-default gate (W6):** On ASR gold, `hybrid` completeness ≥ `regex` **and** false-complete ≤ `regex`; no regress on clean strong-rule exact 100%; p95 `extract_ms` / RSS within budgets locked in W6 plan on Pi. Else remain default `regex`, keep `hybrid` opt-in.

---

## Waves

| Wave | Scope |
|------|-------|
| **W0** | Spec + ADR-009 + contracts/profile/README/AGENTS/as-built Planned + Implementation-Plan stub |
| **W1** | ASR gold + false-complete metrics + bake-off harness + TUI args display clarity |
| **W2** | Intent bank paraphrase / collision hygiene + suite remeasure |
| **W3** | Structured schemas + regex patterns + gold (`music_play` + prioritized stub) — **Done** (S4 Met) |
| **W4** | Validators + `hybrid` EXTRACT_ENGINE + units — **Done** (S5 Met) |
| **W5** | Ask-merge dialogue + re-extract/re-route — **Done** (S6 Met; Type-only) |
| **W6** | Full-bank acceptance + Pi bake-off + promote/remain + ground-spec — **Done** (S7 Met; remain `regex`) |

**Suggested branch:** `feature/extract-reliability-010`

---

## Out of scope

- spaCy for classify or soft ML re-rank
- Larger spaCy models (`md`/`lg`/`trf`)
- Requiring spaCy or live Cara/LLM for CI Done
- Replacing strong-rule modules with spaCy
- Always-on LLM extract for every slot
- Web UI / HTTP multi-tenant service
- Absolute latency SLOs failing CI (report-only budgets OK)

---

## Testing (Done bar per wave)

| Layer | Expectation |
|-------|-------------|
| Unit | FakeEmbedder / gold / fillers / route / ask-merge state; spaCy tests skip or gate when model missing |
| Live verify | Extend `verify_extract_bakeoff` / assistant_eval as waves land; `VERIFY_SPACY=0` must not fail core |
| Gate | `make check` && `make test` green before wave Done |

Feature map: [`tests/README.md`](../../../tests/README.md) — update each wave.

---

## Revision

| Ver | Date | Note |
|-----|------|------|
| 0.1 | 2026-07-30 | **W0 Accepted** — full-bank extract reliability INIT; ADR-009 Accepted |
| 0.2 | 2026-07-30 | **W1 Done** — ASR gold + false-complete bake-off + TUI `(zero-arg)`; S2 Met |
| 0.3 | 2026-07-30 | **W2 Done** — thin-list paraphrases + assistant_eval 100%/100%; S3 Met |
| 0.4 | 2026-07-30 | **W3 Done** — structured `music_play` + `make_call` gold/FakeToolPort keys; S4 Met |
| 0.5 | 2026-07-30 | **W4 Done** — `hybrid` engine + enum validators; unused_spans remain empty; S5 Met |
| 0.6 | 2026-07-30 | **W5 Done** — Type ask-merge (1 follow-up, sticky intent, merge C); Select deferred; S6 Met |
| 0.7 | 2026-07-31 | **W6 Done** — Pi hybrid bake-off remain (RSS); full-bank acceptance; INIT Done; S7 Met |
