# Feasibility report — INIT-INTENTIFIER-003 (W0)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-003 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-003.md](../product/INIT-INTENTIFIER-003.md) (wave **W0**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-003-w0-capability-spec` (rebased on `main` after INIT-002 merge) |
| Review scope | **W0 only** — Spec + ADR-004 + contracts + draft corpus + as-built Planned; **no runtime code** |
| Canon | INIT-003 W0; ADR-004 (Accepted on W0 closeout); [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-003.md) Phase W0; [03-data-contracts](../product/03-data-contracts.md) §1a/§4b/§5b |
| Product lock | Hard capability→intent cosine hierarchy; dual output; flat classify removed after cutover |
| Follow-up | **SF4 resolved** — INIT-002 merged to `main` (`3b22333`). Blocking Q1 answered: merge INIT-002 first. |

## Summary

**W0 is buildable and largely already delivered on this branch** as a docs-only Spec slice. **0 Critical.** Remaining W0 closeout at review time: status flips, taxonomy/contract naming, merge-base vs `main`. **Update (same day):** INIT-002 is on `main`; W0 acceptance tasks close SF1–SF3 / G2 in the W0 implementation PR. Runtime gaps remain expected until W1–W3.

**Findings:** 9 total (0 Critical, 4 Should fix, 2 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 56 passing; flat v1 bank | `make test`; `tests/unit/test_intents.py` expects `version: 1` |
| Live verify | Domain + TUI inventory; no hierarchy scripts | `tests/verify/verify_all.py` L9–16; `tests/README.md` L64–76 |
| As-built | Hierarchy row **Planned**; INIT-001/002 Done | `implementation-status.md` L15–18 |
| Runtime bank | Flat `data/intents.yaml` v1 | `IntentBank.load` rejects non-1 (`intents.py` L55–57) |
| Classify | Flat nearest intent centroid | `classify.Prediction` has `intent_id` only (`classify.py` L18–22) |
| Draft corpus | v2 under `product/drafts/` — **not** loaded | `drafts/intents-v2-capabilities.yaml`; header “NOT loaded by runtime yet” |
| W0 docs | Present on branch | INIT-003, ADR-004, plan, contracts §1a/§4b/§5b |
| Merge base | Tip stacks INIT-002 W0–W5; `main` = INIT-001 W3 | `git log main..HEAD`; `main` @ `e11d872` |

## Traceability matrix (W0)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| W0 | Accept INIT + ADR-004 | INIT Status **Draft**; ADR **Proposed** | n/a | docs gate | **partial** — content ready; status flip pending |
| W0 | Contracts amended §1/§4/§5 | `03-data-contracts.md` §1a, §4b, §5b | n/a | n/a | **exists** |
| W0 | Draft YAML reviewed | Draft: 17 caps, all v1 intents, drive-settings examples | n/a | n/a | **exists** (review = human accept) |
| W0 | As-built “Planned” | as-built L18 | n/a | n/a | **exists** |
| S1 (later) | ≥ listed capabilities | Draft has all 17 required caps | — | — | **aligned** (draft) |
| S6 (later) | refine drive settings → `vehicle_settings` | Example in draft `open_drive_settings` | — | W3 | **aligned** (data only) |
| W1+ | v2 loader / dual centroids / dual Prediction | Still v1 loader + flat classify | gap | gap | **gap** (post-W0 — expected) |
| Constraint | No initiative blocks in AGENTS | AGENTS points Active INIT path only | — | — | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F5 / F10 | **W0 closeout incomplete:** INIT Status still **Draft**; ADR-004 still **Proposed**; Spec README still “Draft”. W0 target is accept — flip on Spec merge / W0 acceptance commit. | INIT L6; ADR-004 L5; `docs/specification/README.md` Active table |
| SF2 | F6 | **`tests/README.md` omits INIT-003** (still 001 + 002 only). Add Planned / hierarchy note on W0 accept so feature map does not drift. | `tests/README.md` L5 vs as-built L18 |
| SF3 | F10 | **Taxonomy table vs draft intent ids diverge** (INIT says `set_temperature` / `defrost`; draft has `set_cabin_temperature` / `defrost_windows` / `toggle_ac`). S1 allows “documented renames” — either update INIT table to draft ids or add an explicit rename appendix. | INIT L72; draft `climate` intents |
| SF4 | F9 / F10 | **Merge base:** ~~`main` lacks TUI~~ — **RESOLVED:** INIT-002 merged to `main` (`3b22333`); INIT-003 rebased. | `origin/main` includes W5 tip |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | W0 verify = `make check && make test` only — **correct**; no new verify scripts required for docs wave. Confirm Spec PR checklist states that. | INIT W0 verify focus L102; plan TASK-W0 verify |
| V2 | F7 | Overlap rule for later waves is clear (no MiniLM quality in TUI verify). W0 has no unit/verify dual path — **PASS** for W0. | INIT L119 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Runtime modules still flat — expected until W1–W4. Impact listed below for planning, not W0 defect. | `intents.py` L55–57; `classify.py`; `logging_tsv.py` columns |
| G2 | F6 | Contracts §2 still says sentences used by **CLI** select/random — stale post-INIT-002. Cosmetic for W0; scrub with Spec edits. | `03-data-contracts.md` L81 |
| G3 | F10 / F11 | Hard hierarchy + always-on `unsupported` capability may **cascade** or **absorb** ambiguous probes; S6 success not guaranteed by taxonomy alone. Mitigate in W3 fixture/verify; soft re-rank deferred. | ADR-004 Consequences; INIT Out of scope soft re-rank |

## Impact surface (post-W0 — for awareness)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| W1 Bank | `data/intents.py`, promote `data/intents.yaml`, fixtures | `test_intents.py`; mini → v2; `verify_data_load_counts` |
| W2 Precompute | `scripts/precompute_*.py`, `artifacts.py` | FakeEmbedder units; HF precompute verify |
| W3 Classify | `classify.py` `Prediction` | `test_classify.py`; classify verify + settings fixture |
| W4 UX/log | `logging_tsv.py`, `pipeline.py`, `batch.py`, `tui/screens/*` | TSV units; TUI Pilot asserts capability field |
| W5 Close | as-built, feature map, INIT Done | `verify_all` scrub |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Spec assumes INIT-002 Done on the line of development used for W1+ | Merge or explicitly stack INIT-002 → main before W1 |
| R2 | Draft YAML is canon for promote; INIT summary table is non-normative on intent names | SF3 — lock draft ids in INIT |
| R3 | Artifact key name: contracts use `intent_capability_ids`; INIT W2 line says `capability_of_intent` map | Unify naming in contracts/plan before W2 |
| R4 | Promoting v2 in W1 alone breaks flat classify until W2/W3 | Plan already prefers W1+W2 tight sequence / clear refuse error |
| A1 | Example-union capability centroids are sufficient vs mean-of-intent-centroids | ADR-004 alternatives; revisit only if W3 gold fails |
| A2 | Cosine hard hierarchy meets Kara min-error enough for this INIT | Out of scope: ML heads, abstain required |

## Recommended spec edits (W0 acceptance PR — no silent runtime fixes)

1. Flip INIT Status → **Accepted** (or “Spec accepted — W0”); ADR-004 → **Accepted**; refresh README/ADR index.
2. Align INIT taxonomy “Includes” column with **actual draft intent ids** (climate, media extras, locks).
3. Add one line to `tests/README.md` Initiatives: INIT-003 Planned / hierarchy.
4. Fix contracts §2 “CLI select/random” → TUI select/random.
5. Note merge prerequisite: INIT-002 on `main` (or document stacked delivery).
6. Optional: unify `capability_of_intent` vs `intent_capability_ids` wording in INIT W2 row vs contracts §4b.

## PM questions

### Blocking

1. **Merge strategy:** Must INIT-002 W0–W5 land on `main` before INIT-003 Spec/`W0` merge, or is stacked feature-branch delivery accepted until a later integration PR?
2. **W0 acceptance:** Approve flipping ADR-004 + INIT-003 from Proposed/Draft to **Accepted** on this content, with SF3 taxonomy id alignment as a same-PR doc fix?

### Defer

1. Is **`unsupported` / `out_of_scope`** required in stage-1 ranking for INIT-003, or may it remain catalog-only until abstain thresholds (post-W5)?
2. For S6, is a **single gold fixture probe** enough, or do you want a small settings-vs-navigate confusion set in W3 verify?
3. Confirm **hard hierarchy only** for this INIT (no soft top-2 re-rank even if cascade shows up in W3)?
4. Artifact packaging preference for W2: **single `.npz`** with both levels vs split files (contracts allow either)?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Units/verify/as-built/draft documented |
| F2 Spec → service map | PASS (W0) | Docs-only; runtime mapped as **gap/expected** for W1+ |
| F3 Spec → verify map | PASS | W0 = make check/test; no new verify claimed |
| F4 Spec → unit map | PASS | W0 none; later waves mapped |
| F5 As-built drift | FAIL→SF1 | Planned row OK; Status/ADR not Accepted yet |
| F6 Docs drift | FAIL→SF2, G2 | tests/README; contracts CLI wording |
| F7 Overlap risk | PASS | W0 N/A; later rule stated |
| F8 CI vs live boundary | PASS | No CI; local gate; W0 docs |
| F9 Cross-service touch | PASS / SF4 | Contracts+ADR exist; merge-base vs main |
| F10 Assumptions | FAIL→SF3, G3, R* | Taxonomy names; cascade; stack |
| F11 Effort drivers | PASS | See impact surface; W0 low (docs) |
| F12 PM questions | PASS | Blocking + Defer numbered above |

### F11 Effort drivers (by wave — not hours)

| Wave | Drivers |
|------|---------|
| **W0** | Spec acceptance edits; merge-base decision |
| **W1** | Nested YAML validation; global unique intents; fixture rewrite; promote large corpus |
| **W2** | Dual matrices + meta schema bump; hash invalidation |
| **W3** | Two-stage rank; Prediction breaking change; FakeEmbedder tests; settings regression fixture |
| **W4** | TSV column additive migration; all TUI result panes; pipeline/batch wire-through |
| **W5** | verify_all / as-built Done; optional summary-by-capability |

---

**Merge recommendation (W0 Spec):** **Accept with Should-fix doc edits** (SF1–SF3) and an explicit answer to Blocking Q1 on merge base. Do **not** start W1 runtime until Spec Accepted and stack/main strategy is clear.
