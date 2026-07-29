# Feasibility report — INIT-INTENTIFIER-008 (W0)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-008 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-008.md](../product/INIT-INTENTIFIER-008.md) (wave **W0**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-008-w0-spec` @ `fbae870` |
| Review scope | **W0 only** — docs gate: INIT Accepted; ADR-007; contracts §5f/§8d Planned; as-built Planned; AGENTS / README / profile Active INIT. Forward waves flagged for buildability only — **not** implement |
| Canon | INIT W0 L151; S1 L179; ADR-007; contracts §5f/§8d |
| Prior | INIT-007 Done @ `41b3296`; 219 units; route/llm/tools live with fakes |

## Summary

**W0 is buildable and already delivered** as a docs-only gate on this branch: Spec, ADR-007, contracts stubs, and tracker Active INIT pointers are aligned. **0 Critical** for Spec merge. Main W0 nits: S1 is labeled “Planned W0–W1” but no `assistant_eval` fixture/stub exists yet (W0 allowed optional stub); Implementation-Plan for W1+ not cut; bake-off accuracy Δ still “measured later.” Forward waves (W1–W6) are large but grounded on existing `route` / `args` / `llm` / embedder factory — **proceed** to `/spec-implementation-plan` W1 after locking S1 stub vs W1-only.

