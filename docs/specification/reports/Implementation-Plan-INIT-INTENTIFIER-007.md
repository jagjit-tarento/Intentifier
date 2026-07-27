---
goal: INIT-INTENTIFIER-007 — W2 extract coverage Done
initiative: INIT-INTENTIFIER-007
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock:** W0–W2 **Done**. W3–W6 **Planned**. Full-bank extract + `rule_strength` live; pipeline skip removed. Next = confidence route (W3).

**Active slice:** next = **W3** confidence + route.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `453e440` | **Done** |
| W1 | `0714e10` | **Done** |
| W2 | (this PR tip) | **Done** — extract coverage |
| W3–W6 | — | **Planned** |

### W2 locked decisions (from feasibility + defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w2-extract` from `0714e10` |
| Missing rules (Q1) | **A** — default weak: partial/empty fill + `missing_required` for unmet required + **low** `rule_strength` (**0.3**); never raise for known schema ids |
| Zero-arg | `args={}`, `missing_required=()`, `rule_strength=1.0` |
| Strong rules | Keep `navigate_direct` / `distance` / `set_reminder`; on successful strong fill set `rule_strength=0.9` (incomplete strong still ≤0.5) |
| Shared parsers | **Light optional** — only if needed for ≥1 weak gold row; not required for all 37 nonempty |
| Gold bar (Q2) | **A** — keep all 60 slice rows; add **≥10** zero-arg rows (≥1 per capability that has a zero-arg intent, or 10 total); add **≥5** weak nonempty non-slice intents (mix complete and/or missing cases). Optional `rule_strength` **not** in gold TSV (assert in dedicated units) |
| Pipeline | Always `extract_args`; remove `SLICE_INTENT_IDS` skip / `empty_args_result` skip path |
| `SLICE_INTENT_IDS` | Keep export if still useful for docs/tests; stop using in pipeline |
| Unknown intent id | Still `ArgSchemaError` via schema `for_intent` (not in bank) |
| Verify | No new verify; `make check && make test`; optional `VERIFY_HF=0 verify_all` |
| Out of W2 | Route scorer, ToolPort, LlmPort, TUI confidence/route, perfect rules for all 37 |

### `rule_strength` bands (W2)

| Band | Value | When |
|------|-------|------|
| Zero-arg | `1.0` | Schema `args` empty |
| Strong complete | `0.9` | Dedicated rule module filled required (and XOR) |
| Strong incomplete | `0.5` | Dedicated rule but `missing_required` non-empty |
| Default weak | `0.3` | Fallback path (no dedicated rule) |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT W0 | Spec Accepted | Done @ `453e440` |
| REQ-W1 | INIT W1 / S1 | Full-bank schemas | Done @ `0714e10` |
| REQ-W2-01 | S2; L45 | Zero-arg extract `{}` + strength 1.0; never missing | SF1 |
| REQ-W2-02 | S2; Q1A | Default weak extract for schematized intents without rules | SF1 |
| REQ-W2-03 | contracts §7b | `ArgsResult.rule_strength` populated | SF3 |
| REQ-W2-04 | L46 | Remove pipeline non-slice skip | SF2 |
| REQ-W2-05 | §7c; Q2A | Expand gold; all gold rows pass | G3 |
| REQ-W2-06 | INIT S2; as-built | Docs S2 Met; as-built Done; Plan W2 Done | G1 |
| REQ-W3+ | INIT W3–W6 | Route / ports / TUI / close | deferred |

---

## 2. Implementation phases

### Phase W0–W1 — **Done**

W0 Spec @ `453e440`. W1 full-bank schemas @ `0714e10`.

### Phase W2 — Extract coverage — **Done**

**GOAL-W2:** S2 Met — extract for all bank intents; skip removed; `rule_strength` live; gold expanded.

Executed: TASK-W2-01…08.

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `src/intentifier/args/types.py` | add `rule_strength: float = 1.0` (or required field) |
| FILE-W2-02 | `src/intentifier/args/extract.py` | zero-arg / default weak / set strength; stop raise-on-missing-rule |
| FILE-W2-03 | `src/intentifier/args/default_extract.py` | create — weak filler (optional shared helpers) |
| FILE-W2-04 | `src/intentifier/args/__init__.py` | export if needed |
| FILE-W2-05 | `src/intentifier/pipeline.py` | remove skip; always extract |
| FILE-W2-06 | `tests/fixtures/args_gold.tsv` | expand per Q2A |
| FILE-W2-07 | `tests/unit/test_extract_args.py` | gold + strength + default/zero-arg cases; fix unknown-intent test |
| FILE-W2-08 | `tests/unit/test_pipeline.py` | replace non-slice skip test with extract assertion |
| FILE-W2-09 | `tests/unit/test_arg_schema.py` / format_args / TUI | only if `ArgsResult` ctor breaks — add `rule_strength` where constructed |
| FILE-W2-10 | `docs/specification/product/INIT-INTENTIFIER-007.md` | W2 Done; S2 Met; rev |
| FILE-W2-11 | `docs/specification/as-built/implementation-status.md` | Extract coverage → Done |
| FILE-W2-12 | `docs/specification/product/03-data-contracts.md` | `rule_strength` **live** W2 |
| FILE-W2-13 | `tests/README.md` / `AGENTS.md` / Plan | W2 Done; active_wave W3 |
| FILE-W2-14 | this Implementation-Plan | W2 Done notes after land |

