---
goal: INIT-INTENTIFIER-010 — W6 full-bank acceptance + Pi hybrid bake-off
initiative: INIT-INTENTIFIER-010
status: Done
date_created: 2026-07-30
updated: 2026-07-31
active_wave: none
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-010.md
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch:** `feature/extract-reliability-010`  
**Active slice:** none — INIT **Done**. W6 Met (remain `regex`).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-009 @ `5a9bd59` |
| W1 | **Done** | ASR gold + false-complete + TUI `(zero-arg)`; S2 Met @ `bb5f96d` |
| W2 | **Done** | Thin-list hygiene + assistant_eval 100%/100%; S3 Met @ `0ecf746` |
| W3 | **Done** | Structured music / make_call; S4 Met @ `783cfdf` |
| W4 | **Done** | Validators + `hybrid`; S5 Met @ `0216856` |
| W5 | **Done** | Type ask-merge; S6 Met @ `f386d06` (tip `8ac7297`) |
| W6 | **Done** | Pi bake-off remain (RSS); acceptance; S7 Met — tip recorded after deliver commit |

---

## W6 locked decisions (feasibility SF1–SF5 / blocking Q1–Q3 — applied)

PM blocking questions unanswered at plan time; **recommended defaults locked** (override only via Spec/plan amend):

| Topic | Lock |
|-------|------|
| Branch | `feature/extract-reliability-010` |
| Host | **Pi required** for promote/remain decision (`rpi-2712` / aarch64). Mac timings informative only |
| Acceptance report (**A**) | Write `docs/specification/reports/Full-Bank-Acceptance-INIT-INTENTIFIER-010-W6.md`: (1) MiniLM `assistant_eval` remeasure with **per-capability** classify table + overall floors; (2) extract rollup from W6 bake-off (overall / place_clock / strong_rule on clean+ASR). **No new CI floor raise** — keep intent ≥90% / capability ≥92% |
| Bake-off engines | **`regex` + `hybrid`** required for S7 decision when spaCy available. Legacy `spacy` optional. Keep W1 report intact; write **W6** report path |
| Promote measurement | Hybrid leg **must** use warm spaCy `nlp` (no soft-fallback-to-regex counting as hybrid). If spaCy missing / `VERIFY_SPACY=0`: bake-off may PASS regex-only for CI; decision = **promote measurement SKIPPED** (not a promote) |
| Quality promote gate | On **ASR overall**: hybrid completeness ≥ regex **and** hybrid false-complete ≤ regex. On **clean strong-rule**: hybrid exact **100%** (regex remains 100%). Else **remain** `regex` |
| Latency / RSS budgets | Always **report** `extract_ms` p50/p95 for regex+hybrid on Pi. RSS = **optional appendix** (`resource.getrusage` max RSS if cheap). **If quality gate fails → remain; latency/RSS unused for decision** (INIT-009 pattern). **If quality passes → promote only if** hybrid ASR overall `extract_ms` p95 ≤ **100.0 ms** (warm nlp once; locked here). RSS not required to promote if unmeasured; if measured, peak ≤ **512 MiB** or document exceed + remain |
| Default flip | Only after documented **promote** on Pi. Else leave `DEFAULT_EXTRACT_ENGINE = "regex"`; keep `hybrid` opt-in |
| Procedure | **Always measure** hybrid on Pi when spaCy present, then remain-or-promote from evidence (no pre-commit short-circuit) |
| CI Done | `make check && make test` green **without** spaCy. Absolute latency SLOs must not fail CI |
| Docs close | Spec S7 Met + INIT **Done**; as-built; AGENTS; service-profile; contracts if default flips; tests/README; plan tip |
| Out of W6 | Select ask-merge; unused_spans populate; Cara HTTP; new extract per-cap CI floors; floor raise above 90%/92% |

### Promote decision algorithm (normative)

```text
[pre] On Pi: warm en_core_web_sm once. If unavailable → write W6 bake-off with regex only;
      Decision: promote measurement SKIPPED; default remains regex; still complete acceptance + Done.

[bake] Run extract bake-off: engines regex, hybrid (+ optional spacy).
       Suites: clean args_gold.tsv + ASR args_gold_asr.tsv.
       Write Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md (do not overwrite W1).

[quality]
  asr_ok = hybrid.asr.overall.completeness >= regex.asr.overall.completeness
           AND hybrid.asr.overall.false_complete <= regex.asr.overall.false_complete
  strong_ok = hybrid.clean.strong_rule.exact == 100%
  if not (asr_ok and strong_ok):
      Decision: REMAIN regex (cite Δ pp / FC). Latency/RSS unused for decision.
  else if hybrid.asr.overall.extract_ms_p95 > 100.0:
      Decision: REMAIN regex (quality ok, p95 over budget).
  else if RSS measured and peak_rss_mib > 512:
      Decision: REMAIN regex (RSS over budget).
  else:
      Decision: PROMOTE default EXTRACT_ENGINE=hybrid
      → flip config default + .env.example + README + contracts §3 + test_config

[accept] Remeasure assistant_eval (VERIFY_HF=1 on Pi when artifacts present):
         overall floors ≥90%/≥92%; write per-capability classify table + extract rollup
         into Full-Bank-Acceptance-INIT-INTENTIFIER-010-W6.md

[close] Spec S7 Met; INIT Done; as-built; AGENTS; service-profile; make check && make test
```

