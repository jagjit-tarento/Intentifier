# Feasibility report — INIT-INTENTIFIER-007 (W6)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W6**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-007-w5-llm-tui` @ `2b662c8` (W6 not cut yet) |
| Review scope | **W6 only** — close-out / `/ground-spec`: S7 Met; INIT Status **Done**; as-built marks INIT-007 Done; Active INIT → none; align as-built ↔ `tests/README.md` ↔ AGENTS / profile / spec README. **Not** new product features, live Cara/LLM HTTP, multi-turn ask-merge |
| Canon | INIT W6 L116; S7 L142; Ground-spec L144–146; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-007.md) Phase W6 **stub** L170–172 |
| Prior | W5 Done — LlmPort + FakeLlmPort; ask/llm paths; response templates; TUI route/reply; S5–S6 **Met** @ `2b662c8` |

## Summary

**W6 is buildable** as a **docs + gate** close-out. Product path for INIT-007 (full-bank schemas → extract → score/route → ToolPort → LlmPort/response → TUI) is already **Done** on the W5 tip; S1–S6 are **Met**. On this tip, `make check`, `make test` (219 passed), and `VERIFY_HF=0 verify_all` already exit 0. Remaining work is Status/S7 flips, tracker/docs alignment (`AGENTS` Active INIT → none), expand Phase W6 TASK list, re-run the regression gate, and optionally emit a short ground report. **0 Critical.** Main locks: (1) expand Phase W6 plan before coding; (2) whether `VERIFY_HF=0` satisfies S7 `verify_all` green; (3) how aggressively to scrub stale “Accepted / W6 Planned” pointers (spec README still says W0–W2 Done).

