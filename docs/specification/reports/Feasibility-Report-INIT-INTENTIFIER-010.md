# Feasibility report — INIT-INTENTIFIER-010 W3

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-010 |
| Wave | **W3** (structured schemas + regex patterns + gold — `music_play` + prioritized stub) |
| Spec | [`docs/specification/product/INIT-INTENTIFIER-010.md`](../product/INIT-INTENTIFIER-010.md) |
| ADR | [`docs/specification/adr/ADR-009-extract-reliability.md`](../adr/ADR-009-extract-reliability.md) |
| Contracts | [`03-data-contracts.md`](../product/03-data-contracts.md) §7 (W3 music Planned) |
| Plan | [`Implementation-Plan-INIT-INTENTIFIER-010.md`](Implementation-Plan-INIT-INTENTIFIER-010.md) |
| Prior | W0–W2 **Done** (S3 Met @ `0ecf746`); tip record `b4d1fa2`; this review is incremental for W3 |
| Repo | Intentifier |
| Date | 2026-07-30 |
| Branch | `feature/extract-reliability-010` |

## Summary

**W3 is buildable** on the existing type-platform extract stack (`fill_by_schema` / `fill_text` / `ArgsResult` / gold TSVs / `FakeToolPort`). Work is **schema + regex fillers + gold + FakeToolPort key asserts**, not classify/route math and not `hybrid` (W4). **0 Critical.** Before coding: expand Implementation-Plan Phase W3 and lock (1) `track`/`query` constraint semantics vs current XOR-exactly-one, (2) what “improve `make_call`” means given `contact` already exists, (3) `platform` as `text` vs `enum` (no enum filler today).

**Findings:** 10 total (0 Critical, 4 Should fix, 3 Verify, 3 Gap)

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **303** collected | `pytest --collect-only` |
| Live verify | 15 scripts under `tests/verify/`; aggregator `verify_all` | `tests/README.md` inventory |
| Branch / tip | `feature/extract-reliability-010` @ `b4d1fa2` (W2 tip record); deliver `0ecf746` | `git` |
| `music_play` schema | Single required `query: text`; `cara_action: media.play` | `data/arg_schemas.yaml` L104–110 |
| `make_call` schema | Single required `contact: text`; `cara_action: communication.call` | `data/arg_schemas.yaml` L185–191 |
| Type fillers | `fill_text` has `query` / `contact` patterns; **no** `track` / `artist` / `platform` | `src/intentifier/args/fillers/text.py` |
| Enum fill | Schema allows `enum`; `_FILLERS` has **no** `enum` (skipped silently) | `fillers/__init__.py` L11–16, L26–27; `distance.mode` enum unused by platform |
| Constraints | Only `xor` (exactly one present; else clear group + mark all missing) | `extract._apply_schema_constraints` L138–143; `schema.py` L201–203 |
| Gold | Clean + ASR music rows expect `{"query":…}`; call expects `{"contact":…}` | `args_gold.tsv` L73–87; `args_gold_asr.tsv` L22–25 |
| FakeToolPort | Records `(cara_action, args)`; no schema-key validation | `tools/fake.py`; `test_tool_port.py` |
| Plan Phase W3 | **Stub only** (“Cut Phase W3 plan before music schema coding”) | Implementation-Plan L122–124 |
| As-built | Structured music/call **Planned** INIT-010 W3 | `implementation-status.md` L146 / L49 |
| AGENTS / README | Active INIT-010 W3–W6 Planned; W2 feature map row present; no W3 row yet | `AGENTS.md` L20; `tests/README.md` L95 |

## Traceability matrix (W3 / S4)

