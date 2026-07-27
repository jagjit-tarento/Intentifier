# Feasibility report — INIT-INTENTIFIER-006 (W1)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-006 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-006.md](../product/INIT-INTENTIFIER-006.md) (wave **W1**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-006-w0-spec` @ `6b59a4d` (W1 not cut yet) |
| Review scope | **W1 only** — promote `data/arg_schemas.yaml`; schema load/validate; `ArgsResult` + cara map; units. **Not** `extract_args`, gold suite, TSV, TUI, Cara execute |
| Canon | INIT W1 row; S1; Locked “Schema home / ArgsResult / Slice intents”; contracts §7a–b; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-006.md) Phase W1; ADR-005 |
| Prior | W0 Done — Spec Accepted, drafts, ADR-005, contracts §7 @ `6b59a4d` |

## Summary

**W1 is buildable** as a thin loader/types wave with no HF and no classify changes. Draft SSOT already parses; PyYAML and `IntentBank.load` are proven patterns to mirror; Implementation-Plan Phase W1 has TASK/FILE/TEST ready for `/pre-implement`. **0 Critical.** Main locks before coding: (1) cut `feature/INIT-INTENTIFIER-006-w1-arg-schema` from W0 tip; (2) whether load **must** cross-check intent ids against `data/intents.yaml` in W1 or only self-validate the arg YAML; (3) default path constant vs `ARG_SCHEMAS_PATH` in Settings (contracts allow “later”).

