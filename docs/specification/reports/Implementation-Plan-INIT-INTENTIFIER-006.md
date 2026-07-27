---
goal: INIT-INTENTIFIER-006 — W2 Done; W3 next (pipeline + TSV)
initiative: INIT-INTENTIFIER-006
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W3
source_spec: docs/specification/product/INIT-INTENTIFIER-006.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-006.md
adr: docs/specification/adr/ADR-005-constrained-arg-extract.md
---

# Implementation plan — INIT-INTENTIFIER-006

**Product lock:** W0–W2 **Done**. **W3 next** — `classify_and_extract` + `runs.tsv` args columns.

**Active slice:** **W3** — pipeline + TSV (expand at `/pre-implement`).

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `6b59a4d` | **Done** — Spec Accepted |
| W1 | `8677db0` | **Done** — schema loaders + ArgsResult |
| W2 | (this PR) | **Done** — extract_args + gold 60/60 |
| W3–W5 | — | Planned stubs |

### W2 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-006-w2-extract-gold` from W1 tip `8677db0` |
| API | `extract_args(text: str, intent_id: str, schema: IntentArgSchema \| ArgSchemaBank \| None = None) -> ArgsResult` — if `None`, `load_arg_schemas()`; if bank, `for_intent(intent_id)` |
| Engine | Deterministic regex/rules only; **no** LLM; **no** classify/embed |
| Module layout | `extract.py` dispatcher + `rules_navigate.py`, `rules_distance.py`, `rules_reminder.py` |
| Gold promote | Copy `docs/specification/product/drafts/args_gold_v1.tsv` → `tests/fixtures/args_gold.tsv` |
| Gold compare (SF3) | `json.loads(args_json) == result.args` (exact strings); `tuple(m for m in missing_required.split(";") if m)` == `result.missing_required` (**gold column order**); `unused_spans` may be `()` |
| Gold vs rules (G2) | Prefer **(A)** adjust gold + INIT revision note if rule cannot match without ugly special cases; do **not** lower “all rows pass” |
| XOR | After fill: if xor group has 0 or ≥2 filled → drop those keys from `args`; append group members to `missing_required` in schema/gold order (`time` then `delay`) |
| Omit | Never fill args with `omit=True` (`navigate_direct.origin`) |
| Required (non-XOR) | Missing required args appended to `missing_required` after XOR resolution |
| `cara_action` | Copy from `IntentArgSchema.cara_action` |
| Unknown intent | `ArgSchemaError` via `for_intent` |
| Spec wording (G1) | Fix Locked Gold “promote in W1” → “promote in W2” in same PR |
| Verify | **None** new — regression gate only |
| Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-* / REQ-W1-* | Spec | Spec + schema loaders | — | **Done** |
| REQ-W2-01 | S2 / SF2 | Cut W2 branch from `8677db0` | SF2 | W2 |
| REQ-W2-02 | S2 | Promote `tests/fixtures/args_gold.tsv` | — | W2 |
| REQ-W2-03 | S2 / API | Implement `extract_args` + per-intent rule modules | — | W2 |
| REQ-W2-04 | XOR / Omit | Enforce omit + XOR drop/missing per locks | Spec L51–52 | W2 |
| REQ-W2-05 | S2 / SF3 | Parametrized gold suite — **all** rows pass | SF3 | W2 |
| REQ-W2-06 | G2 | If needed: adjust gold (A) + INIT revision note | G2 | W2 |
| REQ-W2-07 | G1 / G6 / P9 | INIT W2 Done + S2 Met; as-built extract Done; tests README; fix Gold promote wording | G1/G6 | W2 |
| REQ-W2-08 | V1 | Regression gate green | V1 | W2 |
| REQ-W2-09 | Plan | WorkManifest W2 Done; `active_wave` → W3 | SF1 | W2 |
| REQ-W3-* … | S3–S6 | Pipeline → TUI → close | — | **Stub** |

---

## 2. Implementation phases

### Phase W0–W1 — **DONE**

