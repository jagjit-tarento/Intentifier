---
goal: INIT-INTENTIFIER-008 W1 embedder bake-off
initiative: INIT-INTENTIFIER-008
date: 2026-07-29
host: vigil
suite: tests/fixtures/assistant_eval.tsv
---

# Embedder bake-off — INIT-INTENTIFIER-008 W1

**Host:** `vigil` (`Linux-6.18.34+rpt-rpi-2712-aarch64-with-glibc2.41`)
**Suite:** `tests/fixtures/assistant_eval.tsv` (48 rows)

## Gates (locked)

- Mean `embed_ms` ≤ **1.5×** MiniLM
- p95 `embed_ms` ≤ **150.0 ms**
- Promote only if intent top-1 ≥ MiniLM **+2.0 pp** (absolute) and latency OK

## Results

| Model | Intent top-1 | Cap top-1 | embed_ms mean | p50 | p95 | Δ pp vs MiniLM | Latency OK |
|-------|-------------:|----------:|--------------:|----:|----:|---------------:|:----------:|
| `sentence-transformers/all-MiniLM-L6-v2` | 85.4% | 89.6% | 196.9 | 204.0 | 270.5 | +0.00 | no |
| `BAAI/bge-small-en-v1.5` | 89.6% | 93.8% | 437.5 | 436.7 | 541.3 | +4.17 | no |
| `thenlper/gte-small` | 87.5% | 91.7% | 4583.9 | 4442.3 | 7088.7 | +2.08 | no |

## Decision

**Default embedder:** `sentence-transformers/all-MiniLM-L6-v2`

**Reason:** keep MiniLM — no candidate met +2 pp intent top-1 **and** latency gate; prefer bank/extract (W2+)

**Notes:**

- Host is Raspberry Pi (`rpi-2712`). MiniLM baseline itself has p95 `embed_ms` **270.5 ms** (above Spec absolute ceiling 150 ms). No candidate is under that absolute ceiling either.
- `bge-small` gained **+4.17 pp** intent top-1 but failed both latency gates (mean 2.2× MiniLM; p95 541 ms) — disqualified for promote.
- `gte-small` gained **+2.08 pp** but is far outside the latency budget on this host.
- Promote path unchanged: only a future candidate that clears **both** accuracy Δ and latency on target hardware may replace MiniLM.

`.env.example` / committed artifacts **unchanged** (default remains MiniLM).
