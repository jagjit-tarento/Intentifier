# Feasibility report — INIT-INTENTIFIER-003 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-003 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-003.md](../product/INIT-INTENTIFIER-003.md) (wave **W1**) |
| Repo | Intentifier |
| Date | 2026-07-22 |
| Branch | `feature/INIT-INTENTIFIER-003-w0-capability-spec` @ `e45d46d` (W0 Accepted; W1 not branched yet) |
| Review scope | **W1 only** — IntentBank v2 loader; promote draft → `data/intents.yaml`; mini fixtures; reject v1; actionable path if classify/precompute still flat |
| Canon | INIT W1 row; S1; contracts §1a; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-003.md) Phase W1; ADR-004 Accepted |
| Prior | [W0 feasibility](Feasibility-Report-INIT-INTENTIFIER-003.md) closed via W0 acceptance (`e45d46d`); INIT-002 on `main` |

## Summary

**W1 is buildable** on the Accepted Spec: rewrite `IntentBank.load` for nested `capabilities`, promote [`drafts/intents-v2-capabilities.yaml`](../product/drafts/intents-v2-capabilities.yaml) (17 caps / 63 intents) to `data/intents.yaml`, convert mini fixture + unit YAML to v2, reject `version: 1`. Downstream `compute_centroids` / precompute / flat `classify` can keep working **if** the bank still exposes a flat `intents: dict[str, Intent]` (with examples) — that is the recommended interim API. **0 Critical.** Main design lock: whether W1 alone may merge to `main` while classify remains flat (intent-only centroids), vs requiring W2 in the same integration window. Broad fixture scrub: many tests still embed `version: 1` stubs.

