# Feasibility report — INIT-INTENTIFIER-006 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-006 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-006.md](../product/INIT-INTENTIFIER-006.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-006-w2-extract-gold` @ `cb9b4b4` (W3 not cut yet) |
| Review scope | **W3 only** — library `classify → extract` orchestration; `runs.tsv` `args_json` + `missing_required` (S3–S4). **Not** TUI result-pane UI (W4), Cara execute, extract-rule changes |
| Canon | INIT W3 row L98; S3–S4 L122–123; contracts §5d; unit/verify table L108; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-006.md) Phase W3 **stub** |
| Prior | W2 Done — `extract_args` + gold 60/60 @ `cb9b4b4` |

## Summary

**W3 is buildable** as a thin glue wave: `extract_args` and `ArgsResult` exist; `classify_and_log` / `append_run` / `batch.run_batch` are the known call sites. Work is extending TSV columns after `total_ms`, orchestrating classify→extract, and updating unit/header asserts. **0 Critical.** Main locks: (1) expand Phase W3 TASK/FILE/TEST; (2) behavior when predicted intent is **outside** the three-intent schema slice; (3) whether `classify_and_log` gains extract internally (keeps TUI signatures) vs a new `classify_and_extract` return type; (4) batch must write the new columns too.

**Findings:** 10 total (0 Critical, 4 Should fix, 1 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 164 collected | `pytest --collect-only -q` |
| Live verify | 8 scripts; header asserts `embed_ms`/`classify_ms`/`total_ms` | `verify_*` |
| Extract | Live — `extract_args` + rules; S2 Met | `src/intentifier/args/extract.py` |
| Pipeline | `classify_and_log` → classify + `append_run` (no extract) | `pipeline.py` |
| TSV columns | Through `total_ms`; no `args_json` | `logging_tsv.py` L8–26 |
| Batch | Calls `append_run` without args cols | `batch.py` L188–206 |
| TUI | Still `classify_and_log` → Prediction only | type/select/random screens |
| As-built | classify→extract + TSV **Planned** | `implementation-status.md` L31, L59 |
| Contracts §5d | **Planned** W3+ | `03-data-contracts.md` L223–228 |
| Contracts intro | Stale “Arg extract **Planned** W1+” | L3 |
| Plan W3 | Stub only | Implementation-Plan L178–180 |
| Branch tip | W2 Done; W3 not cut | `cb9b4b4` |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S3 / W3 | classify → extract without hierarchy math change | No orchestration yet; classify untouched | FakeEmbedder / inject | optional Type smoke | **gap** |
| S4 / W3 | `runs.tsv` `args_json` + `missing_required` | §5d Planned; `append_run` lacks kwargs | TSV + pipeline units | header presence optional | **gap** |
| Contracts §5d | Columns after `total_ms`; upgrade note recreate TSV | Not in `TSV_COLUMNS` | yes | update col list asserts | **gap** |
| W3 out of scope | TUI display of args (W4) | Screens unchanged OK | — | — | **aligned** if W3 only logs |
| Non-slice intent | Schema only has 3 ids; `for_intent` raises | `ArgSchemaError` | must lock | — | **assumption** |
| Overlap | Do not re-assert cosine | Spec L112 | pipeline mocks classify | no cosine in verify | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W3** before coding: TASK/FILE/TEST for `append_run` cols, orchestration API, batch parity, units, docs, gate, WorkManifest. Stub today. | Implementation-Plan L178–180; WorkManifest W3 `status: next` |
| SF2 | F2 | **Cut** `feature/INIT-INTENTIFIER-006-w3-pipeline-tsv` from W2 tip `cb9b4b4`. | INIT L91; WorkManifest |
| SF3 | F10 | **Lock non-slice predicted intent.** Schema SSOT is exactly three intents; most bank intents will raise `ArgSchemaError` on `for_intent`. Recommend **(A)** catch / soft-fail: log `args_json={}` and `missing_required=""` (or a sentinel) without failing classify — **or (B)** only extract when `intent_id in SLICE_INTENT_IDS`. Prefer **(B)** explicit skip — clearest. | `schema.py` exact slice; `extract.py` `for_intent` |
| SF4 | F10 | **Lock orchestration shape.** Recommend: `classify_and_extract(...) -> tuple[Prediction, ArgsResult]` (ArgsResult may be empty for non-slice); `classify_and_log` calls it, appends TSV with args cols, **returns Prediction only** so Type/Select/Random/Batch keep working until W4. Batch `append_run` must pass args fields (extract after classify, same skip rule). | `pipeline.py`; TUI still needs Prediction; S3–S4 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | **No new verify script required.** Optional: extend existing batch/type header asserts to include `args_json` / `missing_required` under `VERIFY_HF` (cheap presence check). Do **not** assert extract gold or cosine. Default: update unit header asserts; optional live header presence in W3 or defer to W4 scrub. | INIT L98 “optional Type smoke”; verify_* col loops |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 / F6 | Contracts intro still says arg extract Planned W1+; §5d Planned — flip §5d to **live** and fix intro in W3 PR. | contracts L3, L223 |
| G2 | F11 | All `append_run` call sites + test fakes (TUI Pilot helpers) need new kwargs or defaults. | `rg append_run` |
| G3 | F7 | Overlap: units own extract+header; live verify only column presence if added — no gold re-test. | Spec overlap L112 |
| G4 | F9 | Cara `cara_action` may be logged inside `args_json`? **No** — contracts say args object only; `cara_action` stays on `ArgsResult` for library/W4, not a TSV column this INIT unless added later. | §5d columns only two |
| G5 | F6 | Feature map “classify→extract + TSV args cols \| Planned W3” → flip in W3 PR. | tests/README.md L74 |

## Impact surface (W3)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| TSV | `logging_tsv.py` — columns + `append_run` kwargs | `test_logging_tsv.py` |
| Pipeline | `pipeline.py` — `classify_and_extract` + update `classify_and_log` | `test_pipeline.py` |
| Batch | `batch.py` — extract + pass cols | `test_batch_summary.py` |
| TUI fakes | test helpers calling `append_run` | `test_tui_*.py` kwargs |
| Docs | INIT W3 Done; S3–S4 Met; contracts §5d live; as-built | — |
| Out of W3 | Result-pane args UI; Cara; new extract rules | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Non-slice intents crash probes if extract always runs | SF3 B — skip extract when not in slice |
| R2 | Breaking `classify_and_log` return type breaks TUI | Keep return `Prediction`; extract side-effect via TSV + optional internal tuple helper |
| R3 | Old `runs.tsv` header mismatch | Contracts upgrade note — delete/rename local results file |
| A1 | Extract math unchanged; only orchestration | Reuse `extract_args`; mock classify in units |
| A2 | W4 will surface ArgsResult in UI | W3 can keep ArgsResult library-visible via `classify_and_extract` |

## Recommended spec edits

- None blocking.
- Optional INIT locked decision: “Non-slice predicted intent → skip extract; TSV empty args fields.”
- Flip contracts §5d Planned → live in W3 PR (not before).

## PM questions

### Blocking

_None — proceed with SF3=B and SF4 defaults if unanswered._

### Defer

1. **Non-slice intent (SF3):** Prefer **(B)** skip extract when `intent_id not in SLICE_INTENT_IDS`, or **(A)** soft empty ArgsResult always?
2. **Live header assert:** Add `args_json`/`missing_required` to existing `verify_batch` / `verify_tui_*` header loops in W3, or defer presence asserts to W4?
3. **Return API:** Export public `classify_and_extract -> tuple[Prediction, ArgsResult]` now (W4-ready), or keep extract private inside `classify_and_log` until W4?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W2 extract live; pipeline/TSV gap expected |
| F2 Spec → service map | PASS | pipeline + logging_tsv + batch; SF2 branch |
| F3 Spec → verify map | PASS | Optional header only — V1 |
| F4 Spec → unit map | PASS | pipeline/TSV/batch units; SF1 expand plan |
| F5 As-built drift | PASS | Planned rows correct for W3 |
| F6 Docs drift | PASS | G1/G5 flips in W3 PR |
| F7 Overlap risk | PASS | G3 |
| F8 CI vs live boundary | PASS | Local Makefile; no new CI |
| F9 Cross-service touch | PASS | G4 no Cara TSV |
| F10 Assumptions | FAIL→flags | SF3 non-slice; SF4 API shape |
| F11 Effort drivers | PASS | Glue + call-site kwargs; SF1 plan |
| F12 PM questions | PASS | 3 Defer; 0 Blocking |

## Verdict

**Buildable — proceed to `/spec-implementation-plan` W3.** Defaults if unanswered: **SF3=B** (skip non-slice), **public `classify_and_extract`**, **`classify_and_log` returns Prediction**, **batch writes args cols**, **defer live header asserts to optional polish / W4** (units cover S4).
