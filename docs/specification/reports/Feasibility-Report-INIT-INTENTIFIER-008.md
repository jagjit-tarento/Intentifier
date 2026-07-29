# Feasibility report — INIT-INTENTIFIER-008 (W5)

| Field | Value |
|-------|-------|
| Initiative | INIT-INTENTIFIER-008 |
| Spec | [docs/specification/product/INIT-INTENTIFIER-008.md](../product/INIT-INTENTIFIER-008.md) (wave **W5**) |
| Repo | Intentifier |
| Date | 2026-07-29 |
| Branch | `feature/INIT-INTENTIFIER-008-w4-route-boost-abstain` @ `652f98e` |
| Review scope | **W5 only** — env-gated real `LlmPort` (`openai_compat`); slot repair; knowledge/trivia phrase; Fake remains CI default; S7. Forward W6 flagged only — **not** implement |
| Canon | INIT W5 L156; locked LLM L65–67; pipeline L113; S7 L185; unit/verify L168; ADR-007 §6; contracts §8a `LLM_PORT` / §8c |
| Prior | W0–W4 Done; FakeLlmPort live (INIT-007); boost/abstain live; Implementation-Plan **W5 stub** |

## Summary

**W5 is buildable** on the existing `intentifier.llm` Protocol + factory + Fake, and the OpenAI-compat HTTP pattern already used by embedders. **1 Critical:** `classify_and_route` always `ToolPort.invoke` after `repair.ready` — Spec requires `live_data` / `trivia` to phrase via LlmPort (**or abstain**) and **never** silent wrong Cara tools; Fake today still “invokes” FakeToolPort on that path. Main other gaps: `ALLOWED_LLM_PORTS={"fake"}` rejects Spec’s `openai_compat`; no live adapter module; no `verify_llm_*`; S7 proof shape unlocked; Implementation-Plan stub. Cut an Implementation-Plan after locking knowledge routing + repair policy + live-verify env.

**Findings:** 13 total (1 Critical, 4 Should fix, 2 Verify, 6 Gap)

**Merge recommendation:** Spec Accepted already. Resolve **Blocking** PM questions before coding; no Spec re-accept required if answers stay within L65–67 / ADR-007 §6.

## Baseline snapshot (F1)

| Area | Current state | Evidence |
|------|---------------|----------|
| Unit tests | **273** collected | `pytest --collect-only` @ `652f98e` |
| LlmPort Protocol | Live: `repair_or_decide` → `RepairDecision`; `phrase(cara, args, tool_result)` | `src/intentifier/llm/base.py` |
| FakeLlmPort | Incomplete → ask; complete → ready **same args** (no fill); phrase → template | `llm/fake.py` L20–37 |
| Factory | `LLM_PORT=fake` only; else `ValueError` | `llm/factory.py` L10–13 |
| Settings | `ALLOWED_LLM_PORTS = {"fake"}` — **rejects** `openai_compat` | `config.py` L14; `test_config.py` L108–112 |
| Pipeline llm branch | ready → **always** `tools.invoke` then `phrase` | `pipeline.py` L142–165 |
| Embedder HTTP pattern | `OpenAICompatEmbedder` (httpx) reusable for chat | `embedders/openai_compat.py` |
| Contracts §8a | `LLM_PORT` `fake` \| `openai_compat` — real adapter **Planned** INIT-008 W5 | `03-data-contracts.md` L413 |
| As-built | Real LlmPort + knowledge phrase **Planned** W5 | `implementation-status.md` L45, L133 |
| Implementation-Plan | W5 **stub** (`TASK-W5-01`) | Plan L175–181 |
| Verify live LLM | Spec skip-or-pass; **no** `verify_llm_*` script | `tests/verify/`; INIT L156, L168 |
| Knowledge schemas | `live_data` / `trivia` / `user_manual` under knowledge cara_actions | `data/arg_schemas.yaml` L401+ |

## Traceability matrix (W5)

