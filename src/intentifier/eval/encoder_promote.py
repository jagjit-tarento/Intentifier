"""INIT-012 W4 multilingual encoder promote-default decision."""

from __future__ import annotations

from typing import Any

# Locked Implementation-Plan-INIT-INTENTIFIER-012 W4.
LATENCY_MEAN_MULT = 1.5
LATENCY_P95_MULT = 1.5
RSS_BUDGET_MIB = 512.0
EN_INTENT_FLOOR = 0.90
EN_CAPABILITY_FLOOR = 0.92
IN_INTENT_FLOOR = 0.80
IN_CAPABILITY_FLOOR = 0.85
# W3 open-place MiniLM intent top-1 (hold floor vs historical).
OPEN_PLACE_INTENT_HOLD = 0.933

BASELINE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CANDIDATE_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

DECISION_PROMOTE = "promote"
DECISION_REMAIN = "remain"
DECISION_SKIPPED = "skipped"


def open_place_intent_floor(minilm_open_place_intent: float) -> float:
    """Hold bar: min(W3 93.3%, MiniLM open-place intent on same run)."""
    return min(OPEN_PLACE_INTENT_HOLD, float(minilm_open_place_intent))


def decide_encoder_default(
    *,
    candidate_available: bool,
    baseline: dict[str, Any] | None,
    candidate: dict[str, Any] | None,
    peak_rss_mib: float | None = None,
) -> tuple[str, str]:
    """Return (decision, reason) for default EMBEDDING_MODEL.

    Suite dicts use keys:
      en_intent_top1, en_capability_top1,
      in_intent_top1, in_capability_top1,
      open_place_intent_top1,
      embed_ms_mean, embed_ms_p95
    """
    if not candidate_available:
        return (
            DECISION_SKIPPED,
            "candidate unavailable or VERIFY_HF=0 — encoder promote measurement skipped; "
            "default remains MiniLM",
        )
    if baseline is None or candidate is None:
        return DECISION_SKIPPED, "incomplete bake-off summaries for encoder promote gate"

    en_i = float(candidate["en_intent_top1"])
    en_c = float(candidate["en_capability_top1"])
    if en_i < EN_INTENT_FLOOR or en_c < EN_CAPABILITY_FLOOR:
        return (
            DECISION_REMAIN,
            (
                f"EN floors failed: intent={en_i:.1%} cap={en_c:.1%} "
                f"(need ≥{EN_INTENT_FLOOR:.0%}/{EN_CAPABILITY_FLOOR:.0%}); "
                "latency/RSS unused for decision"
            ),
        )

    in_i = float(candidate["in_intent_top1"])
    in_c = float(candidate["in_capability_top1"])
    if in_i < IN_INTENT_FLOOR or in_c < IN_CAPABILITY_FLOOR:
        return (
            DECISION_REMAIN,
            (
                f"IN floors failed: intent={in_i:.1%} cap={in_c:.1%} "
                f"(need ≥{IN_INTENT_FLOOR:.0%}/{IN_CAPABILITY_FLOOR:.0%}); "
                "latency/RSS unused for decision"
            ),
        )

    base_op = float(baseline["open_place_intent_top1"])
    cand_op = float(candidate["open_place_intent_top1"])
    op_floor = open_place_intent_floor(base_op)
    if cand_op < op_floor:
        return (
            DECISION_REMAIN,
            (
                f"open-place hold failed: intent={cand_op:.1%} < floor {op_floor:.1%} "
                f"(min of W3 {OPEN_PLACE_INTENT_HOLD:.1%} and MiniLM same-run {base_op:.1%}); "
                "latency/RSS unused for decision"
            ),
        )

    base_mean = float(baseline["embed_ms_mean"] or 0.0)
    base_p95 = float(baseline["embed_ms_p95"] or 0.0)
    cand_mean = float(candidate["embed_ms_mean"] or 0.0)
    cand_p95 = float(candidate["embed_ms_p95"] or 0.0)
    mean_ok = cand_mean <= LATENCY_MEAN_MULT * base_mean if base_mean > 0 else False
    p95_ok = cand_p95 <= LATENCY_P95_MULT * base_p95 if base_p95 > 0 else False
    if not mean_ok or not p95_ok:
        return (
            DECISION_REMAIN,
            (
                f"latency gate failed: mean={cand_mean:.1f} vs MiniLM {base_mean:.1f} "
                f"(≤{LATENCY_MEAN_MULT}×); p95={cand_p95:.1f} vs MiniLM {base_p95:.1f} "
                f"(≤{LATENCY_P95_MULT}×); RSS unused for decision"
            ),
        )

    if peak_rss_mib is not None and peak_rss_mib > RSS_BUDGET_MIB:
        return (
            DECISION_REMAIN,
            (
                f"floors+latency ok but peak RSS={peak_rss_mib:.1f} MiB "
                f"> budget {RSS_BUDGET_MIB:.0f} MiB"
            ),
        )

    rss_note = (
        f"; peak RSS={peak_rss_mib:.1f} MiB within budget"
        if peak_rss_mib is not None
        else "; RSS not measured"
    )
    return (
        DECISION_PROMOTE,
        (
            f"EN {en_i:.1%}/{en_c:.1%}; IN {in_i:.1%}/{in_c:.1%}; "
            f"open-place {cand_op:.1%} ≥ {op_floor:.1%}; "
            f"latency mean={cand_mean:.1f} p95={cand_p95:.1f} within "
            f"{LATENCY_MEAN_MULT}× MiniLM"
            f"{rss_note}"
        ),
    )