---

## W5 locked decisions (historical — applied; S6 Met)

| Topic | Lock |
|-------|------|
| Surface | Type required; Select deferred |
| Max follow-ups | 1; merge **C**; sticky intent; stop with clarify |
| Tip | `@f386d06` / tip record `8ac7297` |

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W5 | S1–S6 | Prior waves | Done through tip `8ac7297` |
| REQ-W6-01 | S7 | Hybrid vs regex bake-off on Pi; W6 report; warm-nlp hybrid (no fake hybrid) | SF4; V1–V2 |
| REQ-W6-02 | S7 | Promote/remain decision from quality (+ p95/RSS locks); document in bake-off | SF2; V4 |
| REQ-W6-03 | S7 | Full-bank acceptance report (**A**): per-capability classify + extract rollup | SF3 |
| REQ-W6-04 | S7 | Conditional default flip only on promote; else remain regex | Spec L108; V4 |
| REQ-W6-05 | Testing | CI without spaCy still green; live bake-off/acceptance on Pi | V2–V3 |
| REQ-W6-06 | Traceability | Spec S7 Met; INIT Done; as-built; AGENTS; service-profile; README; plan tip | SF5 |

---

## 2. Implementation phases

### Phase W0–W5 — **Done**

| Wave | Tip |
|------|-----|
| W0–W4 | `@5a9bd59` / `@bb5f96d` / `@0ecf746` / `@783cfdf` / `@0216856` |
| W5 | `@f386d06` (tip `8ac7297`) |

### Phase W6 — Full-bank acceptance + Pi bake-off — **Done**

**GOAL-W6:** Met S7 — Pi hybrid vs regex bake-off + remain-or-promote documented; full-bank acceptance report (A); INIT Done; `make check` + `make test` green.

**Decision:** **REMAIN** `regex` — quality+p95 ok; peak RSS > 512 MiB.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W6-01 | Extend `verify_extract_bakeoff`: run **hybrid** when spaCy available; pass warm `nlp` into hybrid (and spacy); write report to **W6** path; leave W1 report untouched; optional RSS appendix | Live on Pi with spaCy: report includes regex+hybrid tables; without spaCy / `VERIFY_SPACY=0`: regex PASS, hybrid skipped, no promote claim | `feature/extract-reliability-010` |
| TASK-W6-02 | Decision section in W6 bake-off: apply quality + p95 (+ RSS if measured) algorithm; **REMAIN** or **PROMOTE** or **SKIPPED** | Report Decision matches locks; W1 file unchanged | same |
| TASK-W6-03 | Per-capability classify helper (library) + unit; acceptance report writer (verify module or bake-off sibling) producing Full-Bank-Acceptance W6 md | Unit covers per-cap table math; report file exists with overall floors + per-cap table + extract rollup | same |
| TASK-W6-04 | Remeasure `assistant_eval` on Pi (`VERIFY_HF=1` when artifacts/.env ready); fold metrics into acceptance report; floors still ≥90%/≥92% | Acceptance report shows measured overall + per-cap; floors Met or FAIL documented | same |
| TASK-W6-05 | If Decision=PROMOTE: flip `DEFAULT_EXTRACT_ENGINE` to `hybrid` + docs/tests; if REMAIN/SKIPPED: leave regex, document remain | `test_config` matches decision; README/contracts aligned | same |
| TASK-W6-06 | Ground-spec: INIT S7 Met + **Done**; as-built; AGENTS; service-profile; tests/README; plan tip SHA | Trackers say Done; no “W6 Planned” left on active row | same |
| TASK-W6-07 | Gate: `make check && make test` | Exit 0 without spaCy | same |

**S7 Done checklist**

- [x] W6 extract bake-off report on Pi (`regex`+`hybrid` when spaCy present)
- [x] Decision REMAIN / PROMOTE / SKIPPED per locks (W1 report preserved)
- [x] Full-bank acceptance report (A) with per-capability classify + extract rollup
- [x] Overall assistant_eval floors still ≥90% / ≥92%
- [x] Default engine matches Decision (flip only on PROMOTE)
- [x] Spec S7 Met; INIT **Done**; as-built; AGENTS; service-profile; tests/README
- [x] `make check && make test` green (no spaCy required)

#### Files (W6)