| Spec ref / wave | Spec claim | Code / docs evidence | Unit | Verify | Status |
|-----------------|------------|----------------------|------|--------|--------|
| W5 L156 | Real LlmPort repair + knowledge phrase; Fake CI default | Fake only; no openai adapter | `test_llm_port` Fake | none | **gap** |
| Locked L65 | Fake CI Done; live `LLM_PORT=openai_compat` skip-or-pass | Config forbids `openai_compat` | rejects | — | **gap** / drift |
| Locked L67 | knowledge → phrase (or abstain); never wrong Cara tool | Pipeline always tools on ready | — | — | **critical gap** |
| Pipeline L113 | llm → repair → tool \| ask \| knowledge phrase | tool \| ask only; no knowledge branch | pipeline units | — | **gap** |
| S7 L185 | Env-gated real; Fake CI green; no wrong Cara for knowledge | Unmet; proof shape unset | TBD | skip-or-pass TBD | **gap** (assumption) |
| L168 | Fake default unit; verify skip-or-pass; live LLM ≠ Done bar | Policy clear; script missing | partial | **gap** | **aligned** (policy) / **gap** (script) |
| ADR-007 §6 | Repair residual slots; phrase knowledge/trivia | Fake no repair | — | — | **gap** |
| §8c Protocol | RepairDecision + phrase | Live Fake; may need extend for phrase-without-tool | — | — | **partial** |
| W6 Select UX | Out | — | — | — | forward |

## Findings by severity

### Critical

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| C1 | F2 / F10 | **Knowledge path missing.** Spec: `live_data` / `trivia` → phrase via LlmPort (or abstain); **never** silent wrong Cara tool. Today any `route=llm` with `ready=True` calls `ToolPort.invoke` then phrases the tool payload — including knowledge intents under Fake. W5 cannot Met S7 without a pipeline (and possibly Protocol) change. | INIT L67, L113; `pipeline.py` L155–164; FakeToolPort still “ok” invokes |

### Should fix

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| SF1 | F10 / F12 | **Lock knowledge routing design** before code: (A) capability/intent allowlist skips ToolPort and calls a knowledge phrase API; (B) extend `RepairDecision` with `invoke_tool: bool` / `direct_response`; (C) route knowledge to `abstain` when no live LLM — which? Fake CI must also avoid wrong tools. | C1; ADR-007 §6 |
| SF2 | F2 / F10 | **Allow `LLM_PORT=openai_compat`** in Settings + factory; lock model/base_url/api_key env (reuse `OPENAI_*` vs new `LLM_MODEL`). Today config **rejects** Spec’s value. | `ALLOWED_LLM_PORTS`; contracts L413; `test_bad_llm_port_rejected` |
| SF3 | F4 / F11 | **Cut detailed Implementation-Plan W5** (adapter, repair policy, knowledge branch, Fake updates, mock units, skip-or-pass verify, S7 proof, docs). | Plan stub L175–181 |
| SF4 | F10 | **Lock repair policy:** schema-constrained fill of `missing_required` only vs free-form LLM JSON; failure → still `ask`. Bound latency/timeouts for Pi. | Goals L60; Fake Q1A no invent |

### Verify

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| V1 | F3 / F8 | Done bar stays Fake: `make check && make test && VERIFY_HF=0 verify_all`. Live LLM is **skip-or-pass**, not required for Done. | INIT L65, L168, L186 |
| V2 | F7 | Overlap OK: Fake + mocked httpx in **unit**; live verify only hits real endpoint when env set. Do not re-assert cosine/route math. | INIT L171 |

### Gap

| ID | Check | Finding | Evidence |
|----|-------|---------|----------|
| G1 | F2 | No `OpenAICompatLlmPort` (or similar) module | `llm/` has fake/factory/base only |
| G2 | F3 | No `tests/verify/verify_llm_openai_compat.py` (or aggregator hook) | `tests/verify/` inventory |
| G3 | F2 | `phrase(..., tool_result)` assumes a tool ran — awkward for knowledge-only replies | `base.py` L23; Fake L35–37 |
| G4 | F4 | Units cover Fake policy only — need mocked live adapter + knowledge no-tool pipeline cases | `test_llm_port.py` |
| G5 | F5 / F6 | As-built / AGENTS / README say W5 Planned — aligned with Spec Planned | as-built L45; AGENTS |
| G6 | F9 | No Cara HTTP; knowledge must not depend on live Cara | Spec L67; ToolPort fake |

## Impact surface

| Wave / area | Likely files/modules | Test touch |
|-------------|----------------------|------------|
| Settings / factory | `config.py`, `.env.example`, `llm/factory.py` | `test_config` (flip reject→allow) |
| OpenAI LlmPort | `src/intentifier/llm/openai_compat.py` (new) | mocked httpx units |
| Protocol / types | optional `RepairDecision` / `phrase` signature extend | unit |
| Pipeline | `pipeline.py` — knowledge / `invoke_tool` branch | `test_route_pipeline` / new |
| Fake | knowledge: ready + no tool **or** phrase-only; keep ask for incomplete | `test_llm_port` |
| Verify | `tests/verify/verify_llm_*.py` + `verify_all` | skip-or-pass |
| Suite (optional) | `route_class=llm_tool` knowledge row already; args for live_data | suite load |
| Docs | Spec S7 Met; as-built; contracts §8a/§8c live real adapter; tests README | same PR |
| Out of W5 | Select UX (W6); Cara HTTP; always-on LLM classify | — |

