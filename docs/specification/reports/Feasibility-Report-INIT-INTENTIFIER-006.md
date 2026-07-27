# Feasibility report — INIT-INTENTIFIER-006 (W2)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-006 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-006.md](../product/INIT-INTENTIFIER-006.md) (wave **W2**) |
| Repo | Intentifier |
| Date | 2026-07-27 |
| Branch | `feature/INIT-INTENTIFIER-006-w1-arg-schema` @ `8677db0` (W2 not cut yet) |
| Review scope | **W2 only** — `extract_args` rules for 3 intents; promote gold; **all** fixture rows pass (S2). **Not** pipeline/TSV, TUI, Cara execute, classify math |
| Canon | INIT W2 row L97; S2 L121; Locked Engine/XOR/Omit/Gold pass bar L50–54; contracts §7b–c; [Implementation-Plan](Implementation-Plan-INIT-INTENTIFIER-006.md) Phase W2 **stub**; ADR-005 |
| Prior | W1 Done — `load_arg_schemas` + `ArgsResult` + `data/arg_schemas.yaml` @ `8677db0` |

## Summary

**W2 is buildable** on W1: schema bank + `ArgsResult` exist; 60-row gold draft is ready to promote; extract is pure string/rules with no HF. **0 Critical.** Main risks are **rule fidelity vs gold string equality** (articles, “there”, dual time+delay utterances) and that **Phase W2 is still stub-only** — expand TASK/FILE/TEST before coding. Prefer gold-oracle API (`extract_args(text, intent_id, schema)`) with given `intent_id`; do not re-test classify.

