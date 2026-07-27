# Feasibility report — INIT-INTENTIFIER-007 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W1**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-007-w0-spec` @ `453e440` (W1 not cut yet) |
| Review scope | **W1 only** — promote full-bank `arg_schemas.yaml` (63 intents); loaders reject missing/extra vs `intents.yaml`; S1 Met. **Not** extract rules, route, ToolPort/LlmPort, TUI |
| Canon | INIT W1 row L111; S1 L142; Locked 2A L44; contracts §7 full-bank + `number` + empty `args`; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-007.md) Phase W1 TASK-W1-01…03; draft [`arg_schemas_v2.yaml`](../product/drafts/arg_schemas_v2.yaml) |
| Prior | W0 Done — Spec Accepted @ `453e440`; draft 63-intent parity with bank |

## Summary

**W1 is buildable** as a focused schema+loader wave, but a **naive copy of the draft into `data/arg_schemas.yaml` will fail today’s loader** — code still hard-requires exactly the three INIT-006 slice ids, **non-empty** `args`, and types without `number`. Draft has **26** zero-arg intents (`args: {}`) and **3** `number` args (allowed in contracts §7, rejected in `ALLOWED_ARG_TYPES`). W1 must rewrite validation + units in the same PR as the promote. Pipeline **non-slice skip** can stay until W2 if PM confirms Spec L46 “W1+” vs Plan W2. **0 Critical** if W1 scope explicitly includes loader + unit rewrites (not YAML-only). **1 Blocking PM question** on skip-removal timing.

