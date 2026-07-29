# Feasibility report — INIT-INTENTIFIER-008 (W6)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-008 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-008.md](../product/INIT-INTENTIFIER-008.md) (wave **W6**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-008-w5-llm-port` @ `fe6403f` |
| Review scope | **W6 only** — Select visibility UX; ground-spec; S8; INIT Status **Done**; Active INIT → none. **Not** new classify/extract/route math; **not** live Cara HTTP; **not** requiring live LLM for Done; **not** multi-turn ask-merge |
| Canon | INIT Goal UX L45; W6 L157; unit/verify L169; S8 L186; Ground-spec L190–192; Constraints L196–203; Plan Phase W6 stub L156–162 |
| Prior | W0–W5 Done; S1–S7 Met; [prior W5 feasibility](.) superseded by this W6 review; Implementation-Plan **W6 stub** |

## Summary

**W6 is buildable.** Product path for W1–W5 is already Met on tip `fe6403f`; Done bar (`make check` · **283** units · `VERIFY_HF=0 verify_all`) exits 0. W6 is **two tracks:** (1) **Select visibility** — Spec Goal “Type and Select show full args/route/response without clipping” is **underspecified** (widgets already populate; no CSS/scroll layout; OptionList + 40 sentences + many result Statics can push content off-screen on short terminals); (2) **close-out / ground-spec** — docs scrub + Status Done + as-built Done + Active INIT → none + S8. **0 Critical.** Cut an executable Implementation-Plan before coding; lock Select acceptance + whether Random is in scope.

**Findings:** 12 total (0 Critical, 4 Should fix, 2 Verify, 6 Gap)

**Merge recommendation:** Spec already Accepted. Resolve **Blocking** PM questions in the W6 plan (not a Spec re-accept) before implementation.

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **283** collected / tip green | `pytest --collect-only`; `make test` @ `fe6403f` |
| Live verify | Aggregator green with HF/LLM SKIP | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` exit 0 |
| Select screen | OptionList + full result Static ids (args/route/response) | `src/intentifier/tui/screens/select.py` L38–57, L147–154 |
| Type / Random | Same result widgets; no OptionList | `tui/screens/type.py`, `random.py` |
| TUI CSS / scroll | **None** — no `DEFAULT_CSS`, no `ScrollableContainer` / `VerticalScroll` | `tui/app.py`; `rg` over `src/intentifier/tui` |
| Sentence bank | **40** probes → tall OptionList | `data/sentences.txt`; `SentenceBank.load` |
| Select Pilot | Asserts capability/intent/timings/args/route; **no** `#result-response` assert | `tests/unit/test_tui_select_random.py` L179–188 |
| Type Pilot | Asserts `response:` content | `tests/unit/test_tui_type.py` L200–201 |
| Live Select verify | Asserts `response:` prefix when HF on | `tests/verify/verify_tui_select_random.py` L126 |
| As-built | INIT-008 close row **Planned** W6; W1–W5 rows Done | `implementation-status.md` L40–46 |
| Implementation-Plan | W6 **stub** (`TASK-W6-01`) | Plan L156–162 |
| Active trackers | AGENTS Active INIT-008 W6 Planned; profile L46 stale “W1–W6 Planned” | `AGENTS.md` L20; `00-service-profile.md` L23, L46 |

