---
goal: INIT-INTENTIFIER-008 — W5 real LlmPort + knowledge phrase + S7
initiative: INIT-INTENTIFIER-008
status: W5 Done
date_created: 2026-07-29
updated: 2026-07-29
active_wave: W6
source_spec: docs/specification/product/INIT-INTENTIFIER-008.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-008.md
adr: docs/specification/adr/ADR-007-assistant-reliability.md
---

# Implementation plan — INIT-INTENTIFIER-008

**Product lock:** Spec Accepted; **W0–W5 Done**. **Next:** W6 close-out.

**Active slice:** **W6** (stub until planned). W5 delivered openai_compat LlmPort + knowledge no-tool; S7 Met.

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec / ADR-007 |
| W1 | **Done** | Suite + bake-off @ `8355c78` |
| W2 | **Done** | Bank hygiene @ `0ed8ddd` |
| W3 | **Done** | Type extract @ `dfe3aca` |
| W4 | **Done** | Boost + abstain @ `652f98e` |
| W5 | **Done** | Real LlmPort + knowledge; S7 Met |
| W6 | Stub | Select UX + close-out |

### W5 locked decisions (Spec + Feasibility C1/A1–A4 + defer defaults)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-008-w5-llm-port` from W4 tip `652f98e` |
| Knowledge set (A1) | Intents **`live_data`** and **`trivia`** only (`user_manual` **deferred** to later / W6+) |
| Knowledge path (C1 / SF1 → A) | On `route=llm`, if predicted intent ∈ knowledge set: **never** call `ToolPort`; LlmPort produces user-facing phrase. Fake **and** live share this rule |
| Non-knowledge llm path | Unchanged: `repair_or_decide` → if not ready → `ask`; if ready → ToolPort → `phrase(tool_result)` |
| Repair policy (SF4 → A2) | Live adapter may fill **only** keys in `missing_required` (schema-validated string values); unknown keys dropped; if still incomplete after repair → `ask`. No free-form rewrite of already-filled args unless correcting empty slots |
| Fake repair | Keep Q1A: incomplete → ask; complete non-knowledge → ready same args; **knowledge complete** → ready + pipeline phrases **without** tool (deterministic template, e.g. `Knowledge: {query}` or `format_knowledge_phrase`) |
| Protocol (defer → overload) | Add optional knowledge phrase via `phrase(..., tool_result: dict \| None)` **or** thin `phrase_knowledge(text, prediction, args_result) -> str` on Protocol; prefer **`phrase_knowledge`** on Protocol + Fake/OpenAI impl so tool phrase stays typed |
| Env (SF2) | Allow `LLM_PORT=fake \| openai_compat`. Reuse `OPENAI_BASE_URL` / `OPENAI_API_KEY`; add **`LLM_MODEL`** (default e.g. `gpt-4o-mini`). Require API key when `LLM_PORT=openai_compat` |
| Abstain | **No** LlmPort on `route=abstain` (Spec default) |
| S7 proof (→ C both) | (1) Units: knowledge never tools (Fake + mocked openai); repair fills only missing keys; (2) skip-or-pass live verify one factoid when env set |
| Live verify | New `tests.verify.verify_llm_openai_compat`: SKIP if `LLM_PORT!=openai_compat` or missing `OPENAI_API_KEY`; else call repair/phrase or pipeline once; exit 0. Register in `verify_all` |
| Done bar | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` — live LLM **not** required |
| Product boundaries | Touch `llm/`, `pipeline.py`, `config`, `.env.example`, verify, docs. **Do not** Select UX (W6), Cara HTTP, always-on LLM classify |
| Overlap | Mocked httpx in **unit**; live only in skip-or-pass verify |

### Pipeline target (llm branch)

```text
repair = llms.repair_or_decide(text, prediction, args_result)
if not repair.ready:
  → ask (llm_used=true; no tool)
elif prediction.intent_id in KNOWLEDGE_INTENTS:   # live_data, trivia
  → response = llms.phrase_knowledge(...); tool_result=None; route=llm; llm_used=true
else:
  → tool_result = tools.invoke(...); response = llms.phrase(..., tool_result); route=llm
