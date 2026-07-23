# Feasibility report — INIT-INTENTIFIER-004 (W3)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-004 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-004.md](../product/INIT-INTENTIFIER-004.md) (wave **W3**) |
| Repo | Intentifier |
| Date | 2026-07-23 |
| Branch | `feature/INIT-INTENTIFIER-004-w2-tsv-timing` @ `63dc611` |
| Review scope | **W3 only** — Type / Select / Random TUI show **embed** and **classify** timings after successful classify. **Not** Batch screen timings, verify_all scrub (W4), initiative Done (W5) |
| Canon | INIT W3 row; S3; locked TUI precision; as-built Planned W3 |
| Prior | W0–W2 Done — Prediction + `runs.tsv` timings live |

## Summary

**W3 is buildable** with small, repetitive UI changes: three screens already share a `_show_prediction` pattern and Pilot units mock `Prediction` with timing fields. Remaining work is adding result widgets + formatting per locked precision, asserting labels in Pilot tests, and flipping as-built. **0 Critical.** Main locks: (1) confirm display is **embed + classify only** (not `total_ms`); (2) shared format helper vs copy-paste in three screens; (3) whether live `verify_tui_*` assert timing labels in W3 or stay Pilot-unit-only until W4.

**Findings:** 8 total (0 Critical, 3 Should fix, 1 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 70 collected | `pytest --collect-only` |
| Live verify | TUI verifies check `predicted_capability:` only | `verify_tui_type_classify.py` L97–98; `verify_tui_select_random.py` L100–118 |
| As-built | TUI timing display **Planned** W3 | `implementation-status.md` L26, L50 |
| Prediction / TSV | Timings live (W1–W2) | `classify.py`; `logging_tsv.py` |
| Type / Select / Random | Result panes: capability, distances, intent, top3 — **no** timing widgets | `type.py` L32–36; `select.py` L41–45; `random.py` L40–44 |
| `_show_prediction` | Triplicated; ignores `*_ms` | same three files |
| Pilot units | Assert capability/intent; Prediction has dummy `0.0` timings | `test_tui_type.py` L115–119; `test_tui_select_random.py` L128–129 |
| TUI precision (spec) | 1 fractional digit; if `< 0.1` use 3 | INIT locked L44 |
| Plan W3 | Stub only | Implementation-Plan “Phase W3–W5 — STUB” |
| Branch tip | W2 branch; W3 not cut | `feature/INIT-INTENTIFIER-004-w2-tsv-timing` |

## Traceability matrix (W3)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1–W2 / S1–S2 / S4–S5 | Library + TSV timings | Live | yes | deferred live | **Done** |
| W3 / S3 | Type/Select/Random show embed + classify timings | No widgets / no updates | planned Pilot | smoke labels | **gap** |
| Locked precision | `12.3 ms` / `<0.1` → 3 digits | No formatter | unit format cases | — | **gap** |
| Goals “both timings” | Embed + classify (not total) | S3 wording | display two fields | — | **aligned** (if locked) |
| Batch TUI | Out of W3 | `batch.py` screen shows summary only | — | — | **out of scope** |
| As-built | Planned W3 | L26 | — | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Lock display fields.** S3 + Goals ask for **embed** and **classify** timings. `total_ms` stays log-only unless PM wants it on screen. Recommend **embed_ms + classify_ms only** (two Static lines). | INIT S3 L107; Goals L28; locked Precision L44 |
| SF2 | F10 | **Lock format helper.** Spec: 1 fractional digit (e.g. `12.3 ms`); if value `< 0.1`, use 3 digits. Recommend one shared `format_latency_ms(ms: float) -> str` (e.g. under `intentifier.tui` or small util) used by all three `_show_prediction` methods — avoids three divergent formatters. Label strings e.g. `embed_ms: 12.3 ms` / `classify_ms: 0.045 ms`. | INIT L44; three screens |
| SF3 | F2 | **Cut `feature/INIT-INTENTIFIER-004-w3-tui-timing`** from W2 tip `63dc611`. Expand Implementation-Plan Phase W3 before coding. | INIT L77; plan stub |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | Spec W3 verify focus: “TUI type/select/random”; unit: “Pilot + mocked Prediction”; table: “Type/select smoke shows labels”. Prefer **Pilot units assert label substrings** (e.g. `embed_ms:` / `classify_ms:`) with non-trivial fixture values (`12.3`, `0.045`) to exercise both precision branches. Optional: extend `verify_tui_type_classify` / `verify_tui_select_random` to require those substrings under `VERIFY_HF` — **or** defer live label asserts to W4 with TSV header asserts. Lock choice. | INIT W3 L84, L94; existing verifies |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | Implementation-Plan Phase W3 stub — expand TASK/FILE/TEST | plan L152–158 |
| G2 | F5 | As-built W3 Planned until PR Done + matrix unit-tested | as-built L26, L50 |
| G3 | F6 | `tests/README.md` has no TUI timing feature-map row yet | feature map |
| G4 | F11 | Fixture timings today are `0.0` — Pilot format tests need at least one `< 0.1` and one `>= 0.1` value (or dedicated format unit) | `PREDICTION` / type prediction `embed_ms=0.0` |

## Impact surface (W3)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Format helper (recommended) | new small module or `tui/` util | unit for `<0.1` vs `>=0.1` |
| Type / Select / Random screens | `tui/screens/type.py`, `select.py`, `random.py` | compose widgets + `_show_prediction` |
| Pilot units | — | `test_tui_type.py`, `test_tui_select_random.py` — assert timing labels |
| Optional verify | `verify_tui_type_classify.py`, `verify_tui_select_random.py` | only if V1 chooses live |
| As-built / INIT / feature map | docs | W3 Done |
| Batch screen / Home | **Out of W3** | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Divergent format strings across three screens | SF2 shared helper |
| R2 | Scope creep to Batch TUI / Home history | Spec W3 only Type/Select/Random |
| R3 | Live verify flaky on absolute ms | Assert **labels present**, never numeric budgets |
| A1 | Prediction always has timings on success after W1 | Live @ W2 tip |
| A2 | Error path leaves timing widgets blank (empty Static) | Matches failure path — no invented zeros |
| A3 | Widget ids e.g. `#result-embed-ms`, `#result-classify-ms` | Mirror existing `#result-*` pattern |

## Recommended spec / plan edits (flag only)

1. Expand Phase W3: format helper, three screens, Pilot asserts, as-built/feature map, optional verify.
2. Lock SF1: display **embed + classify only**.
3. Lock SF2: shared `format_latency_ms`.
4. Lock V1 default: **Pilot-unit-first**; defer live TUI label asserts to W4 unless one-liner cheap.
5. Branch: `feature/INIT-INTENTIFIER-004-w3-tui-timing` off `63dc611`.

## PM questions

### Blocking

1. TUI shows **embed_ms + classify_ms only**, or also `total_ms`?
2. **Shared** `format_latency_ms` helper, or inline format in each screen?
3. Live `verify_tui_*` assert timing **labels** in W3, or Pilot units only until W4?

### Defer

1. Exact label text: `embed_ms: 12.3 ms` vs `embed: 12.3 ms`?
2. Feature-map row in W3 vs W5 close?
3. Cold-start README one-liner now or W5 polish?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Snapshot table |
| F2 Spec → service map | PASS | Three TUI screens; SF3 branch |
| F3 Spec → verify map | PASS | V1 Pilot vs live lock |
| F4 Spec → unit map | FAIL | G1 plan stub; G4 fixture values for format |
| F5 As-built drift | PASS | Planned W3 aligned; G2 Done in PR |
| F6 Docs drift | PASS | G3 feature map optional |
| F7 Overlap risk | PASS | Labels only in TUI; no cosine re-assert |
| F8 CI vs live boundary | PASS | Local Makefile; HF SKIP |
| F9 Cross-service touch | SKIPPED | N/A — local TUI |
| F10 Assumptions | FAIL | SF1 fields; SF2 format |
| F11 Effort drivers | PASS | Small UI + format; triplication risk |
| F12 PM questions | PASS | 3 blocking + 3 defer |
