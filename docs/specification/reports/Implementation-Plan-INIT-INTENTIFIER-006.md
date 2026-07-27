---
goal: INIT-INTENTIFIER-006 — W1 Done; W2 next (extract + gold)
initiative: INIT-INTENTIFIER-006
status: Active
date_created: 2026-07-27
updated: 2026-07-27
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-006.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-006.md
adr: docs/specification/adr/ADR-005-constrained-arg-extract.md
---

# Implementation plan — INIT-INTENTIFIER-006

**Product lock:** W0 **Done** @ `6b59a4d`. **W1 Done** — SSOT promoted, `load_arg_schemas` + `ArgsResult`, units. **W2 next** — extract + gold.

**Active slice:** **W2** — rule extract + gold (S2). Expand Phase W2 at `/pre-implement`.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `6b59a4d` | **Done** — Spec Accepted |
| W1 | (this PR) | **Done** — schema loaders + ArgsResult |
| W2–W5 | — | Planned stubs (expand at wave start) |

### W1 locked decisions (feasibility defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-006-w1-arg-schema` from W0 tip `6b59a4d` (stack OK if W0 unmerged) |
| Bank cross-check (SF2) | **(A)** Loader self-validates arg YAML only. Separate **unit** asserts the three slice ids exist in `data/intents.yaml` via `IntentBank.load` — loader does **not** take/`require` IntentBank |
| Path (SF3) | `load_arg_schemas(path: Path \| None = None)` → default `Path("data/arg_schemas.yaml")`. **No** `ARG_SCHEMAS_PATH` / Settings change |
| Promote | Copy draft → `data/arg_schemas.yaml` (content-equivalent) |
| Module | `intentifier.args` — `types.py`, `schema.py`, `__init__.py` |
| `ArgsResult` | Frozen dataclass now (unused by extract until W2) |
| Cara map | Exposed as `IntentArgSchema.cara_action` string on load — no HTTP |
| Verify | **None** new — regression gate only |
| Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Feasibility | Wave |
|----|--------|---------|-------------|------|
| REQ-W0-01 | Spec W0 | Spec Accepted; contracts §7; ADR-005; drafts | — | **Done** |
| REQ-W1-01 | S1 / SF1 | Cut W1 branch from `6b59a4d` | SF1 | W1 |
| REQ-W1-02 | S1 | Promote `data/arg_schemas.yaml` from draft | — | W1 |
| REQ-W1-03 | S1 / SF3 | `load_arg_schemas` + validation (`version==1`, slice intents, cara_action, args, constraints) | SF3 | W1 |
| REQ-W1-04 | S1 | `ArgsResult` + schema dataclasses; export from `intentifier.args` | — | W1 |
| REQ-W1-05 | S1 / G1 | Units: happy load (promoted + tmp); reject bad schemas | G1 | W1 |
| REQ-W1-06 | SF2 A | Unit: three slice ids ∈ committed `data/intents.yaml` (not in loader) | SF2 | W1 |
| REQ-W1-07 | G2 / G3 / P9 | As-built schema load **Done**; INIT W1 Done; tests README unit row | G2/G3 | W1 |
| REQ-W1-08 | V1 / S1 | Full regression gate green | V1 | W1 |
| REQ-W2-* … | S2–S6 | Extract → pipeline → TUI → close | — | **Stub** W2–W5 |

---

## 2. Implementation phases

### Phase W0 — Spec Accept (**DONE**)

Tip `6b59a4d`. Not re-executed.

---

### Phase W1 — Schema loaders + ArgsResult (**DONE**)

**GOAL-W1:** S1 Met — promoted SSOT loads; validation rejects bad files; `ArgsResult` importable; docs/as-built schema-load Done.

**Branch:** `feature/INIT-INTENTIFIER-006-w1-arg-schema` (from `6b59a4d`).

| Task | Description | Done when | Status |
|------|-------------|-----------|--------|
| TASK-W1-01…09 | Branch; promote; types; loader; units; docs; gate; WorkManifest | S1 Met | **Done** |

