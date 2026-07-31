---
goal: INIT-INTENTIFIER-010 — W1 ASR gold + false-complete + TUI display
initiative: INIT-INTENTIFIER-010
status: Accepted
date_created: 2026-07-30
updated: 2026-07-30
active_wave: W2
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-010.md
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch:** `feature/extract-reliability-010`  
**Active slice:** **W2** next (bank hygiene). W1 S2 Met.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-009 @ `5a9bd59` |
| W1 | **Done** | ASR gold + false-complete + TUI `(zero-arg)`; S2 Met — tip on commit |
| W2 | **Planned** | Bank hygiene (after W1) |
| W3 | **Planned** | Structured music / make_call |
| W4 | **Planned** | Validators + `hybrid` |
| W5 | **Planned** | Ask-merge |
| W6 | **Planned** | Full-bank acceptance + Pi bake-off + close |

---

## W1 locked decisions (feasibility SF1–SF4 — applied)

PM blocking questions from [Feasibility-Report-INIT-INTENTIFIER-010.md](Feasibility-Report-INIT-INTENTIFIER-010.md) were unanswered at plan time; **recommended defaults are locked** for executable W1 (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/extract-reliability-010` (cut; V2 closed) |
| ASR gold path | `tests/fixtures/args_gold_asr.tsv` — same columns as clean gold |
| ASR gold size | **≥30** data rows |
| ASR coverage | Must include: (1) strong-rule ASR variants for `navigate_direct` / `distance` / `set_reminder` (≥5 each), (2) ≥1 place/clock non-strong intent, (3) ≥1 contact-bearing (`make_call` or equivalent), (4) ≥3 zero-arg controls, (5) ≥1 `music_play` blob row |
| ASR style | Lowercase OK; strip terminal `?.!`; allow fillers (`um`, `uh`, `hey`, `can you`); drop cue words sparingly (`to` optional). **Expected `args_json` = semantic truth**, not “what regex currently returns” |
| Authoring | Synthetic transforms of clean gold **allowed**; eng-authored |
| Bake-off | **Always** run **regex** on clean + ASR; **spaCy leg optional** (skip leg if model/`VERIFY_SPACY=0`, still PASS with regex metrics). Do **not** require spaCy for W1 Done |
| Metrics | Exact, completeness, **false-complete**, `extract_ms` (mean/p50/p95) per suite × engine-present |
| False-complete | Among rows with gold `missing_required` empty and gold `args` non-empty: pred fills all required keys but **any** required value ≠ gold → count false-complete. Rate = false-complete / that denom. **Report-only** (no CI fail on rate) |
| Report path | `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W1.md` — **do not** overwrite INIT-009 report |
| TUI API | `format_args_display(args_result, *, schema: IntentArgSchema \| None = None)` |
| TUI copy | (a) zero-arg schema → `args: (zero-arg)`; (b) empty args + non-empty missing → `args: (none)` + missing line; (c) empty args + empty missing + schema has args (all optional unfilled) → `args: (none)` + `missing_required: (none)` (unchanged semantics, documented); (d) filled → existing |
| Call sites | Type / Select / Random pass schema from loaded bank (or intent schema resolve) |
| Out of W1 | `hybrid`, validators, music structured schema, ask-merge, bank hygiene, default flip |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0-01 | S1 | Spec + ADR-009 + trackers | Done @ W0 |
| REQ-W1-01 | S2 / Goals fair gold | ASR gold fixture ≥30 rows per locks | SF4 → locked |
| REQ-W1-02 | S2 / contracts §7 | False-complete (+ exact/completeness/ms) in bake-off report | SF2 → locked |
| REQ-W1-03 | S2 | Clean `args_gold.tsv` still unit-green | — |
| REQ-W1-04 | S2 / TUI | Zero-arg vs miss display via schema-aware formatter | SF3 → locked |
| REQ-W1-05 | Testing / F8 | `VERIFY_SPACY=0` / no spaCy → regex bake-off still runs; core gate green | SF2, V1 |
| REQ-W1-06 | Traceability | As-built + tests README + plan tip for W1 Done | G1 |
| REQ-W2+ | S3–S7 | Later waves | Out of this phase |

---

## 2. Implementation phases

### Phase W0 — Spec — **Done**

**GOAL-W0:** Accept INIT-010 + ADR-009.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W0-01…04 | Spec / ADR / trackers / plan stub | Met @ `5a9bd59` | historical |

### Phase W1 — Measurement + TUI clarity — **Done**

**GOAL-W1:** Met S2 — ASR gold live; false-complete reported; clean gold green; TUI distinguishes zero-arg; spaCy optional for verify.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W1-01…07 | ASR gold, metrics, bake-off, TUI, docs, gate | **Met** — see bake-off report INIT-010-W1 | `feature/extract-reliability-010` |

**S2 Done checklist**

- [x] `args_gold_asr.tsv` ≥30 + coverage locks
- [x] Bake-off report includes false-complete for clean + ASR (regex; spaCy if present)
- [x] Clean gold units still pass
- [x] TUI shows `args: (zero-arg)` for zero-arg intents
- [x] `VERIFY_SPACY=0` bake-off PASS
- [x] As-built + tests README updated

#### Files (W1)

| ID | Path | Action |
|----|------|--------|
| FILE-W1-01 | `tests/fixtures/args_gold_asr.tsv` | create |
| FILE-W1-02 | `src/intentifier/args/gold_metrics.py` (or `eval/extract_metrics.py`) | create — `is_exact`, `is_false_complete`, aggregate helpers |
| FILE-W1-03 | `tests/verify/verify_extract_bakeoff.py` | edit — multi-suite, regex-always, optional spaCy, new report path |
| FILE-W1-04 | `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W1.md` | create (verify may write) |
| FILE-W1-05 | `src/intentifier/tui/format_args.py` | edit — `schema=` param + copy locks |
| FILE-W1-06 | `src/intentifier/tui/screens/type.py` | edit — pass schema |
| FILE-W1-07 | `src/intentifier/tui/screens/select.py` | edit — pass schema |
| FILE-W1-08 | `src/intentifier/tui/screens/random.py` | edit — pass schema |
| FILE-W1-09 | `tests/unit/test_format_args.py` | edit — zero-arg / miss / optional-empty; fix bogus `music_play` empty fixture |
| FILE-W1-10 | `tests/unit/test_gold_metrics.py` (or extend extract tests) | create — false-complete cases |
| FILE-W1-11 | `tests/unit/test_extract_args.py` | edit if needed — do not break clean gold; optional ASR load smoke |
| FILE-W1-12 | `tests/unit/test_tui_type.py` / `test_tui_select_random.py` | edit — assert `(zero-arg)` where applicable |
| FILE-W1-13 | `docs/specification/as-built/implementation-status.md` | edit — ASR gold / false-complete / TUI display notes |
| FILE-W1-14 | `tests/README.md` | edit — INIT-010 W1 feature map |
| FILE-W1-15 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-010.md` | edit — tip SHA when Done |
| FILE-W1-16 | `docs/specification/product/03-data-contracts.md` | edit — mark §7 ASR gold / false-complete / TUI **live** W1 (brief) |

#### Tests (W1)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W1-U1 | unit | `poetry run pytest tests/unit/test_gold_metrics.py tests/unit/test_format_args.py -q` | false-complete math; TUI copy |
| TEST-W1-U2 | unit | `make test` | clean gold + full suite green; no spaCy required |
| TEST-W1-V1 | live | `VERIFY_SPACY=0 poetry run python -m tests.verify.verify_extract_bakeoff` | regex metrics on clean+ASR; report written; exit 0 |
| TEST-W1-V2 | live (optional) | `poetry run python -m tests.verify.verify_extract_bakeoff` | + spaCy leg when model present |
| TEST-W1-G | gate | `make check && make test` | W1 Done bar |

**S2 Done checklist**

- [ ] `args_gold_asr.tsv` ≥30 + coverage locks
- [ ] Bake-off report includes false-complete for clean + ASR (regex; spaCy if present)
- [ ] Clean gold units still pass
- [ ] TUI shows `args: (zero-arg)` for zero-arg intents
- [ ] `VERIFY_SPACY=0` bake-off PASS
- [ ] As-built + tests README updated

### Phase W2+ — stubs

See Spec waves W2–W6. **Do not** implement in W1 PR. Cut Phase W2 plan after W1 tip.

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W1-01 | W0 Spec Accepted @ `5a9bd59` | W1 start |
| DEP-W1-02 | Existing `extract_args` + clean gold + `format_args` | W1 tasks |
| DEP-W1-03 | W1 Done | W2 bank hygiene plan/code |
| DEP-W1-04 | spaCy optional install | Optional dual-engine columns only |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W1-01 | ASR gold biased to current regex | Locks: semantic truth args; report-only false-complete |
| RISK-W1-02 | Clobber INIT-009 bake-off | Separate report path |
| RISK-W1-03 | Screens lack schema in scope | Resolve via `load_arg_schemas` / session schemas already used in pipeline |
| RISK-W1-04 | Unrelated WIP on branch (fillers/select/poetry) | Do not mix into W1 PR; revert or stash non-W1 diffs |

---

## 5. Out of scope (W1)

- `EXTRACT_ENGINE=hybrid` / changing spaCy-first order (W4)
- Structured `music_play` track/artist/platform (W3) — ASR may still use blob `query`
- Ask-merge (W5); validators (W4); bank paraphrase campaign (W2)
- Promoting default engine; Pi RSS absolute CI fail
- Requiring spaCy or live Cara for Done

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — W0–W1 REQs; W2+ stubbed via Spec |
| P2 Every REQ ≥1 TASK | PASS — REQ-W1-01…06 → TASK-W1-01…07 |
| P3 Every TASK has FILE paths | PASS — FILE-W1-01…16 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W1-* |
| P6 No scope beyond Spec | PASS — S2 only |
| P7 Feasibility blockers | PASS — locked defaults (SF1–SF4 / V1–V2) |
| P8 Wave order / deps | PASS — DEP table |
| P9 As-built / README in PR | PASS — TASK-W1-06 / FILE-W1-13…16 |
| P10 Self-contained | PASS — locks + files + commands above |

**Next:** Implement W1 on `feature/extract-reliability-010` per TASK-W1-01…07; do not start W2 until S2 checklist Met.
