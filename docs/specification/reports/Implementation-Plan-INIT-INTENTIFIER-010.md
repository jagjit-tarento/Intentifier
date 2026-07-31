---
goal: INIT-INTENTIFIER-010 — W3 structured music / make_call schemas
initiative: INIT-INTENTIFIER-010
status: Accepted
date_created: 2026-07-30
updated: 2026-07-30
active_wave: W4
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-010.md
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch:** `feature/extract-reliability-010`  
**Active slice:** **W4** next (validators + `hybrid`). W3 S4 Met.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-009 @ `5a9bd59` |
| W1 | **Done** | ASR gold + false-complete + TUI `(zero-arg)`; S2 Met @ `bb5f96d` |
| W2 | **Done** | Thin-list hygiene + assistant_eval 100%/100%; S3 Met @ `0ecf746` |
| W3 | **Done** | Structured music / make_call; S4 Met — tip pending commit |
| W4 | **Planned** | Validators + `hybrid` |
| W5 | **Planned** | Ask-merge |
| W6 | **Planned** | Full-bank acceptance + Pi bake-off + close |

---

## W3 locked decisions (feasibility SF1–SF4 / blocking Q1–Q3 — applied)

PM blocking questions unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/extract-reliability-010` |
| Engine | Keep default `EXTRACT_ENGINE=regex`; **no** `hybrid` / validators / ask-merge (W4–W5) |
| Classify | Unchanged; no bank paraphrase required for W3 |
| `music_play` fields | `track` (text), `artist` (text, optional), `platform` (text, optional), `query` (text, vague fallback) |
| Constraint | **`xor: [track, query]`** — exactly one of track/query must be present for complete (existing XOR engine; no new constraint type) |
| Filler exclusivity | If structured patterns match a **track**, **do not** also set `query`. Vague “play some jazz” / genre-only → `query` only (no track) |
| `platform` typing | **`text`** + alias normalize in filler (`spotify`, `youtube music`, `youtube`, `apple music`, …). **No** enum filler this wave |
| `artist` | Optional; fill from `by <artist>` / `from <artist>` when present alongside track or query |
| `make_call` Done bar | **No schema split.** Keep single required `contact: text`. Improve = tighten dial/`call` patterns as needed + **≥2 new clean-gold rows** (digit dial + name/relationship) beyond existing Mom/Neha |
| Gold scope | **Clean** `args_gold.tsv`: add structured music rows (≥3) + keep ≥1 vague `query` row; update existing music gold if schema changes completeness. **ASR:** keep existing vague `query` / contact rows; add **≥1** structured music ASR row (defer Q3 → include minimal ASR) |
| FakeToolPort | Unit assert: `invoke("media.play", …)` records structured keys (`track` and/or `query`, optional `artist`/`platform`); `communication.call` records `contact` |
| Cascade units | Update pipeline / llm / format_args / route floors / batch probes that hard-code `query`-only music expectations so `make test` stays green |
| `assistant_eval` | **Leave** music/call `args_json` as `{}` this wave (classify-only; defer extract columns) |
| Docs | Contracts §7 W3 normative field list; Spec S4 Met; as-built Done; README feature map; plan tip |
| Out of W3 | podcast/live_data schema splits; enum filler; Cara HTTP; `hybrid`; validators; ask-merge; default engine flip |

### Normative `music_play` schema (contracts §7 lock)

```yaml
music_play:
  cara_action: media.play
  args:
    track:
      type: text
      required: false   # completeness via xor with query
    artist:
      type: text
      required: false
    platform:
      type: text
      required: false
    query:
      type: text
      required: false   # completeness via xor with track
  constraints:
    - xor:
        - track
        - query
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0-01 | S1 | Spec + ADR-009 | Done |
| REQ-W1-01…06 | S2 | ASR gold / false-complete / TUI | Done @ `bb5f96d` |
| REQ-W2-01…06 | S3 | Bank hygiene + floors | Done @ `0ecf746` |
| REQ-W3-01 | S4 | `music_play` structured schema + contracts lock | SF2, SF4 → locked |
| REQ-W3-02 | S4 | Regex-first fillers for track/artist/platform/query exclusivity | V1, A1 |
| REQ-W3-03 | S4 | Clean (+ minimal ASR) gold for structured + vague music | V2; defer Q3 → minimal ASR |
| REQ-W3-04 | S4 | `make_call` improve: patterns as needed + ≥2 new gold rows | SF3 → locked (i) |
| REQ-W3-05 | S4 | FakeToolPort unit asserts structured keys | S4 |
| REQ-W3-06 | Testing | Cascade unit updates; `make check`/`make test` green; bake-off still PASS if run | V2, A4 |
| REQ-W3-07 | Traceability | Spec S4 Met; contracts §7; as-built; README; plan tip | G1, G3 |

