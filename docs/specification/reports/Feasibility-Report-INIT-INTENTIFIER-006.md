# Feasibility report — INIT-INTENTIFIER-006 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-006 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-006.md](../product/INIT-INTENTIFIER-006.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-006-w4-tui-args` @ `63a7df3` (W5 not cut yet) |
| Review scope | **W5 only** — close-out / `/ground-spec`: S6 Met; INIT Status **Done**; Active INIT → none; align as-built ↔ tests README ↔ AGENTS. **Not** new product features, Cara, extract rules, Batch arg UI |
| Canon | INIT W5 row L102; S6 L127; Ground-spec L129–131; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-006.md) Phase W5 **stub** L177–179 |
| Prior | W4 Done — TUI args + missing @ `63a7df3`; S1–S5 **Met** |

## Summary

**W5 is buildable** as a **docs + gate** close-out. Product work for the three-intent slice (schema → extract → pipeline/TSV → TUI) is already **Done** on the W4 tip; as-built capability rows for W1–W4 are **Done**. Remaining work is Status/S6 flips, tracker/docs alignment (`AGENTS` Active INIT → none), expand Phase W5 TASK list, run the regression gate, and optionally emit a short ground report. **0 Critical.** Main locks: (1) expand Phase W5 plan before coding; (2) whether `VERIFY_HF=0` (SKIP HF verifies) satisfies S6 `verify_all` green; (3) how aggressively to scrub stale “Accepted / Planned W5” pointers (profile, drafts captions).

