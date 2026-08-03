"""INIT-011 W1: regex-only IN extract baseline (sibling of EN bake-off)."""

from __future__ import annotations

import csv
import json
import platform
import statistics
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.gold_metrics import is_exact, is_false_complete
from intentifier.args.schema import ArgSchemaBank, ArgSchemaError
from intentifier.args.types import ArgsResult

REPO_ROOT = Path(__file__).resolve().parents[2]
CLEAN_IN_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold_in.tsv"
ASR_IN_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold_asr_in.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"
INTENTS_PATH = REPO_ROOT / "data" / "intents.yaml"
REPORT_PATH = (
    REPO_ROOT
    / "docs"
    / "specification"
    / "reports"
    / "Extract-Baseline-IN-INIT-INTENTIFIER-011-W1.md"
)

STRONG_RULE_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})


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


def _run_regex(
    gold_rows: list[dict[str, str]],
    schemas: ArgSchemaBank,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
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
            extract_engine="regex",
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


def _load_gold(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    if not rows:
        raise ValueError(f"{path} has no data rows")
    return rows


def _fmt_pct(rate: float) -> str:
    return f"{rate:.1%}"


def _fmt_ms(val: float) -> str:
    return f"{val:.2f}"


def _write_report(
    *,
    suite_summaries: dict[str, dict[str, Any]],
    host: str,
    n_clean: int,
    n_asr: int,
) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "---",
        "goal: INIT-INTENTIFIER-011 W1 IN extract baseline",
        "initiative: INIT-INTENTIFIER-011",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suites: tests/fixtures/args_gold_in.tsv; tests/fixtures/args_gold_asr_in.tsv",
        "engines: regex",
        "decision: measurement_baseline",
        "---",
        "",
        "# Extract baseline IN — INIT-INTENTIFIER-011 W1",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        (
            f"**Suites:** clean_in `args_gold_in.tsv` (n={n_clean}) + "
            f"ASR_in `args_gold_asr_in.tsv` (n={n_asr})"
        ),
        "**Engines run:** regex",
        "",
        "## Locks (W1)",
        "",
        "- Exact = `args` + `missing_required` match gold",
        "- Completeness = exact on gold rows expecting no missing",
        "- False-complete = wrong value on gold-complete nonempty args (report-only)",
        "- Gold `args_json` = **utterance surface** desired fills (not W2 canonical aliases)",
        "- Hinglish rows that current regex cannot fill → expected low exact (baseline miss)",
        "- EN `args_gold` / bake-off / INIT-010 W6 report untouched",
        "- Default `EXTRACT_ENGINE` unchanged (`regex`)",
        "",
        "## Results",
        "",
    ]

    for suite_name, summary in suite_summaries.items():
        lines.extend([f"### Suite: `{suite_name}`", ""])
        for slice_name, label in (
            ("overall", "Overall"),
            ("place_clock", "Place / clock-bearing"),
            ("strong_rule", "Strong-rule"),
        ):
            m = summary["slices"][slice_name]
            lines.extend(
                [
                    f"#### {label}",
                    "",
                    (
                        "| Engine | n | Exact | Completeness "
                        "| False-complete | extract_ms mean | p50 | p95 |"
                    ),
                    "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
                    f"| regex | {m['n']} | {_fmt_pct(m['exact_rate'])} | "
                    f"{_fmt_pct(m['completeness_rate'])} (n={m['completeness_n']}) | "
                    f"{_fmt_pct(m['false_complete_rate'])} (n={m['false_complete_n']}) | "
                    f"{_fmt_ms(m['extract_ms_mean'])} | {_fmt_ms(m['extract_ms_p50'])} | "
                    f"{_fmt_ms(m['extract_ms_p95'])} |",
                    "",
                ]
            )

    lines.extend(
        [
            "## Decision",
            "",
            "**Decision:** `measurement_baseline`",
            "",
            "**Default extract engine:** `regex` (unchanged — W1 measurement only)",
            "",
            "Low exact/completeness on Hinglish is expected before W2 gazetteer/frames. "
            "No promote gate. Canonical place aliases deferred to W2.",
            "",
            "EN `Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md` left untouched.",
            "",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT_PATH.relative_to(REPO_ROOT)}")


def main() -> int:
    if not CLEAN_IN_PATH.is_file():
        print(f"FAIL: missing gold {CLEAN_IN_PATH}", file=sys.stderr)
        return 1
    if not ASR_IN_PATH.is_file():
        print(f"FAIL: missing ASR gold {ASR_IN_PATH}", file=sys.stderr)
        return 1

    try:
        schemas = load_arg_schemas(SCHEMAS_PATH, intents_path=INTENTS_PATH)
    except (ArgSchemaError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    try:
        clean_rows = _load_gold(CLEAN_IN_PATH)
        asr_rows = _load_gold(ASR_IN_PATH)
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if len(clean_rows) < 20:
        print(f"FAIL: clean IN gold needs ≥20 rows; got {len(clean_rows)}", file=sys.stderr)
        return 1
    if len(asr_rows) < 12:
        print(f"FAIL: ASR IN gold needs ≥12 rows; got {len(asr_rows)}", file=sys.stderr)
        return 1

    slices = _intent_slices(schemas)
    suite_summaries: dict[str, dict[str, Any]] = {}

    for suite_name, gold_rows in (("clean_in", clean_rows), ("asr_in", asr_rows)):
        print(f"baseline suite={suite_name} extract_engine=regex")
        row_results = _run_regex(gold_rows, schemas)
        summary = {
            "engine": "regex",
            "slices": {name: _slice_metrics(row_results, ids) for name, ids in slices.items()},
        }
        suite_summaries[suite_name] = summary
        overall = summary["slices"]["overall"]
        print(
            f"  exact={overall['exact_rate']:.1%} "
            f"completeness={overall['completeness_rate']:.1%} "
            f"false_complete={overall['false_complete_rate']:.1%} "
            f"extract_ms mean={overall['extract_ms_mean']:.2f} "
            f"p95={overall['extract_ms_p95']:.2f}"
        )

    host = platform.node() or "unknown"
    _write_report(
        suite_summaries=suite_summaries,
        host=host,
        n_clean=len(clean_rows),
        n_asr=len(asr_rows),
    )

    print("PASS verify_extract_baseline_in (INIT-011 W1; measurement_baseline; default=regex)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