**Findings:** 11 total (0 Critical, 3 Should fix, 2 Verify, 6 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 219 collected | `pytest --collect-only` @ `fbae870` |
| Live verify | 8 scripts; `VERIFY_HF=0` aggregator | `tests/verify/`; `tests/README.md` |
| Pipeline (007) | Live: classify → extract → score → ToolPort/LlmPort fakes | `intentifier.pipeline`, `route/`, `args/`, `llm/`, `tools/` |
| Extract rules | **3** strong (`navigate_direct`, `distance`, `set_reminder`) | `args/extract.py` `_RULES` |
| Route enum in code | `direct` \| `llm` \| `ask` only | `route/score.py` — no `abstain` yet |
| Assistant eval suite | **Absent** | no `assistant_eval` fixture/path |
| As-built | INIT-008 capability rows **Planned**; harness Active 008 | `implementation-status.md` L40–46, L82 |
| AGENTS / profile / README | Active INIT-008 W0 Done | `AGENTS.md` L20; profile; spec README |
| ADR-007 | **Accepted** on branch | `docs/specification/adr/ADR-007-assistant-reliability.md` |
| Implementation-Plan-008 | **Absent** | reports dir |

## Traceability matrix (W0)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| W0 L151 | INIT Accepted; ADR-007; contracts Planned; trackers Active | Files present @ `fbae870` | docs | docs | **aligned** |
| S1 L179 | Suite covers every capability; loader/units | No fixture yet; S1 says W0–W1 | — | — | **partial** (W1) |
| Contracts §5f | Eval TSV shape Planned | §5f written; no file on disk | — | — | **aligned** (Planned) |
| Contracts §8d | Boost + abstain Planned W4 | Normative text in contracts; code unchanged | — | — | **aligned** (Planned) |
| ADR-007 | Measure first; bake-off; extract platform; boost/abstain | ADR Accepted | — | — | **aligned** |
| Depends INIT-007 | Pipeline live | 007 Done; ports live | yes | skip-or-pass | **aligned** |
| W1–W6 | Product waves | Gaps expected until later PRs | — | — | **gap** (forward) |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | None for W0 docs merge | Spec+ADR+trackers consistent; no `src/` required for W0 |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F10 | **Clarify S1 ownership.** Spec S1 = “Planned W0–W1” and W0 allows “optional stub,” but no suite file/loader exists. Either (A) add minimal stub fixture + load unit in a W0 follow-up, or (B) retarget S1 to **W1 only** and keep W0 docs-pure. | INIT L151, L179; no `assistant_eval*` in repo |
| SF2 | F4 / F11 | **Cut Implementation-Plan-INIT-INTENTIFIER-008** before W1 coding (TASK/FILE/TEST for bake-off harness + suite). | No `reports/Implementation-Plan-INIT-INTENTIFIER-008.md` |
| SF3 | F10 | **Lock bake-off accuracy Δ** (or “any statistically meaningful lift on suite”) before W1 promote decision — Spec only says “measured Δ.” | INIT L59; ADR-007 §2 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | W0: no new verify script. Gate remains `make check && make test && VERIFY_HF=0 verify_all`. W1 bake-off = skip-or-pass HF. | INIT L151, L164; tests README |
| V2 | F7 | Overlap OK: suite metrics/FakeEmbedder in unit; live bake-off only accuracy+`embed_ms` — do not re-assert cosine. | INIT L171 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F6 | Goals L43 say weak-margin → `abstain` \| `ask`; locked decision L63 only **`abstain`**. Prefer lock (abstain only). | INIT L43 vs L63 |
| G2 | F2 | W1–W6 map to existing packages (`embedders`, `args`, `route`, `llm`, TUI) — buildable; no new service | `src/intentifier/` |
| G3 | F5 | As-built Planned rows match Spec — expected until later waves | as-built L40–46 |
| G4 | F11 | W3 extract platform is largest product effort (many arg-bearing intents) | `_RULES` size 3 vs ~63 leaves |
| G5 | F11 | W1 bake-off needs target hardware timing (Pi) — p95 ceilings may fail bge/gte | INIT L59 |
| G6 | F10 | Baseline rule L189: floors after suite measure — suite not yet runnable | chicken/egg until W1 |

## Impact surface (W0 vs forward)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| **W0 (this)** | INIT / ADR-007 / contracts / AGENTS / as-built / READMEs / profile | none required |
| W1 | eval fixture + harness; bake-off script; possibly `.env.example` model note | suite load unit; live HF |
| W2 | `data/intents.yaml`; re-precompute | collision fixtures |
| W3 | `args/` type fillers; `args_gold.tsv` | extract units |
| W4 | `route/score.py`; Settings; TSV if needed | route fixtures |
| W5 | `llm/` real adapter | Fake + skip-or-pass |
| W6 | Select screen layout; ground-spec | Pilot / verify |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Full-capability suite too large for W1 | Stratify: min N per capability + regression anchors; grow later |
| A2 | No candidate beats MiniLM under 1.5× / 150 ms | Spec already: keep MiniLM; invest W2–W4 |
| A3 | Abstain threshold blocks legitimate weak-but-correct | Tune from suite histograms in W4 |
| A4 | S1 ambiguity delays W1 | Resolve SF1 before plan |

## Recommended spec edits

- Resolve SF1: S1 → **W1** only, or deliver stub fixture under W0.
- Align Goals L43 with locked **abstain-only** (G1).
- After feasibility: run `/spec-implementation-plan` for W1 (SF2).
- Footnote bake-off Δ: e.g. “≥ +2 pp intent top-1 on suite **or** PM-approved lift” (SF3).

## PM questions

### Blocking

1. **S1 / suite stub (SF1):** Keep W0 docs-pure (S1 starts W1), or require a minimal `assistant_eval` stub + load unit before calling W0 complete?
2. **Bake-off promote Δ (SF3):** What minimum accuracy lift vs MiniLM justifies a new default (given latency gate also must pass)?

### Defer

1. Exact path for suite file (`tests/fixtures/assistant_eval.tsv` vs `data/`)?
2. Minimum rows per capability in v1 suite (e.g. 3 vs 5)?
3. Does `unsupported` need gold rows in v1 or later?
4. Absolute p95 150 ms measured on which host (this Pi vs laptop) as SSOT?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 219 units; 007 pipeline live; no suite yet |
| F2 Spec → service map | PASS | W0 docs; W1+ maps to existing packages (G2) |
| F3 Spec → verify map | PASS | No new W0 verify; V1 |
| F4 Spec → unit map | FAIL→SF1/SF2 | Suite stub/plan missing |
| F5 As-built drift | PASS | Planned rows expected (G3) |
| F6 Docs drift | PASS (G1 nit) | Trackers Active 008; Goals vs lock abstain |
| F7 Overlap risk | PASS | V2 |
| F8 CI vs live boundary | PASS | Local make; HF/LLM skip-or-pass |
| F9 Cross-service / contracts | PASS | §5f/§8d Planned; ADR-007 exists |
| F10 Assumptions | FAIL→SF1/SF3/G6 | Suite/Δ/baseline timing |
| F11 Effort drivers | PASS | Extract platform + bake-off (G4/G5) |
| F12 PM questions | PASS | 2 blocking + 4 defer |

## Verdict

**W0 Spec merge / docs gate: proceed.** Defaults if unanswered: **S1 starts W1** (no stub required for W0), bake-off Δ = **+2 pp intent top-1** on suite subject to latency gate, suite path `tests/fixtures/assistant_eval.tsv`. Next: `/spec-implementation-plan` for **W1** (eval harness + embedder bake-off).