**Findings:** 10 total (0 Critical, 4 Should fix, 3 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Spec W0 | **Accepted**; taxonomy locked to draft ids | INIT-003 Status Accepted; ADR-004 Accepted |
| Runtime bank | Flat v1 `data/intents.yaml` | `data/intents.yaml` L1; loader `version != 1` → error (`intents.py` L55–57) |
| Draft corpus | v2 ready to promote | `product/drafts/intents-v2-capabilities.yaml` |
| `IntentBank` | No capabilities; flat `intents` only | `src/intentifier/data/intents.py` |
| Centroid / precompute | Iterates `bank.intents.items()` + examples | `centroid.py` L28–39; `scripts/precompute_intent_embeddings.py` |
| Classify | Flat artifact centroids only | `classify.py`; `artifacts.py` schema 1 |
| Mini fixture | v1 three intents | `tests/fixtures/intents_mini.yaml` |
| Unit intents tests | All assert v1 YAML | `tests/unit/test_intents.py` |
| Other units | Stub `version: 1\nintents: {}` for Settings paths | `test_tui_*.py`, `test_pipeline.py`, `test_artifacts.py`, … |
| Verify load | Loads Settings `INTENTS_PATH` via `IntentBank.load` | `verify_data_load_counts.py` L35–36 |
| As-built | Hierarchy **Planned** | `implementation-status.md` L18 |
| Feature map | Mentions INIT-003 Accepted Spec | `tests/README.md` Initiatives line |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code evidence | Unit | Verify | Status |
|-----------------|------------|---------------|------|--------|--------|
| W1 / S1 | `data/intents.yaml` schema v2 + ≥ listed capabilities | Still v1 on disk | — | `verify_data_load_counts` | **gap** |
| W1 | IntentBank v2 parse/validate; reject v1 | Loader expects v1 only | `test_intents.py` v1 | — | **gap** |
| W1 | Mini fixture v2 | `intents_mini.yaml` v1 | rewrite | HF/TUI verifies load mini | **gap** |
| W1 TASK-W1-04 | Clear error if classify/precompute still flat **or** keep interim flat intent API | `compute_centroids` needs `.intents` + examples | — | classify/precompute verifies | **partial** — design choice |
| Contracts §1a | Nested capabilities; global unique intent ids | Not implemented | add cases | — | **gap** |
| Centroid consumers | Unchanged intent examples API preferred | `centroid.py` L28 | keep green | precompute | **aligned** if flatten on load |
| S2–S6 | Dual centroids / hierarchy / TUI capability | Out of W1 | — | — | **deferred** W2–W4 |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F11 | **Lock W1 merge policy:** (A) W1 ships flattened `bank.intents` so precompute + flat classify still work after re-hash/re-precompute, **or** (B) W1 refuses classify/precompute until W2 and **do not merge W1 alone** to `main`. Plan prefers A+tight W2 follow-up. | Plan TASK-W1-04; `centroid.py` L28; INIT “flat removed after cutover” |
| SF2 | F4 | **Expand unit matrix beyond happy path:** reject v1; empty capabilities; duplicate intent id across caps; invalid capability id; missing capability description; promote load of full draft (or count smoke). | contracts §1a validation; `test_intents.py` today only v1 |
| SF3 | F4 / F6 | **Scrub all committed/fixture YAML that IntentBank loads** to v2 (`intents_mini.yaml` + any verify-used banks). Settings-only stubs with `version: 1` that are **never** `IntentBank.load`’d may stay or switch for consistency — document choice. | `rg 'version: 1'` under `tests/`; mini fixture |
| SF4 | F6 | **Update contracts lead-in** after W1: “loaders accept v1 only until W1” becomes stale; same PR should say runtime loads **v2 only**. | `03-data-contracts.md` L3 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 | W1 verify = `verify_data_load_counts` (+ `make check && make test`). Assert or print higher intent count (63) OK; script currently has **no hard count assert** — PASS if load succeeds. Optional: assert `version==2` / `capability` count in verify — avoid duplicating full validation already in units. | `verify_data_load_counts.py`; INIT W1 verify focus |
| V2 | F7 | Keep heavy validation in **units**; verify only “committed bank loads”. Do not re-assert every validation rule in verify. | INIT overlap rule; unit vs verify table |
| V3 | F8 | After promote, local users must **re-precompute** (intents_hash change) or classify mismatch-refuses — document in W1 PR/README note. Live HF verifies may FAIL until recompute even if loader is fine. | `classify.assert_artifacts_match`; hash on intents file |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | Suggested model shape (not mandated by code today): `Intent.capability_id`; `IntentBank.capabilities` + flat `intents` index; helpers `capability_of(intent_id)`. | Plan FILE-W1-01; ADR-004 map |
| G2 | F2 | `scripts/convert_intent_definitions.py` still emits **v1** — legacy; out of W1 critical path but will confuse if re-run. | `convert_intent_definitions.py` L50–58 |
| G3 | F5 | As-built hierarchy stays **Planned** after W1 (loader≠two-stage classify). Optionally add verification row “v2 intent bank load” unit=yes / live=yes — don’t mark full hierarchy Done. | as-built L18 |

## Impact surface (W1)

| Area | Likely files | Test touch |
|------|--------------|------------|
| Loader | `src/intentifier/data/intents.py`, `data/__init__.py` exports | `tests/unit/test_intents.py` rewrite |
| Corpus | Promote `docs/specification/product/drafts/intents-v2-capabilities.yaml` → `data/intents.yaml` | `verify_data_load_counts` |
| Fixtures | `tests/fixtures/intents_mini.yaml` → small v2 (e.g. navigation+media+time) | TUI/classify/batch verifies using mini |
| Docs | contracts L3; as-built note; `tests/README` feature map row | — |
| Consumers | Prefer **no** change to `centroid.py` if flat `intents` preserved | existing centroid/classify units |
| Stubs | TUI/pipeline Settings stubs | only if IntentBank.load starts being called on them |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Promote without loader update → total load failure | Land loader + YAML in same commit |
| R2 | W1 on `main` without W2 → product still flat-ranks all intents (including new settings) | Accept interim; hierarchy in W2–W3; or hold merge |
| R3 | intents_hash invalidates artifacts | Re-precompute; mismatch already refuses |
| R4 | Mini fixture missing capabilities used by gold/probes | Keep `distance`, `music_play`, `locale_time` under correct caps |
| A1 | Flattened `bank.intents` is allowed by Spec (file schema v2; in-memory index flat) | Document in as-built |
| A2 | Rejecting v1 is hard cutover (no dual-read) | Matches INIT locked decision |

## Recommended spec/plan edits (flag only — do not implement here)

1. Clarify in INIT or plan: W1 **in-memory** model may expose flat intent index for centroid compatibility; on-disk schema is v2 only.
2. Explicit merge rule: W1 alone OK under A1, with README “re-precompute”; hierarchy not claimed until W3.
3. Contracts L3 wording update listed as W1 FILE (with loader PR).
4. Optionally expand plan FILE list: `tests/README.md`, contracts lead-in, as-built verification row for “v2 bank load”.

## PM questions

### Blocking

1. **Merge policy:** May W1 merge to `main` with **flat classify still in force** (flattened intents + re-precompute), or must W1+W2 (dual centroids) land before `main`?
2. **TASK-W1-04:** Prefer **(A)** preserve `bank.intents` for centroid/classify continuity, or **(B)** hard-error classify/precompute until W2 artifacts exist?

### Defer

1. Should `verify_data_load_counts` assert exact `intent_count==63` / `capability_count==17`, or only successful load?
2. Retire or update `scripts/convert_intent_definitions.py` in W1, or leave as legacy v1 tool until touched?
3. Settings-only `version: 1` stubs in TUI units — convert to v2 stubs in W1 or leave until something loads them?
4. After W1, is promoting draft **byte-copy** (keep DRAFT header comments) OK, or strip draft banners in `data/intents.yaml`?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | Documented |
| F2 Spec → service map | PASS | `intents.py`, centroid, precompute, verify mapped |
| F3 Spec → verify map | PASS | `verify_data_load_counts`; V1 notes |
| F4 Spec → unit map | FAIL→SF2, SF3 | Need v2 tests + fixture scrub |
| F5 As-built drift | PASS / G3 | Planned OK; optional load row |
| F6 Docs drift | FAIL→SF4 | Contracts lead-in stale post-W1 |
| F7 Overlap risk | PASS | V2 guidance |
| F8 CI vs live boundary | PASS | No CI; hash/re-precompute note V3 |
| F9 Cross-service touch | PASS / SKIPPED | Local TUI; contracts only |
| F10 Assumptions | FAIL→SF1 | Merge + TASK-W1-04 |
| F11 Effort drivers | PASS | See below |
| F12 PM questions | PASS | Blocking + Defer |

### F11 Effort drivers (W1)

| Driver | Why it matters |
|--------|----------------|
| Nested YAML validation | Global uniqueness, capability+intent id regex, empty lists |
| API shape for `IntentBank` | Preserve vs break `compute_centroids` |
| Corpus promote | Large file move; hash churn |
| Fixture/test cascade | mini + many v1 unit strings |
| Docs contracts lead-in | Same PR as cutover |

---

**Merge recommendation (W1):** **Buildable — proceed after Blocking Q1/Q2.** Recommended default assumptions if unanswered: **A1 + merge W1 alone OK** (flat classify interim); **TASK-W1-04 = (A)** preserve flat `intents` index; follow with W2 promptly; document re-precompute.