**Findings:** 11 total (0 Critical, 4 Should fix, 2 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 219 collected / **219 passed** | `make test` @ `2b662c8` |
| Live verify | 8 scripts; route/response labels + TSV `llm_used`/`response_text` asserts live (SKIP under `VERIFY_HF=0`) | `verify_tui_type_classify` / `verify_tui_select_random`; `VERIFY_HF=0 verify_all` → exit 0 |
| Lint gate | **green** | `make check` — ruff check + format |
| Product code W1–W5 | Live: schemas, extract, route, tools, llm, response, TUI widgets | `intentifier.{args,route,tools,llm,response}`, `pipeline.classify_and_route`, `tui/format_route.py`, screens |
| S1–S6 | **Met** in INIT | INIT L136–141 |
| S7 | **Planned W6** | INIT L142 |
| INIT Status | **Accepted** — W0–W5 Done; W6 Planned | INIT L6 |
| As-built product rows | W1–W5 capabilities **Done**; close row **Planned** | `implementation-status.md` L34–39 |
| As-built harness | Still “Accepted — W0–W5 Done; W6 Planned” | L75 |
| AGENTS Active INIT | Points at INIT-007 W6 Planned | `AGENTS.md` L20 |
| Profile | “W0–W5 Done; W6 Planned” | `00-service-profile.md` L22, L45 |
| Spec README | **Stale** — “W0–W2 Done; W3–W6 Planned” | `docs/specification/README.md` L19, L35 |
| Plan W6 | Stub only; WorkManifest yaml still `active_wave: W5` / W5 `status: next` | Implementation-Plan L170–172, L216–244 vs frontmatter `active_wave: W6` |
| Branch tip | W5 Done; W6 not cut | `2b662c8`; Spec branch pattern `…-w6-<slug>` |

## Traceability matrix (W6)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S1 | Full-bank schemas (63) + parity | `data/arg_schemas.yaml`; `test_arg_schema.py` | yes | n/a | **aligned** |
| S2 | Extract all intents; gold; rule_strength | `extract.py`; gold 76 rows; skip removed | yes | n/a | **aligned** |
| S3 | Scorer + RouteDecision + TSV §5e | `intentifier.route`; `classify_and_route` | yes | optional | **aligned** |
| S4 | ToolPort direct; no LlmPort | `FakeToolPort`; `test_tool_port` / `test_route_pipeline` | yes | n/a | **aligned** |
| S5 | LlmPort ask/llm → tool/phrase | `FakeLlmPort`; `test_llm_port` / pipeline | yes | n/a | **aligned** |
| S6 | TUI confidence/route/outcome/response | `#result-*` widgets; Pilot + live labels | yes | skip-or-pass | **aligned** |
| S7 / W6 L116 | Gate green + as-built marks INIT-007 **Done** | Gate green on tip; Status/as-built close still Planned | gate | `verify_all` | **gap** (docs/status) |
| Ground-spec L144–146 | Spec ↔ as-built ↔ tests README; live Cara/LLM OOS | Feature map W1–W5 Done; Active INIT still 007 | — | — | **partial** |
| W6 L116 | Close-out; optional polish; Active INIT → none | AGENTS still Active INIT-007 | none required | none new | **gap** |
| Out of scope | Live Cara/LLM **required**; multi-turn ask-merge | Deferred L120–125; INIT OOS L160–166 | — | — | **aligned** |
| Prior waves S1–S6 | Already Met | Units + verifies in place | yes | skip-or-pass | **aligned** — do not re-implement |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | Product path complete; fakes satisfy Done; live HTTP OOS |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W6** before close: TASK/FILE/TEST for Status/S7 flips, AGENTS Active INIT → none, as-built Done narrative, profile/README scrub, gate, WorkManifest complete / initiative closed. Stub today; WorkManifest yaml still says W5 `next`. | Implementation-Plan L170–172, L216–244; REQ-W6 deferred L92 |
| SF2 | F5 / F6 | **Define “as-built marks INIT-007 Done”.** Recommend: INIT Status → **Done**; as-built close row L39 → **Done**; harness Domain line → INIT-007 **Done**; keep W1–W5 capability rows; move deferred “Arg schemas for full intent bank \| In scope W1” → Done/historical. | INIT L142; as-built L39, L75, L122 |
| SF3 | F10 | **Lock S7 verify bar.** Prior closes used `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` (HF scripts SKIP; aggregator still reports PASS). Tip already green under that bar. Recommend same unless PM requires at least one HF live PASS before Done. | INIT L142; tip gate run 2026-07-29 |
| SF4 | F6 | **Scrub stale index docs.** `docs/specification/README.md` still “W0–W2 Done; W3–W6 Planned”; flip to **Done** and align profile / tests README Initiatives line. | README L19, L35 vs INIT L6 (W0–W5 Done) |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | No new verify script required for W6. Gate = existing `make check` / `make test` / `verify_all`. Optional polish must not add cosine/gold re-asserts. | INIT L116 “Close-out”; overlap L128 |
| V2 | F7 | Overlap already correct for W1–W5; W6 should not introduce unit/verify duplicates. Live Type/Select already assert route/response prefixes when HF runs. | Spec L128; verify scripts |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F6 | `00-service-profile.md` still “W6 Planned” — scrub in W6 ground-spec. | profile L22, L45 |
| G2 | F6 | Spec README drafts still “promote in INIT-007 W1” though promoted — optional wording cleanup. | `docs/specification/README.md` L28 |
| G3 | F6 | INIT Problem section still present tense (pre-007 framing) — refresh to past/as-built on close. | INIT L16–21 |
| G4 | F11 | “Optional polish” is unbounded — default **no code polish** in W6 unless a listed bug blocks Done. | INIT L116 |
| G5 | F5 | Plan frontmatter `active_wave: W6` vs WorkManifest `active_wave: W5` / W5 `status: next` — reconcile in W6 plan expand. | Implementation-Plan L7 vs L216–238 |

## Impact surface (W6)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| INIT | `INIT-INTENTIFIER-007.md` — Status Done; W6 Done; S7 Met; rev note | none |
| As-built | `implementation-status.md` — close row Done; harness Done; deferred scrub | none |
| Trackers | `AGENTS.md` Active INIT → none; `tests/README.md`; `docs/specification/README.md`; `00-service-profile.md` | none |
| Plan | Phase W6 expand → WorkManifest complete / status closed | none |
| Optional | Short `Ground-Report-INIT-INTENTIFIER-007.md` if playbook expects it | none |
| Product `src/` | **None** expected | gate only |
| Out of W6 | Live Cara/LLM HTTP; multi-turn ask-merge; Batch rich route UI; new extract/scorer math | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Unmerged W0–W5 wave branches vs `main` | W6 branch from W5 tip `2b662c8`; merge order is process, not product scope |
| A2 | Treating SKIP as green for S7 challenged later | Lock SF3 in plan; document `VERIFY_HF=0` in W6 Done notes |
| A3 | Profile/AGENTS/spec README left pointing at Active 007 after Status Done | Explicit TASK checklist (SF2/SF4) |
| A4 | Scope creep into “optional polish” | Default G4 — no `src/` changes unless gate fails |

## Recommended spec / plan edits

- Expand Phase W6 TASK/FILE/TEST (docs + gate only).
- Lock SF3: `VERIFY_HF=0` gate sufficient for S7.
- Lock SF2 Done definition (INIT Status + Active INIT none + as-built close Done).
- Default G4: no optional polish unless blocking bug found during ground-spec scrub.
- Flip spec README L19/L35 (stale W0–W2) and profile L22/L45 as part of ground-spec.
- Reconcile WorkManifest yaml with frontmatter (G5).
- Optional: past-tense Problem refresh (G3); draft caption cleanup (G2).

## Effort drivers (F11) — W6

- Multi-file docs scrub (mechanical)
- Gate re-run (minutes; already green on tip)
- No feature code expected
- Risk of missing a stale “Accepted / Planned” pointer (checklist mitigates)

## PM questions

### Blocking

1. **S7 verify bar (SF3):** Is `VERIFY_HF=0` (SKIP HF verifies; aggregator PASS) enough to mark S7 Met / INIT Done, or must HF live verifies PASS once?
2. **Active INIT (SF2):** Confirm AGENTS Active INIT → **none** (INIT-007 listed only among closed priors), matching INIT-006 close pattern?

### Defer

1. Emit a separate `Ground-Report-INIT-INTENTIFIER-007.md`, or is INIT Status Done + as-built/README alignment enough?
2. Any optional polish before close? Default **none**.
3. Draft README “promote in W1” caption cleanup in W6 or leave historical?
4. Refresh INIT Problem to past tense in W6, or leave as historical framing?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 219 units green; W5 tip; S1–S6 Met; S7 Planned; gate green under VERIFY_HF=0 |
| F2 Spec → service map | PASS | W6 docs-only; `src/` already complete for S1–S6 |
| F3 Spec → verify map | PASS | Existing verify_all; V1 no new script |
| F4 Spec → unit map | FAIL→SF1 | Phase W6 stub; no new units expected |
| F5 As-built drift | FAIL→SF2/G5 | Capabilities Done; Status/close/narrative not Done; WorkManifest drift |
| F6 Docs drift | FAIL→SF4/G1/G2/G3 | AGENTS/profile/READMEs still Planned W6; spec README stale W0–W2 |
| F7 Overlap risk | PASS | V2 — don’t add duplicates |
| F8 CI vs live boundary | PASS | No GHA; SF3 lock VERIFY_HF |
| F9 Cross-service / contracts | PASS | §5e/§7/§8 live; Cara/LLM HTTP OOS |
| F10 Assumptions | FAIL→SF3 | S7 green definition |
| F11 Effort drivers | PASS | Docs + gate (G4 polish bound) |
| F12 PM questions | PASS | 2 blocking + 4 defer |

## Verdict

**Buildable — proceed to `/spec-implementation-plan` W6.** Defaults if unanswered: **VERIFY_HF=0** for S7, **Active INIT → none**, **no product polish**, ground alignment via INIT/as-built/AGENTS/README/profile (separate Ground-Report optional). Cut `feature/INIT-INTENTIFIER-007-w6-closeout` from `2b662c8`.
