# Feasibility report — INIT-INTENTIFIER-009 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-009 |
| Spec | `docs/specification/product/INIT-INTENTIFIER-009.md` |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/implementing-spaCy-basic` |
| Review scope | **W2** — dual-engine bake-off harness (incremental after W0 report 2026-07-29; W1 Done @ `a7af5c8`) |
| Prior feasibility | W0 verdict **Buildable** (same path, superseded for W2 detail) |

## Summary

W2 is **buildable** on the current branch: W1 already exposes `extract_args(..., extract_engine=)` with spaCy soft-fallback, and `tests/fixtures/args_gold.tsv` (90 rows) plus `verify_embedder_bakeoff` give a clear harness pattern. Main gaps are **underspecified bake-off locks** (metric defs, skip env, report path, cold vs warm timing, numeric latency/RSS budgets referenced but absent) and **docs/as-built lag** expected until W2/W3 land. No Critical blockers to start implementation if PM locks the Defer questions as assumptions.

**Findings:** 9 total (0 Critical, 5 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | `tests/unit/` via pytest; spaCy gated/faked in `test_spacy_extract.py`; gold floors in `test_extract_s4_floors.py` / `test_extract_args.py` | `pyproject.toml` `[tool.pytest.ini_options]` `testpaths = ["tests/unit"]`; W1 commit |
| Live verify | Skip-or-pass scripts; aggregator `verify_all` — **no** spaCy extract bake-off yet | `tests/verify/verify_all.py` REGISTERED; `verify_embedder_bakeoff` pattern |
| As-built | INIT-008 Done; **no** INIT-009 / spaCy / extract bake-off rows | `docs/specification/as-built/implementation-status.md` (ends INIT-008) |
| Gold fixture | 90 data rows; 69 place/clock-bearing; 60 strong-rule; ~2 contact-ish | `tests/fixtures/args_gold.tsv` + `data/arg_schemas.yaml` |
| Optional dep | Poetry group `spacy` optional; CI must not require install | `pyproject.toml`; INIT constraint |

## Traceability matrix

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| S2 / W1 | `EXTRACT_ENGINE=spacy` place/clock/contact + regex default | `config.py`, `extract.py`, `spacy_nlp.py`, fillers | `test_spacy_extract.py`, `test_config.py` | — | **exists** |
| S3 / W2 | Dual-run `args_gold`; completeness / exact / `extract_ms`; report | Plan one-liner only | none for dual-engine | none | **gap** |
| Promote gate (W4 uses W2 data) | place/clock completeness↑; p95 `extract_ms` / RSS in Spec budget; no strong-rule regress | No numeric budget in Spec/contracts; no RSS helper | — | — | **partial** (measure in W2; gate W4) |
| Strong rules unchanged | navigate/distance/reminder stay rule SSOT | `_RULES` short-circuit in `extract.py` before type fillers | gold units | bake-off should compare | **exists** (engine-independent) |
| ADR-008 optional dep | Core tests green without spaCy | Soft fallback in `_resolve_engine` | gated units | bake-off must SKIP | **exists** / verify **gap** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F11 | **No numeric Spec budget** for p95 `extract_ms` or RSS, yet promote gate cites “within Spec budget.” W2 can still *report* timings, but gate columns need locked numbers (or explicit “report-only, no gate”) before W4. | INIT-009: “p95 `extract_ms` / RSS within Spec budget”; no numbers in INIT, ADR-008, or `03-data-contracts.md` |
| SF2 | F3 / F8 | **Skip / live boundary unset** for W2. Mirror `VERIFY_HF` + `verify_embedder_bakeoff`: e.g. skip unless spaCy+`en_core_web_sm` present (and/or `VERIFY_SPACY=1`). Must not join `make test`. | INIT: “Core CI (`make test`) must stay green **without** spaCy”; plan W2 has no skip policy; `verify_all.py` has no extract bake-off entry |
| SF3 | F10 | **Metric definitions ambiguous.** S3 lists completeness **and** exact match; existing S4 “completeness” is already exact `args` equality on gold-with-slots (`test_s4_gold_completeness`). Lock: (a) exact = full `args`+`missing_required` match; (b) completeness = required slots filled vs gold / missing parity; (c) subset = full gold vs place/clock-bearing only. | INIT S3; `tests/unit/test_extract_s4_floors.py` `test_s4_gold_completeness` |
| SF4 | F10 | **`extract_ms` not on `ArgsResult`.** Timing must be harness-side (time `extract_args` calls). Cold model load vs warm steady-state must be locked — W3 owns preload; W2 should warm once then measure per-utterance extract only. | `src/intentifier/args/types.py` (no `extract_ms`); INIT W3 “RuntimeSession preload”; plan W2 only says report `extract_ms` |
| SF5 | F6 / F5 | **Docs/as-built lag for W2.** `tests/README.md` has no INIT-009 / extract bake-off row; as-built has no spaCy capability (W3 owns as-built per INIT S4, but verify inventory should update when W2 lands). Plan `active_wave: W1` stale. | `tests/README.md` Feature map ends INIT-008; as-built ends INIT-008; Implementation-Plan frontmatter |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F7 | Gold already exercised in **units** (`test_extract_args`, `test_extract_s4_floors`). W2 dual-run belongs in **verify** (report + skip-or-pass), not duplicate CI floors — same pattern as embedder bake-off. | `tests/unit/test_extract_*.py`; `tests/verify/verify_embedder_bakeoff.py` |
| V2 | F4 | Contact signal thin (~2 gold rows with contact-ish slots). Bake-off contact delta may be noise; place/clock (69 rows) is the real signal. | `args_gold.tsv` + schema types |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | W2 maps cleanly to new `tests/verify/verify_extract_bakeoff.py` (name TBD) + report under `docs/specification/reports/`; no new `src/` required unless timing helper is shared. | Plan Phase W2; INIT wave table |
| G2 | F9 | No cross-service HTTP; contracts only need report artifact path if documented — optional. | INIT OOS: live Cara |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| W2 bake-off harness | `tests/verify/verify_extract_bakeoff.py` (new); register in `verify_all.py` | Live skip-or-pass only |
| Metrics / report | `docs/specification/reports/*Extract*Bakeoff*INIT-INTENTIFIER-009.md` (new); optional raw JSON under `results/` | Manual / verify output |
| Plan locks | `Implementation-Plan-INIT-INTENTIFIER-009.md` W2 locked decisions | — |
| Docs inventory | `tests/README.md` feature map + verify inventory | — |
| Optional helper | thin timer wrapper around `extract_args` (harness-local OK) | — |
| Not W2 | `RuntimeSession` preload, as-built rows, promote decision | W3 / W4 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Soft fallback makes `EXTRACT_ENGINE=spacy` look like regex if model missing → false “parity” bake-off | Fail SKIP (or hard fail) when engine requested but `SpacyUnavailableError`; do not dual-report fallback as spaCy |
| R2 | Including model load in `extract_ms` poisons latency vs W3 preload story | Warm `get_spacy_nlp()` once; time only extract loop |
| R3 | Strong-rule rows dominate gold (60/90) → overall completeness may not move even if place fillers improve | Report **overall** and **place/clock-bearing** and **strong-rule** slices |
| R4 | RSS measurement needs OS APIs not in repo today | Defer RSS to W4 **or** add optional `resource`/proc read in verify only |
| A1 | W2 Done = harness + report artifact generated on a machine with spaCy; not promote | Matches S3 vs S5 split |
| A2 | W1 soft-fallback remains for interactive probes; bake-off is stricter | Document in plan |

## Recommended spec / plan edits

- Add **W2 locked decisions** to Implementation Plan (mirror W1 table): script name, skip env, report path, metric defs, warm-then-measure, slices (overall / place-clock / strong), whether RSS is in/out of W2.
- Clarify INIT promote gate: either add numeric budgets (ms / MB) or state “budgets locked in W2 report / W4 decision.”
- Optionally note in contracts §7 / testing harness that extract bake-off is skip-or-pass verify (not CI).
- Bump plan `active_wave` → W2 when implementation starts.

## PM questions

### Blocking

*(none — W2 can start under documented assumptions)*

### Defer

1. **Skip policy:** Prefer `VERIFY_SPACY=1` (explicit) vs auto-run when `en_core_web_sm` importable (like HF default)? Recommendation: **auto SKIP if unavailable; PASS when available** — no new env required unless you want opt-in-only.
2. **Metric defs:** Confirm exact = `args` + `missing_required` match gold; completeness = required slots present with gold values (or keep S4-equivalent exact-on-gold-with-slots only and drop separate “completeness” label)?
3. **Slices in report:** Require overall + place/clock-bearing + strong-rule columns in W2 report?
4. **RSS in W2:** Measure peak RSS in bake-off now, or defer entirely to W4 promote decision?
5. **Numeric latency budget draft:** Any provisional p95 `extract_ms` ceiling for the report (e.g. ≤ Nx regex p95 on same host), or report-only until W4?
6. **Report filename:** OK to follow `Extract-Bakeoff-INIT-INTENTIFIER-009.md` under `docs/specification/reports/`?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Units, verify, as-built, gold inventoried |
| F2 Spec → service map | PASS | W2 → verify harness; extract API exists |
| F3 Spec → verify map | FAIL | No extract bake-off script / aggregator entry yet (expected pre-W2) — SF2 |
| F4 Spec → unit map | PASS | No new CI units required; contact gold thin (V2) |
| F5 As-built drift | FAIL | No INIT-009 rows — expected until W3; note SF5 |
| F6 Docs drift | FAIL | `tests/README` / plan `active_wave` lag — SF5 |
| F7 Overlap risk | PASS | Keep dual-run in verify, not unit floors — V1 |
| F8 CI vs live boundary | FAIL | Boundary not locked in plan — SF2 |
| F9 Cross-service touch | PASS / N/A | No HTTP; contracts optional |
| F10 Assumptions | FAIL | Budget / metrics / warm timing / RSS — SF1, SF3, SF4 |
| F11 Effort drivers | PASS | Thin harness; metric locks + spaCy install are drivers |
| F12 PM questions | PASS | Defer Q1–Q6 cover gaps |

**Verdict:** **Buildable** — proceed with W2 after locking Defer assumptions in the Implementation Plan (even briefly).