## Risks & assumptions

| ID | Risk / assumption | Mitigation |
|----|-------------------|------------|
| R1 | Live LLM invents args outside schema → bad tools | Constrained JSON / validate against `ArgSchema`; else ask |
| R2 | Knowledge still tools under Fake → S7 fails CI | SF1: Fake + real share no-tool knowledge path |
| R3 | Live verify flaky / no key in CI | Skip when `LLM_PORT!=openai_compat` or missing key; not in Done bar |
| R4 | Latency / cost on Pi if LLM overused | Only on `route=llm` (already); keep `direct`/`abstain` LLM-free |
| R5 | Protocol break if `phrase` requires tool_result | Add `phrase_knowledge(text, prediction, args)` or allow `tool_result=None` |
| A1 | Default knowledge set: **`live_data` + `trivia`** only (`user_manual` optional same PR) | Lock in plan |
| A2 | Default repair: fill only listed `missing_required` keys; refuse unknown keys | SF4 |
| A3 | Default Fake knowledge: complete → phrase template **without** ToolPort; incomplete → ask | Matches S7 under CI |
| A4 | Default live verify: new skip-or-pass module; env `LLM_PORT=openai_compat` + `OPENAI_API_KEY` | V1 |

## Recommended spec edits

- State explicit knowledge intent allowlist and “no ToolPort” rule in W5 Done language / S7.
- Note `RepairDecision` / pipeline may gain `invoke_tool` or knowledge phrase branch (contracts §8c).
- Lock live verify module name + skip conditions.
- After W5: S7 **Met**; as-built real LlmPort **Done**; `LLM_PORT=openai_compat` **live** (optional).

## PM questions

### Blocking

1. **Knowledge path (C1 / SF1):** For `live_data` / `trivia` on `route=llm`, choose: (A) never call ToolPort — LlmPort returns user-facing phrase only; (B) ToolPort allowed only for non-knowledge; Fake must match (A); (C) knowledge → `abstain` when `LLM_PORT=fake`, phrase only when live — OK?
2. **Repair policy (SF4):** Live `repair_or_decide` may (A) fill only schema `missing_required` via constrained JSON, (B) free-form rewrite of all args, or (C) ask-only (no fill) and only add knowledge phrase — which?
3. **Env surface (SF2):** Reuse `OPENAI_BASE_URL` / `OPENAI_API_KEY` + new `LLM_MODEL`, or separate `LLM_*` keys? Default model id?
4. **S7 / verify proof:** What closes S7 — (A) unit: knowledge never tools under Fake + mocked openai repair/phrase; (B) also skip-or-pass live verify one factoid; (C) both?

### Defer

1. Include `user_manual` in knowledge no-tool set in W5 or later?
2. Extend Protocol with `phrase_knowledge` vs overload `phrase(..., tool_result=None)`?
3. Should live LLM ever run on `route=abstain` (Spec default **no**)?
4. Touch Select clipping UX in W5 or strictly W6?

## Check summary

| Check | Status | Findings |
|-------|--------|----------|
| F1 Baseline snapshot | PASS | 273 units; Fake LlmPort; config blocks openai LLM |
| F2 Spec → service map | FAIL | C1 knowledge; G1 adapter; SF2 factory (Critical + Should) |
| F3 Spec → verify map | FAIL | G2 no live LLM verify script (optional but Spec-named) |
| F4 Spec → unit map | FAIL | Need mocked adapter + knowledge pipeline units (SF3, G4) |
| F5 As-built drift | PASS | Planned W5 aligned |
| F6 Docs drift | PASS | Trackers say W5 Planned |
| F7 Overlap risk | PASS | Unit mock vs live skip-or-pass (V2) |
| F8 CI vs live boundary | PASS | Fake Done bar; live optional (V1) |
| F9 Cross-service touch | PASS / N/A | No Cara required; OpenAI HTTP optional |
| F10 Assumptions | FAIL | Knowledge design, repair policy, S7 proof, env keys unlocked |
| F11 Effort drivers | PASS | Impact surface listed |
| F12 PM questions | PASS | Blocking 1–4 cover C1/SF1–SF4 |

**Overall:** W5 **feasible** after Implementation-Plan locks knowledge no-tool path + repair/env/verify; **do not implement** until Blocking answers (or documented A1–A4) are accepted. Highest risk if coding starts without fixing C1 — Fake CI would still “tool” knowledge.
