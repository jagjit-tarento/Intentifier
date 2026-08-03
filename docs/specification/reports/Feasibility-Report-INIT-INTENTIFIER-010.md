# Feasibility report — INIT-INTENTIFIER-010 W6

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-010 |
| Wave | **W6** (full-bank acceptance + Pi hybrid bake-off + promote/remain + close) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-010.md`](../product/INIT-INTENTIFIER-010.md) |
| ADR | [`docs/specification/adr/ADR-009-extract-reliability.md`](../adr/ADR-009-extract-reliability.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §3 `EXTRACT_ENGINE`, §7 gold metrics |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-010.md`](Implementation-Plan-INIT-INTENTIFIER-010.md) |
| Prior | W0–W5 **Done** (S6 Met @ `f386d06`); tip `8ac7297`; prior slice was W5 ask-merge (this file) |
| Repo | Intentifier |
| Date | 2026-07-31 |
| Branch | `feature/extract-reliability-010` |

## Summary

**W6 is buildable** mostly as **measurement + decision + ground-spec**, not new extract math: `hybrid` already wired (W4), ASR/clean gold + false-complete harness exist (W1), assistant_eval floors Met (W2), ask-merge Done (W5). Gap is operational: add a **hybrid** bake-off leg on **this Pi**, lock **p95/RSS budgets** (or explicitly unused for remain), define what **“full-bank acceptance report (per-capability)”** means, document promote-or-remain, mark INIT Done. **0 Critical** for coding start after plan cut; **blocking PM locks** remain on acceptance shape and latency/RSS budgets.

