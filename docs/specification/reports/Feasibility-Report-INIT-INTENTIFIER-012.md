# Feasibility report — INIT-INTENTIFIER-012 W4

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-012 |
| Wave | **W4** (multilingual encoder bake-off; S5) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-012.md`](../product/INIT-INTENTIFIER-012.md) |
| ADR | [`docs/specification/adr/ADR-011-india-production-nlu.md`](../adr/ADR-011-india-production-nlu.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 — multilingual encoder bake-off **Planned** W4 |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-012.md`](Implementation-Plan-INIT-INTENTIFIER-012.md) — `active_wave: W4` (stub only) |
| Prior | W3 **Done** @ `8319823` — open-place bank/cues/frames; S4 Met; open-place classify intent **93.3%** / cap **100%** (MiniLM) |
| Prior bake-off | [Embedder-Bakeoff INIT-008](Embedder-Bakeoff-INIT-INTENTIFIER-008.md) — keep MiniLM; EN `bge`/`gte` failed Pi latency |
| Repo | Intentifier |
| Date | 2026-08-04 |
| Branch | `feature/india-production-nlu-012` |

## Summary

**W4 is buildable** by cloning the INIT-008 embedder bake-off harness (`verify_embedder_bakeoff` + per-model temp centroids via `HfEmbedder(model_id)`) and extending it for **multilingual** candidate(s) against MiniLM on EN + INIT-011 IN + open-place suites, with **latency + RSS** gates and a remain-or-promote decision report. Pluggable HF path already accepts any sentence-transformers id; promote is env + re-precompute only. **0 Critical.** Must lock before implement: candidate model id(s), promote gates (EN/IN floors + open-place bar + embed_ms/RSS numbers), and whether W4 Done allows **remain MiniLM** without code churn beyond the report.

