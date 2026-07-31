---
goal: INIT-INTENTIFIER-010 — full-bank extract reliability
initiative: INIT-INTENTIFIER-010
status: Accepted
date_created: 2026-07-30
updated: 2026-07-30
active_wave: W0
source_spec: docs/specification/product/INIT-INTENTIFIER-010.md
feasibility_report: _(cut per wave before code — /initiative-feasibility)_
adr: docs/specification/adr/ADR-009-extract-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-010

**Branch (suggested):** `feature/extract-reliability-010`

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** (Spec) | INIT + ADR-009 + trackers Accepted |
| W1 | **Planned** | ASR gold + false-complete + TUI display |
| W2 | **Planned** | Bank hygiene + suite floors |
| W3 | **Planned** | Structured music (+ make_call) schemas |
| W4 | **Planned** | Validators + `hybrid` engine |
| W5 | **Planned** | Ask-merge |
| W6 | **Planned** | Full-bank acceptance + Pi bake-off + close |

Before coding each wave: run feasibility / expand this plan’s Phase with REQ/TASK/FILE/TEST (playbook). Do **not** implement W1+ in the W0 Spec PR unless PM explicitly expands scope.

---

## Requirements (high-level)

| ID | Wave | Requirement |
|----|------|-------------|
| REQ-W0-01 | W0 | Spec + ADR-009 Accepted; contracts mention `hybrid` + ask-merge Planned |
| REQ-W1-01 | W1 | `args_gold_asr.tsv` (or equivalent) + false-complete in bake-off report |
| REQ-W1-02 | W1 | TUI args line: zero-arg vs miss |
| REQ-W2-01 | W2 | Paraphrase/collision hygiene for thin leaves; suite Met |
| REQ-W3-01 | W3 | `music_play` structured args + gold + FakeToolPort |
| REQ-W3-02 | W3 | At least `make_call` contact structured or equivalent stub upgrade |
| REQ-W4-01 | W4 | Validators + `EXTRACT_ENGINE=hybrid` |
| REQ-W5-01 | W5 | Ask-merge re-extract on Type |
| REQ-W6-01 | W6 | Full-bank report + promote/remain; Status Done |

## Phase W0 — Spec — **Done**

| Task | Status |
|------|--------|
| TASK-W0-01 | **Done** — `INIT-INTENTIFIER-010.md` |
| TASK-W0-02 | **Done** — `ADR-009-extract-reliability.md` |
| TASK-W0-03 | **Done** — contracts / profile / README / AGENTS / as-built / adr index |
| TASK-W0-04 | **Done** — this plan stub |

## Out of scope (initiative)

- spaCy default without W6 gate; larger spaCy models; classify math change; live Cara required for Done

## Plan check summary

| Check | Status |
|-------|--------|
| W0 Spec-only | PASS — no `src/` required for S1 |
