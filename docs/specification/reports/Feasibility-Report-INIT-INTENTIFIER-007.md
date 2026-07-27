# Feasibility report — INIT-INTENTIFIER-007 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-007 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-007.md](../product/INIT-INTENTIFIER-007.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-007-w1-full-schemas` @ `0714e10` (W2 not cut yet) |
| Review scope | **W2 only** — extract coverage for all bank intents; remove non-slice skip; `rule_strength` on `ArgsResult`; expand gold; S2 Met. **Not** confidence scorer, ToolPort, LlmPort, TUI route |
| Canon | INIT W2 L112; S2 L137; lock L45–46 (zero-arg; skip removed W2); contracts §7b `rule_strength`; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-007.md) Phase W2 **stub** L113–115 |
| Prior | W1 Done — full-bank schemas (63) + loader parity; pipeline still skips extract outside slice |

## Summary

**W2 is buildable** on top of W1 schemas, but it is larger than a thin glue wave: today only **3** rule modules exist and `extract_args` **raises** for any other intent. Removing pipeline skip without a **default / schema-driven fallback** will break classify→extract for ~60 intents. Spec allows weak fills (empty + `missing_required`) and zero-arg `{}` with high `rule_strength`. Implementation-Plan Phase W2 is still a **stub** — expand TASK/FILE/TEST before coding. **0 Critical** if W2 locks a default extractor + gold coverage bar. **2 Blocking PM questions** (fallback semantics; gold size).