**Findings:** 15 total (0 Critical, 7 Should fix, 4 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Tip | W3 deliver `8319823`; clean tree | `git log -1`; `git status` |
| Default embedder | `hf` + `sentence-transformers/all-MiniLM-L6-v2` | `.env.example` L4–5; contracts §3 |
| HF embedder | Any ST `model_id`; probes dim; no model allowlist | `src/intentifier/embedders/hf.py` |
| Artifacts | schema 2; refuse on embedder/model/hash mismatch; stores `embedding_dim` | `artifacts.py` L71–74, L129+ |
| INIT-008 bake-off | MiniLM vs `bge-small-en` / `gte-small` on EN suite only; **keep MiniLM** | `tests/verify/verify_embedder_bakeoff.py` L28–33; report 2026-07-29 |
| Bake-off gates (008) | mean ≤1.5× MiniLM; p95 ≤150 ms; promote if intent +≥2 pp | `verify_embedder_bakeoff.py` L35–38 |
| Pi reality | MiniLM p95 **270.5 ms** already > absolute 150 ms; candidates slower | Embedder-Bakeoff-008 L36–38 |
| RSS pattern | **extract** bake-off only (`ru_maxrss`, ≤512 MiB); **not** in embedder bake-off | `verify_extract_bakeoff.py` L190–192; Extract-Bakeoff-010-W6 |
| Suites | EN 48+header; IN 26; open-place 15 classify | `assistant_eval*.tsv` |
| Open-place classify (W3) | intent 93.3% / cap 100% MiniLM; 1 miss `navigate_with_stops` | Open-Place-Progress W3 L40–53 |
| EN / IN floors | EN intent ≥90% / cap ≥92%; IN ≥80% / ≥85% | `verify_assistant_eval.py` L18–19; `verify_assistant_eval_in.py` L25–26 |
| As-built | W4 row **Planned** | `implementation-status.md` L63 |
| Contracts | Multilingual bake-off **Planned** W4 | `03-data-contracts.md` L442 |
| Plan W4 | Stub one-liner | Implementation-Plan L198–202 |
| CI | Unit pytest; HF verify skip-or-pass | Spec L13–14; `tests/README.md` |
| Unit / verify | `test_embedders.py` (mocked); `verify_embedder_bakeoff` in `verify_all` | `tests/unit/`; `verify_all.py` L17 |

## Traceability matrix (W4 / S5)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S5 / W4 | Multilingual encoder bake-off vs MiniLM | Bake-off exists but candidates are **English** bge/gte | FakeEmbedder elsewhere; no ML unit bake-off | `verify_embedder_bakeoff` (EN only) | **partial** — harness exists; multilingual gap |
| S5 / W4 | Remain **or** promote with floors + latency/RSS | Promote decision logic exists; **no RSS**; floors = EN suite Δ only | — | 008 script | **partial** |
| Spec L41 / L67 | EN+IN floors must hold on promote | IN / open-place **not** in bake-off loop | — | separate `verify_assistant_eval*` | **gap** |
| Spec L67 | embed_ms/RSS budget (Pi report) | embed_ms yes; RSS absent in embedder verify | `test_extract_promote` RSS for extract | extract bake-off only | **gap** (RSS) |
| ADR-011 L24 / L44 | Candidate set small (1–2); multilingual | No multilingual model id in Spec/plan/code | — | — | **gap** |
| Promote path | Update default model + artifacts if win | `.env.example` + committed artifacts; hash refuse works | `test_artifacts` | `verify_precompute_hf_fixture` | **exists** (ops) |
| Classify math | Unchanged hierarchy + cosine | `classify` unchanged | `test_classify` | suite verifies | **exists** |
| Soft re-rank | Forbidden | none | — | — | **exists** (OOS) |
| Spec L66 | Open-place floors lock after W1 → W5 | Still unlocked; W3 report-only | — | open-place verifies report-only | **drift** vs “floors” wording in S5 |
| W3 posture | Bake-off on improved open-place leaf | W3 Done; MiniLM already 93.3% open-place | — | open-place classify | **exists** (dep Met) |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Multilingual candidate(s) unlocked.** Spec/ADR require “multilingual candidate(s)” / “1–2” but name no HF ids. INIT-008 candidates are English-only and already failed Pi latency — unsuitable as W4 set. | Spec L41, L104; ADR-011 L24, L44; `verify_embedder_bakeoff.py` L29–33 |
| SF2 | F10 | **Promote gates unlocked for W4.** Spec says “floors + latency/RSS” without numeric embed_ms multiplier, absolute p95, RSS MiB, or open-place Δ / hold bar. Reusing 008’s absolute p95 ≤150 ms is already failed by MiniLM on this Pi. | Spec L67, L104; Embedder-Bakeoff-008 L36; ADR-007 absolute ceiling |
| SF3 | F3 / F8 | **Suite scope incomplete.** Current bake-off measures only `assistant_eval.tsv`. Spec promote requires EN **and** IN floors; India wave also needs open-place classify reported (even if report-only floors). | Spec L64–65, L67; `verify_embedder_bakeoff.py` L22–23 |
| SF4 | F6 | **Plan W4 not executable.** Need REQ/TASK/FILE/TEST + locked candidate list + gates (like W3 plan) before implement. | Implementation-Plan L198–202; revision 0.7 only flips `active_wave` |
| SF5 | F10 | **S5 “floors” vs W5 open-place floor lock.** Spec L66 defers open-place numeric floors to W5; S5 still says “floors + latency/RSS”. Need explicit W4 floor set: EN+IN hard hold; open-place report / hold-W3 / or early lock. | Spec L66 vs L104 |
| SF6 | F6 / F3 | **Report clobber risk.** `verify_embedder_bakeoff` writes `Embedder-Bakeoff-INIT-INTENTIFIER-008.md`. W4 must use a new path (e..g. `Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md`) and leave 008 untouched. | `verify_embedder_bakeoff.py` L23–25; Dual-Acceptance-011 pattern |
| SF7 | F5 / F10 | **Remain-as-Done path under-specified.** ADR allows remain MiniLM; S5 allows remain **or** promote. Confirm W4 Done = decision report + gate run with default unchanged if remain — no forced promote. | Spec L104; ADR-011 L24 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Extend or fork bake-off verify: MiniLM baseline + 1–2 multilingual ids; per-model temp centroids; EN (`verify_assistant_eval` floors) + IN (`verify_assistant_eval_in`) + open-place suite metrics; `VERIFY_HF=0` SKIP. | Spec L142–145; existing suite verifies |
| V2 | F8 | Add RSS peak measurement to encoder bake-off (reuse extract bake-off `ru_maxrss` pattern); lock budget (likely ≤512 MiB unless PM amends). | `verify_extract_bakeoff.py` L190+; Spec L67 |
| V3 | F3 | On promote: re-precompute committed artifacts; update `.env.example` `EMBEDDING_MODEL`; remeasure EN/IN/open-place; do not flip `EXTRACT_ENGINE`. | contracts L168; Spec L58 |
| V4 | F4 / F7 | Units stay FakeEmbedder / mocked HF env; no live model download in CI. Decision/gate math can unit-test like `test_extract_promote`. | Spec L142; `test_extract_promote.py`; `test_embedders.py` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | No multilingual model wiring beyond generic `HfEmbedder(model_id)`. | `hf.py` L18–23 |
| G2 | F11 | Open-place headroom small after W3 (93.3% intent) — multilingual may win on soft fails / margin quality more than top-1; wrong-tool / margin metrics optional for W4. | Open-Place-Progress W3 L46–53 |
| G3 | F11 | Multilingual MiniLM-class models often larger dim / slower on Pi — latency/RSS likely force **remain** (same class of outcome as 008). | Embedder-Bakeoff-008; ADR-011 L44 |
| G4 | F9 | Contracts §7 W4 row still Planned — flip to live when bake-off report lands. | `03-data-contracts.md` L442 |

## Impact surface (W4)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Bake-off verify | Extend/fork `tests/verify/verify_embedder_bakeoff.py` **or** new `verify_embedder_bakeoff_in.py` / `verify_encoder_bakeoff_012.py` | `VERIFY_HF=0\|1`; `verify_all` entry |
| Decision report | `docs/specification/reports/Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md` (new; do not clobber 008) | raw JSON under `results/` |
| Gate helpers | Optional shared promote policy (accuracy + latency + RSS) | `tests/unit/test_extract_promote.py`-style |
| Promote (only if win) | `.env.example` `EMBEDDING_MODEL`; committed `artifacts/`; as-built / contracts / profile | `verify_precompute_hf_fixture`; EN/IN/open-place verifies |
| Docs | Spec S5 Met note; contracts §7 live; as-built W4; tests/README; plan tip | trackers |
| **Out of W4** | LLM structured repair (W5); PlaceResolve redesign; GeoNames; Devanagari; always-on LLM; `EXTRACT_ENGINE` flip; soft re-rank | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Absolute p95 ≤150 ms from ADR-007 / 008 is already violated by MiniLM on Pi | Lock W4 latency as **relative** to MiniLM (e.g. ≤1.5× mean and ≤1.5× p95) **or** document absolute ceiling as aspirational / host-noted |
| A2 | Multilingual candidate fails RSS/latency → remain | Spec/ADR already allow remain; Done = report + remain |
| A3 | Measuring only EN suite promotes a model that regresses IN | Require IN floors in promote AND of gates |
| A4 | Clobbering 008 bake-off report | Separate 012-W4 report path |
| A5 | Dim change breaks old centroids silently | Existing hash/model refuse; always re-precompute per model in bake-off and on promote |
| A6 | Large candidate download / hub time on Pi | Cap to 1–2 models; cache ST models locally; skip-or-pass CI |
| A7 | Treating W3 open-place 93.3% as promote target Δ | Prefer hold ≥ W3 intent (or report-only Δ) + EN/IN floors; avoid requiring +2 pp on n=15 |

## Recommended spec / plan edits

- Spec S5 / locked decisions: name candidate HF id(s) (1–2 multilingual) **or** explicitly defer naming to Implementation Plan with silent default.
- Spec S5: define W4 floor set — EN ≥90%/≥92%, IN ≥80%/≥85%, open-place = hold W3 / report-only / early numeric lock.
- Spec / plan: lock latency (relative vs absolute) and RSS MiB for encoder promote.
- Implementation Plan: expand W4 executable REQ/TASK/FILE/TEST + silent defaults; tip SHA placeholder.
- Contracts / as-built: remain Planned until report lands; note remain-or-promote.
- Do **not** edit Embedder-Bakeoff-008 or INIT-011 Dual-Acceptance reports.

## Recommended silent defaults (if PM defers)

| Topic | Default |
|-------|---------|
| Candidates | **1 primary:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (same ST family, multilingual); optional 2nd only if PM adds (keep ADR “1–2”) |
| Baseline | Remain `all-MiniLM-L6-v2` |
| Suites | EN `assistant_eval` + IN `assistant_eval_in` + open-place `assistant_eval_open_place` (all reported) |
| Promote AND | EN floors hold; IN floors hold; open-place intent ≥ W3 measured (93.3%) **or** no regress vs MiniLM on same run; latency mean ≤1.5× MiniLM **and** p95 ≤1.5× MiniLM p95 on same host; peak RSS ≤512 MiB |
| Absolute 150 ms | **Report-only** note (MiniLM already fails on Pi); do not use as sole disqualify if relative gate passes |
| Accuracy Δ | Do **not** require +2 pp on open-place n=15; EN suite optional Δ ≥0 pp (floors more important than beating MiniLM by 2 pp) |
| Remain | Valid Done outcome; no `.env` / artifact change |
| Report | `Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md`; leave 008 untouched |
| CI | `VERIFY_HF=0` SKIP; no new unit network; optional unit tests for gate pure functions |
| Scope | No LLM repair; no PlaceResolve changes; no bank churn unless collision from re-precompute only |

## PM questions

### Blocking

1. **Candidate set:** Confirm W4 multilingual HF id(s) — **(A)** `paraphrase-multilingual-MiniLM-L12-v2` only (recommended), **(B)** that plus a second id (which?), or **(C)** different primary?
2. **Promote gates:** Accept silent defaults above (EN+IN floors + open-place hold/no-regress + ≤1.5× MiniLM latency + RSS ≤512 MiB; absolute 150 ms report-only), or specify alternate numbers?
3. **Open-place bar in W4:** **(A)** hold ≥ MiniLM-on-same-run / ≥ W3 93.3% (recommended), **(B)** report-only open-place in bake-off (EN+IN only gate promote), or **(C)** lock a new numeric open-place floor now (what %)?

### Defer

1. Fork new verify module vs extend `verify_embedder_bakeoff` with INIT/env flags?
2. Record wrong-tool / margin histograms in W4 report, or defer quality nuance to W5 acceptance?
3. Commit promoted artifacts in the same W4 PR if promote wins, or tip-SHA follow-up?
4. Optional second host (non-Pi) bake-off appendix, or Pi-only decision host?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W3 tip; MiniLM default; 008 harness + Pi latency history documented |
| F2 Spec → service map | PASS | `HfEmbedder` + artifacts + classify path exist; multilingual is config not new module |
| F3 Spec → verify map | FAIL | Bake-off EN-only; no RSS; report path tied to 008; IN/open-place not in loop |
| F4 Spec → unit map | PASS | Mocked embedders + promote-gate unit pattern available |
| F5 As-built drift | PASS | W4 Planned aligned; no false Done claim |
| F6 Docs drift | FAIL | Plan W4 stub; S5 floors wording vs W5 lock |
| F7 Overlap risk | PASS | Live HF in verify only; units mocked |
| F8 CI vs live boundary | PASS | `VERIFY_HF=0` skip-or-pass; gate green without HF |
| F9 Cross-service / contracts | PASS | Contracts Planned W4; no Cara/LLM required |
| F10 Assumptions | FAIL | Candidates, gates, open-place bar, remain-Done unlocked |
| F11 Effort drivers | PASS | Candidate size/latency/RSS; multi-suite precompute; Pi wall time; remain likely |
| F12 PM questions | PASS | 3 Blocking + 4 Defer |

**Merge / implement recommendation:** Proceed to **Implementation Plan W4 expansion** after Blocking Q1–Q3 (or apply silent defaults above). Do not start coding candidate list or gate numbers until locked. Expect **remain MiniLM** as the probable Pi outcome; W4 still valuable as measured proof for ADR-011.
