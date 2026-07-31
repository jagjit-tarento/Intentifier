# Feasibility report — INIT-INTENTIFIER-010 W2

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-010 |
| Wave | **W2** (intent bank paraphrase / collision hygiene + suite remeasure) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-010.md`](../product/INIT-INTENTIFIER-010.md) |
| ADR | [`docs/specification/adr/ADR-009-extract-reliability.md`](../adr/ADR-009-extract-reliability.md) |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-010.md`](Implementation-Plan-INIT-INTENTIFIER-010.md) |
| Prior | W0–W1 **Done** (S2 Met @ `bb5f96d`); this review is incremental for W2 |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/extract-reliability-010` |

## Summary

**W2 is buildable** on the existing INIT-008 hygiene / `assistant_eval` / `verify_assistant_eval` stack. Work is **data + re-precompute + suite remeasure**, not new classify math. **0 Critical.** Before coding: expand Implementation-Plan Phase W2 and lock (1) which thin/collision leaves are in scope, (2) S3 numeric floors (Spec currently says “lock in W3 plan after baseline” while S3 is a **W2** criterion), (3) whether `assistant_eval.tsv` must grow for thin intents.

**Findings:** 7 total (0 Critical, 3 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **303** collected | `pytest --collect-only` |
| Bank | 63 leaves; **11** with &lt;3 examples | `data/intents.yaml` histogram |
| Prior hygiene | INIT-008 W2 **Done** — collision-first; suite 100%/100% claimed | as-built L42; INIT-008 S3 |
| Collision units | `tests/unit/test_bank_collisions.py` (FakeEmbedder) | live |
| Eval fixture | `tests/fixtures/assistant_eval.tsv` (~48 data rows; thin caps e.g. weather/knowledge=2) | `wc` / capability counts |
| Live verify | `verify_assistant_eval` floors intent≥90% / cap≥92%; `VERIFY_HF=0` → SKIP | `verify_assistant_eval.py` L17–19, L48–50 |
| W1 | ASR gold + bake-off **Done** | tip `bb5f96d` |
| Plan Phase W2 | **Stub only** (“Planned — Bank hygiene”) | Implementation-Plan L22 |

## Traceability matrix (W2 / S3)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S3 thin leaves paraphrased | Add examples for thin/collision intents | 11 leaves &lt;3 examples; bank editable | collision FakeEmbedder exists | — | **partial** — target set unlocked |
| S3 collision hygiene | Continue collision-first edits | `test_bank_collisions.py` | yes | via suite | **exists** — extend for new pairs |
| S3 assistant_eval floors Met | Floors Met after remeasure | `verify_assistant_eval` 90%/92% | metrics units | HF skip-or-pass | **partial** — Spec defers number lock to “W3 plan” (wording bug) |
| S3 suite remeasure | Re-run after bank + re-precompute | `scripts/precompute_intent_embeddings.py` + artifacts | — | `VERIFY_HF=1 verify_assistant_eval` | **gap** until W2 runs |
| OOS W2 | No hybrid / music schema / ask-merge | — | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 / F11 | **No Phase W2 TASK/FILE/TEST** in Implementation-Plan — only wave stub. Cut Phase W2 before code. | Plan L16–22; playbook “expand before coding” |
| SF2 | F10 | **S3 floor lock wording conflicts with wave.** Spec S3: “assistant_eval capability floors Met (**lock numbers in W3 plan after baseline**)” but S3 is **W2**. Recommend: lock floors in **W2 plan** (default keep INIT-008 **90% / 92%**, or remeasure tip then lock Δ). Do not wait for W3. | INIT-010 L102; INIT-008 S3 floors; `verify_assistant_eval.py` L17–19 |
| SF3 | F10 | **Thin/collision scope unlocked.** 11 leaves with &lt;3 examples; assistant_eval under-covers weather/knowledge/profile. Without a closed list, “thin/collision paraphrased” is unbounded. | thin list from bank; `assistant_eval` capability histogram |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F8 | S3 **Met** for live floors requires `VERIFY_HF=1` + fresh artifacts after bank edit. `VERIFY_HF=0` SKIP must remain allowed for default `verify_all` / CI Done bar — document that S3 live Met is eng gate, not `VERIFY_HF=0`. | Spec Testing L145–146; `verify_assistant_eval` SKIP path |
| V2 | F2 | Re-precompute is mandatory after `intents.yaml` example edits (hash/artifacts). Miss → classify refuse or stale centroids. | `classify` intents_hash; INIT-008 W2 pattern |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built “Full-bank intent hygiene **Done**” is INIT-008; INIT-010 W2 incremental not yet a capability row. Add W2 row when coding. | as-built L42 vs INIT-010 Planned L48 |
| G2 | F4 | Likely units: extend `test_bank_collisions` for new pairs; optional FakeEmbedder suite smoke; **not** re-assert cosine formula in TUI verify. | tests/README overlap policy |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Bank examples | `data/intents.yaml` | collision units; suite |
| Eval fixture (if expanded) | `tests/fixtures/assistant_eval.tsv` | `test_assistant_eval_*` |
| Artifacts | `artifacts/` (gitignored) via precompute script | live verify |
| Verify | `tests/verify/verify_assistant_eval.py` (floors if changed) | `VERIFY_HF=1` |
| Docs | as-built, plan Phase W2, tests README, maybe Spec S3 wording | — |
| Out of W2 | `hybrid`, music schema, validators, ask-merge, ASR gold changes | W3–W5 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Adding paraphrases creates new collisions | Collision-first review; suite before Done |
| A2 | Live floors regress vs INIT-008 100%/100% | Keep 90/92 floors; report measured %; don’t invent higher floors without baseline |
| A3 | Spec “lock in W3” delays W2 Done | Amend Spec or lock in W2 plan (SF2) |
| A4 | Thin list expands forever | Cap W2 to listed 11 + known collision pairs from INIT-008 |

## Recommended spec / plan edits

- Expand **Phase W2** Implementation-Plan: REQ/TASK/FILE/TEST + Done checklist.
- Fix S3 text: lock floors in **W2** plan (propose keep **intent ≥90% / capability ≥92%** unless baseline says otherwise).
- Publish W2 target leaf list (thin &lt;3 + any new collision probes).
- Note re-precompute + `VERIFY_HF=1 verify_assistant_eval` as S3 live gate.

## PM questions

### Blocking

1. **S3 floors for W2 Done:** Keep INIT-008 **90% / 92%**, require measured post-hygiene report only, or raise floors (e.g. toward prior 100%/100%)? (Recommend: **keep 90/92**, report measured.)
2. **Thin-leaf scope:** Is W2 Done = all **11** leaves with &lt;3 examples get ≥3 paraphrases, or a smaller priority set (name it)?
3. **Eval fixture:** Must `assistant_eval.tsv` add rows for those thin intents this wave, or bank-only + existing suite remeasure?

### Defer

1. Amend Spec L102 “lock in W3 plan” → “lock in W2 plan” in a docs nit, or leave and lock only in Implementation-Plan?
2. Collision pairs beyond INIT-008 volume/settings / vehicle/flight / fruit→oos — any new pairs from demos?
3. Is FakeEmbedder-only Met acceptable if HF verify SKIP, or is `VERIFY_HF=1` mandatory for S3 Met?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 303 units; bank thin=11; eval + verify exist |
| F2 Spec → service | PASS | intents.yaml + classify + precompute; no new engine |
| F3 Spec → verify | PASS | `verify_assistant_eval` mapped; HF gate noted (V1) |
| F4 Spec → unit | PASS | collision + assistant_eval units; extend (G2) |
| F5 As-built drift | PASS | W2 not falsely Done; INIT-008 row distinct (G1) |
| F6 Docs drift | FAIL | Phase W2 missing (SF1); S3 lock wording (SF2) |
| F7 Overlap | PASS | FakeEmbedder units vs HF verify established |
| F8 CI vs live | PASS | VERIFY_HF=0 SKIP; S3 live needs HF (V1) |
| F9 Cross-service | SKIPPED | Local TUI only |
| F10 Assumptions | FAIL | Thin scope + floors unlocked (SF2, SF3) |
| F11 Effort drivers | PASS | Bank authoring + precompute + suite; not hybrid |
| F12 PM questions | PASS | Blocking Q1–Q3 |

**Merge recommendation (W2 implementation):** Proceed after Phase W2 plan expansion + PM answers to Blocking 1–3. No architecture ADR change required (ADR-009 already allows hygiene).