**Findings:** 12 total (0 Critical, 5 Should fix, 4 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **330** collected | `pytest --collect-only -q` |
| Tip | `8ac7297` (W5 tip); deliver `f386d06` | `git` |
| Host | Raspberry Pi 5-class (`rpi-2712` aarch64) — **valid Pi gate host** | `uname` / W1 bake-off host `vigil` |
| Default engine | `regex` (`DEFAULT_EXTRACT_ENGINE`) | `src/intentifier/config.py` |
| Hybrid engine | **Live** regex-first / spaCy-on-miss; units without spaCy | `test_hybrid_extract.py`; fillers place/clock/contact |
| Bake-off verify | Clean + ASR; engines **`regex`, `spacy` only** — **no `hybrid` leg** | `tests/verify/verify_extract_bakeoff.py` L285–293, L345 |
| W1 bake-off report | ASR: regex completeness **74.1%**; spacy same; clean strong-rule **100%**; default remain regex | `Extract-Bakeoff-INIT-INTENTIFIER-010-W1.md` |
| RSS | **Never measured** in INIT-009/010 harness | INIT-009 feasibility / bake-off; no `psutil`/RSS in verify |
| p95 / RSS budgets | Spec defers to “locked in W6 plan” — **plan stub only** | INIT-010 L108; Implementation-Plan L151–153 |
| Full-bank acceptance | S7 names report; no W6 report template; `EvalMetrics` is **overall** only | `assistant_suite.EvalMetrics`; Bank-Hygiene W2 overall floors |
| Soft hybrid fallback | Missing spaCy → hybrid **silently becomes regex** | `args/extract.py` `_resolve_engine` L72–76 |
| Plan Phase W6 | **Stub only** | Implementation-Plan L151–153 |
| As-built | INIT-010 **In progress**; W6 Planned | as-built L52 / L93 |
| Docs drift | INIT header still “W5–W6 Planned”; service-profile “W1–W6 Planned”; AGENTS already “W0–W5 Done; W6 Planned” | INIT L6; `00-service-profile.md` L25; `AGENTS.md` L20 |

## Traceability matrix (W6 / S7)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S7 full-bank acceptance (per-capability) | Report classify + extract bar across bank | Overall assistant_eval floors Met (W2); no per-capability table; no extract completeness on suite | partial units | `verify_assistant_eval` overall | **gap** — shape unlocked |
| S7 hybrid vs regex bake-off on Pi | Compare engines on ASR (+ clean strong-rule) | Bake-off runs regex+spacy; **hybrid not in engine list** | `test_hybrid_extract` | extend `verify_extract_bakeoff` | **partial** |
| S7 promote gate — completeness / false-complete | hybrid ASR completeness ≥ regex **and** FC ≤ regex | Metrics exist (`is_exact` / `is_false_complete`); need hybrid rows + decision text | gold_metrics units | bake-off report | **partial** |
| S7 strong-rule exact 100% | No regress on clean strong-rule | W1 clean strong-rule 100% both engines | gold | bake-off slice | **exists** — remeasure with hybrid |
| S7 p95 extract_ms / RSS budgets | Within budgets locked in W6 plan on Pi | `extract_ms` p95 in harness; **RSS absent**; **budgets unlocked** | — | bake-off | **gap** |
| S7 default remain-or-promote | Document; flip only if gate passes | `DEFAULT_EXTRACT_ENGINE = "regex"`; flip = config/README/contracts/tests | `test_config` | — | **partial** — decision after measure |
| S7 INIT Done + gates | `make check` + `make test`; ground as-built | Prior waves green pattern | full suite | `verify_all` | **exists** — close-out |
| Goal full-bank bar | Per-capability classify + extract floors | Classify floors overall only; extract floors not per-capability | — | — | **unlocked** with S7 |
| OOS | Absolute latency SLOs failing CI | Report-only OK | — | — | **aligned** |
| unused_spans populate | W5 feas listed as W6; Spec S7 **silent** | Field stays empty (W4 lock) | — | — | **defer** — not S7 |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 / F11 | **No Phase W6 TASK/FILE/TEST** — plan stub only. Cut Phase W6 before coding (budgets, acceptance report shape, FILE list, gate commands). | Implementation-Plan L151–153; Spec S7 L106–108 |
| SF2 | F10 | **p95 `extract_ms` / RSS budgets unlocked.** Spec requires them “locked in W6 plan.” Numbers do not exist. For a likely **remain-regex** outcome, may document budgets unused (INIT-009 pattern) — but must lock explicitly before claiming S7. | Spec L108; INIT-009 Feasibility SF2 / remain close |
| SF3 | F10 | **“Full-bank acceptance report (per-capability)” unlocked.** Options: (A) remeasure `assistant_eval` with **per-capability** classify table + optional extract completeness where `args_json` gold exists; (B) gold-driven extract completeness by capability from `args_gold` / ASR; (C) narrative rollup of W1–W5 Met criteria only. Affects harness work. | Spec L45, L106; `EvalMetrics` overall-only; Bank-Hygiene W2 |
| SF4 | F3 / F2 | **Bake-off must run `hybrid` on Pi**, not only legacy `spacy`. Today `engines = ["regex"]` (+ optional `spacy`). Extend verify + write W6 report (new path or supersede W1 decision section). | `verify_extract_bakeoff.py` L285–293; Spec L108 |
| SF5 | F5 / F6 | **Tracker drift:** INIT status line still “W5–W6 Planned”; service-profile “W1–W6 Planned” while AGENTS/as-built/plan say W5 Done / W6 Planned. Fix in W6 ground-spec (not blocking measure). | INIT L6; `00-service-profile.md` L25; AGENTS L20 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F8 / F10 | **Hybrid soft-fallback to regex** if spaCy missing must **not** count as a promote measurement. Pi bake-off: require warm `nlp` for hybrid leg; FAIL or SKIP promote decision if model absent — do not silently compare regex-to-regex. | `extract.py` L72–76; Spec constraint spaCy optional for CI |
| V2 | F3 / F8 | CI Done stays `make check` && `make test` **without** spaCy. Hybrid Pi bake-off is **live/report** (like W1); `VERIFY_SPACY=0` must not fail core / must not invent promote. | Spec Testing L144–146; `verify_all` already registers bake-off |
| V3 | F7 | Keep promote math in bake-off report + optional unit asserting comparison helpers; do not re-assert gold exactness in TUI verify. | `tests/README.md` overlap policy |
| V4 | F11 | If gate **fails** (likely if hybrid ≈ spacy on ASR and does not beat regex), S7 still Met via **documented remain** + INIT Done — flip is optional success path, not required for close. | Spec L108 “Else remain default `regex`”; W1 ASR hybrid unknown |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Little new unit code expected unless acceptance report adds per-cap metrics helpers or default-flip tests. | impact surface |
| G2 | F9 | Cara/HTTP, Select ask-merge, unused_spans populate — **not** required by S7. | Spec OOS; W5 Select defer; contracts §7 unused_spans deferred |
| G3 | F1 | W1 ASR n=33 (≥30); place/clock ASR n=21 — hybrid may tie regex if spaCy-on-miss rarely helps (W1 spacy matched regex completeness). Expect remain-regex unless ASR gains appear. | Bake-off W1 ASR tables |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Hybrid bake-off leg + W6 report | `tests/verify/verify_extract_bakeoff.py`; new/updated `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md` (or decision section) | live verify on Pi; optional unit for report helpers |
| RSS (if gating) | bake-off harness (+ optional `resource`/`psutil`) | report-only; not CI fail |
| Full-bank acceptance report | new report under `docs/specification/reports/`; maybe `assistant_suite` per-cap breakdown | `verify_assistant_eval` and/or scripted report |
| Default flip (only if promote) | `config.py` default, `.env.example`, README, contracts §3, `test_config.py` | unit default assert |
| Close-out / ground-spec | INIT-010 Done; as-built; AGENTS; service-profile; Implementation-Plan; tests/README | `make check` && `make test` |
| Out of W6 unless PM expands | Select ask-merge; unused_spans populate; CI latency SLOs | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Hybrid ≈ regex on ASR → promote fails | Document remain; still close INIT (S7 allows remain) |
| A2 | Soft-fallback makes hybrid look equal to regex | Require spaCy for promote measurement; label SKIP if missing |
| A3 | Inventing tight p95/RSS after seeing numbers | Lock budgets **before** or treat as unused for remain (INIT-009) |
| A4 | “Per-capability” scope creep into new extract floors | Lock acceptance = report + existing W2 floors unless PM raises |
| A5 | Overwriting W1 bake-off report loses history | Prefer W6-dated report path; leave W1 intact |
| A6 | Default flip without Pi evidence | Spec forbids; Mac timings informative only |

## Recommended spec / plan edits

- Expand **Phase W6** Implementation-Plan: REQ/TASK/FILE/TEST + locks below; tip prerequisite already Met (`8ac7297`).
- Lock **acceptance report**: recommend **(A)** MiniLM `assistant_eval` remeasure + per-capability classify table (coverage already required §5f) + short extract note from clean/ASR bake-off slices; no new CI floor raise unless measured.
- Lock **budgets**: either numeric p95/RSS on Pi **before** promote attempt, or **unused for remain-regex** if completeness gate fails first (INIT-009 pattern).
- Lock bake-off: engines **`regex` + `hybrid`** required for S7 decision; legacy `spacy` optional; write **W6** report; keep W1 report.
- Lock promote measurement: hybrid leg **must** have warm spaCy; else no promote claim.
- Ground-spec: INIT header / service-profile / as-built → Done; default remain or flip documented.

## PM questions

### Blocking

1. **Full-bank acceptance report shape:** (A) per-capability classify table from `assistant_eval` + extract bake-off rollup, (B) new per-capability extract floors from gold, or (C) checklist rollup of S2–S6 only? (Recommend: **A**.)
2. **p95 `extract_ms` / RSS budgets:** set numeric Pi budgets now for promote, or declare **unused if remain-regex** / only required when attempting promote? (Recommend: measure p95; **RSS optional appendix**; budgets unused unless promoting.)
3. **Promote attempt this wave:** always run hybrid bake-off and decide, or pre-commit to remain-regex if a quick hybrid smoke shows no ASR completeness gain? (Recommend: **always measure hybrid on Pi**, then remain-or-promote from evidence.)

### Defer

1. Populate `unused_spans` in this INIT, or leave empty indefinitely?
2. Select ask-merge UI in a follow-on INIT?
3. Raise assistant_eval floors above 90%/92% after W6 remeasure?
4. Add CI assertion that default stays `regex` unless an explicit promote commit flips it?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 330 units; Pi host; hybrid live; bake-off lacks hybrid; plan stub |
| F2 Spec → service | FAIL | hybrid product path exists; bake-off + acceptance report + budgets incomplete |
| F3 Spec → verify | FAIL | need hybrid leg + W6 report; assistant_eval partial for per-cap |
| F4 Spec → unit | PASS | minimal new units unless flip/acceptance helpers |
| F5 As-built drift | PASS | In progress / W6 Planned accurate |
| F6 Docs drift | FAIL | Phase W6 stub; INIT/profile status lines stale vs AGENTS |
| F7 Overlap risk | PASS | keep promote math in bake-off/units |
| F8 CI vs live | PASS | core without spaCy; Pi bake-off live/report |
| F9 Cross-service | PASS | Cara OOS; Select/unused_spans defer |
| F10 Assumptions | FAIL | acceptance shape + budgets + promote procedure unlocked |
| F11 Effort drivers | PASS | harness/report/decision; conditional default flip |
| F12 PM questions | PASS | 3 blocking + 4 defer |