#### API sketch (TASK-W1-03 / TASK-W1-04)

Mirror `intentifier.data.intents` style:

```python
# intentifier/args/types.py
@dataclass(frozen=True)
class ArgsResult:
    intent_id: str
    cara_action: str
    args: dict[str, str]
    missing_required: tuple[str, ...]  # or list — match contracts; prefer tuple if frozen
    unused_spans: tuple[str, ...]

# intentifier/args/schema.py
DEFAULT_ARG_SCHEMAS_PATH = Path("data/arg_schemas.yaml")
SLICE_INTENT_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})

def load_arg_schemas(path: Path | None = None) -> ArgSchemaBank:
    ...
```

Validation rules (load-time):

| Rule | Reject when |
|------|-------------|
| Root | not a mapping; `version != 1` |
| `intents` | missing, empty, or not a mapping |
| Intent id | not `[a-z][a-z0-9_]*` |
| `cara_action` | missing / non-string / blank |
| `args` | missing / empty / not a mapping |
| Arg `type` | not in `{place, text, enum, clock_or_datetime, duration}` |
| Arg `required` | not bool |
| `enum` | missing non-empty `values` list of strings |
| `omit` | if present, not bool |
| `constraints` | if present, not a list; xor entries must name args that exist on that intent |
| Slice completeness | promoted file **must** include exactly the three slice intents (extra intents: **reject in W1** to keep slice tight — or allow extras? **Lock: require at least the three; reject unknown types; allow only these three keys in W1**) |

**W1 lock — file keys:** SSOT must contain **exactly** `{navigate_direct, distance, set_reminder}` (no more, no less). Keeps S1 crisp.

Lookup helper (optional thin method): `bank.for_intent(intent_id) -> IntentArgSchema` raises `KeyError` / `ArgSchemaError` if missing.

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `data/arg_schemas.yaml` | create — copy from `docs/specification/product/drafts/arg_schemas_v1.yaml` |
| FILE-W1-02 | `src/intentifier/args/__init__.py` | create — export load + types |
| FILE-W1-03 | `src/intentifier/args/types.py` | create — `ArgsResult` (+ schema types if preferred here) |
| FILE-W1-04 | `src/intentifier/args/schema.py` | create — `load_arg_schemas`, `ArgSchemaError`, dataclasses |
| FILE-W1-05 | `tests/unit/test_arg_schema.py` | create — happy + reject + bank membership |
| FILE-W1-06 | `docs/specification/product/INIT-INTENTIFIER-006.md` | edit — W1 Done; revision note |
| FILE-W1-07 | `docs/specification/as-built/implementation-status.md` | edit — schema load Done; matrix unit-tested=yes; harness split |
| FILE-W1-08 | `tests/README.md` | edit — feature map unit file |
| FILE-W1-09 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-006.md` | edit — WorkManifest W1 Done |

**Out of W1:** `extract_args`; gold promote; `pipeline` / `logging_tsv`; TUI; Settings/`ARG_SCHEMAS_PATH`; Cara execute; classify changes; new verify scripts.

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_arg_schema.py -q` | REQ-W1-05 / S1 |
| TEST-W1-U2 | unit | same file — `test_slice_ids_in_intent_bank` | REQ-W1-06 / SF2 A |
| TEST-W1-G | gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | REQ-W1-08 |

Suggested unit cases:

1. `test_load_promoted_arg_schemas` — `REPO_ROOT/data/arg_schemas.yaml` → 3 intents; cara_actions match draft; `set_reminder` has xor `[time, delay]`; `navigate_direct.origin.omit is True`
2. `test_load_valid_tmp` — minimal valid YAML in `tmp_path`
3. `test_reject_bad_version` / `missing_cara_action` / `empty_intents` / `enum_without_values` / `xor_unknown_arg` / `wrong_intent_set` (extra or missing slice id)
4. `test_slice_ids_in_intent_bank` — `IntentBank.load(data/intents.yaml)` contains the three ids
5. **Do not** import classify, embedders, or HF