| Spec ref | Spec claim | Code evidence | Unit | Verify | Status |
|----------|------------|---------------|------|--------|--------|
| S4 `music_play` structured | Add `track` (req unless `query`), optional `artist`/`platform`; keep `query` fallback | Schema still `query`-only | gold + filler units | bake-off optional | **gap** |
| S4 regex-first fill | Patterns for structured music utterances | `_PLAY` fills whole blob into `query` only | `test_arg_fillers` / `test_extract_args` | — | **partial** — need new name branches |
| S4 gold | Clean (+ ASR if wave includes) rows for structured fills | query-only music gold | extract gold suite | bake-off uses both | **gap** until rewritten/extended |
| S4 ≥1 other stub | Default `make_call` improved | `contact` already required + `_CALL` regex | exists | — | **partial** — improvement bar unlocked |
| S4 FakeToolPort keys | Assert structured keys on invoke | Fake records args; no music key assert | extend `test_tool_port` / route pipeline | n/a for Fake | **gap** |
| Contracts §7 | Exact required/XOR group locked in W3 **plan** before code | Contracts L411 Planned; plan stub | — | — | **drift** — unlocked |
| OOS W3 | No `hybrid`, validators, ask-merge, default flip | Spec W4–W6 | — | — | **aligned** |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| — | — | **None** | — |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F6 / F11 | **No Phase W3 TASK/FILE/TEST** in Implementation-Plan — only stub. Cut Phase W3 before schema coding. | Plan L122–124; Spec S4 L103 |
| SF2 | F10 | **`track` unless `query` ≠ current XOR.** Spec: track required unless query filled (at-least-one / prefer structured). Runtime XOR: if `len(present) != 1`, **clears all** group members and marks **every** name missing — so filling both `track` and `query` fails completeness. Plan must lock: (A) `xor: [track, query]` + filler exclusivity (never emit both), or (B) new constraint (`require_one_of` / soft OR), or (C) both optional + custom completeness (not supported today). | INIT-010 L61; `extract.py` L138–143; contracts L411 |
| SF3 | F10 | **`make_call` improvement undefined.** Schema already has required `contact`; gold/ASR already score contact fills. S4 “≥1 other high-value stub improved (default: `make_call`)” needs a closed Done bar (e.g. phone-digit pattern + gold rows; `contact`/`number` split; stronger “call my brother” → still contact string). | Spec L62, L103; `arg_schemas.yaml` L185–191; `args_gold.tsv` L75, L87 |
| SF4 | F2 / F10 | **Contracts defer exact constraint group to W3 plan** — still unlocked. Spec Locked Decisions name fields; contracts say “Exact required/XOR group locked in W3 implementation plan before code.” | contracts §7 L411; Spec L61 |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F4 | **Filler surface gap:** new arg names `track`/`artist`/`platform` need `fill_text` (or dedicated) regex; if `platform` is `enum`, need an **enum filler** (today skipped) or keep `text` + closed alias list in filler. | `fillers/__init__.py` L11–27; bank examples already use Spotify / YouTube Music (`intents.yaml` L106–116) |
| V2 | F3 / F8 | **S4 Done bar is unit-heavy.** No dedicated live verify required by Spec beyond gate `make check`/`make test`; FakeToolPort asserts are units. Optional: extend `args_gold` / ASR so `verify_extract_bakeoff` still green. `VERIFY_HF=0` / `VERIFY_SPACY=0` must stay non-blocking. | Spec Testing L144–146; `tests/README.md` bake-off row |
| V3 | F7 | **Overlap risk low** if structured music asserts stay in `test_extract_args` / `test_arg_fillers` / `test_tool_port` and live bake-off only reports aggregate metrics (no duplicate per-utterance asserts). | overlap policy in `tests/README.md` |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F5 | As-built already lists structured music/call **Planned**; flip to Done + verification matrix row when W3 lands. | as-built L146, L90 |
| G2 | F9 | Cara live HTTP optional; `media.play` arg key set will change from `{query}` to structured keys — document in contracts/as-built; FakeToolPort does not enforce Cara. | Spec L66; `FakeToolPort.invoke` |
| G3 | F6 | `tests/README.md` / Spec revision table lack W3 feature-map row until wave ships. | README L94–95; Spec Revision L158 |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Schema | `data/arg_schemas.yaml` (+ draft sync if used) | `test_arg_schema.py` |
| Constraints (if new OR) | `src/intentifier/args/schema.py`, `extract.py`, repair path | constraint units |
| Fillers | `src/intentifier/args/fillers/text.py` (± enum filler) | `test_arg_fillers.py` |
| Gold | `tests/fixtures/args_gold.tsv`, `args_gold_asr.tsv` | `test_extract_args.py` |
| Tool asserts | `tests/unit/test_tool_port.py` (± pipeline) | FakeToolPort key asserts |
| Cascade units | pipeline / llm / format_args / route floors / batch_summary expecting `query` | grep `music_play` + `query` |
| Docs | Spec S4 Met, contracts §7 live, as-built, plan Phase W3, README | — |
| Out of W3 | `hybrid`, validators, ask-merge, default engine flip | W4–W6 |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| A1 | Naïve XOR + dual fill → empty args on “play X by Y” if query still fills | Prefer structured fill; suppress `query` when `track` present (lock in plan) |
| A2 | Broad `_PLAY` regex regresses vague “play some jazz” / podcast collisions | Intent-scoped glue or ordered patterns; gold for both structured + vague |
| A3 | `make_call` “improved” becomes unbounded phone/NER work | Cap W3 to named Done bar (recommend: digit + “call &lt;name&gt;” gold only; no schema split unless PM chooses) |
| A4 | Cascade unit failures on `missing_required=("query",)` / `{"query":"song"}` | Budget update list; keep FakeEmbedder pipeline probes intentional |
| A5 | Enum platform without filler → always missing optional (OK) or never filled (product miss) | Prefer `text` + alias normalize, or add enum filler in W3 |