**Findings:** 11 total (0 Critical, 4 Should fix, 2 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 173 collected | `pytest tests/unit/ --collect-only` |
| Live verify | 8 scripts; none W2-specific | `tests/README.md` — extract gold unit-only |
| Schemas | Full bank **live** (63); 26 zero-arg; 37 nonempty | `data/arg_schemas.yaml`; W1 @ `0714e10` |
| Extract rules | 3 only (`navigate_direct`, `distance`, `set_reminder`) | `args/extract.py` `_RULES`; `rules_*.py` |
| `ArgsResult` | No `rule_strength` field | `args/types.py` |
| Pipeline | Skips non-slice → `empty_args_result` | `pipeline.args_result_for_prediction` |
| Gold | 60 data rows (+ header) — slice only | `tests/fixtures/args_gold.tsv` |
| As-built | Extract coverage **Planned** INIT-007 W2 | `implementation-status.md` |
| Plan W2 | Stub only | Implementation-Plan L113–115 |
| Active wave | W2 next | Plan `active_wave: W2` |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S2 / W2 L112 | Extract for all intents; zero-arg `{}`; expanded gold; remove skip | 3 rules; skip live; gold slice-only | `test_extract_args.py` | — | **gap** |
| L45 zero-arg | Empty fill; never missing; high `rule_strength` | No zero-arg rule path; no `rule_strength` | — | — | **gap** |
| L46 skip → W2 | Remove non-slice skip | `pipeline.py` still skips | `test_classify_and_extract_non_slice_skips` | — | **gap** (must flip) |
| contracts §7b | `rule_strength` on `ArgsResult` | Field absent | — | — | **drift** |
| contracts §7c | Expand gold zero + weak | Still 60 slice rows | — | — | **gap** |
| W2 verify | “—” none | No new verify | — | none | **aligned** |
| W3+ | Route uses `rule_strength` | Out of W2 | — | — | **aligned** — emit field only |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None if default extract + plan expand land in W2 | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 / F10 | **`extract_args` must not raise for schematized intents without dedicated rules.** Today: `No extract rules for intent`. Need zero-arg path (`{}`, strength 1.0) + default/weak filler for nonempty schemas (fill what parsers can; rest → `missing_required`; low `rule_strength`). | `extract.py` L31–33; Spec L45, S2 |
| SF2 | F2 | **Remove pipeline non-slice skip** and delete/repurpose `empty_args_result` skip path; update `test_classify_and_extract_non_slice_skips` to assert real extract (e.g. zero-arg or weak). | Spec L46; `pipeline.py`; `test_pipeline.py` |
| SF3 | F10 | **Add `rule_strength: float` to `ArgsResult`** (default 1.0 zero-arg; strong rules high; default weak low). Contracts §7b Planned W2–W3 — land in W2 so W3 scorer can consume. | `types.py`; contracts L357 |
| SF4 | F4 / F11 | **Expand Implementation-Plan Phase W2** (TASK/FILE/TEST + gold bar) before coding — currently stub. | Implementation-Plan L113–115 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | No new live verify for W2. Gate = `make check && make test`; optional `VERIFY_HF=0 verify_all`. | INIT W2 L112; unit table L123 |
| V2 | F7 | Extract vs gold stays unit-only — no overlap with verify. Keep HF verifies from re-asserting extract gold. | INIT overlap L128 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built “Extract coverage” still **Planned** — flip Done + S2 Met in W2 PR. | as-built; INIT S2 |
| G2 | F11 | **37 nonempty** intents beyond 3 strong rules — Spec does **not** require production-quality regex for all in W2; “representative weak” + default is enough if PM confirms. | schema nonempty count; Spec W2 “strong + representative weak/zero” |
| G3 | F4 | Gold suite must grow; keep all 60 slice rows green; add zero-arg + weak rows. Exact row counts unlocked — see PM Q2. | `args_gold.tsv`; contracts §7c |
| G4 | F2 | Shared parsers (place/time/duration/number) are effort drivers — optional reuse across intents; not blocking if default weak path exists. | Plan TASK-W2-01 wording |
| G5 | F9 | No cross-service; ToolPort OOS until W4. | INIT OOS |

## Impact surface (W2)

| Area | Likely files/modules | Test touch |
|------|----------------------|------------|
| Extract core | `args/extract.py`, `args/types.py` (`rule_strength`) | `test_extract_args.py` |
| Default / zero-arg | new helper e.g. `args/default_extract.py` or inline | units |
| Optional shared parsers | `args/parsers.py` + extend `rules_*` | units |
| Pipeline | `pipeline.py` — remove skip; always `extract_args` | `test_pipeline.py` |
| Gold | `tests/fixtures/args_gold.tsv` | parametrized gold tests |
| Docs | INIT S2 Met; as-built; Plan W2 Done; `tests/README.md` | — |
| Leave alone | route/scorer, ports, TUI confidence, classify math | W3+ |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Remove skip before default extract → runtime errors on non-slice probes | Ship SF1 before/with SF2 in same PR |
| A2 | Over-scoping W2 to 37 perfect rule modules | Lock “default weak + representative gold” (PM Q1/Q2) |
| A3 | `rule_strength` values uncalibrated for W3 τ | Document discrete bands (e.g. 1.0 / 0.8 / 0.3) in plan; tune in W3 |
| A4 | TUI still shows args only — fine; W5 adds confidence | No TUI route work in W2 |

## Recommended spec / plan edits

- Expand Implementation-Plan Phase W2 with concrete TASK-W2-01…N (default extract, `rule_strength`, remove skip, gold rows, docs, gate).
- Optionally footnote S2: “all intents extractable without raise; strong rules remain for slice; others may return incomplete + low `rule_strength`.”
- Do not require live verify for extract gold.

## PM questions

### Blocking

1. **Default extract for intents without dedicated rules:** When schema has required slots and no strong rule module, should W2:
   - **(A)** Return `args={}` (or partial if a shared parser hits) + `missing_required` for all unmet required + **low** `rule_strength` (e.g. 0.2–0.3) — **recommended**
   - **(B)** Require a hand-written rule module for every nonempty schema before S2 Met (large scope)
   - **(C)** Something else (describe)

2. **Gold coverage bar for S2:** Minimum expansion beyond existing 60 slice rows?
   - **(A)** ≥1 zero-arg row per capability that has a zero-arg intent (or ~10 zero-arg total) + ≥5 representative weak/nonempty non-slice intents (complete and/or missing cases) — **recommended**
   - **(B)** Fixed N rows per all 63 intents (heavy)
   - **(C)** Custom counts (state them)

### Defer

1. Exact `rule_strength` numeric bands for strong vs weak (lock in W2 plan vs leave soft until W3)?
2. Keep `SLICE_INTENT_IDS` constant (unused after skip removal) vs delete/rename in W2?
3. Shared parsers in W2 vs only default weak + keep 3 strong modules?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 173 units; 3 rules; 63 schemas; skip live |
| F2 Spec → service map | FAIL→actionable | SF1–SF3 extract/pipeline/`rule_strength` |
| F3 Spec → verify map | PASS | No W2 verify (V1) |
| F4 Spec → unit map | FAIL→actionable | Gold + pipeline tests; plan stub SF4 |
| F5 As-built drift | PASS (expected) | Planned until W2 Done (G1) |
| F6 Docs drift | PASS | Trackers point W2 next |
| F7 Overlap risk | PASS | Extract unit-only (V2) |
| F8 CI vs live boundary | PASS | Local make gate; optional verify_all |
| F9 Cross-service touch | SKIPPED | N/A — local TUI/library |
| F10 Assumptions | FAIL→actionable | S2 “all intents” vs raise-on-missing-rules |
| F11 Effort drivers | PASS | Default vs 37 rules is main driver (G2/G4) |
| F12 PM questions | PASS | 2 Blocking + 3 Defer |

## Verdict

**Proceed after PM answers Blocking Q1–Q2** (defaults recommended: **1A**, **2A**). Cut `feature/INIT-INTENTIFIER-007-w2-extract` from `0714e10`; expand Implementation-Plan Phase W2; implement default+zero-arg extract + `rule_strength` + remove skip + expand gold in one PR.