**Findings:** 9 total (0 Critical, 3 Should fix, 2 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 171 collected | `pytest tests/unit/ --collect-only -q` |
| Live verify | 8 scripts; args labels + TSV header asserts live (SKIP under `VERIFY_HF=0`) | `tests/README.md` L74–87 |
| Product code W1–W4 | Live: schemas, extract, pipeline/TSV, TUI widgets | `intentifier.args`, `pipeline.py`, `tui/format_args.py`, screens |
| S1–S5 | **Met** in INIT | INIT L122–126 |
| S6 | **Planned W5** | INIT L127 |
| INIT Status | **Accepted** — W0–W4 Done; close-out Planned W5 | INIT L6 |
| As-built product rows | All four INIT-006 capabilities **Done** | `implementation-status.md` L29–32 |
| As-built narrative | Still “Accepted; W4 Done; close-out Planned W5” | L64 |
| AGENTS Active INIT | Points at INIT-006 Planned W5 | `AGENTS.md` L20 |
| Profile | Stale “Accepted W0; runtime Planned” | `00-service-profile.md` L44 |
| Plan W5 | Stub only | Implementation-Plan L177–179 |
| Branch tip | W4 Done; W5 not cut | `63a7df3`; WorkManifest W5 `status: next` |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S6 / W5 | Gate green + as-built marks INIT-006 **Done** | Capabilities Done; INIT Status still Accepted; harness line not Done | gate only | `verify_all` | **gap** (docs/status) |
| Ground-spec L129–131 | Spec ↔ as-built ↔ tests README aligned; Cara/LLM/full-bank remain OOS | Feature map W1–W4 Done; Active INIT still 006 | — | — | **partial** |
| W5 L102 | Close-out; optional polish; Active INIT → none | AGENTS still Active INIT-006 | none required | none new | **gap** |
| Out of scope | Cara, LLM slots, ask-merge, full-bank schemas | Deferred table L105–108 | — | — | **aligned** |
| Prior waves S1–S5 | Already Met | Units + verifies in place | yes | skip-or-pass | **aligned** — do not re-implement |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W5** before close: TASK/FILE/TEST for Status/S6 flips, AGENTS Active INIT → none, as-built Done narrative, profile/README scrub, gate, WorkManifest complete / initiative closed. Stub today. | Implementation-Plan L177–179; REQ-W5-* stub L60 |
| SF2 | F5 / F6 | **Define “as-built marks INIT-006 Done”.** Recommend: INIT Status → **Done**; as-built harness Domain line → INIT-006 **Done**; optional single summary capability row “Arg extract slice (INIT-006) \| **Done** \| W1–W5”; keep W1–W4 rows as-is. | INIT L127; as-built L64 vs L29–32 |
| SF3 | F10 | **Lock S6 verify bar.** Prior closes used `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` (HF scripts SKIP = aggregator PASS). Recommend same unless PM requires at least one HF live PASS before Done. | INIT L127; tests README; prior INIT-005/004 pattern |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | No new verify script required for W5. Gate = existing `verify_all` + `make check` / `make test`. Optional polish must not add cosine/gold re-asserts. | INIT L102 “Close-out”; overlap L114 |
| V2 | F7 | Overlap already correct for W1–W4; W5 should not introduce unit/verify duplicates. | Spec L114 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F6 | `00-service-profile.md` L44 still “Accepted W0; runtime Planned” — scrub in W5 ground-spec. | profile L44 |
| G2 | F6 | Spec README / tests README Initiatives still “Accepted; … Planned W5” — flip to **Done** in W5. | `docs/specification/README.md` L24, L33; `tests/README.md` L5 |
| G3 | F6 | Draft captions in spec README still say “promote in INIT-006 W1” though promoted — optional wording cleanup in W5. | `docs/specification/README.md` drafts rows |
| G4 | F11 | “Optional polish” is unbounded — default **no code polish** in W5 unless a listed bug blocks Done (shared result-pane mixin, cara_action display remain out). | INIT L102 |

## Impact surface (W5)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| INIT | `INIT-INTENTIFIER-006.md` — Status Done; W5 Done; S6 Met; rev 0.6 | none |
| As-built | `implementation-status.md` — Done narrative / summary | none |
| Trackers | `AGENTS.md` Active INIT → none; spec README; tests README; `00-service-profile.md` | none |
| Plan | Phase W5 expand → WorkManifest complete / status closed | none |
| Optional | Short `Ground-Report-INIT-INTENTIFIER-006.md` if playbook expects it | none |
| Product `src/` | **None** expected | gate only |
| Out of W5 | Cara; LLM; full-bank schemas; Batch arg UI; new extract rules | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Unmerged W0–W4 wave branches vs `main` | W5 branch from `63a7df3`; merge order is process (user/PR), not product scope |
| A2 | Treating SKIP as green for S6 challenged later | Lock SF3 in plan; document VERIFY_HF=0 in W5 Done notes |
| A3 | Profile/AGENTS left pointing at Active 006 after Status Done | Explicit TASK to clear Active INIT |

## Recommended spec / plan edits

- Expand Phase W5 TASK/FILE/TEST (docs + gate only).
- Lock SF3: `VERIFY_HF=0` gate sufficient for S6.
- Lock SF2 Done definition (INIT Status + Active INIT none + harness Done).
- Default G4: no optional polish unless blocking bug found during ground-spec scrub.
- Flip profile L44 and README drafts captions as part of ground-spec alignment.

## Effort drivers (F11) — W5

- Multi-file docs scrub (mechanical)
- Gate re-run (minutes)
- No feature code expected
- Risk of missing a stale “Accepted / Planned” pointer (checklist mitigates)

## PM questions

### Blocking

1. **S6 verify bar (SF3):** Is `VERIFY_HF=0` (SKIP HF verifies) enough to mark S6 Met / INIT Done, or must HF live verifies PASS once?
2. **Active INIT (SF2):** Confirm AGENTS Active INIT → **none** (INIT-006 listed only among closed priors), matching INIT-005 close pattern?

### Defer

1. Emit a separate `Ground-Report-INIT-INTENTIFIER-006.md`, or is INIT Status Done + as-built/README alignment enough?
2. Any optional polish before close (shared TUI result helper, show `cara_action`)? Default **none**.
3. Draft README “promote in W1” caption cleanup in W5 or leave historical?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 171 units; W4 tip; S1–S5 Met; S6 Planned |
| F2 Spec → service map | PASS | W5 docs-only; src already complete |
| F3 Spec → verify map | PASS | Existing verify_all; V1 no new script |
| F4 Spec → unit map | FAIL→SF1 | Phase W5 stub; no new units expected |
| F5 As-built drift | FAIL→SF2 | Capabilities Done; Status/narrative not Done |
| F6 Docs drift | FAIL→G1/G2/G3 | AGENTS/profile/READMEs still Planned W5 |
| F7 Overlap risk | PASS | V2 — don’t add duplicates |
| F8 CI vs live boundary | PASS | No GHA; SF3 lock VERIFY_HF |
| F9 Cross-service / contracts | PASS | §7 already live; Cara OOS |
| F10 Assumptions | FAIL→SF3 | S6 green definition |
| F11 Effort drivers | PASS | Docs + gate |
| F12 PM questions | PASS | 2 blocking + 3 defer |

**Buildable — proceed to `/spec-implementation-plan` W5.** Defaults if unanswered: **VERIFY_HF=0** for S6, **Active INIT → none**, **no product polish**, ground alignment via INIT/as-built/AGENTS/README/profile (separate Ground-Report optional).