| ID | Path | Action |
|----|------|--------|
| FILE-W6-01 | `tests/verify/verify_extract_bakeoff.py` | edit — hybrid leg, warm nlp, W6 report path, decision, optional RSS |
| FILE-W6-02 | `docs/specification/reports/Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md` | **create** — Pi results + Decision (do not overwrite W1) |
| FILE-W6-03 | `src/intentifier/eval/assistant_suite.py` | edit — `score_by_capability` (or equivalent) helper |
| FILE-W6-04 | `tests/unit/test_assistant_eval_metrics.py` (or suite unit) | edit — per-capability table unit |
| FILE-W6-05 | `tests/verify/verify_full_bank_acceptance.py` (or extend assistant_eval) | **create/edit** — write acceptance report; register in `verify_all` if new |
| FILE-W6-06 | `docs/specification/reports/Full-Bank-Acceptance-INIT-INTENTIFIER-010-W6.md` | **create** — acceptance (A) |
| FILE-W6-07 | `src/intentifier/config.py` + `.env.example` + `README.md` + `03-data-contracts.md` | edit **only if PROMOTE** — default `hybrid` |
| FILE-W6-08 | `tests/unit/test_config.py` | edit **only if PROMOTE** — default assert |
| FILE-W6-09 | `docs/specification/product/INIT-INTENTIFIER-010.md` | edit — S7 Met; Status **Done**; revision |
| FILE-W6-10 | `docs/specification/as-built/implementation-status.md` | edit — INIT-010 Done; W6 row |
| FILE-W6-11 | `AGENTS.md` | edit — Active INIT Done / next |
| FILE-W6-12 | `docs/specification/product/00-service-profile.md` | edit — INIT-010 Done |
| FILE-W6-13 | `tests/README.md` | edit — W6 feature map |
| FILE-W6-14 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-010.md` | edit — tip after deliver |
| FILE-W6-15 | `tests/verify/verify_all.py` | edit — register new verify if FILE-W6-05 is new module |

#### Tests (W6)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W6-U1 | unit | `poetry run pytest tests/unit/test_assistant_eval_metrics.py tests/unit/test_assistant_eval_suite.py -q` | per-cap helper |
| TEST-W6-U2 | unit | `poetry run pytest tests/unit/test_config.py -q` | default matches Decision |
| TEST-W6-U3 | unit | `make test` | full regress without spaCy |
| TEST-W6-V1 | live (Pi) | `poetry run python -m tests.verify.verify_extract_bakeoff` | W6 report; hybrid when spaCy |
| TEST-W6-V2 | live (Pi) | `VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval` | floors; feed acceptance |
| TEST-W6-V3 | live | `VERIFY_SPACY=0 poetry run python -m tests.verify.verify_extract_bakeoff` | regex PASS; no fake promote |
| TEST-W6-V4 | live | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | exit 0 |
| TEST-W6-G | gate | `make check && make test` | W6 Done bar (CI) |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-W6-01 | W5 tip @ `8ac7297` | W6 start |
| DEP-W6-02 | W4 hybrid engine + W1 bake-off harness | TASK-W6-01…02 |
| DEP-W6-03 | W2 assistant_eval floors + suite loader | TASK-W6-03…04 |
| DEP-W6-04 | spaCy `en_core_web_sm` on Pi | hybrid promote measurement (else SKIPPED) |
| DEP-W6-05 | TASK-W6-02 Decision | TASK-W6-05 flip (conditional) |
| DEP-W6-06 | TASK-W6-01…05 | TASK-W6-06 ground-spec |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W6-01 | Soft-fallback makes hybrid == regex | Require warm `nlp` for hybrid rows; SKIPPED if missing |
| RISK-W6-02 | Overwrite W1 bake-off history | Separate W6 report path |
| RISK-W6-03 | Inventing budgets after seeing numbers | p95 ≤ 100 ms / RSS ≤ 512 MiB locked in this plan before measure |
| RISK-W6-04 | Acceptance scope creep to new extract CI floors | Lock shape **A**; floors stay 90%/92% |
| RISK-W6-05 | HF/artifacts missing on Pi for acceptance | `VERIFY_HF=0` SKIP for that verify; acceptance report notes SKIP + last Met (W2) or re-run when ready — **prefer** live remeasure for S7 |
| RISK-W6-06 | Promote without updating all docs | TASK-W6-05 FILE list; test_config guards default |

---

## 5. Out of scope (W6)

- Select ask-merge UI
- Populating `unused_spans`
- Live Cara HTTP / requiring live LLM for Done
- CI fail-on-latency / absolute SLOs in `make test`
- New per-capability **extract** CI floors (report-only rollup only)
- Raising assistant_eval floors above 90%/92%
- Larger spaCy models; spaCy-first as default without gate
- Re-classify on ask-merge follow-up

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave/section ≥1 REQ | PASS — REQ-W6-01…06 |
| P2 Every REQ ≥1 TASK | PASS — TASK-W6-01…07 map to REQs |
| P3 Every TASK has FILE paths | PASS — FILE-W6-01…15 |
| P4 Every TASK has done when | PASS |
| P5 Test TASKs name commands | PASS — TEST-W6-* |
| P6 No scope beyond Spec | PASS — S7 only; Select/unused_spans OOS |
| P7 Feasibility blockers | PASS — locked A / budgets / always-measure |
| P8 Wave order / deps | PASS — DEP-W6-* |
| P9 As-built / README in PR | PASS — TASK-W6-06 |
| P10 Self-contained | PASS — decision algorithm + locks + commands |

**Next:** none — INIT-010 closed. Record W6 tip SHA after deliver commit.