---

## 2. Implementation phases

### Phase W0 — Spec — **Done**

| Task | Done when |
|------|-----------|
| TASK-W0-* | Met @ `5a9bd59` |

### Phase W1 — Measurement + TUI — **Done**

| Task | Done when |
|------|-----------|
| TASK-W1-01…07 | Met @ `bb5f96d`; bake-off INIT-010-W1 |

### Phase W2 — Bank hygiene + suite remeasure — **Done**

| Task | Done when |
|------|-----------|
| TASK-W2-01…07 | Met @ `0ecf746`; [Bank-Hygiene-INIT-INTENTIFIER-010-W2.md](Bank-Hygiene-INIT-INTENTIFIER-010-W2.md) |

### Phase W3 — Structured music / make_call — **Done**

**GOAL-W3:** Met S4 — `music_play` structured + regex-first fill + gold; `make_call` improved per lock; FakeToolPort asserts keys.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W3-01…08 | Schema + fillers + gold + FakeToolPort + cascade + docs + gate | **Met** — S4; `make check` + 313 units | `feature/extract-reliability-010` |

**S4 Done checklist**

- [x] `music_play` schema matches normative YAML (xor track/query)
- [x] Fillers: structured utterance → track (+ optional artist/platform), no dual query; vague → query
- [x] Clean gold: ≥3 structured music + ≥1 vague; ≥2 new make_call rows
- [x] ASR: ≥1 structured music row
- [x] FakeToolPort (unit) asserts structured `media.play` keys
- [x] Cascade units green
- [x] Spec S4 Met + contracts §7 + as-built + README
- [x] `make check && make test` green

#### Files (W3)

| ID | Path | Action |
|----|------|--------|
| FILE-W3-01…15 | (see prior plan revision) | **Done** |

#### Tests (W3)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W3-U* / G | unit / gate | `make check && make test` | **Met** — 313 passed |

### Phase W4+ — stubs

Do **not** implement until W3 tip recorded. Cut Phase W4 plan before validators/`hybrid` coding.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W3-01 | W2 Done @ `0ecf746` | W3 start |
| DEP-W3-02 | Type platform (`fill_by_schema`, xor engine) | TASK-W3-01…02 |
| DEP-W3-03 | Existing gold + FakeToolPort | TASK-W3-03…05 |
| DEP-W3-04 | W3 Done | W4 validators + `hybrid` |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W3-01 | Dual fill track+query → XOR wipe | Exclusive filler rule (TASK-W3-02); unit cases for both structured and vague |
| RISK-W3-02 | Broad play regex steals podcast / favorite-song | Prefer track patterns before blob query; gold for play_favorite / podcast unchanged |
| RISK-W3-03 | Cascade unit churn | Grep `music_play` / `missing_required=("query"` before Done |
| RISK-W3-04 | make_call scope creep | Cap to lock: no contact/phone split; ≥2 gold rows sufficient |

---

## 5. Out of scope (W3)

- `EXTRACT_ENGINE=hybrid` / spaCy-on-miss (W4)
- Validators / unused_spans policy (W4)
- Ask-merge (W5)
- podcast / live_data structured splits
- Enum filler / `platform` as enum
- Changing MiniLM / classify / bank paraphrases
- Requiring HF or spaCy for Done
- Live Cara HTTP key enforcement

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — W0–W3 REQs |
| P2 Every REQ ≥1 TASK | PASS — REQ-W3-01…07 → TASK-W3-01…08 |
| P3 Every TASK has FILE paths | PASS — FILE-W3-01…15 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W3-* |
| P6 No scope beyond Spec | PASS — S4 only |
| P7 Feasibility blockers | PASS — locked defaults (A / i / text; SF1–SF4) |
| P8 Wave order / deps | PASS — DEP table |
| P9 As-built / README in PR | PASS — TASK-W3-07 |
| P10 Self-contained | PASS — normative schema + locks + commands |

**Next:** `/pre-implement` then implement W4 on `feature/extract-reliability-010` (validators + `hybrid`); do not start until S4 Met tip recorded.
