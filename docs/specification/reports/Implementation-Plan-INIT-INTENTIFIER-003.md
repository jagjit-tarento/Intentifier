---
goal: INIT-INTENTIFIER-003 — capability→intent hierarchy (spec only until W0+)
initiative: INIT-INTENTIFIER-003
status: Draft
date_created: 2026-07-22
updated: 2026-07-22
active_wave: W0
source_spec: docs/specification/product/INIT-INTENTIFIER-003.md
adr: docs/specification/adr/ADR-004-capability-intent-hierarchy.md
draft_corpus: docs/specification/product/drafts/intents-v2-capabilities.yaml
---

# Implementation plan — INIT-INTENTIFIER-003

**Product lock:** Two-stage **capability → intent** cosine classification; dual output in library / TSV / TUI. **Do not implement runtime until W0 Spec accepted and wave branch opened.**

**Active slice:** W0 — Spec acceptance (docs + draft corpus).

---

## Locked decisions

| Topic | Decision |
|-------|----------|
| Schema | `version: 2` nested capabilities |
| Hierarchy | **Hard** — stage-2 only within winning capability |
| Prototypes | Capability = mean of all child examples; intent = ADR-002 |
| Cutover | Single cutover; drop flat bank loader |
| ML heads | Out of scope |
| Draft corpus | Promote in **W1** to `data/intents.yaml` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Wave |
|----|--------|---------|------|
| REQ-W0-01 | INIT §Locked | ADR-004 Accepted; contracts §1/§4/§5 amended; README/AGENTS/as-built Planned | W0 |
| REQ-W0-02 | INIT §Taxonomy | Draft YAML reviewed; covers v1 intents + new settings/climate/… | W0 |
| REQ-W1-01 | Contracts §1 | `IntentBank` loads v2; validates capability/intent ids; global unique intents | W1 |
| REQ-W1-02 | INIT S1 | `data/intents.yaml` replaced by promoted draft (or equivalent) | W1 |
| REQ-W1-03 | Fixtures | `intents_mini.yaml` → v2; unit tests updated | W1 |
| REQ-W2-01 | Contracts §4 | Precompute writes capability + intent centroids + map; meta bump | W2 |
| REQ-W3-01 | ADR-004 | `classify` two-stage; `Prediction` has capability + intent | W3 |
| REQ-W3-02 | INIT S6 | Gold/fixture path for drive-settings → `vehicle_settings` | W3 |
| REQ-W4-01 | Contracts §5 | TSV columns for capability; pipeline/batch wire-through | W4 |
| REQ-W4-02 | INIT S4 | TUI shows capability + intent on type/select/random (+ batch row detail as practical) | W4 |
| REQ-W5-01 | INIT S7 | verify_all / as-built Done / ground-spec | W5 |

---

## 2. Implementation phases

### Phase W0 — Spec (this PR / docs commit)

| Task | Deliverable |
|------|-------------|
| TASK-W0-01 | `INIT-INTENTIFIER-003.md` Draft→Ready for acceptance |
| TASK-W0-02 | `ADR-004` Proposed→Accepted on Spec PR |
| TASK-W0-03 | Amend `03-data-contracts.md` for v2 / artifacts / TSV |
| TASK-W0-04 | Draft corpus under `product/drafts/` |
| TASK-W0-05 | Index README, ADR README, AGENTS active INIT, as-built Planned row |

**Verify:** `make check && make test` (no behavior change).

### Phase W1 — Bank loader + promote corpus

| Task | Deliverable |
|------|-------------|
| TASK-W1-01 | Rewrite `data/intents.py` for v2 |
| TASK-W1-02 | Promote draft → `data/intents.yaml` |
| TASK-W1-03 | Update mini fixtures + unit tests |
| TASK-W1-04 | Temporary: precompute/classify may fail until W2/W3 — document; or keep reading flattened view only for W1 compile |

**Prefer:** W1 lands loader + YAML; W2 immediately follows so main never sits broken. If merging W1 alone, gate classify behind clear error “re-precompute / upgrade classify”.

### Phase W2 — Precompute dual centroids

| Task | Deliverable |
|------|-------------|
| TASK-W2-01 | Extend `precompute_intent_embeddings.py` / artifacts module |
| TASK-W2-02 | `meta.json` fields: `schema_version`, `capability_count`, `capability_ids`, … |
| TASK-W2-03 | Verify script asserts shapes + map consistency |

### Phase W3 — Hierarchical classify

| Task | Deliverable |
|------|-------------|
| TASK-W3-01 | `Prediction` fields: `capability_id`, `capability_distance`, `intent_id`, `distance`, `top_k`, `top_k_capabilities` |
| TASK-W3-02 | `classify()` stage-1 then stage-2 |
| TASK-W3-03 | Unit: FakeEmbedder forces capability then intent |
| TASK-W3-04 | Fixture/verify: settings-like probe → `vehicle_settings` / `open_drive_settings` |

### Phase W4 — TSV + TUI

| Task | Deliverable |
|------|-------------|
| TASK-W4-01 | `logging_tsv.RUN_COLUMNS` + `append_run` |
| TASK-W4-02 | `pipeline` / `batch` pass capability |
| TASK-W4-03 | Type / Select / Random result widgets show both |
| TASK-W4-04 | Batch: include capability in run rows; summary may stay intent-keyed |

### Phase W5 — Close

| Task | Deliverable |
|------|-------------|
| TASK-W5-01 | Scrub docs / feature map / as-built Done |
| TASK-W5-02 | Optional: document margin-based clarify as follow-up |
| TASK-W5-03 | `/ground-spec`; INIT status **Done** |

---

## 3. File map (expected)

| Path | W1 | W2 | W3 | W4 | W5 |
|------|----|----|----|----|-----|
| `data/intents.yaml` | replace | | | | |
| `src/intentifier/data/intents.py` | edit | | | | |
| `scripts/precompute_intent_embeddings.py` | | edit | | | |
| `src/intentifier/artifacts.py` | | edit | | | |
| `src/intentifier/classify.py` | | | edit | | |
| `src/intentifier/logging_tsv.py` | | | | edit | |
| `src/intentifier/pipeline.py` / `batch.py` | | | | edit | |
| `src/intentifier/tui/screens/*.py` | | | | edit | |
| `tests/**` | edit | edit | edit | edit | scrub |
| `docs/specification/**` | | | | | Done |

---

## 4. WorkManifest (§9)

```yaml
initiative: INIT-INTENTIFIER-003
delivery_model: waves
codebase: Intentifier
status: draft
work:
  - id: W0
    status: in_progress
    title: "[W0] Spec + ADR-004 + draft corpus"
    branch: feature/INIT-INTENTIFIER-003-w0-capability-spec
    verify: "make check && make test"
  - id: W1
    status: pending
    title: "[W1] IntentBank v2 + promote intents.yaml"
  - id: W2
    status: pending
    title: "[W2] Dual centroid precompute"
  - id: W3
    status: pending
    title: "[W3] Hierarchical classify + Prediction"
  - id: W4
    status: pending
    title: "[W4] TSV + TUI capability display"
  - id: W5
    status: pending
    title: "[W5] Verify scrub + ground-spec Done"
```

---

## 5. Plan check summary

| Check | Status |
|-------|--------|
| Waves cover schema → artifacts → classify → UX → close | PASS |
| Draft corpus exists before W1 promote | PASS (W0) |
| No ML classifier in scope | PASS |
| Runtime unchanged until W1+ | PASS |

**Next action after Spec acceptance:** open `feature/INIT-INTENTIFIER-003-w1-…` and implement loader + promote YAML.