**Do not touch (W2):** route/scorer, ports, TUI confidence widgets, classify math, schema YAML (unless gold needs a typo fix).

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_extract_args.py -q` | S2 gold + strength bands |
| TEST-W2-U2 | unit | `poetry run pytest tests/unit/test_pipeline.py -q` | Skip removed; non-slice extracts |
| TEST-W2-U3 | unit | `make test` | Full regression (ArgsResult call sites) |
| TEST-W2-C | check | `make check` | Lint/format |
| TEST-W2-V | verify (optional) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Aggregator green |

#### Default weak extract (normative for TASK-W2-03)

```text
extract_args(text, intent_id, schema):
  intent_schema = resolve(schema)  # raises if unknown id
  if not intent_schema.args:
    return ArgsResult(..., args={}, missing=(), rule_strength=1.0)
  if intent_id in _RULES:
    filled = _RULES[intent_id](text, intent_schema)
    # apply omit / XOR / required → missing
    strength = 0.9 if not missing else 0.5
    return ArgsResult(..., rule_strength=strength)
  # default weak:
  filled = default_fill(text, intent_schema)  # may be {}
  # same omit/XOR/required completeness
  return ArgsResult(..., rule_strength=0.3)
```

#### Gold expansion checklist (TASK-W2-06)

- Keep existing 60 slice rows (all must still pass)
- Add ≥10 zero-arg utterances → `args_json={}` empty `missing_required`
- Add ≥5 nonempty non-slice intents (e.g. `on_route_places`, `music_play`, `set_volume`, `make_call`, `current_weather`) covering at least one complete (if default can fill) and one missing-required case

### Phase W3–W6 — **Stub**

Confidence/route → ToolPort → LlmPort/TUI → close. Unchanged from Spec.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W1 tip `0714e10` (full-bank schemas) | W2 — **satisfied** |
| DEP-02 | Feasibility Q1A / Q2A locked this plan | Scope |
| DEP-03 | TASK-W2-02/03 before TASK-W2-05 | Avoid runtime raises after skip removal |
| DEP-04 | W2 Done | W3 scorer consumes `rule_strength` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Skip removed before default extract | Order TASK-W2-03 before W2-05; same PR |
| RISK-02 | `ArgsResult` ctor breaks many tests | Grep/fix all `ArgsResult(`; default field value eases migration |
| RISK-03 | Gold bar creep toward 63×N rows | Hard cap Q2A counts |
| RISK-04 | Default fill too clever / flaky | Prefer empty+missing over brittle heuristics |

---

## 5. Out of scope (W2)

- Hand-written rules for all 37 nonempty intents
- Confidence scorer / `RouteDecision` / TSV §5e (W3)
- ToolPort / LlmPort / response / TUI route (W4–W5)
- Live Cara / production LLM
- Changing classify / hierarchy / centroids
- Changing `data/arg_schemas.yaml` set (unless fixing a W1 typo)

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-007
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W3
waves:
  - id: W0
    tip: "453e440"
    status: done
  - id: W1
    tip: "0714e10"
    status: done
  - id: W2
    title: "[W2] Extract coverage"
    branch: feature/INIT-INTENTIFIER-007-w2-extract
    status: done
    depends_on: [W1]
    base: "0714e10"
  - id: W3
    title: "[W3] Confidence + route"
    status: next
    depends_on: [W2]
  - id: W4
    title: "[W4] ToolPort direct path"
    status: planned
    depends_on: [W3]
  - id: W5
    title: "[W5] LlmPort + response + TUI"
    status: planned
    depends_on: [W4]
  - id: W6
    title: "[W6] Close-out / ground-spec"
    status: planned
    depends_on: [W5]
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W0/W1/W2-01…06/W3+ |
| P2 Every REQ ≥1 TASK | PASS — TASK-W2-01…08 |
| P3 Every TASK has FILE or docs | PASS — FILE-W2-01…14 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name module + command | PASS — TEST-W2-U1/U2/U3/C/V |
| P6 No scope beyond Spec W2/S2 | PASS — perfect full-bank rules OOS |
| P7 Feasibility blockers addressed | PASS — Q1A/Q2A locked; SF1–SF4 tasked |
| P8 Wave order / deps | PASS — DEP + WorkManifest |
| P9 As-built / README in same PR | PASS — TASK-W2-07 |
| P10 Fresh agent can execute W2 | PASS — bands, default algorithm, gold bar |

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1–0.3 | 2026-07-27 | W0–W1 Done |
| 0.4 | 2026-07-27 | **W2 executable plan** — default weak + gold Q2A; skip removal; `rule_strength` bands |
| 0.5 | 2026-07-27 | **W2 Done** — S2 Met; active_wave W3 |
