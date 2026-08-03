"""INIT-010 W6 hybrid promote-default decision (quality + locked budgets)."""

from __future__ import annotations

from typing import Any

# Locked Implementation-Plan-INIT-INTENTIFIER-010 W6.
P95_BUDGET_MS = 100.0
RSS_BUDGET_MIB = 512.0

DECISION_PROMOTE = "promote"
DECISION_REMAIN = "remain"
DECISION_SKIPPED = "skipped"


def decide_extract_default(
    *,
    hybrid_available: bool,
    regex_asr_overall: dict[str, Any] | None,
    hybrid_asr_overall: dict[str, Any] | None,
    hybrid_clean_strong_rule: dict[str, Any] | None,
    peak_rss_mib: float | None = None,
) -> tuple[str, str]:
    """Return (decision, reason) for default EXTRACT_ENGINE.

    ``decision`` is one of promote / remain / skipped.
    Slice dicts use bake-off keys: completeness_rate, false_complete_rate, exact_rate,
    extract_ms_p95.
    """
    if not hybrid_available:
        return (
            DECISION_SKIPPED,
            "spaCy unavailable or VERIFY_SPACY=0 — hybrid promote measurement skipped; "
            "default remains regex",
        )
    if regex_asr_overall is None or hybrid_asr_overall is None or hybrid_clean_strong_rule is None:
        return DECISION_SKIPPED, "incomplete bake-off summaries for promote gate"

    r_comp = float(regex_asr_overall["completeness_rate"])
    h_comp = float(hybrid_asr_overall["completeness_rate"])
    r_fc = float(regex_asr_overall["false_complete_rate"])
    h_fc = float(hybrid_asr_overall["false_complete_rate"])
    strong_exact = float(hybrid_clean_strong_rule["exact_rate"])

    if h_comp < r_comp or h_fc > r_fc:
        return (
            DECISION_REMAIN,
            (
                f"quality gate failed: ASR completeness hybrid={h_comp:.1%} vs regex={r_comp:.1%}; "
                f"false-complete hybrid={h_fc:.1%} vs regex={r_fc:.1%}; "
                "latency/RSS unused for decision"
            ),
        )
    if strong_exact < 1.0:
        return (
            DECISION_REMAIN,
            (
                f"quality gate failed: clean strong-rule exact hybrid={strong_exact:.1%} "
                f"(need 100%); latency/RSS unused for decision"
            ),
        )

    p95 = float(hybrid_asr_overall["extract_ms_p95"])
    if p95 > P95_BUDGET_MS:
        return (
            DECISION_REMAIN,
            f"quality ok but p95 extract_ms={p95:.2f} > budget {P95_BUDGET_MS:.1f} ms",
        )
    if peak_rss_mib is not None and peak_rss_mib > RSS_BUDGET_MIB:
        return (
            DECISION_REMAIN,
            f"quality+p95 ok but peak RSS={peak_rss_mib:.1f} MiB > budget {RSS_BUDGET_MIB:.0f} MiB",
        )

    rss_note = (
        f"; peak RSS={peak_rss_mib:.1f} MiB within budget"
        if peak_rss_mib is not None
        else "; RSS not measured (unused for promote)"
    )
    return (
        DECISION_PROMOTE,
        (
            f"ASR completeness hybrid={h_comp:.1%} ≥ regex={r_comp:.1%}; "
            f"false-complete hybrid={h_fc:.1%} ≤ regex={r_fc:.1%}; "
            f"clean strong-rule exact 100%; ASR hybrid p95={p95:.2f} ms ≤ {P95_BUDGET_MS:.1f} ms"
            f"{rss_note}"
        ),
    )