#### Docs checklist (TASK-W1-07)

| Doc | Change |
|-----|--------|
| INIT-006 | W1 row → **Done**; Status still Accepted (runtime in progress); revision 0.2 |
| as-built product | “Arg schema SSOT + loaders” → **Done** |
| as-built matrix | Arg schema load → unit-tested **yes** |
| as-built harness | Schema load **Done** (W1); extract Planned W2 (split former combined line) |
| tests/README.md | Feature map: `test_arg_schema.py` |

---

### Phase W2 — Rule extract + gold (**STUB** — expand at `/pre-implement` W2)

**GOAL-W2:** S2 — `extract_args` + all gold rows. Depends on W1 tip.

Outline: promote `tests/fixtures/args_gold.tsv`; `extract.py` + per-intent rules; parametrized gold; as-built extract Done.

### Phase W3 — Pipeline + TSV (**STUB**)

**GOAL-W3:** S3–S4 — `classify_and_extract`; `args_json` / `missing_required` columns.

### Phase W4 — TUI display (**STUB**)

**GOAL-W4:** S5 — Type/Select/Random show args + missing.

### Phase W5 — Close-out (**STUB**)

**GOAL-W5:** S6 — Done flips; `/ground-spec`; Active INIT → none.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W0 tip `6b59a4d` (draft + contracts §7) | W1 promote + docs |
| DEP-02 | W1 Done (loader + `ArgsResult`) | W2 `extract_args` |
| DEP-03 | W2 Done | W3 pipeline/TSV |
| DEP-04 | W3 Done | W4 TUI |
| DEP-05 | W4 Done | W5 close |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Scope creep into extract under “cara map” | Out of W1; only store/expose `cara_action` string |
| RISK-02 | Loader couples to IntentBank and slows/fails without bank | SF2 A — membership unit only |
| RISK-03 | W0 unmerged; W1 conflicts later | Stack on `6b59a4d`; rebase after W0 merge if needed |
| RISK-04 | Exactly-three-intents lock too strict later | W2+ can relax to “≥ slice” via INIT revision if expanding |

---

## 5. Out of scope (W1)

- `extract_args` / gold / rule engines
- `classify_and_extract`, `runs.tsv` args columns
- TUI display
- `ARG_SCHEMAS_PATH` / Settings
- Cara tool execute / HTTP
- New verify scripts
- Hierarchy / centroid / timing changes

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-006
delivery_model: waves
codebase: Intentifier
status: active
active_wave: W2
waves:
  - id: W0
    tip: "6b59a4d"
    status: done
  - id: W1
    title: "[W1] Arg schema loaders + ArgsResult"
    branch: feature/INIT-INTENTIFIER-006-w1-arg-schema
    status: done
    depends_on: [W0]
    base: "6b59a4d"
  - id: W2
    title: "[W2] Rule extract + gold suite"
    branch: feature/INIT-INTENTIFIER-006-w2-extract-gold
    status: next
    depends_on: [W1]
  - id: W3
    title: "[W3] classify_and_extract + runs.tsv args"
    branch: feature/INIT-INTENTIFIER-006-w3-pipeline-tsv
    status: planned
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
| P1 | PASS | W0 Done REQ; W1 REQ-W1-01…08; W2–W5 stub REQs via outline |
| P2 | PASS | Each W1 REQ mapped to TASK-W1-01…09 |
| P3 | PASS | FILE-W1-01…09 |
| P4 | PASS | Done when on every TASK |
| P5 | PASS | TEST-W1-U1/U2/G named |
| P6 | PASS | No extract/TSV/TUI/Cara in W1 |
| P7 | PASS | SF1–SF3 locked (A / no Settings / branch from tip) |
| P8 | PASS | DEP + WorkManifest |
| P9 | PASS | TASK-W1-07 docs same PR |
| P10 | PASS | Fresh agent can execute W1 from this file alone |