## Traceability matrix (W6)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| Goal UX L45 | Type **and** Select full args/route/response **without clipping** | Widgets populated; no layout/scroll fix; clipping unproven in tests | Type yes response; Select **no** response assert | skip-or-pass label prefix only | **partial** / **gap** (clipping) |
| W6 L157 | Select visibility; ground-spec; Status Done; Active → none | Plan stub; Status still Accepted W6 Planned | — | — | **gap** (docs + UX) |
| L169 | Select UX: Pilot; verify skip-or-pass Type/Select | Pilot exists; verify exists; visibility ≠ clipping proof | partial | SKIP/`VERIFY_HF=0` | **partial** |
| S8 L186 | Gate green; as-built INIT-008 **Done** | Gate green on tip; as-built still Planned | — | verify_all | **partial** (docs flip) |
| Ground-spec L190–192 | Spec ↔ as-built ↔ tests/README; live Cara/LLM not required | Align on close; policy already locked W5 | — | — | **aligned** (policy) / **gap** (scrub) |
| Plan L192 | Select OptionList / clipping deferred from W5 | Still deferred | — | — | **forward** → W6 |
| user_manual knowledge | Deferred W5 → “W6+” in plan | Not in Spec W6 target text | — | — | **out** unless PM expands |
| S1–S7 | Met W1–W5 | Tip `fe6403f` | yes | skip-or-pass where needed | **exists** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F12 | **Lock Select “no clipping” acceptance** before code: (A) wrap Select (and optionally Type) results in `VerticalScroll` / scrollable pane; (B) cap OptionList height + scroll list separately from results; (C) split panes (list top / results bottom); (D) docs-only close if Pilot/live already “good enough” and Goal L45 is waived/reworded. Without this, Met of Goal L45 is ambiguous. | INIT L45, L157; `select.py` OptionList unbounded; no CSS |
| SF2 | F4 / F11 | **Expand Implementation-Plan Phase W6** (REQ/TASK/FILE/TEST): Select UX tasks (if any `src/`), ground-spec checklist, Status/S8 flips, tracker scrub (`AGENTS`, profile, spec README, as-built), gate re-run. Replace stub `TASK-W6-01`. | Plan L156–162 |
| SF3 | F8 / F12 | **Lock S8 Done bar** = `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` (SKIP counts as pass) — same as W5; live HF/LLM **not** required. Tip already green. | INIT L186, L65, L192 |
| SF4 | F4 / F6 | **Select Pilot should assert `#result-response`** (parity with Type) when proving UX Goal; clipping itself may need a layout/height assertion or documented manual/Pilot size probe — lock in plan. | `test_tui_select_random.py` missing response; Type L200–201 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | No new verify script required for close-out if UX stays within existing `verify_tui_type_classify` / `verify_tui_select_random`. Optional: only if plan adds a dedicated visibility smoke. | `tests/verify/`; INIT L169 |
| V2 | F7 | Overlap OK: Pilot for widget text; live HF for real classify; do **not** re-assert cosine/route floors in W6. Clipping proof should not duplicate INIT-007 route label checks. | INIT L171 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F6 | `00-service-profile.md` L46 still “W0 Done; W1–W6 Planned” while L23 says W0–W5 Done — scrub in ground-spec. | profile L23 vs L46 |
| G2 | F5 / F6 | As-built close row Planned; AGENTS Active INIT-008; README “W6 Planned” — all expected until W6 Done. | as-built L46; AGENTS L20; spec README L36 |
| G3 | F2 | No Textual scroll/CSS today — layout fix is greenfield-small, not blocked on missing modules. | `tui/app.py`; no `*.tcss` |
| G4 | F10 | Spec asserts clipping problem; repo has **no** screenshot/issue/test failure proving clip — treat as **assumed** Pi/short-terminal risk from OptionList + dense Statics. | Goal L45 vs tests green |
| G5 | F11 | `user_manual` knowledge set deferred “W6+” in W5 plan — Spec W6 text does **not** require it; default **out of W6**. | Plan W5 L34; INIT W6 L157 |
| G6 | F9 | Cross-service: none. Contracts/ADR-007 unchanged for close unless Select UX needs a TUI note (optional). | ADR-007; contracts §8 |

