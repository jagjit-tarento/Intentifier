"""Skip-or-pass extract bake-off on clean + ASR gold (INIT-010 W6; extends W1)."""

from __future__ import annotations

import csv
import json
import os
import platform
import resource
import statistics
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.gold_metrics import is_exact, is_false_complete
from intentifier.args.schema import ArgSchemaBank, ArgSchemaError
from intentifier.args.spacy_nlp import SpacyUnavailableError, get_spacy_nlp
from intentifier.args.types import ArgsResult
from intentifier.eval.extract_promote import (
    DECISION_PROMOTE,
    DECISION_REMAIN,
    DECISION_SKIPPED,
    P95_BUDGET_MS,
    RSS_BUDGET_MIB,
    decide_extract_default,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
CLEAN_GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold.tsv"
ASR_GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold_asr.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"
INTENTS_PATH = REPO_ROOT / "data" / "intents.yaml"
REPORT_PATH = (
    REPO_ROOT / "docs" / "specification" / "reports" / "Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md"
)
RAW_JSON_PATH = REPO_ROOT / "results" / "extract_bakeoff_raw.json"
DECISION_JSON_PATH = REPO_ROOT / "results" / "extract_bakeoff_decision.json"
REPORT_PATH_NOSPACY = REPO_ROOT / "results" / "extract_bakeoff_nospacy.md"

STRONG_RULE_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})


def _env_forces_skip_spacy() -> bool:
    raw = os.environ.get("VERIFY_SPACY")
    if raw is None:
        return False
    return raw.strip() in {"0", "false", "False", "no", "NO"}


def _parse_missing(cell: str) -> frozenset[str]:
    return frozenset(p for p in (cell or "").split(";") if p)


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def _intent_slices(schemas: ArgSchemaBank) -> dict[str, frozenset[str]]:
    place_clock: set[str] = set()
    for intent_id, schema in schemas.intents.items():
        types = {arg.type for arg in schema.args.values()}
        if "place" in types or "clock_or_datetime" in types:
            place_clock.add(intent_id)
    return {
        "overall": frozenset(schemas.intents),
        "place_clock": frozenset(place_clock),
        "strong_rule": STRONG_RULE_IDS,
    }


def _slice_metrics(
    rows: list[dict[str, Any]],
    intent_ids: frozenset[str],
) -> dict[str, Any]:
    subset = [r for r in rows if r["intent_id"] in intent_ids]
    n = len(subset)
    if n == 0:
        return {
            "n": 0,
            "exact_rate": 0.0,
            "completeness_rate": 0.0,
            "completeness_n": 0,
            "false_complete_rate": 0.0,
            "false_complete_n": 0,
            "extract_ms_mean": 0.0,
            "extract_ms_p50": 0.0,
            "extract_ms_p95": 0.0,
        }

    exact_hits = sum(1 for r in subset if r["exact"])
    complete_denom = [r for r in subset if r["gold_args"] and not r["gold_missing"]]
    complete_hits = sum(1 for r in complete_denom if r["exact"])
    fc_denom = complete_denom
    fc_hits = sum(1 for r in fc_denom if r["false_complete"])
    times = sorted(float(r["extract_ms"]) for r in subset)
    return {
        "n": n,
        "exact_rate": exact_hits / n,
        "completeness_rate": (complete_hits / len(complete_denom)) if complete_denom else 0.0,
        "completeness_n": len(complete_denom),
        "false_complete_rate": (fc_hits / len(fc_denom)) if fc_denom else 0.0,
        "false_complete_n": len(fc_denom),
        "extract_ms_mean": statistics.fmean(times),
        "extract_ms_p50": _percentile(times, 50),
        "extract_ms_p95": _percentile(times, 95),
    }


def _run_engine(
    *,
    engine: str,
    gold_rows: list[dict[str, str]],
    schemas: ArgSchemaBank,
    nlp: Any | None,
) -> list[dict[str, Any]]:
    """Run extract for one engine. Pass warm nlp for hybrid/spacy (no soft-fallback)."""
    out: list[dict[str, Any]] = []
    use_nlp = nlp if engine in {"hybrid", "spacy"} else None
    for row in gold_rows:
        utterance = row["utterance"]
        intent_id = row["intent_id"]
        gold_args = json.loads(row["args_json"] or "{}")
        gold_missing = _parse_missing(row.get("missing_required") or "")

        t0 = time.perf_counter()
        result: ArgsResult = extract_args(
            utterance,
            intent_id,
            schemas,
            extract_engine=engine,
            nlp=use_nlp,
        )
        extract_ms = (time.perf_counter() - t0) * 1000.0

        out.append(
            {
                "utterance": utterance,
                "intent_id": intent_id,
                "gold_args": gold_args,
                "gold_missing": sorted(gold_missing),
                "exact": is_exact(result, gold_args, gold_missing),
                "false_complete": is_false_complete(result, gold_args, gold_missing),
                "extract_ms": extract_ms,
                "pred_args": result.args,
                "pred_missing": list(result.missing_required),
            }
        )
    return out


