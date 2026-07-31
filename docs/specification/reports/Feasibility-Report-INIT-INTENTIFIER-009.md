# Feasibility report — INIT-INTENTIFIER-009 (W4)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-009 |
| Spec | `docs/specification/product/INIT-INTENTIFIER-009.md` |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/implementing-spaCy-basic` |
| Review scope | **W4** — promote-or-opt-in + ground-spec + close (S5) |
| Prior | W1–W3 Done (`a7af5c8` / `dd901e3` / `34971cf`); plan `active_wave: W4` |

## Summary

W4 is **buildable as a docs/decision close-out** — almost certainly **no product-code change**. Bake-off evidence already **fails the promote-default gate** on place/clock completeness (spaCy **−1.89 pp** vs regex) while strong-rule gold holds at 100% both engines. Numeric Spec budgets for p95 `extract_ms` / RSS were never locked and RSS was never measured; for a **remain-opt-in** decision those budgets are moot if completeness does not improve. Main work: document the decision, mark INIT **Done**, ground as-built/AGENTS/service-profile pointers, re-run `make check` / `make test`.

**Findings:** 7 total (0 Critical, 3 Should fix, 2 Verify, 2 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit / verify | SpaCy wiring + bake-off + session preload live; core CI without spaCy | W1–W3 tips; `tests/README.md` INIT-009 row |
| Bake-off | Report committed; place/clock completeness regex 100% vs spaCy 98.1%; strong-rule exact 100%/100%; spaCy p95 `extract_ms` ~6–9 ms (warm) on Pi host | `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md` |
| Default engine | Still `regex` in Settings / `.env.example` | `config.py` `DEFAULT_EXTRACT_ENGINE`; `.env.example` |
| As-built | INIT-009 capability **Live (opt-in)**; harness says Active W0–W3; promote W4 | `implementation-status.md` |
| AGENTS | Active INIT → INIT-009 | `AGENTS.md` |
| Plan W4 | Stub: TASK-W4-01 decision; TASK-W4-02 ground-spec + Done | Implementation-Plan Phase W4 |
| RSS | Not measured | Bake-off locks: “RSS = out of W2 (W4)” — still absent |

## Traceability matrix

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| S1–S4 | Spec/ADR, wiring, bake-off, session | Tips W0–W3 | yes | bake-off | **exists** |
| Promote gate | place/clock completeness↑ **and** latency/RSS budget **and** no strong-rule regress | Completeness ↓; strong OK; no budget/RSS | — | bake-off | **fail promote** (evidence) |
| S5 / W4 | Promote-or-opt-in documented; INIT Done; gates green | Decision text still “deferred to W4” | — | — | **gap** (docs) |
| Goals Promote | Default stays regex unless gates pass | Default already regex | — | — | **aligns with remain-opt-in** |
| ADR-008 §6 | Promote only after gates; else opt-in | ADR Accepted; decision not finalized in report | — | — | **partial** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Promote is not justified by current gold.** Place/clock completeness Δ = **−1.89 pp**; overall exact also slightly worse. Gate requires completeness↑. Recommend **remain opt-in** (`EXTRACT_ENGINE` default `regex`). | INIT promote gate; Extract-Bakeoff Decision notes; place/clock table |
| SF2 | F10 | **Spec latency/RSS budgets still undefined.** Measuring RSS now only matters if promoting. For remain-opt-in, document **RSS not required** / budgets unused. Do not invent promote numbers post-hoc to force a flip. | INIT “within Spec budget”; no numbers in contracts/INIT; bake-off report-only |
| SF3 | F5 / F6 | **Ground-spec doc surface for Done.** Update INIT Status → Done + S5 Met; bake-off Decision final; as-built Live→**Done** + harness Active→Done; `AGENTS.md` Active INIT → none (INIT-009 in prior closed); optional `00-service-profile.md` one-liner; plan W4 Done + tip. | INIT S5; as-built “Active … promote W4”; `AGENTS.md` Active INIT-009 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F8 | Re-run `make check` + `make test` at close (S5). Optional: `VERIFY_SPACY=0` bake-off still SKIP. No new verify script required. | INIT S5; plan TASK-W4-02 |
| V2 | F7 | Gold is regex-shaped (exact-match floors). spaCy “loss” may understate messy-ASR value. Remain-opt-in still correct for **this** gate; future INIT may need ASR-ish gold if promote revisited. | `tests/fixtures/args_gold.tsv`; bake-off Δ negative |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | W4 maps to **docs only** if remain-opt-in — no `src/` / default flip. | DEFAULT already regex |
| G2 | F9 | No cross-service. | INIT OOS Cara |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Decision | `Extract-Bakeoff-INIT-INTENTIFIER-009.md` Decision section; INIT S5 / Status / W4 Done | — |
| ADR (optional) | ADR-008 Consequences note “INIT-009 closed: remain opt-in” | — |
| As-built | capability Status **Done**; harness Active→Done | — |
| Tracker | `AGENTS.md` Active INIT | — |
| Plan | W4 Done + tip; `status` / `active_wave` | — |
| Service profile | `00-service-profile.md` if other INITs listed there | — |
| Code | **None** expected for remain-opt-in | `make check` / `make test` |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Operators expect spaCy default after INIT | Explicit remain-opt-in in bake-off + INIT Status Done |
| R2 | Skipping RSS looks incomplete | State: completeness gate failed first; RSS N/A for this close |
| A1 | Remain-opt-in is the W4 product decision | Matches bake-off + Goals Promote |
| A2 | Ground-spec = docs alignment + green gates, not new features | Matches S5 |

## Recommended spec / plan edits

- Expand Implementation Plan Phase W4 locks: **decision = remain opt-in**; no default flip; RSS deferred indefinitely (or “not measured; not needed for remain-opt-in”); FILE list for docs; gate commands.
- Bake-off Decision: replace “deferred to W4” with final **remain opt-in** + rationale (Δ pp, strong-rule OK, latency/RSS unused).
- INIT: Status **Done**; S5 Met; W4 Done.

## PM questions

### Blocking

*(none — remain-opt-in is strongly evidenced; proceed with documented assumption)*

### Defer

1. **Confirm remain-opt-in** (recommended) vs force-promote despite −1.89 pp (would violate locked gate)?
2. **RSS:** skip for close, or one-shot measure for the report appendix only (not gate)?
3. **ADR-008:** add short “Closed INIT-009: remain opt-in” note, or leave ADR as-is and point from INIT only?
4. **Gold caveat:** mention in decision that `args_gold` is regex-aligned (future ASR gold OOS this INIT)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Bake-off + as-built + tips inventoried |
| F2 Spec → service map | PASS | Docs-only for remain-opt-in — G1 |
| F3 Spec → verify map | PASS | No new verify; re-run gates — V1 |
| F4 Spec → unit map | PASS | No new units required |
| F5 As-built drift | FAIL | Still Active/Live pending Done — SF3 |
| F6 Docs drift | FAIL | INIT/AGENTS/bake-off Decision pending — SF3 |
| F7 Overlap risk | PASS | No duplicate assert risk |
| F8 CI vs live boundary | PASS | Unchanged |
| F9 Cross-service | PASS / N/A | — |
| F10 Assumptions | FAIL | Budgets unused; promote fails completeness — SF1, SF2 |
| F11 Effort drivers | PASS | Docs + decision; low effort |
| F12 PM questions | PASS | Defer Q1–Q4 |

**Verdict:** **Buildable** — close as **remain opt-in**; document decision + ground-spec; do not flip default.
