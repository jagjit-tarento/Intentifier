---
goal: INIT-INTENTIFIER-010 W2 bank hygiene remeasure
initiative: INIT-INTENTIFIER-010
date: 2026-07-30
suite: tests/fixtures/assistant_eval.tsv
---

# Bank hygiene — INIT-INTENTIFIER-010 W2

**Host:** local MiniLM via `verify_assistant_eval`  
**Suite:** `tests/fixtures/assistant_eval.tsv` (n=57 after thin-intent expansion)

## Bank edits

Closed thin list (was &lt;3 examples) now ≥3 each in `data/intents.yaml`:
`traffic`, `on_route_places`, `location_reminder`, `past_weather`, `uv_index`, `weather_alerts`, `save_language`, `delete_user_data`, `vehicle_command`, `trivia`, `user_manual`.

Artifacts re-precomputed (schema 2; 17 capabilities / 63 intents).

## Floors (locked W2 plan)

| Metric | Floor | Measured |
|--------|------:|---------:|
| Intent top-1 | ≥90% | **100.0%** |
| Capability top-1 | ≥92% | **100.0%** |

**Decision:** S3 Met. No floor raise this wave.