def _summarize(
    engine: str,
    row_results: list[dict[str, Any]],
    slices: dict[str, frozenset[str]],
) -> dict[str, Any]:
    return {
        "engine": engine,
        "slices": {name: _slice_metrics(row_results, ids) for name, ids in slices.items()},
    }


def _fmt_pct(rate: float) -> str:
    return f"{rate:.1%}"


def _fmt_ms(val: float) -> str:
    return f"{val:.2f}"


def _load_gold(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    if not rows:
        raise ValueError(f"{path} has no data rows")
    return rows


def _peak_rss_mib() -> float:
    # Linux ru_maxrss is kilobytes.
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def _slice_of(
    suite_summaries: dict[str, list[dict[str, Any]]],
    suite: str,
    engine: str,
    slice_name: str,
) -> dict[str, Any] | None:
    for summary in suite_summaries.get(suite, []):
        if summary["engine"] == engine:
            return summary["slices"][slice_name]
    return None


def _write_report(
    *,
    suite_summaries: dict[str, list[dict[str, Any]]],
    host: str,
    engines_run: list[str],
    decision: str,
    decision_reason: str,
    peak_rss_mib: float | None,
    report_path: Path,
) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    default_engine = "hybrid" if decision == DECISION_PROMOTE else "regex"
    lines = [
        "---",
        "goal: INIT-INTENTIFIER-010 W6 extract bake-off",
        "initiative: INIT-INTENTIFIER-010",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suites: tests/fixtures/args_gold.tsv; tests/fixtures/args_gold_asr.tsv",
        f"engines: {', '.join(engines_run)}",
        f"decision: {decision}",
        "---",
        "",
        "# Extract bake-off — INIT-INTENTIFIER-010 W6",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        "**Suites:** clean `args_gold.tsv` + ASR `args_gold_asr.tsv`",
        f"**Engines run:** {', '.join(engines_run)}",
        "",
        "## Locks (W6)",
        "",
        "- Exact = `args` + `missing_required` match gold",
        "- Completeness = exact on gold rows expecting no missing",
        "- False-complete = wrong value on gold-complete nonempty args",
        "- Timing = harness `extract_ms` (spaCy warm once when present)",
        "- Promote engines: `regex` + `hybrid` when spaCy available; legacy `spacy` optional",
        "- Hybrid leg requires warm `nlp` (soft-fallback must not count as hybrid)",
        f"- p95 budget (promote only after quality): ≤ {P95_BUDGET_MS:.1f} ms ASR overall hybrid",
        f"- RSS budget if measured: ≤ {RSS_BUDGET_MIB:.0f} MiB; else unused",
        "- W1 report left untouched",
        "",
        "## Results",
        "",
    ]

    for suite_name, summaries in suite_summaries.items():
        by_engine = {s["engine"]: s for s in summaries}
        lines.extend([f"### Suite: `{suite_name}`", ""])
        for slice_name, label in (
            ("overall", "Overall"),
            ("place_clock", "Place / clock-bearing"),
            ("strong_rule", "Strong-rule"),
        ):
            lines.extend(
                [
                    f"#### {label}",
                    "",
                    (
                        "| Engine | n | Exact | Completeness "
                        "| False-complete | extract_ms mean | p50 | p95 |"
                    ),
                    "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
                ]
            )
            for engine in engines_run:
                m = by_engine[engine]["slices"][slice_name]
                lines.append(
                    f"| {engine} | {m['n']} | {_fmt_pct(m['exact_rate'])} | "
                    f"{_fmt_pct(m['completeness_rate'])} (n={m['completeness_n']}) | "
                    f"{_fmt_pct(m['false_complete_rate'])} (n={m['false_complete_n']}) | "
                    f"{_fmt_ms(m['extract_ms_mean'])} | {_fmt_ms(m['extract_ms_p50'])} | "
                    f"{_fmt_ms(m['extract_ms_p95'])} |"
                )
            lines.append("")

    rss_line = (
        f"**Peak RSS (appendix):** {peak_rss_mib:.1f} MiB"
        if peak_rss_mib is not None
        else "**Peak RSS (appendix):** not recorded"
    )
    lines.extend(
        [
            "## Decision",
            "",
            f"**Decision:** `{decision}`",
            "",
            f"**Default extract engine:** `{default_engine}`",
            "",
            f"**Reason:** {decision_reason}",
            "",
            rss_line,
            "",
            "W1 bake-off report left untouched.",
            "",
        ]
    )
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {report_path.relative_to(REPO_ROOT)}")


def main() -> int:
    if not CLEAN_GOLD_PATH.is_file():
        print(f"FAIL: missing gold {CLEAN_GOLD_PATH}", file=sys.stderr)
        return 1
    if not ASR_GOLD_PATH.is_file():
        print(f"FAIL: missing ASR gold {ASR_GOLD_PATH}", file=sys.stderr)
        return 1

    try:
        schemas = load_arg_schemas(SCHEMAS_PATH, intents_path=INTENTS_PATH)
    except (ArgSchemaError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    try:
        clean_rows = _load_gold(CLEAN_GOLD_PATH)
        asr_rows = _load_gold(ASR_GOLD_PATH)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if len(asr_rows) < 30:
        print(f"FAIL: ASR gold needs ≥30 rows; got {len(asr_rows)}", file=sys.stderr)
        return 1

    nlp = None
    engines = ["regex"]
    hybrid_available = False
    if _env_forces_skip_spacy():
        print("NOTE: hybrid/spaCy legs skipped (VERIFY_SPACY=0)")
    else:
        try:
            nlp = get_spacy_nlp()
            # Warm once before timed legs.
            _ = nlp("warm up spaCy for extract bake-off")
            engines.append("hybrid")
            engines.append("spacy")
            hybrid_available = True
        except SpacyUnavailableError as exc:
            print(f"NOTE: hybrid/spaCy legs skipped ({exc})")

    slices = _intent_slices(schemas)
    suite_summaries: dict[str, list[dict[str, Any]]] = {}
    raw_suites: dict[str, Any] = {}

    for suite_name, gold_rows in (("clean", clean_rows), ("asr", asr_rows)):
        summaries: list[dict[str, Any]] = []
        raw_rows: dict[str, Any] = {}
        for engine in engines:
            print(f"bake-off suite={suite_name} extract_engine={engine}")
            row_results = _run_engine(
                engine=engine,
                gold_rows=gold_rows,
                schemas=schemas,
                nlp=nlp,
            )
            summary = _summarize(engine, row_results, slices)
            summaries.append(summary)
            raw_rows[engine] = row_results
            overall = summary["slices"]["overall"]
            print(
                f"  exact={overall['exact_rate']:.1%} "
                f"completeness={overall['completeness_rate']:.1%} "
                f"false_complete={overall['false_complete_rate']:.1%} "
                f"extract_ms mean={overall['extract_ms_mean']:.2f} "
                f"p95={overall['extract_ms_p95']:.2f}"
            )
        suite_summaries[suite_name] = summaries
        raw_suites[suite_name] = raw_rows

    peak_rss_mib = _peak_rss_mib()
    decision, reason = decide_extract_default(
        hybrid_available=hybrid_available,
        regex_asr_overall=_slice_of(suite_summaries, "asr", "regex", "overall"),
        hybrid_asr_overall=_slice_of(suite_summaries, "asr", "hybrid", "overall"),
        hybrid_clean_strong_rule=_slice_of(suite_summaries, "clean", "hybrid", "strong_rule"),
        peak_rss_mib=peak_rss_mib if hybrid_available else None,
    )

    host = platform.node() or "unknown"
    # Do not clobber the Pi hybrid Decision report when spaCy is skipped (CI smoke).
    report_path = REPORT_PATH if hybrid_available else REPORT_PATH_NOSPACY
    _write_report(
        suite_summaries=suite_summaries,
        host=host,
        engines_run=engines,
        decision=decision,
        decision_reason=reason,
        peak_rss_mib=peak_rss_mib if hybrid_available else None,
        report_path=report_path,
    )

    RAW_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "host": host,
        "platform": platform.platform(),
        "engines": engines,
        "n_clean": len(clean_rows),
        "n_asr": len(asr_rows),
        "decision": decision,
        "decision_reason": reason,
        "peak_rss_mib": peak_rss_mib if hybrid_available else None,
        "default_extract_engine": "hybrid" if decision == DECISION_PROMOTE else "regex",
        "summaries": suite_summaries,
        "rows": raw_suites,
    }
    # Persist Decision JSON only for hybrid-capable runs (canonical remain/promote).
    if hybrid_available:
        RAW_JSON_PATH.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        DECISION_JSON_PATH.write_text(
            json.dumps(
                {
                    "decision": decision,
                    "reason": reason,
                    "default_extract_engine": payload["default_extract_engine"],
                    "peak_rss_mib": payload["peak_rss_mib"],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    else:
        (REPO_ROOT / "results" / "extract_bakeoff_raw_nospacy.json").write_text(
            json.dumps(payload, indent=2, default=str),
            encoding="utf-8",
        )

    print(
        f"PASS verify_extract_bakeoff (INIT-010 W6; decision={decision}; "
        f"default={payload['default_extract_engine']})"
    )
    # CI must not fail on REMAIN/SKIPPED; PROMOTE is also PASS (flip is a separate docs task).
    _ = (DECISION_REMAIN, DECISION_SKIPPED, DECISION_PROMOTE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
