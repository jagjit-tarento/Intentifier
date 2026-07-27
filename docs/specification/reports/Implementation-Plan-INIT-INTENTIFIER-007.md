---
goal: INIT-INTENTIFIER-007 — W1 full-bank arg schemas (executable)
initiative: INIT-INTENTIFIER-007
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock:** W0–W1 **Done**. W2–W6 **Planned**. Ports = Fake ToolPort/LlmPort for Done (1A). Schemas = full bank 63 intents (2A) — **live** W1. Live Cara/LLM not required for Done. Pipeline non-slice skip **kept** through W1.

**Active slice:** next = **W2** extract coverage.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `453e440` | **Done** — Spec Accepted |
| W1 | (this PR tip) | **Done** — full-bank schemas + loader |
| W2–W6 | — | **Planned** |

### W1 locked decisions (executed)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w1-full-schemas` from `453e440` |
| Promote | `drafts/arg_schemas_v2.yaml` → `data/arg_schemas.yaml` (63) |
| Loader | Empty `args`; `number`; parity vs bank; `intent_ids=` override for fixtures |
| Pipeline skip | **Kept** (`SLICE_INTENT_IDS`) through W1 |
| S1 | **Met** |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0 | INIT W0 | Spec Accepted package | Done @ `453e440` |
| REQ-W1-01 | INIT W1 L111; S1 L142; lock 2A | `data/arg_schemas.yaml` contains every `intents.yaml` leaf | SF1; draft parity |
| REQ-W1-02 | contracts §7 | Loader accepts empty `args` + type `number`; rejects missing/extra vs bank | SF2, SF3 |
| REQ-W1-03 | INIT unit table | Units prove load + parity + rejection cases | SF4 |
| REQ-W1-04 | INIT S1; as-built | Docs: S1 Met; as-built W1 Done; Plan wave Done | G1 |
| REQ-W2+ | INIT W2–W6 | Extract, route, ports, TUI, close — **out of this plan’s execute scope** | deferred |

---

## 2. Implementation phases

### Phase W0 — Spec Accepted — **Done**

**GOAL-W0:** INIT Accepted; ADR-006; contracts; draft `arg_schemas_v2.yaml`; Active INIT=007.

Docs-only @ `453e440`. No further W0 work.

### Phase W1 — Full-bank arg schemas — **Done**

**GOAL-W1:** S1 Met — full-bank SSOT loads; exact parity with intent bank; empty args + `number` supported; units green; docs flipped.

Executed: TASK-W1-01…08 (promote + loader + units + docs + gate).

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `data/arg_schemas.yaml` | replace with promoted v2 (63 intents) |
| FILE-W1-02 | `src/intentifier/args/schema.py` | edit — empty args; `number`; parity vs intents bank; drop exact-`SLICE_INTENT_IDS` schema-key check |
| FILE-W1-03 | `src/intentifier/args/__init__.py` | edit only if exporting new helper; keep `SLICE_INTENT_IDS` |
| FILE-W1-04 | `tests/unit/test_arg_schema.py` | rewrite — full-bank load; zero-arg; number; parity missing/extra; keep useful validation tests |
| FILE-W1-05 | `docs/specification/product/INIT-INTENTIFIER-007.md` | S1 Met; W1 Done; clarify L46 skip→W2; revision row |
| FILE-W1-06 | `docs/specification/as-built/implementation-status.md` | Full-bank schemas row → **Done** |
| FILE-W1-07 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-007.md` | this file — W1 Done notes + WorkManifest after land |
| FILE-W1-08 | `tests/README.md` | optional one-line: arg schema load full-bank (INIT-007 W1) |
| FILE-W1-09 | `docs/specification/product/drafts/arg_schemas_v2.yaml` | leave as draft canon (or note “promoted”); do not delete |

**Do not touch (W1):** `extract.py`, `pipeline.py` skip logic (beyond verifying unchanged), TUI, `logging_tsv.py` §5e, ports.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_arg_schema.py -q` | S1 load + parity + empty/`number` |
| TEST-W1-U2 | unit | `make test` | No regressions (extract gold still 3-intent; skip path intact) |
| TEST-W1-C | check | `make check` | Lint/type if configured |
| TEST-W1-V | verify (optional) | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Aggregator green / SKIP HF |

#### Loader behavior (normative for TASK-W1-03/04)