**Findings:** 10 total (0 Critical, 3 Should fix, 1 Verify, 6 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | 102 collected | `pytest --collect-only -q` |
| Live verify | 8 scripts in `verify_all.REGISTERED` | `tests/verify/verify_all.py` |
| As-built product | Schema load **Done**; extract **Planned** W2 | `implementation-status.md` L29–30 |
| As-built matrix | Rule extract vs gold Planned / n/a | L58 |
| Schema API | Live — `load_arg_schemas`, `ArgsResult`, slice lock | `src/intentifier/args/` |
| `extract_args` | **Absent** | no `extract.py`; `__init__` exports load only |
| Gold fixture | Draft 60 rows (20×3); **not** promoted | `drafts/args_gold_v1.tsv`; `tests/fixtures/args_gold.tsv` missing |
| Hard gold rows | Vague nav (“Take me there”); dual time+delay reminders; “half an hour”; article-preserving places | gold L16–20, L58–59, L61, L2–3 |
| Plan W2 | Outline stub only | Implementation-Plan L165–166 |
| AGENTS / feature map | W1 Done; extract Planned W2 | `AGENTS.md`; `tests/README.md` L73 |
| Branch tip | W1 Done; W2 not cut | `8677db0` |

## Traceability matrix (W2)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| S2 / W2 | `extract_args` matches **all** gold rows | No extract; gold draft only | Planned `test_extract_args.py` | — | **gap** — W2 work |
| API | `extract_args(text, intent_id, schema) -> ArgsResult` | Spec L47; schema load exists | yes | — | **gap** |
| XOR | neither/both → `missing_required` includes `time`+`delay`; drop fills | Spec L51; gold L43, L54, L58–59 | yes | — | **assumption** — implement per lock |
| Omit | never fill `navigate_direct.origin` | Spec L52; schema `omit: true` | yes | — | **aligned** (schema ready) |
| Gold promote | Spec L53 says promote in **W1** | W1 deferred; plan W2 owns promote | — | — | **drift** — treat as W2 (G1) |
| W2 out of scope | No pipeline/TSV/TUI | Correctly absent | — | — | **aligned** |
| Overlap | No cosine / HF in extract units | Spec L108–112 | gold only | none | **aligned** |

## Findings by severity

### Critical

_None._

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F4 / F11 | **Expand Implementation-Plan Phase W2** before coding: TASK/FILE/TEST for promote gold, `extract_args`, per-intent rules, parametrized suite, docs, gate, WorkManifest. Currently stub. | Implementation-Plan L165–166; WorkManifest W2 `status: next` |
| SF2 | F2 / F11 | **Cut** `feature/INIT-INTENTIFIER-006-w2-extract-gold` from W1 tip `8677db0`. | INIT L91; WorkManifest L235–239 |
| SF3 | F10 | **Lock gold compare semantics.** Recommend: parse `args_json` as JSON object; compare `args` dict equality (exact strings); compare `missing_required` as ordered `;`-split list **or** as set — prefer **sorted tuple equality** matching gold column order (`time;delay`, `task;time;delay`). `unused_spans` may be `()`. Unknown `intent_id` → `ArgSchemaError` via `for_intent`. | contracts §7c; gold header; `ArgsResult` types |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | **No new verify script for W2.** Spec: unit-only extract vs gold. Gate = `make check && make test && VERIFY_HF=0 verify_all` (regression). | INIT L97, L107; as-built L58 `live-verified=n/a` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 / F6 | Spec Locked “Gold … promote in **W1**” lags delivery (W1 shipped schema only). W2 owns promote; optional INIT wording fix in W2 PR. | INIT L53 vs W1 Done / plan W2 |
| G2 | F10 | Exact-string gold is brittle (“the airport” vs “airport”; “7:00 p.m. today”). Rules must copy gold spans or gold must be adjusted in same PR with INIT revision note. | gold L2–3, L46 |
| G3 | F11 | High-effort utterances: “Take me there” → missing destination; dual clock+delay → both missing; “half an hour”; “tomorrow morning”; “from A to B” origin/destination order. | gold L16, L24, L58–61 |
| G4 | F7 | Overlap risk none if extract units never call classify/embed. | INIT overlap L112 |
| G5 | F9 | Cara `cara_action` only copied onto `ArgsResult` — no tool I/O. | ADR-005; schema bank |
| G6 | F6 | Feature map “Rule extract vs args gold \| Planned W2” → flip to `test_extract_args.py` in W2 PR. | tests/README.md L73 |

## Impact surface (W2)

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Gold promote | `tests/fixtures/args_gold.tsv` ← draft | — |
| Extract API | `src/intentifier/args/extract.py` | parametrize gold |
| Rules | `rules_navigate.py` / `rules_distance.py` / `rules_reminder.py` (or single module) | same |
| Package export | `args/__init__.py` — export `extract_args` | — |
| Docs | INIT W2 Done + S2 Met; as-built extract Done; tests README; plan WorkManifest → W3 | — |
| Out of W2 | `pipeline.py`, `logging_tsv.py`, TUI screens, Settings | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Rules fail some gold rows under “all must pass” | Iterate rules **or** adjust gold + revision note in same PR; do not lower S2 bar |
| R2 | Scope creep into classify_and_extract / TSV | Out of W2; given `intent_id` only |
| R3 | LLM temptation for messy tasks | ADR-005 / Engine v1 lock — rules only |
| A1 | W1 `IntentArgSchema` + XOR/omit fields sufficient for extract | Use schema bank; don’t re-parse YAML per call beyond load |
| A2 | Gold is extract-oracle (intent given) | Matches prior feasibility SF1 |

## Recommended spec edits

- Optional: Locked Gold line “promote in W1” → “promote in W2” (G1).
- None blocking for W2 start.

## PM questions

### Blocking

_None — proceed with SF3 compare lock and plan expand._

### Defer

1. **Gold vs rules conflict (G2):** If a rule cannot match an exact gold string without ugly special cases, prefer **(A)** adjust gold to the rule’s canonical span, or **(B)** special-case the utterance — default **(A)** with INIT revision note?
2. **`missing_required` order:** Keep gold column order as normative list, or compare as unordered set?
3. **Module layout:** Separate `rules_*.py` per intent (plan sketch) or one `extract.py` with private helpers?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | W1 live; extract/gold gap expected |
| F2 Spec → service map | PASS | Maps to `args/extract.py` + rules; SF2 branch |
| F3 Spec → verify map | PASS | No W2 verify — V1 |
| F4 Spec → unit map | PASS | Planned gold suite; SF1 expand plan |
| F5 As-built drift | PASS | Planned rows correct; G1 promote wording |
| F6 Docs drift | PASS | G1/G6 wording flips in W2 PR |
| F7 Overlap risk | PASS | G4 |
| F8 CI vs live boundary | PASS | Local Makefile; no new CI |
| F9 Cross-service touch | PASS | G5 cara string only |
| F10 Assumptions | FAIL→flags | SF3 compare; G2/G3 rule difficulty |
| F11 Effort drivers | PASS | Rule tuning is main driver; SF1 plan expand |
| F12 PM questions | PASS | 3 Defer; 0 Blocking |

## Verdict

**Buildable — proceed to `/spec-implementation-plan` W2** (expand stub), then `/pre-implement`. Defaults if unanswered: gold adjust **(A)** when needed; `missing_required` **list order as in gold**; prefer **separate rule modules** under `intentifier/args/` for clarity.