**Findings:** 9 total (0 Critical, 3 Should fix, 1 Verify, 5 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 89 collected | `pytest --collect-only -q` |
| Live verify | 8 scripts in `verify_all.REGISTERED` | `tests/verify/verify_all.py` L8–16 |
| As-built product | Arg schema loaders **Planned** (W1); extract/TSV/TUI Planned W2–W4 | `implementation-status.md` L29–32 |
| As-built matrix | Arg schema load Planned / n/a | L57 |
| Arg extract code | **Absent** — no `intentifier/args/`, no `ArgsResult`, no `data/arg_schemas.yaml` | `rg` empty; `data/` has intents+sentences only |
| Draft SSOT | Present; `version: 1`; 3 intents; parses | `drafts/arg_schemas_v1.yaml`; `yaml.safe_load` OK |
| Bank membership | Slice intents exist in live bank | `data/intents.yaml` L10, L39, L170 |
| YAML dep | `pyyaml` in Poetry | `pyproject.toml` |
| Loader pattern | `IntentBank.load` + `IntentDataError` + `ID_RE` | `src/intentifier/data/intents.py` |
| Settings paths | `INTENTS_PATH` / `SENTENCES_PATH` only — no arg schema path | `config.py` L75–76 |
| Plan W1 | TASK/FILE/TEST expanded | Implementation-Plan L73–109 |
| AGENTS Active INIT | INIT-006 Accepted W0; runtime Planned | `AGENTS.md` |
| Branch tip | W0 Done; W1 not cut | `feature/INIT-INTENTIFIER-006-w0-spec` @ `6b59a4d` |

## Traceability matrix (W1)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S1 / W1 | Promote + load SSOT for 3 intents with `cara_action` + required/optional/XOR | Draft only; no `data/arg_schemas.yaml`; no loader | Planned `test_arg_schema.py` | — (spec: none) | **gap** — W1 work |
| S1 / ArgsResult | Frozen sibling type with intent_id, cara_action, args, missing_required, unused_spans | Not in `src/` | Planned types.py | — | **gap** — W1 work |
| S1 / cara map | `cara_action` on schema (`navigation.navigate`, etc.) | Draft YAML has strings; no runtime map API | via schema load | — | **gap** — load exposes field |
| Contracts §7a | `version: 1`; enum `values`; XOR constraint shape | Draft matches; loader absent | reject bad cases | — | **partial** — draft aligned |
| Contracts §7a | Intent ids “must exist in bank when used” | No loader yet; plan does not require bank join in W1 | ? | — | **assumption** — lock SF2 |
| W1 out of scope | No extract_args / TSV / TUI | Correctly absent | — | — | **aligned** |
| S2–S5 | Extract, pipeline, TUI | Later waves | — | — | **out of W1** |
| Overlap | No cosine re-assert | N/A for schema units | schema only | none | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F2 / F11 | **Cut W1 branch** `feature/INIT-INTENTIFIER-006-w1-arg-schema` from W0 tip `6b59a4d` (after merge to main, or stack on W0). Plan already names branch. | INIT L91; Implementation-Plan L77; WorkManifest W1 `status: next` |
| SF2 | F10 | **Lock bank cross-check for W1.** Contracts §7a: intent ids “must exist in bank when used.” Recommend **(A)** W1 self-validates arg YAML only (ids present in schema file; types/XOR shape); optional unit that the three slice ids exist in `data/intents.yaml` without coupling loader to `IntentBank.load` on every call — **or (B)** `load_arg_schemas` requires `IntentBank` and rejects unknown ids. Prefer **A** to keep W1 thin; defer hard join to W2/W3 if needed. | contracts §7a L317; plan TASK-W1-03 (no bank mention) |
| SF3 | F10 | **Lock default path.** Contracts: path `data/arg_schemas.yaml`, “override later via env if needed.” Recommend W1: `load_arg_schemas(path: Path \| None = None)` defaulting to `Path("data/arg_schemas.yaml")` — **no** `ARG_SCHEMAS_PATH` / Settings change unless product wants it now. | contracts §7 L264; `config.py` has no arg path |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | **No new verify script for W1.** Spec unit focus only; gate = `make check && make test && VERIFY_HF=0 verify_all` (regression). Do not register arg-schema live verify. | INIT W1 row L96; unit/verify table L106; as-built matrix L57 `live-verified=n/a` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F4 | No `tests/unit/test_arg_schema.py` yet — expected; plan FILE-W1-05. Cover happy promote path + reject: bad version, missing `cara_action`, enum without `values`, XOR naming unknown args, empty intents. | Implementation-Plan FILE-W1-05; contracts §7a |
| G2 | F5 | As-built harness line still says “Arg extract Planned — … (INIT-006 W1–W2)” — after W1, split wording: schema load **Done**, extract still Planned W2. | as-built L74 vs L29 |
| G3 | F6 | `tests/README.md` feature map row “Arg schema load (slice) \| Planned W1” — flip to unit file name in W1 PR. | tests/README.md |
| G4 | F9 | Cara `cara_action` strings are map-only placeholders — no Cara contract files in this repo; W1 only stores/exposes strings. | ADR-005; draft YAML |
| G5 | F7 | Overlap risk **none** for W1 — schema units must not call classify/embed/HF. | INIT overlap L112 |

## Impact surface (W1)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Promote SSOT | `data/arg_schemas.yaml` ← draft copy | — |
| Types | `src/intentifier/args/types.py` — `ArgsResult` | import smoke |
| Loader | `src/intentifier/args/schema.py` — load/validate | `test_arg_schema.py` |
| Package | `src/intentifier/args/__init__.py` | — |
| Docs | INIT W1 Done; as-built schema Done; tests README | — |
| Out of W1 | `extract.py`, gold promote, pipeline, TSV, TUI, Settings env | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Scope creep into `extract_args` under “cara map” | Plan Out of W1; expose `cara_action` via loaded schema only |
| R2 | W0 not on `main` yet | Stack W1 on `6b59a4d` or merge W0 first |
| R3 | Over-validating enum/XOR at load vs extract time | Load: shape + known constraint keys; completeness XOR is extract (W2) |
| A1 | PyYAML + dataclass pattern from IntentBank is sufficient | Mirror `IntentDataError` → `ArgSchemaError` |
| A2 | `ArgsResult` in W1 without extract is OK | Type landed early; extract fills it in W2 |
| A3 | Draft YAML is promote-as-is | Already matches contracts example |

## Recommended spec edits

- None **blocking** for W1 merge of code.
- Optional INIT/plan note if SF2=A: “W1 validates arg SSOT self-consistency; bank membership of slice ids asserted in unit against `data/intents.yaml` without runtime IntentBank dependency.”
- Optional contracts footnote: `ARG_SCHEMAS_PATH` deferred past W1.

## PM questions

### Blocking

_None for W1 start — proceed with documented defaults below if unanswered._

### Defer

1. **Bank cross-check (SF2):** Prefer **(A)** self-validate arg YAML + unit assert three slice ids ∈ `data/intents.yaml`, or **(B)** hard `IntentBank` join in loader?
2. **Settings path (SF3):** Keep default `Path("data/arg_schemas.yaml")` with optional `path=` arg only, or add `ARG_SCHEMAS_PATH` to `.env` / Settings in W1?
3. **W0 merge:** Cut W1 from stacked W0 tip now, or wait until `feature/INIT-INTENTIFIER-006-w0-spec` merges to `main`?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 89 units; 8 verifies; draft present; code gap expected |
| F2 Spec → service map | PASS | Maps to new `intentifier/args/` (planned); SF1 branch cut |
| F3 Spec → verify map | PASS | W1 claims no verify — V1 |
| F4 Spec → unit map | PASS | Planned `test_arg_schema.py`; G1 cases listed |
| F5 As-built drift | PASS | Planned rows correct; G2 harness wording at W1 close |
| F6 Docs drift | PASS | Feature map Planned; G3 flip in W1 PR |
| F7 Overlap risk | PASS | G5 — schema units only |
| F8 CI vs live boundary | PASS | Local Makefile only; no new CI |
| F9 Cross-service touch | PASS | Cara map strings only; G4 |
| F10 Assumptions | FAIL→flags | SF2 bank join; SF3 path env — locked recommend A / no Settings |
| F11 Effort drivers | PASS | Thin promote+loader; SF1 branch; low complexity |
| F12 PM questions | PASS | 3 Defer; 0 Blocking |

## Verdict

**Buildable — proceed to `/pre-implement` W1** with defaults: SF2=A (self-validate + unit bank membership), SF3=no Settings yet, branch from W0 tip `6b59a4d`.