**Findings:** 10 total (0 Critical, 4 Should fix, 2 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 171 collected | `poetry run pytest tests/unit/ --collect-only -q` |
| Live verify | 8 scripts via `verify_all` | `tests/verify/` — none W1-specific |
| As-built | Full-bank schemas **Planned** INIT-007 W1 | `implementation-status.md` L34 |
| Live SSOT | `data/arg_schemas.yaml` — **3** intents | slice only |
| Draft SSOT | `drafts/arg_schemas_v2.yaml` — **63** intents; bank parity OK | `draft-bank` empty; 26 empty-args; types include `number` |
| Loader | Exact `SLICE_INTENT_IDS`; rejects empty `args`; no `number` | `schema.py` L15–16, L75–78, L93–94, L107–110 |
| Pipeline | Still skips extract outside slice | `pipeline.py` `args_result_for_prediction` L43–47 |
| Extract rules | 3 rule modules only | `args/extract.py` `_RULES` |
| Active INIT | INIT-007 Accepted; W1 next | `AGENTS.md`; Implementation-Plan `active_wave: W1` |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S1 / W1 L111 | Full-bank `arg_schemas.yaml`; loaders reject missing/extra vs bank | Draft 63 ready; live 3; loader enforces slice-only | `test_arg_schema.py` asserts `== SLICE_INTENT_IDS` | — | **gap** (implement) |
| Contracts §7 | Empty `args: {}` allowed; type includes `number` | Contracts L336; draft uses both | loader rejects both | — | **drift** (code behind contracts) |
| Locked L46 | Non-slice skip **Removed (W1+)** | Plan TASK-W2-02 removes skip in **W2** | — | — | **partial** (spec vs plan) |
| S2 / W2 | Extract all intents; remove skip | Out of W1 | — | — | **aligned** — defer |
| W1 verify | “—” none | No new verify claimed | — | none required | **aligned** |
| Overlap L118–124 | Schema load unit-only | Matches INIT-006 pattern | yes | skip | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None — if W1 includes loader+unit rewrite with promote (not YAML-only) | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 / F10 | **Loader must change before/with promote.** Today `keys != SLICE_INTENT_IDS` raises. Replace with exact set parity vs `IntentBank.intent_ids` (or equivalent). | Spec W1 L111; `schema.py` L75–78; draft 63 ids |
| SF2 | F10 | **Allow empty `args: {}`.** Loader: “needs a non-empty args mapping” — draft has 26 zero-arg intents; Spec zero-arg lock L45; contracts §7. | `schema.py` L93–94; draft `pause_media` etc. |
| SF3 | F10 | **Allow `number` in `ALLOWED_ARG_TYPES`.** Contracts §7 list `number`; draft uses it on `set_volume`, `set_cabin_temperature`, `set_fan_speed`. Code frozenset omits `number`. | contracts L336; `schema.py` L16; draft |
| SF4 | F4 | **Rewrite `test_arg_schema.py`.** Tests assert `set(bank.intents) == SLICE_INTENT_IDS` and “exactly” slice errors; `VALID_MINIMAL` is 3-intent-only. Expand parity test vs `data/intents.yaml`. | `test_arg_schema.py` L80–83, L209–234 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | No new live verify for W1 (spec “—”). Gate = existing `make check && make test`; optional `VERIFY_HF=0 verify_all`. | INIT W1 L111; unit/verify table L120 |
| V2 | F7 | No unit/verify overlap risk for W1 — schema load stays unit-only. | INIT L118–124 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built W1 row still **Planned** — flip to **Done** + INIT S1 **Met** in W1 PR (TASK-W1-03). | as-built L34; Plan TASK-W1-03 |
| G2 | F2 | After W1, `extract_args` still only has 3 rules — calling it for other intents raises `ArgSchemaError`. Pipeline skip masks this until W2. Keep skip in W1 **or** add temporary “schema-only empty extract” — see PM Q1. | `extract.py` `_RULES`; `pipeline.py` L43–47 |
| G3 | F11 | `SLICE_INTENT_IDS` exported from `intentifier.args` — W1 may keep constant for pipeline skip until W2, or rename/deprecate. Document in PR. | `args/__init__.py`; Plan W2 |
| G4 | F9 | No cross-service HTTP; ToolPort OOS until W4. | INIT OOS; F9 N/A |

## Impact surface (W1)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| SSOT promote | `data/arg_schemas.yaml` ← `drafts/arg_schemas_v2.yaml` | — |
| Loader | `src/intentifier/args/schema.py` — parity, empty args, `number` | `tests/unit/test_arg_schema.py` |
| Optional helper | `load_arg_schemas(..., intent_ids=…)` or `assert_parity(bank, IntentBank)` | unit |
| Docs | INIT S1 Met; as-built W1 Done; Plan W1 done / active_wave W2 | none |
| Leave alone | `extract.py` rules, `pipeline` skip (unless PM says remove), TUI, TSV §5e | — |
| Out of W1 | Route, ToolPort, LlmPort, gold expand | W2+ |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | YAML-only PR breaks all schema units / import paths | Bundle SF1–SF4 in same W1 PR; run `make test` |
| A2 | Spec L46 “skip removed W1+” vs Plan W2 | PM Q1 — default: **keep skip through W1** (Plan) |
| A3 | Parity uses cwd `data/intents.yaml` vs injectable path | Mirror `Settings.intents_path` / test fixture banks |
| A4 | Draft `cara_action` strings not Cara-production names | Accept for W1; rename in W4 adapter if needed (W0 G2) |

## Recommended spec / plan edits

- Clarify locked decision L46: “Non-slice skip removed in **W2**” (not W1+), matching Implementation-Plan TASK-W2-02 — **or** move skip removal into W1 with a safe default extract for schematized intents without rules.
- Optional: note in INIT W1 that loader changes (empty args, `number`, bank parity) are **in scope** for S1 (today implied only by contracts).
- Do **not** silently shrink draft (remove `number` / invent dummy required args) without PM — contracts already allow them.

## PM questions

### Blocking

1. **Non-slice skip timing:** Spec locked decisions say skip is removed at **W1+** ([INIT L46](../product/INIT-INTENTIFIER-007.md)); Implementation-Plan removes it in **W2** (TASK-W2-02). For the W1 PR, which is correct?
   - **(A) Keep pipeline skip through W1** (recommended — avoid `extract_args` failures on 60 intents with no rules)
   - **(B) Remove skip in W1** and require a temporary default extract (e.g. empty args + missing_required from schema only) for intents without rule modules

### Defer

1. Should `load_arg_schemas` **always** load/cross-check `intents.yaml` (path from Settings), or is a **separate** `assert_arg_schema_bank_parity(schema_bank, intent_bank)` called from tests (+ optional RuntimeSession) enough for S1?
2. Keep exporting `SLICE_INTENT_IDS` through W1 for pipeline, or rename to something like `RULE_EXTRACT_INTENT_IDS` now to avoid confusion?
3. Any draft `cara_action` renames required before promote, or ship Intentifier map strings as-is until ToolPort (W4)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 171 units; 8 verifies; live 3 vs draft 63 |
| F2 Spec → service map | FAIL→actionable | Loader/parity gap SF1–SF3; extract/pipeline out of W1 (G2) |
| F3 Spec → verify map | PASS | No W1 verify claimed |
| F4 Spec → unit map | FAIL→actionable | `test_arg_schema.py` slice assertions SF4 |
| F5 As-built drift | PASS (expected) | Planned until W1 Done (G1) |
| F6 Docs drift | PASS | AGENTS/README point at 007; W1 next |
| F7 Overlap risk | PASS | Schema unit-only (V2) |
| F8 CI vs live boundary | PASS | Local make gate; no GA; V1 |
| F9 Cross-service touch | SKIPPED | N/A — local TUI/library; no integration service |
| F10 Assumptions | FAIL→actionable | Empty args + `number` in draft/contracts not loadable today |
| F11 Effort drivers | PASS | Promote + loader rewrite + unit rewrite; no HF; no ports |
| F12 PM questions | PASS | 1 Blocking + 3 Defer |

## Verdict

**Proceed to cut `feature/INIT-INTENTIFIER-007-w1-full-schemas` after PM answers Blocking Q1.** Treat W1 as **promote + loader/contracts alignment + unit rewrite**, not a data-only copy. Default assumption if PM silent: **(A)** keep non-slice skip until W2.
