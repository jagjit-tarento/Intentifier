# Route histogram / threshold lock — INIT-INTENTIFIER-008 W4

| Field | Value |
|-------|-------|
| Date | 2026-07-29 |
| Branch tip | W4 boost + abstain |
| Method | Unit synthetic `Prediction` suites + S5/S6 floor fixtures (FakeEmbedder not required for threshold confirm) |

## Spec defaults under test

| Variable | Default | Role |
|----------|---------|------|
| `ROUTE_CONFIDENCE_TAU` | 0.75 | Min score for `direct` |
| `ROUTE_INTENT_MARGIN_MIN` | 0.05 | Intent margin floor |
| `ROUTE_CAPABILITY_MARGIN_MIN` | 0.05 | Capability margin floor |
| `ROUTE_STRONG_COMPLETE_BOOST` | 0.15 | Added when complete ∧ strength ≥ 0.9 |
| `ROUTE_ABSTAIN_DISTANCE_MAX` | 0.55 | Weak margins + top-1 distance above → `abstain` |

## Observations

| Probe class | Intent margin | Top-1 distance | Strength | Route (defaults) |
|-------------|---------------|----------------|----------|------------------|
| Strong navigate/distance-like | ≥0.20 | ~0.05 | 0.9 | `direct` (score→1.0 with boost) |
| Soft-complete near τ | 0.12 | 0.10 | 0.9 | `llm` without boost; `direct` with boost |
| Weak score, soft margin, low d | 0.01 | 0.10 | 0.3 | `llm` (not abstain — d ≤ 0.55) |
| Collision-like wrong leaf | 0.01 | 0.58 | 1.0 | `abstain` |
| Incomplete | any | any | any | `llm` → FakeLlmPort `ask` |

## Decision

**Confirm Spec defaults** — no retune. Distributions in unit fixtures and suite `route_class` exemplars are compatible with τ 0.75 / floors 0.05 / boost 0.15 / abstain max 0.55.

Locked live in contracts §8a / §8d (INIT-008 W4).