## Impact surface (W6)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Select UX (if SF1 ≠ D) | `tui/screens/select.py` (± `type.py`); optional app CSS / scroll containers | `test_tui_select_random.py` (+ response assert); optional Type; live `verify_tui_select_random` when HF on |
| Ground-spec / S8 | `INIT-INTENTIFIER-008.md`; `implementation-status.md`; `AGENTS.md`; `tests/README.md`; `docs/specification/README.md`; `00-service-profile.md`; Implementation-Plan / WorkManifest | none (docs) + gate re-run |
| Plan | Expand Phase W6 TASK/FILE/TEST | — |
| Product core | **None** expected (pipeline/llm/route/args) | — |
| Out of W6 | Live Cara HTTP; always-on LLM classify; soft ML heads; multi-turn ask-merge; `user_manual` knowledge (unless PM expands); requiring live LLM for Done | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | “No clipping” has no measurable Done when — scope creep into redesign | SF1 lock A/B/C/D in plan; prefer smallest scroll fix |
| A2 | OptionList + 40 rows always hides results on Pi | Cap list height (B) or scroll whole screen (A); Pilot at constrained size if Textual supports |
| A3 | Docs-only close leaves Goal L45 unmet | Either ship UX or Spec-edit Goal/W6 wording in same PR |
| A4 | Stale Active INIT / profile pointers after Status Done | Explicit scrub checklist (G1/G2) |
| A5 | Gate already green — W6 fails only if UX regresses Pilot | Keep VERIFY_HF=0 Done bar; don’t add HF-required checks |

## Recommended spec / plan edits

- Expand Phase W6 to executable REQ/TASK/FILE/TEST (replace stub).
- Lock SF1 Select acceptance (A/B/C/D) and SF3 Done bar.
- Default G5: `user_manual` **out** of W6 unless Blocking Q answers include it.
- On Done: flip INIT Status **Done**; S8 Met; as-built close **Done**; AGENTS Active INIT → none; scrub profile L46; plan `active_wave` none / status closed.
- Optional: add Select Pilot `#result-response` assert even if layout-only change is minimal.
- If SF1 = D (waive clipping): Spec-edit Goal L45 / W6 target in the close PR (no silent drop).

## Effort drivers (F11) — W6

- Select layout (Textual scroll / height) — small but needs acceptance lock
- Multi-file docs scrub (mechanical)
- Gate re-run (already green on tip)
- Risk: unbounded “polish” if SF1 left open

## PM questions

### Blocking

1. **Select no-clipping design (SF1):** Prefer (A) scrollable results/screen, (B) capped OptionList height + separate results, (C) split panes, or (D) docs-only close with Goal L45 reworded/waived?
2. **Is Random in W6 UX scope?** Spec names Type **and** Select only — confirm Random out unless clipping also reported there.
3. **Does S8 / Done require only `VERIFY_HF=0 verify_all`?** (Recommended yes — tip already green.)

### Defer

1. Include `user_manual` in knowledge no-tool set in W6, or leave deferred past INIT-008?
2. Add a dedicated `verify_tui_select_visibility` script, or reuse existing Type/Select verifies?
3. Optional short `Ground-Report-INIT-INTENTIFIER-008.md` artifact, or Spec revision table + as-built enough?
4. Any Batch rich route UI in W6? (Recommend **no** — out of INIT Goal UX.)

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 283 units; verify_all green SKIP; Select widgets present |
| F2 Spec → service map | PASS | Select/Type TUI modules exist; scroll/CSS gap noted (G3) |
| F3 Spec → verify map | PASS | Existing Type/Select verifies; no mandatory new script (V1) |
| F4 Spec → unit map | FAIL | Select missing response assert (SF4); clipping untested |
| F5 As-built drift | PASS | Planned W6 close expected; W1–W5 Done aligned |
| F6 Docs drift | FAIL | Profile L46 stale; Active INIT expected until Done (G1/G2) |
| F7 Overlap risk | PASS | V2 — no duplicate cosine/route in W6 |
| F8 CI vs live | PASS | SF3 / V1 — Fake/`VERIFY_HF=0` Done bar |
| F9 Cross-service | PASS | None required |
| F10 Assumptions | FAIL | Clipping assumed (G4); acceptance unlocked (SF1) |
| F11 Effort drivers | PASS | Listed above |
| F12 PM questions | PASS | Blocking 1–3; Defer 1–4 |
