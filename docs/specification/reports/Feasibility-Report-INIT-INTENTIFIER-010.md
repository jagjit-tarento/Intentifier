# Feasibility report — INIT-INTENTIFIER-010 W1

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-010 |
| Wave | **W1** (ASR gold + false-complete + bake-off harness + TUI args display) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-010.md`](../product/INIT-INTENTIFIER-010.md) |
| ADR | [`docs/specification/adr/ADR-009-extract-reliability.md`](../adr/ADR-009-extract-reliability.md) |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-010.md`](Implementation-Plan-INIT-INTENTIFIER-010.md) |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/implementing-spaCy-basic` (Spec suggests `feature/extract-reliability-010`) |

## Summary

**W1 is buildable** in this repo: S2 is fixture + metrics + TUI formatting work on top of existing `extract_args`, `args_gold.tsv`, `verify_extract_bakeoff`, and `format_args_display`. No Critical blockers to Spec merge (W0 already Accepted). **Before coding**, expand Implementation-Plan Phase W1 (TASK/FILE/TEST) and lock three product choices: ASR gold scope, whether spaCy is required for the W1 bake-off path, and how TUI distinguishes zero-arg vs empty optional-only misses.

**Findings:** 8 total (0 Critical, 4 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | `tests/unit/` only; **293** collected | `pyproject.toml` `testpaths`; `pytest --collect-only` |
| Live verify | 13 scripts + `verify_all` includes `verify_extract_bakeoff` | `tests/verify/`; `tests/README.md` |
| Clean gold | `tests/fixtures/args_gold.tsv` (~90 rows; dense navigate/distance/reminder) | `wc -l`; intent histogram |
| ASR gold | **Absent** | no `args_gold_asr.tsv` |
| False-complete | **Not computed** | `verify_extract_bakeoff.py` `_slice_metrics` has exact + completeness only |
| TUI args | Always `args: (none)` when empty | `src/intentifier/tui/format_args.py` |
| As-built | INIT-010 **Planned** (W0 Accepted; W1–W6 Planned) | `implementation-status.md` L48, L142 |
| `EXTRACT_ENGINE` | Runtime allows `regex` \| `spacy` only (`hybrid` Spec Planned W4) | `config.py` `ALLOWED_EXTRACT_ENGINES` |

## Traceability matrix (W1 / S2)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S2 ASR gold | `args_gold_asr.tsv` (or equivalent) | none | none | none | **gap** |
| S2 false-complete | Bake-off/report metric | contracts §7 metrics table **Planned**; harness lacks field | none | `verify_extract_bakeoff` exact/completeness only | **gap** |
| S2 clean gold green | Keep `args_gold.tsv` regress | `test_extract_args.py`, `test_extract_s4_floors.py` | yes | bake-off when spaCy present | **exists** (must not regress) |
| S2 TUI zero-arg vs miss | Distinguish display | `format_args_display` always `(none)` | `test_format_args.py` asserts `(none)` | TUI verifies label prefixes | **gap** |
| S2 bake-off harness | Extend dual-run / report | `tests/verify/verify_extract_bakeoff.py` (INIT-009; hard-requires spaCy or SKIP) | n/a | in `verify_all` | **partial** — needs ASR + false-complete; spaCy gate conflicts with regex-only CI |
| W1 OOS hybrid | No `hybrid` this wave | `ALLOWED_EXTRACT_ENGINES` | — | — | **aligned** (W4) |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** for W1 Spec feasibility | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F11 / F12 | **Implementation-Plan has no Phase W1 TASK/FILE/TEST expansion** — playbook expects cut before code. Stub only lists REQ-W1-01/02. | Plan L20–27, L36–37; “Before coding each wave: expand…” L28 |
| SF2 | F3 / F10 | **`verify_extract_bakeoff` SKIP when spaCy missing / `VERIFY_SPACY=0`** — entire script exits 0 without metrics. W1 S2 needs false-complete on ASR/clean; if harness still requires spaCy, default CI never produces the report. Prefer: always run **regex** (+ ASR suite) and attach spaCy leg only when available; write **INIT-010** report path (do not clobber INIT-009 bake-off). | Spec S2 L101; Testing L145 `VERIFY_SPACY=0` must not fail core; `verify_extract_bakeoff.py` L264–277, REPORT_PATH L25–27 |
| SF3 | F2 / F10 | **TUI zero-arg display needs schema (or flag)** — `format_args_display(ArgsResult)` cannot know zero-arg vs arg-bearing miss when `missing_required` is empty. Optional-only intents (`traffic`, weather family, …) can also show empty args + empty missing. Spec example alone underspecifies API. | Spec S2 / contracts §7 TUI note; `format_args.py` L8–18; optional-only list from `arg_schemas.yaml` |
| SF4 | F10 | **ASR gold scope unlocked** — path hinted (`args_gold_asr.tsv`) but min **n**, intent families, ASR distortion rules, and who authors expected `args_json` when current regex fails are unspecified. Blocks TASK estimates and S2 Done bar. | Spec Goals L40; contracts §7 “or Spec-named equivalent”; gold today skewed to 3 strong rules |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F8 | W1 Done bar remains `make check` + `make test` without spaCy. Live bake-off skip-or-pass. Confirm W1 does **not** make ASR bake-off required-green under `VERIFY_SPACY=0`. | Spec Testing L143–146; `tests/README.md` |
| V2 | F6 | Branch name drift: Spec suggests `feature/extract-reliability-010`; work is on `feature/implementing-spaCy-basic`. Docs-only risk; cut W1 branch or amend Spec. | INIT L124; `git branch --show-current` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built has one INIT-010 **Planned** row — fine for W0; after W1, split or note S2 Met / ASR gold live. | `implementation-status.md` L48, L142 |
| G2 | F4 | Units to add: gold loader for ASR file; false-complete helper tests; `format_args` zero-arg cases; update `test_format_args_display_empty` (uses `music_play` with empty missing — not a true zero-arg). | `tests/unit/test_format_args.py` L33–42 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| ASR gold fixture | `tests/fixtures/args_gold_asr.tsv` (new) | `test_extract_args` / new ASR cases; bake-off |
| False-complete metric | `tests/verify/verify_extract_bakeoff.py` (extend or sibling verify); optional helper | unit math tests; report under `docs/specification/reports/` |
| TUI display | `src/intentifier/tui/format_args.py`; call sites Type/Select/Random | `test_format_args.py`; Pilot asserts in `test_tui_*` |
| Contracts / as-built / plan / feature map | docs + `tests/README.md` | — |
| Out of W1 | `hybrid` / validators / music schema / ask-merge / bank hygiene | W2–W5 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | ASR gold authored to match current regex → measurement bias repeats | Author expected truth from utterances; accept regex incompleteness on ASR suite |
| A2 | Extending bake-off overwrites INIT-009 report | New report name e.g. `Extract-Bakeoff-INIT-INTENTIFIER-010-W1.md` |
| A3 | Zero-arg label without schema → wrong UX for optional-only intents | Pass `IntentArgSchema` / `zero_arg: bool` into formatter; document optional-only as `(none)` + hint or `(unfilled optional)` |
| A4 | W1 implements `hybrid` early | Out of scope — defer to W4 |

## Recommended spec / plan edits

- Expand **Phase W1** in Implementation-Plan: REQ → TASK → FILE → TEST → Done bar (S2 checklist).
- Lock ASR gold: minimum row count, capability/intent coverage, utterance rules (no punct, fillers, lowercasing).
- Lock bake-off: regex-always on clean+ASR; spaCy optional leg; false-complete formula; report path INIT-010.
- Lock TUI formatter contract: inputs (`ArgsResult` + schema); strings for zero-arg vs miss vs optional-only empty.
- Optionally amend Spec branch name or cut `feature/extract-reliability-010` from tip.

## PM questions

### Blocking

1. **ASR gold scope for S2:** What is the minimum Done bar — e.g. ≥N rows, must cover place/clock/contact + strong-rule ASR variants, or thin smoke set acceptable for W1 with expansion later?
2. **Bake-off without spaCy:** For W1 S2, is **regex-only** false-complete + exact/completeness on clean+ASR enough when spaCy is missing, with spaCy dual-run best-effort? (Recommended: **yes**.)
3. **TUI formatter API:** Confirm `format_args_display(result, schema=…)` (or equivalent) and copy for: (a) zero-arg, (b) required miss, (c) all-optional unfilled — Spec only exemplifies (a)/(b).

### Defer

1. Cut/rename branch to `feature/extract-reliability-010` now vs stay on spaCy branch until W1 PR?
2. Exact ASR gold authoring ownership (eng vs PM) and whether synthetic ASR transforms of existing clean gold are allowed?
3. Whether false-complete fails CI or is report-only in W1 (Spec implies report; recommend **report-only**, clean exact still unit-green)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 293 units; verify inventory; as-built Planned |
| F2 Spec → service map | PASS | format_args, extract_args, verify bake-off mapped; hybrid N/A W1 |
| F3 Spec → verify map | FAIL | Bake-off exists but spaCy-gated; ASR/false-complete gap (SF2) |
| F4 Spec → unit map | PASS | Clear unit touchpoints; empty-display fixture drift (G2) |
| F5 As-built drift | PASS | Planned aligns with W0; W1 not claimed Done |
| F6 Docs drift | FAIL | Plan Phase W1 missing (SF1); branch name (V2) |
| F7 Overlap risk | PASS | Gold units + bake-off already established pattern; no HTTP dual |
| F8 CI vs live | PASS | SpaCy optional; confirm W1 keeps that (V1) |
| F9 Cross-service | SKIPPED | No cross-service contracts for Intentifier local TUI |
| F10 Assumptions | FAIL | ASR scope + TUI API unlocked (SF3, SF4) |
| F11 Effort drivers | PASS | Fixture authoring + harness + formatter; not classify/hybrid |
| F12 PM questions | PASS | Blocking Q1–Q3 above |

**Merge recommendation (W1 implementation PR):** Proceed after SF1 plan expansion + PM answers to Blocking 1–3. No Spec reopen required if answers land in Implementation-Plan Phase W1 locks.