```text
load_arg_schemas(path=DEFAULT, *, intents_path=None) -> ArgSchemaBank
  intents_path default = REPO data/intents.yaml (or Path("data/intents.yaml") resolved like pipeline)
  expected_ids = set(IntentBank.load(intents_path).intent_ids)
  schema_ids = set(intents_raw.keys())
  if schema_ids != expected_ids:
      raise ArgSchemaError(... missing=... extra=...)
  for each intent:
      args may be {} 
      arg types ⊆ {place, text, enum, clock_or_datetime, duration, number}
  # SLICE_INTENT_IDS constant remains for pipeline extract gating only
```

Tmp-file unit tests that load **partial** schemas must pass `intents_path` pointing at a tiny fixture bank **or** a new optional `require_bank_parity: bool = True` / pass `intent_ids=` override — pick one and document in test module docstring. Recommended: kwarg `intent_ids: set[str] | None = None`; when provided, skip reading intents file and parity-check against that set (tests use this for VALID_MINIMAL-sized fixtures).

#### Docs checklist (TASK-W1-07)

- INIT: W1 Target → **Done**; S1 → **Met**; locked L46 → “Non-slice skip removed in **W2**”; revision `0.2`
- As-built: “Full-bank arg schemas …” → **Done** | INIT-007 W1
- Harness line: note full-bank schema load live
- WorkManifest: W1 `status: done`; `active_wave: W2`

### Phase W2 — Extract coverage — **Stub** (not this execute)

Remove skip; rules + `rule_strength`; expand gold. See INIT W2 / prior plan stub.

### Phase W3–W6 — **Stub**

Confidence/route → ToolPort → LlmPort/TUI → close. Unchanged from Spec waves.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0 tip `453e440` (Spec + draft v2) | W1 — **satisfied** |
| DEP-02 | Feasibility W1 SF1–SF4 addressed in TASK-W1-02…05 | S1 / merge |
| DEP-03 | PM Q1 default **A** (keep skip) | Avoids extract failures — **locked this plan** |
| DEP-04 | W1 Done | W2 extract coverage |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Promote without loader rewrite → all schema tests fail | Order: loader first or same commit as YAML; never YAML-only |
| RISK-02 | Tmp validation tests break if parity always reads full bank | `intent_ids=` override for fixtures (see loader behavior) |
| RISK-03 | Accidental removal of pipeline skip | TASK-W1-06 explicit no-edit / assert skip still present |
| RISK-04 | `test_for_intent_unknown` expects `music_play` missing | After promote, use a truly unknown id (e.g. `not_an_intent`) |

---

## 5. Out of scope (W1)

- Removing pipeline non-slice skip / calling `extract_args` for all intents
- New extract rules, `rule_strength`, gold expansion (W2)
- `RouteDecision`, confidence scorer, TSV §5e (W3)
- ToolPort / LlmPort / response / TUI route widgets (W4–W5)
- Live Cara HTTP / production LLM
- Changing classify / hierarchy / centroids

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-007
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W2
waves:
  - id: W0
    tip: "453e440"
    status: done
  - id: W1
    title: "[W1] Full-bank arg schemas"
    branch: feature/INIT-INTENTIFIER-007-w1-full-schemas
    status: done
    depends_on: [W0]
    base: "453e440"
  - id: W2
    title: "[W2] Extract coverage"
    status: next
    depends_on: [W1]
  - id: W3
    title: "[W3] Confidence + route"
    status: planned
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
| P1 Every wave/section ≥1 REQ | PASS — REQ-W0, REQ-W1-01…04, REQ-W2+ stub |
| P2 Every REQ ≥1 TASK | PASS — W1 tasks cover REQ-W1-* |
| P3 Every TASK has FILE or docs-only | PASS — FILE-W1-01…09 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name module + command | PASS — TEST-W1-U1/U2/C/V |
| P6 No scope beyond Spec W1/S1 | PASS — skip/extract/route OOS |
| P7 Feasibility blockers addressed | PASS — SF1–SF4 tasked; Q1 locked **A**; Defer Q1–Q3 locked |
| P8 Wave order / deps | PASS — DEP + WorkManifest |
| P9 As-built / README in same PR | PASS — TASK-W1-07 |
| P10 Fresh agent can execute W1 | PASS — branch, files, loader contract, gate |

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1 | 2026-07-27 | W0 Done — Spec package |
| 0.2 | 2026-07-27 | **W1 executable plan** — promote + loader + units; skip kept (feasibility A) |
| 0.3 | 2026-07-27 | **W1 Done** — S1 Met; active_wave W2 |