```

---

## 1. Requirements (REQ)

| ID | Source (spec) | Summary | Feasibility ref |
|----|---------------|---------|-----------------|
| REQ-W0…W4 | INIT W0–W4 | Prior waves | Done |
| REQ-W5-CFG | INIT L65; §8a | Allow `LLM_PORT=openai_compat` + `LLM_MODEL` | SF2 |
| REQ-W5-ADAPTER | INIT L156; ADR-007 §6; §8c | OpenAI-compat LlmPort: repair + phrase + knowledge phrase | G1 |
| REQ-W5-KNOW | INIT L67, L113; C1 | Knowledge intents never ToolPort | C1 / SF1 / A1 / A3 |
| REQ-W5-REPAIR | Goals L60; SF4 | Schema-constrained fill of missing_required only | A2 |
| REQ-W5-FAKE | INIT L65; S7 | Fake CI: knowledge no-tool; ask incomplete | A3 |
| REQ-W5-S7 | INIT S7 L185 | Units + skip-or-pass live; Fake green | SF4 / A4 |
| REQ-W5-DOCS | INIT L156 | W5 Done; S7 Met; contracts/as-built | — |
| REQ-W6 | INIT W6 | UX + close-out | Stub |

---

## 2. Implementation phases

### Phase W0–W4 — delivered (archive)

Tips: W3 `dfe3aca`; W4 `652f98e`. FakeLlmPort Q1A; pipeline always tools on ready (W5 must fix for knowledge).

---

### Phase W5 — Real LlmPort + knowledge phrase

**GOAL-W5:** Env-gated openai LlmPort; knowledge no-tool path (Fake + live); constrained repair; S7 Met; Fake remains default Done bar.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W5-01 | Settings: `ALLOWED_LLM_PORTS` include `openai_compat`; require `OPENAI_API_KEY` when set; add `llm_model` from `LLM_MODEL` (default `gpt-4o-mini`); `.env.example` | Config units: allow openai; reject missing key; Fake still default | `…-w5-llm-port` |
| TASK-W5-02 | Extend Protocol: `phrase_knowledge(text, prediction, args_result) -> str`; Fake implements deterministic template | `test_llm_port` Fake knowledge phrase | same |
| TASK-W5-03 | Pipeline: after ready, if intent ∈ `{live_data, trivia}` → `phrase_knowledge`, no ToolPort; else existing tool+phrase | Pipeline unit: knowledge → tool_count=0; music complete → tool still | same |
| TASK-W5-04 | Fake: knowledge complete → ready (same args); incomplete → ask (unchanged) | Fake units green with TASK-W5-03 | same |
| TASK-W5-05 | Implement `OpenAICompatLlmPort` (httpx chat): repair returns JSON object of missing keys only; validate against schema; knowledge phrase = model text; tool phrase may summarize tool_result | Mocked httpx units for repair success/fail/ask + knowledge | same |
| TASK-W5-06 | `build_llm_port`: construct openai adapter from Settings | Factory unit | same |
| TASK-W5-07 | Helper: load intent schema / validate repair fills (reuse `load_arg_schemas` + constraints) | Unknown keys ignored; still-missing → ask | same |
| TASK-W5-08 | `verify_llm_openai_compat`: SKIP without key/port; else one live_data-style call exit 0; register in `verify_all` | Module importable; SKIP under `VERIFY`-style / missing key | same |
| TASK-W5-09 | Prove S7 in units: knowledge never tools; mocked repair fills; document skip-or-pass in Spec S7 | Spec S7 **Met** text | same |
| TASK-W5-10 | Spec / contracts §8a–§8c / as-built / tests README / AGENTS / profile: W5 Done; real adapter live-optional | Trackers aligned | same |
| TASK-W5-11 | Gate | `make check && make test && VERIFY_HF=0 poetry run python -m tests.verify.verify_all` green | same |

#### Files (W5)

| ID | Path | Action |
|----|------|--------|
| FILE-W5-01 | `src/intentifier/config.py` | edit — allow openai LLM; `llm_model` |
| FILE-W5-02 | `.env.example` | edit — `LLM_PORT` / `LLM_MODEL` |
| FILE-W5-03 | `src/intentifier/llm/base.py` | edit — `phrase_knowledge` |
| FILE-W5-04 | `src/intentifier/llm/fake.py` | edit — knowledge phrase; keep Q1A repair |
| FILE-W5-05 | `src/intentifier/llm/openai_compat.py` | create — chat repair + phrase |
| FILE-W5-06 | `src/intentifier/llm/factory.py` | edit |
| FILE-W5-07 | `src/intentifier/llm/__init__.py` | edit — exports |
| FILE-W5-08 | `src/intentifier/llm/knowledge.py` (optional) | create — `KNOWLEDGE_INTENTS` frozenset |
| FILE-W5-09 | `src/intentifier/pipeline.py` | edit — knowledge branch |
| FILE-W5-10 | `src/intentifier/response.py` | edit — `format_knowledge_phrase` for Fake |
| FILE-W5-11 | `tests/unit/test_config.py` | edit — flip openai LLM allow |
| FILE-W5-12 | `tests/unit/test_llm_port.py` | edit — Fake knowledge |
| FILE-W5-13 | `tests/unit/test_llm_openai_compat.py` | create — mocked httpx |
| FILE-W5-14 | `tests/unit/test_route_pipeline.py` | edit — knowledge no-tool |
| FILE-W5-15 | `tests/verify/verify_llm_openai_compat.py` | create |
| FILE-W5-16 | `tests/verify/verify_all.py` | edit — register |
| FILE-W5-17 | `docs/specification/product/INIT-INTENTIFIER-008.md` | edit — W5 Done; S7 Met |
| FILE-W5-18 | `docs/specification/product/03-data-contracts.md` | edit — §8a/§8c real adapter live-optional |
| FILE-W5-19 | `docs/specification/as-built/implementation-status.md` | edit |
| FILE-W5-20 | `tests/README.md` / `AGENTS.md` / spec README / `00-service-profile.md` | edit |
| FILE-W5-21 | `docs/specification/reports/Implementation-Plan-INIT-INTENTIFIER-008.md` | edit — W5 Done when closing |

#### Tests (W5)

| ID | Layer | Command | Proves |
|----|-------|---------|--------|
| TEST-W5-U1 | unit | `poetry run pytest tests/unit/test_config.py tests/unit/test_llm_port.py -q` | Env + Fake knowledge |
| TEST-W5-U2 | unit | `poetry run pytest tests/unit/test_llm_openai_compat.py tests/unit/test_route_pipeline.py -q` | Mocked adapter + no-tool knowledge |
| TEST-W5-U3 | unit | `make test` | Full suite; prior Fake ask/direct green |
| TEST-W5-V0 | verify | `VERIFY_HF=0 poetry run python -m tests.verify.verify_all` | Gate; llm verify **SKIP** |
| TEST-W5-V1 | verify | `LLM_PORT=openai_compat OPENAI_API_KEY=… poetry run python -m tests.verify.verify_llm_openai_compat` | Optional live PASS |

#### Design notes

1. **KNOWLEDGE_INTENTS** — single frozenset in `llm/knowledge.py` (or `pipeline`) imported by pipeline + tests.
2. **OpenAI repair prompt** — system: return JSON object with only missing arg names; user: utterance + intent + schema snippet + current args. Parse JSON; intersect keys with `missing_required`; re-run `_apply_schema_constraints` if available.
3. **Timeouts** — httpx client timeout ≤ 60s (match embedder); failures → treat as not ready / ask with safe message (no crash).
4. **TUI outcome** — knowledge llm path: `tool_result is None` → today `outcome: none` unless route is ask/abstain. Prefer `outcome: llm` when `route=llm` and no tool (small `format_route` tweak in same PR).
5. **Config test** — update `test_bad_llm_port_rejected` to reject unknown ports, not `openai_compat`.

#### S7 measurement (TASK-W5-09)

1. Unit: `classify_and_route` with Fake + `live_data` prediction + complete args → `tool_count==0`, non-empty `response_text`, `llm_used=True`.
2. Unit: mocked openai fills `query` for incomplete music? Prefer incomplete distance/music for repair; knowledge for phrase.
3. Live verify SKIP counts as PASS in aggregator when skipped (same pattern as `VERIFY_HF=0`).

---

### Phase W6 — UX + close-out (stub)

**GOAL-W6:** Select visibility; ground-spec; Status Done; S8.

| Task | Description | Done when | Branch |
|------|-------------|-----------|--------|
| TASK-W6-01 | (plan later) | — | `…-w6-close` |

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-1 | W4 Done @ `652f98e` (abstain clear) | Knowledge refuse vs llm phrase clarity |
| DEP-2 | W5 Feasibility C1/SF1–SF4 locked (this plan) | W5 coding |
| DEP-3 | TASK-W5-03 knowledge branch | S7 units |
| DEP-4 | W5 S7 Met | W6 close |
| DEP-5 | W1–W5 Met | W6 Done / S8 |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-W5-1 | LLM invents out-of-schema args | Intersect missing keys only; validate; else ask |
| RISK-W5-2 | Knowledge still tools if allowlist misspelled | Central `KNOWLEDGE_INTENTS`; unit assert both ids |
| RISK-W5-3 | Live verify flakes / no key | SKIP not FAIL; not in Done bar |
| RISK-W5-4 | Breaking Fake callers expecting tool on all ready | Explicit knowledge branch tests; non-knowledge unchanged |
| RISK-W5-5 | Pi latency if chat overused | Only `route=llm`; direct/abstain LLM-free |

---

## 5. Out of scope (W5)

- Select OptionList / clipping UX (W6)
- `user_manual` in knowledge set (defer)
- Live Cara HTTP ToolPort
- Always-on LLM classify / soft ML heads
- LLM on `route=abstain`
- Multi-turn ask-merge
- Requiring live LLM for Done / `make test`

---

## 6. Plan check summary

| Check | Status |
|-------|--------|
| P1 Every wave ≥1 REQ | **PASS** — REQ-W5-* + W6 stub |
| P2 Every REQ ≥1 TASK | **PASS** — TASK-W5-01…11; TASK-W6-01 stub |
| P3 FILE paths | **PASS** — FILE-W5-01…21 |
| P4 Done when | **PASS** |
| P5 Test commands | **PASS** — TEST-W5-U* / V* |
| P6 Scope ≤ Spec | **PASS** — W5 = LlmPort / knowledge / S7 only |
| P7 Feasibility blockers | **PASS** — C1→knowledge no-tool; SF1–SF4 locked via A1–A4 + table |
| P8 Wave order | **PASS** — DEP |
| P9 As-built/README same PR | **PASS** — TASK-W5-10 |
| P10 Self-contained W5 | **PASS** — locked decisions + pipeline sketch + design notes |

**Fresh-agent entry:** Read Spec INIT-008 W5 + ADR-007 §6 + contracts §8c + this plan § W5 locked decisions → branch from `652f98e` → TASK-W5-01…11 → do **not** implement W6 Select UX in the same PR.