W1 tip `8677db0`: `data/arg_schemas.yaml`, `intentifier.args` load/types, `test_arg_schema.py`, S1 Met.

---

### Phase W2 — Rule extract + gold (**DONE**)

**GOAL-W2:** S2 Met — `extract_args` matches all 60 gold rows.

**Branch:** `feature/INIT-INTENTIFIER-006-w2-extract-gold` (from `8677db0`).

| Task | Status |
|------|--------|
| TASK-W2-01…12 | **Done** — promote gold; rules; extract_args; 60/60; docs; gate |

#### API sketch (TASK-W2-06)

```python
# intentifier/args/extract.py
def extract_args(
    text: str,
    intent_id: str,
    schema: IntentArgSchema | ArgSchemaBank | None = None,
) -> ArgsResult:
    if schema is None:
        bank = load_arg_schemas()
        intent_schema = bank.for_intent(intent_id)
    elif isinstance(schema, ArgSchemaBank):
        intent_schema = schema.for_intent(intent_id)
    else:
        intent_schema = schema
        if intent_schema.intent_id != intent_id:
            raise ArgSchemaError(...)
    filled = _dispatch(intent_id, text, intent_schema)  # dict[str, str]
    # drop omit keys if any slipped in
    # apply xor_groups → maybe clear + missing
    # append other required missing
    return ArgsResult(
        intent_id=intent_id,
        cara_action=intent_schema.cara_action,
        args=filled,
        missing_required=tuple(missing),
        unused_spans=(),
    )
```

#### Rule hints (not exhaustive)

| Intent | Patterns (start from gold) |
|--------|----------------------------|
| `navigate_direct` | `(?i)(?:navigate(?: me)?(?: to)?\|take me to\|drive me to\|start navigation to)\s+(.+)$` — strip trailing punct; refuse bare “there” / empty → missing `destination` |
| `distance` | `from X to Y` → origin/destination; `how far is X` / `distance to X` / `reach X` / `ETA to X`; mode tokens drive/walk/cycle/transit |
| `set_reminder` | delay: `in\|after\|in the next N (minutes\|hours\|…)` / `half an hour`; time: clock (`7 PM`, `7:00 p.m.`, `noon`, `tomorrow morning`); task: remainder after stripping time/delay cues; if both time+delay cues → XOR missing |

#### Files (W2)

| ID | Path | Action |
|----|------|--------|
| FILE-W2-01 | `tests/fixtures/args_gold.tsv` | create — promote from draft |
| FILE-W2-02 | `src/intentifier/args/extract.py` | create — `extract_args` |
| FILE-W2-03 | `src/intentifier/args/rules_navigate.py` | create |
| FILE-W2-04 | `src/intentifier/args/rules_distance.py` | create |
| FILE-W2-05 | `src/intentifier/args/rules_reminder.py` | create |
| FILE-W2-06 | `src/intentifier/args/__init__.py` | edit — export `extract_args` |
| FILE-W2-07 | `tests/unit/test_extract_args.py` | create — gold parametrize |
| FILE-W2-08 | `docs/specification/product/INIT-INTENTIFIER-006.md` | edit — W2 Done; S2 Met; Gold promote wording; rev |
| FILE-W2-09 | `docs/specification/as-built/implementation-status.md` | edit — extract Done; matrix unit-tested=yes |
| FILE-W2-10 | `tests/README.md` | edit — feature map `test_extract_args.py` |
| FILE-W2-11 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-006.md` | edit — WorkManifest |
| FILE-W2-12 | `docs/specification/product/drafts/args_gold_v1.tsv` and/or fixture | edit only if gold adjust (A) — keep draft↔fixture in sync |

**Out of W2:** `classify_and_extract`; `runs.tsv` columns; TUI; Settings; Cara execute; new verify scripts; hierarchy/centroid changes.

#### Tests (W2)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W2-U1 | unit | `poetry run pytest tests/unit/test_extract_args.py -q` | S2 all gold |
| TEST-W2-U2 | unit | same — unknown intent / empty text edges as needed | ArgSchemaError paths |
| TEST-W2-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W2-08 |

Suggested gold loader in test:

```python
@pytest.mark.parametrize("utterance,intent_id,args_json,missing", _load_gold_rows())
def test_extract_matches_gold(utterance, intent_id, args_json, missing):
    bank = load_arg_schemas(REPO_ROOT / "data" / "arg_schemas.yaml")
    result = extract_args(utterance, intent_id, bank)
    assert result.args == json.loads(args_json or "{}")
    expected_missing = tuple(p for p in missing.split(";") if p)
    assert result.missing_required == expected_missing
    assert result.cara_action == bank.for_intent(intent_id).cara_action
