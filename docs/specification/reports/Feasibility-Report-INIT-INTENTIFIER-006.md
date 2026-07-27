# Feasibility report — INIT-INTENTIFIER-006 (W0 / initiative)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-006 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-006.md](../product/INIT-INTENTIFIER-006.md) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Review scope | **Whole INIT** after W0 Spec Accept — arg schemas + rule extract + missing-required + TSV/TUI for three-intent slice. **Not** Cara execute, LLM slots, full-bank schemas |
| Canon | INIT locked decisions; contracts §7 / §5d; ADR-005; drafts `arg_schemas_v1.yaml` + `args_gold_v1.tsv` |
| Prior | INIT-005 Done — RuntimeSession preload; classify/pipeline/TUI stable |

## Summary

**INIT-006 is buildable** as a thin vertical slice on top of existing classify. No blocking unknowns: schema YAML + `ArgsResult` are standard loaders; place/time/delay/task extractors for the three intents are rule-feasible against the committed gold draft; TSV/TUI follow prior INIT-003/004 patterns. **0 Critical.** Main locks: (1) gold is extract-only (given `intent_id`, not re-test classify); (2) XOR conflict → both names in `missing_required`; (3) no Cara execute this INIT; (4) all ~60 gold rows must pass (S2). Expand Implementation-Plan phases before each wave’s `/pre-implement`.

**Findings:** 8 total (0 Critical, 3 Should fix, 1 Verify, 4 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Classify / Prediction | Live hierarchy + latency + session reuse | `classify.py`; INIT-005 Done |
| Arg extract | **Absent** | no `ArgsResult` / `extract_args` |
| Arg schema SSOT | Draft only (W0) | `drafts/arg_schemas_v1.yaml` |
| Args gold | Draft ~60 rows (W0) | `drafts/args_gold_v1.tsv` |
| `runs.tsv` | Through INIT-004 latency cols | contracts §5a–c |
| TUI | Type/Select/Random show capability/intent/timings | screens + Pilot |
| As-built | INIT-006 rows **Planned** | `implementation-status.md` |
| ADR-005 | Accepted (W0) | `ADR-005-constrained-arg-extract.md` |

## Four-lane triage

| Lane | Finding | Blocks merge? |
|------|---------|---------------|
| **Product** | Path C locked: classify → schema extract → missing gate; tools deferred | No |
| **Engineering** | Loaders + rules + TSV/TUI match prior wave patterns | No |
| **Domain** | Three intents; gold draft covers complete + missing + XOR conflict | No — W2 owns extractor fidelity |
| **Impact** | Local library/TUI only; no Cara HTTP contract this INIT | No |

## Technical feasibility

### Schema load (W1)

YAML `version: 1` + three intents with `cara_action`, args, XOR constraint. Validation mirrors intent-bank loaders (`[a-z][a-z0-9_]*` ids, required fields). Promote draft → `data/arg_schemas.yaml`. **Feasible.**

### Rule extract (W2)

| Intent | Extract approach | Risk |
|--------|------------------|------|
| `navigate_direct` | Patterns after navigate/take me to/… → `destination`; never fill `origin` | Vague “there” → missing or weak destination — gold encodes expected |
| `distance` | “how far/long… to X”, “from A to B”, optional mode words | Ambiguous “how far is it?” → missing `destination` (gold) |
| `set_reminder` | Task phrases + clock (`7 PM`, `noon`) vs delay (`in 5 minutes`); XOR | Dual time+delay utterances → both missing (locked) |

Messy free-text tasks / song titles are **out of slice**; Option D (LLM) deferred. **Feasible** if W2 iterates rules until all gold rows pass.

### Pipeline + TSV (W3)

`classify_and_extract` = existing classify + `extract_args` on predicted intent. Append `args_json` / `missing_required` after `total_ms`. Units with FakeEmbedder or inject `intent_id`. **Feasible.**

### TUI (W4)

Extend Type/Select/Random result panes (Pilot + mocked extract). Batch: log columns only. **Feasible.**

## Traceability matrix

| Spec ref | Spec claim | Evidence path | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S1 / W1 | Schema loads 3 intents | promote + loader | yes | — | **Planned** |
| S2 / W2 | extract matches all gold | `args_gold.tsv` | yes | — | **Planned** |
| S3 / W3 | classify→extract, no math change | pipeline helper | FakeEmbedder | optional | **Planned** |
| S4 / W3 | TSV args cols | `append_run` | yes | optional header | **Planned** |
| S5 / W4 | TUI display | screens | Pilot | skip-or-pass | **Planned** |
| S6 / W5 | Gate + as-built Done | close-out | — | `verify_all` | **Planned** |
| Cara execute | Out of INIT | Deferred | — | — | **out of scope** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 | **Gold is extract-oracle only** — rows supply `intent_id`; W2 must not require classify accuracy for S2. Pipeline S3 may use inject/FakeEmbedder. | INIT S2; contracts §7c |
| SF2 | F10 | **XOR lock:** neither or both → `missing_required` includes both `time` and `delay`; drop conflicting fills. Codify in extractor + gold. | INIT locked; contracts §7a |
| SF3 | F4 | **Per-wave plan expand** before coding W1–W5 — Implementation-Plan carries TASK/FILE/TEST; re-run `/pre-implement` each wave. | delivery-model waves |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | No new HF-heavy verify required for S1–S2. Optional Type smoke for args columns/display under `VERIFY_HF`. Gate remains `make check && make test && verify_all`. | INIT unit/verify table |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F9 | Rule extract may miss edge paraphrases in gold until W2 iterates — budget rule tuning in W2, not W1. | gold draft |
| G2 | F10 | `unused_spans` may stay empty v1 — do not block S-criteria on non-empty spans. | INIT ArgsResult |
| G3 | F10 | Cara `cara_action` strings are map-only placeholders — confirm with Cara owners before a later execute INIT. | schema draft |
| G4 | F7 | Do not re-assert cosine/hierarchy/timing in new units/verifies. | INIT overlap rule |

## Impact surface

| Wave | Likely files/modules | Test touch |
|------|----------------------|------------|
| W0 | Spec, contracts, ADR, drafts, router docs | docs only |
| W1 | `intentifier/args/` (or `schema.py`); `data/arg_schemas.yaml` | `test_arg_schema.py` |
| W2 | extractors per intent; `extract_args` | `test_extract_*.py` + gold |
| W3 | `pipeline.py` / logging_tsv | pipeline + TSV units |
| W4 | TUI Type/Select/Random | Pilot |
| W5 | as-built / INIT Done / AGENTS | gate |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Gold expectations too strict for v1 rules | Adjust gold **or** rules in W2 with INIT revision note; keep S2 = all rows |
| R2 | Scope creep into Cara execute | ADR-005 + Deferred; refuse tool PRs in this INIT |
| R3 | Wrong predicted intent → wrong schema | Document cascade; S2 tests given-intent only |
| A1 | Three-intent slice sufficient for decision-frame proof | Expand later INIT |
| A2 | String-valued args enough for v1 | Typed parsing later if Cara needs |

## Recommended wave order

W0 (this PR) → W1 loaders → W2 extract/gold → W3 pipeline/TSV → W4 TUI → W5 ground-spec.

## Open questions (locked for W0)

| Question | Lock |
|----------|------|
| Gold pass bar | **All** fixture rows |
| LLM extract | **No** this INIT |
| Cara execute | **No** this INIT |
| `unused_spans` | Optional empty OK for S-criteria |

## Verdict

**Buildable — proceed.** Merge W0 Spec; run `/spec-implementation-plan` (plan file present); start W1 with `/pre-implement` after W0 lands.
