# Feasibility report — INIT-INTENTIFIER-010 W4

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-010 |
| Wave | **W4** (validators + `hybrid` EXTRACT_ENGINE + units) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-010.md`](../product/INIT-INTENTIFIER-010.md) |
| ADR | [`docs/specification/adr/ADR-009-extract-reliability.md`](../adr/ADR-009-extract-reliability.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §3 `EXTRACT_ENGINE`; §7 `unused_spans` / strength |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-010.md`](Implementation-Plan-INIT-INTENTIFIER-010.md) |
| Prior | W0–W3 **Done** (S4 Met @ `783cfdf`); tip `0ed82c5`; this review is incremental for W4 |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/extract-reliability-010` |

## Summary

**W4 is buildable** on INIT-009 spaCy fillers + `extract_context` + `ArgsResult.rule_strength` / `unused_spans` fields. Work is **config + engine orchestration + validators + units** — not classify/ask-merge, and **not** flipping default off `regex` (W6). **0 Critical.** Before coding: expand Implementation-Plan Phase W4 and lock (1) hybrid “miss” granularity + spaCy scope, (2) closed validator MVP vs unbounded garbage policy, (3) whether `unused_spans` must be populated or strength-only satisfies S5.

**Findings:** 11 total (0 Critical, 4 Should fix, 4 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **313** collected | `pytest --collect-only` |
| Tip | `0ed82c5` (W3 tip); deliver `783cfdf` | `git` |
| `EXTRACT_ENGINE` allowed | **`regex` \| `spacy` only** — `hybrid` **rejected** by config | `config.ALLOWED_EXTRACT_ENGINES` L15; `test_config` |
| Contracts / `.env.example` | Document `hybrid` as **Planned** W4 | contracts L110; `.env.example` L37 |
| Engine resolve | Anything ≠ `spacy` → behave as **regex** (no spaCy) | `extract._resolve_engine` L63–64 |
| spaCy fillers | Place / clock / contact check `engine == "spacy"` (spaCy-**first**) | `fillers/place.py` L81; `clock.py`; `text.py` contact |
| Strong rules | `navigate_direct` / `distance` / `set_reminder` bypass type fillers | `extract._RULES` L23–27 |
| Validators | **None** — no post-fill clear/downgrade module | `extract._extract_args_inner` returns filled as-is after constraints |
| `unused_spans` | Field exists; always `()` | `ArgsResult`; `extract.py` L89–121 |
| `rule_strength` | Zero-arg / strong / weak tiers exist | `STRENGTH_*` in `extract.py` |
| Runtime spaCy warm | Only when `extract_engine == "spacy"` | `runtime._warm_spacy_nlp` L58–59 |
| Bake-off | regex always; spaCy optional; **no hybrid leg** | `verify_extract_bakeoff.py` |
| Plan Phase W4 | **Stub only** | Implementation-Plan L146–148 |
| As-built | `hybrid` **Planned** INIT-010 W4 | as-built L146 / L50 |
| Default | Must stay `regex` until W6 Pi gate | Spec L13, L66–67, L108 |

## Traceability matrix (W4 / S5)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S5 `hybrid` wired | regex first; spaCy on miss; keep legacy `spacy` | Config rejects `hybrid`; resolve collapses non-spacy→regex; fillers are spaCy-first | config / extract / fillers | bake-off optional | **gap** |
| S5 spaCy scope | place / clock / contact only | Fillers already scoped; music `text` untouched | `test_spacy_extract` | — | **exists** (reuse) |
| S5 strong rules | Stay regex SSOT | `_RULES` path ignores engine spaCy | extract units | — | **exists** — keep for hybrid |
| S5 validators | Reject garbage → missing / lower strength | No validators | — | — | **gap** — policy unlocked |
| S5 unused_spans policy | Named in S5 | Always empty tuple | — | — | **partial** — field only |
| S5 units w/o spaCy | `make test` green without spaCy | spaCy tests skip/gate today | `test_spacy_extract` | — | **aligned** — preserve |
| S5 default | Do **not** flip default to hybrid | Default `regex` | config | — | **aligned** for W4 |
| OOS W4 | Ask-merge, Pi promote, Cara | Spec W5–W6 | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 / F11 | **No Phase W4 TASK/FILE/TEST** — plan stub only. Cut Phase W4 before coding. | Plan L146–148; Spec S5 L104 |
| SF2 | F2 / F10 | **`hybrid` documented but not implementable as-is.** Contracts/`.env` advertise `hybrid`; `ALLOWED_EXTRACT_ENGINES` omits it; even if allowed, `_resolve_engine` would treat it as regex and never spaCy-on-miss. Need: allow `hybrid` + per-arg (or per-miss) regex-then-spaCy path without changing spaCy-first legacy. | contracts L110; `config.py` L15; `extract.py` L63–64; ADR-009 L22 |
| SF3 | F10 | **Validator MVP unlocked.** Spec: “Reject garbage fills → `missing_required` / lower strength.” No closed list (enum mismatch? absurd place tokens? digit length? music platform alias?). Without a closed catalog, S5 is unbounded. | Spec Goals L43; S5 L104; flow L85 |
| SF4 | F10 | **`unused_spans` policy unlocked.** S5 names “strength/unused_spans policy” but spans are never populated. Lock: (A) populate leftover token spans when validators clear, (B) keep `()` and document strength-only as S5 Met, or (C) defer spans to later wave with Spec amend. | Spec S5 L104; contracts §7b L376; `extract.py` always `()` |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F2 | **Hybrid miss granularity.** Spec: “spaCy only on miss.” Ambiguous: (i) per required/xor arg None after regex, (ii) entire fill empty, (iii) incomplete `missing_required` non-empty. Recommend **(i)** for place/clock/contact only; do not spaCy `text` blobs. | Spec L58–60, L82–84; fillers spaCy gates |
| V2 | F2 | **RuntimeSession must soft-warm spaCy for `hybrid` too** (same soft-miss as `spacy`). Today warm only if `== "spacy"`. | `runtime.py` L56–59; contracts L110 |
| V3 | F3 / F8 | **S5 Done is unit-first.** Gate `make check`/`make test`; spaCy optional. Optional: extend `verify_extract_bakeoff` with hybrid leg when model present — **not** required for S5 if units cover hybrid+validators; full hybrid-vs-regex gate is **S7/W6**. `VERIFY_SPACY=0` must not fail core. | Spec Testing L144–146; S7 L106–108 |
| V4 | F7 | Keep hybrid/validator asserts in `tests/unit/`; bake-off remains aggregate metrics (no duplicate gold-row asserts). | `tests/README.md` overlap policy |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built hybrid row **Planned** — accurate until W4 lands. | as-built L146 |
| G2 | F4 | Likely new units: `test_config` hybrid; extract hybrid miss path (mock nlp); validator clear/strength; spaCy skip when missing. Cascade: runtime warm, pipeline engine pass-through. | impact surface |
| G3 | F9 | Cara/HTTP N/A; FakeToolPort unchanged. | Spec L66 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Config | `src/intentifier/config.py`, `.env.example` | `test_config.py` |
| Engine resolve + hybrid fill | `extract.py`, `engine_ctx.py`, `fillers/{place,clock,text}.py` | `test_spacy_extract.py`, new hybrid units |
| Validators | new `args/validate.py` (or inline post-fill) | unit cases for clear/strength |
| Runtime warm | `runtime.py` | `test_runtime.py` |
| Bake-off (optional) | `verify_extract_bakeoff.py` | hybrid leg if locked in |
| Docs | Spec S5 Met; contracts `hybrid` live; as-built; README; plan tip | — |
| Out of W4 | ask-merge; default flip; Pi promote | W5–W6 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Naïve spaCy-on-miss after spaCy-first short-circuit patterns | Separate hybrid branch: regex attempt first; spaCy only if that arg still empty |
| A2 | Validators clear good ASR-ish fills → completeness drop | Closed allowlist; unit gold for borderline cases; false-complete still report-only until W6 |
| A3 | `hybrid` without model soft-falls to regex silently | Same soft-miss as INIT-009; document; units without spaCy still pass |
| A4 | Strong-rule path accidentally gets validators that fight SSOT | Apply validators after fill; keep strong rules regex-only for entity source; validators may still clear garbage |
| A5 | Bake-off hybrid leg conflated with W6 promote gate | W4 = wire + units; W6 = Pi comparison + default decision |

## Recommended spec / plan edits

- Expand **Phase W4** Implementation-Plan: REQ/TASK/FILE/TEST + locks below.
- Lock hybrid: allow in config; `_resolve_engine` retains nlp for `hybrid`/`spacy`; fillers or orchestrator implement **regex-first then spaCy-on-per-arg-miss** for place/clock/contact; legacy `spacy` unchanged; default remains `regex`.
- Lock validators MVP (recommend): (1) `enum` values must match schema list; (2) optional place/contact length / empty-after-strip already handled; (3) clear invalid → add to `missing_required` and drop strength to weak/incomplete — **no** open-ended NER garbage model.
- Lock `unused_spans`: recommend **(B)** keep `()` for W4; document strength/clear policy as S5 Met; populate spans only if a cheap leftover capture is free.
- Contracts: flip `hybrid` from Planned → live when coded; as-built Done on tip.

## PM questions

### Blocking

1. **Validator MVP catalog:** Closed list for W4 — e.g. (i) enum membership only, (ii) enum + numeric range sanity, (iii) broader place/contact heuristics? (Recommend: **i**, plus clear empty/whitespace already done by constraints.)
2. **`unused_spans`:** Require non-empty policy in W4, or strength/clear-only with spans remaining `()`? (Recommend: **strength/clear-only**; spans deferred.)
3. **Hybrid miss unit:** Per-arg regex-miss then spaCy (place/clock/contact), or only when entire extract incomplete? (Recommend: **per-arg** for those types only.)

### Defer

1. Add hybrid leg to `verify_extract_bakeoff` in W4, or wait for W6 Pi bake-off?
2. Apply validators to strong-rule fills too, or type-platform only?
3. Soft-fail behavior when `EXTRACT_ENGINE=hybrid` but spaCy missing — identical to `spacy` soft regex (recommend **yes**)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 313 units; hybrid Planned docs vs regex\|spacy code; plan stub |
| F2 Spec → service | FAIL | hybrid not wired; validators absent; resolve collapses hybrid |
| F3 Spec → verify | PASS | S5 unit-first; bake-off optional; VERIFY_SPACY=0 preserved |
| F4 Spec → unit | FAIL | need hybrid/validator/config/runtime units |
| F5 As-built drift | PASS | Planned row accurate |
| F6 Docs drift | FAIL | Phase W4 stub; contracts ahead of code |
| F7 Overlap risk | PASS | keep asserts in unit |
| F8 CI vs live | PASS | no spaCy required for Done; default regex |
| F9 Cross-service | PASS | Cara OOS |
| F10 Assumptions | FAIL | validator / unused_spans / miss granularity unlocked |
| F11 Effort drivers | PASS | config+orchestrate+validate+warm; no classify |
| F12 PM questions | PASS | 3 blocking + 3 defer |