## Recommended spec / plan edits

- Expand **Phase W3** Implementation-Plan: REQ/TASK/FILE/TEST + locked constraint table + Done checklist.
- Lock music constraint: recommend **`xor: [track, query]`** with filler rule **if track matched → do not set query**; `artist`/`platform` optional outside XOR.
- Lock `make_call` Done bar (recommend: **no schema split**; add ≥2 gold rows for digit dial + name; optional `_CALL`/`dial` pattern tighten).
- Lock `platform` type: recommend **`text`** with filler aliases (`spotify`, `youtube music`, …); defer enum filler unless needed.
- After lock: update contracts §7 W3 line from Planned → normative field list; as-built on wave Done.

## PM questions

### Blocking

1. **Music constraint:** Prefer (A) `xor [track, query]` + exclusive fill, (B) new `require_one_of` / OR constraint in schema loader, or (C) other? (Recommend: **A** — no schema-engine change.)
2. **`make_call` S4 bar:** Schema already has `contact`. Is W3 Done = (i) stronger regex + gold only, (ii) split `contact` vs `phone_number`, or (iii) pick a different stub (`play_podcast` / `live_data`)? (Recommend: **i**.)
3. **`platform` typing:** `text` with alias normalize, or `enum` with closed values (requires new filler)? (Recommend: **text**.)

### Defer

1. Include podcast / live_data schema splits in W3, or strictly music + make_call only?
2. Update `assistant_eval.tsv` `args_json` for music/call rows this wave, or leave `{}` (classify-only) until extract suite waves?
3. Must ASR gold gain structured music rows in W3, or clean gold only + keep existing ASR `query` rows as vague fallback?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline | PASS | 303 units; schemas query/contact; plan stub; tip `b4d1fa2` |
| F2 Spec → service | FAIL | music structured fields + fillers absent; constraint semantics mismatch |
| F3 Spec → verify | PASS | S4 unit/FakeToolPort; bake-off optional; no missing named script |
| F4 Spec → unit | FAIL | need filler/gold/tool units; enum gap if chosen |
| F5 As-built drift | PASS | Planned row accurate; Done after wave |
| F6 Docs drift | FAIL | Phase W3 plan stub; README W3 row pending |
| F7 Overlap risk | PASS | keep asserts in unit; bake-off aggregate |
| F8 CI vs live | PASS | gate = check+test; HF/spaCy skip preserved |
| F9 Cross-service | PASS | Cara optional; document key change |
| F10 Assumptions | FAIL | constraint / make_call / platform unlocked |
| F11 Effort drivers | PASS | schema+regex+gold+cascade units; optional constraint engine |
| F12 PM questions | PASS | 3 blocking + 3 defer |