```

**Do not** import classify, embedders, or HF.

#### Docs checklist (TASK-W2-10)

| Doc | Change |
|-----|--------|
| INIT-006 | W2 row **Done**; S2 **Met**; Locked Gold “promote in **W2**”; revision 0.3 |
| as-built product | Rule extract → **Done** |
| as-built matrix | Rule extract vs gold → unit-tested **yes** |
| as-built harness | Arg extract **Done** (W2) |
| tests/README.md | Feature map → `test_extract_args.py` |

---

### Phase W3 — Pipeline + TSV (**STUB**)

**GOAL-W3:** S3–S4 — `classify_and_extract`; `args_json` / `missing_required` on `runs.tsv`.

### Phase W4 — TUI (**STUB**)

**GOAL-W4:** S5 — Type/Select/Random show args + missing.

### Phase W5 — Close-out (**STUB**)

**GOAL-W5:** S6 — Done flips; `/ground-spec`.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W1 tip `8677db0` (schema + ArgsResult) | W2 extract |
| DEP-02 | W2 Done (extract + gold) | W3 pipeline/TSV |
| DEP-03 | W3 Done | W4 TUI |
| DEP-04 | W4 Done | W5 close |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Exact-string gold vs rule spans | Iterate rules; gold adjust (A) + revision note; keep 60/60 bar |
| RISK-02 | Dual time+delay / vague “there” | Explicit XOR + destination refuse lists per gold |
| RISK-03 | Scope creep to pipeline/TUI | Out of W2 list; extract-oracle only |
| RISK-04 | LLM “quick fix” | Forbidden — ADR-005 / Engine v1 |

---

## 5. Out of scope (W2)

- `classify_and_extract` / `runs.tsv` args columns
- TUI display
- Cara tool execute / formatter
- LLM slot-fill
- New verify scripts
- Changing hierarchy / centroids / timing
- Expanding beyond three slice intents

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-006
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W3
waves:
  - id: W0
    tip: "6b59a4d"
    status: done
  - id: W1
    tip: "8677db0"
    status: done
  - id: W2
    title: "[W2] Rule extract + gold suite"
    branch: feature/INIT-INTENTIFIER-006-w2-extract-gold
    status: done
    depends_on: [W1]
    base: "8677db0"
  - id: W3
    title: "[W3] classify_and_extract + runs.tsv args"
    branch: feature/INIT-INTENTIFIER-006-w3-pipeline-tsv
    status: next
    depends_on: [W2]
  - id: W4
    title: "[W4] TUI args + missing display"
    branch: feature/INIT-INTENTIFIER-006-w4-tui-args
    status: planned
    depends_on: [W3]
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-006-w5-close
    status: planned
    depends_on: [W4]
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1 | PASS | W2 REQ-W2-01…09; prior Done; W3–W5 stub |
| P2 | PASS | TASK-W2-01…12 cover REQs |
| P3 | PASS | FILE-W2-01…12 |
| P4 | PASS | Done when on every TASK |
| P5 | PASS | TEST-W2-U1/U2/G |
| P6 | PASS | No pipeline/TUI/Cara |
| P7 | PASS | SF1–SF3 + G2 defaults locked |
| P8 | PASS | DEP + WorkManifest |
| P9 | PASS | TASK-W2-10 docs same PR |
| P10 | PASS | Fresh agent can execute W2 from this file |
