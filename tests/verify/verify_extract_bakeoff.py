"""Skip-or-pass dual-engine extract bake-off on args_gold (INIT-009 W2)."""

from __future__ import annotations

import csv
import json
import os
import platform
import statistics
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.schema import ArgSchemaBank, ArgSchemaError
from intentifier.args.spacy_nlp import SpacyUnavailableError, get_spacy_nlp
from intentifier.args.types import ArgsResult

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"
INTENTS_PATH = REPO_ROOT / "data" / "intents.yaml"
REPORT_PATH = (
    REPO_ROOT / "docs" / "specification" / "reports" / "Extract-Bakeoff-INIT-INTENTIFIER-009.md"
)
RAW_JSON_PATH = REPO_ROOT / "results" / "extract_bakeoff_raw.json"

STRONG_RULE_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})
ENGINES = ("regex", "spacy")


def _env_forces_skip() -> bool:
    raw = os.environ.get("VERIFY_SPACY")
    if raw is None:
        return False
    return raw.strip() in {"0", "false", "False", "no", "NO"}


def _parse_missing(cell: str) -> frozenset[str]:
    return frozenset(p for p in (cell or "").split(";") if p)


def _is_exact(result: ArgsResult, gold_args: dict[str, str], gold_missing: frozenset[str]) -> bool:
    return result.args == gold_args and frozenset(result.missing_required) == gold_missing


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
            "extract_ms_mean": 0.0,
            "extract_ms_p50": 0.0,
            "extract_ms_p95": 0.0,
        }

    exact_hits = sum(1 for r in subset if r["exact"])
    complete_denom = [r for r in subset if r["gold_args"] and not r["gold_missing"]]
    complete_hits = sum(1 for r in complete_denom if r["exact"])
    times = sorted(float(r["extract_ms"]) for r in subset)
    return {
        "n": n,
        "exact_rate": exact_hits / n,
        "completeness_rate": (complete_hits / len(complete_denom)) if complete_denom else 0.0,
        "completeness_n": len(complete_denom),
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
    out: list[dict[str, Any]] = []
    for row in gold_rows:
        utterance = row["utterance"]
        intent_id = row["intent_id"]
        gold_args = json.loads(row["args_json"] or "{}")
        gold_missing = _parse_missing(row.get("missing_required") or "")

        t0 = time.perf_counter()
        if engine == "spacy":
            result = extract_args(
                utterance,
                intent_id,
                schemas,
                extract_engine="spacy",
                nlp=nlp,
            )
        else:
            result = extract_args(
                utterance,
                intent_id,
                schemas,
                extract_engine="regex",
                nlp=None,
            )
        extract_ms = (time.perf_counter() - t0) * 1000.0

        out.append(
            {
                "utterance": utterance,
                "intent_id": intent_id,
                "gold_args": gold_args,
                "gold_missing": sorted(gold_missing),
                "exact": _is_exact(result, gold_args, gold_missing),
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


def _write_report(summaries: list[dict[str, Any]], host: str) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    by_engine = {s["engine"]: s for s in summaries}
    regex = by_engine["regex"]
    spacy = by_engine["spacy"]

    lines = [
        "---",
        "goal: INIT-INTENTIFIER-009 W2 extract bake-off",
        "initiative: INIT-INTENTIFIER-009",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suite: tests/fixtures/args_gold.tsv",
        "---",
        "",
        "# Extract bake-off — INIT-INTENTIFIER-009 W2",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        "**Suite:** `tests/fixtures/args_gold.tsv`",
        "**Model:** `en_core_web_sm` (spaCy leg; warm-loaded once)",
        "",
        "## Locks (W2)",
        "",
        "- Exact = `args` + `missing_required` match gold",
        "- Completeness = exact on gold-with-slots rows that expect no missing (S4-equivalent)",
        "- Timing = harness `extract_ms` after one NLP warm; report-only (no promote gate)",
        "- RSS = out of W2 (W4)",
        "- Default `EXTRACT_ENGINE` unchanged (`regex`)",
        "",
        "## Results",
        "",
    ]

    for slice_name, label in (
        ("overall", "Overall"),
        ("place_clock", "Place / clock-bearing"),
        ("strong_rule", "Strong-rule"),
    ):
        r = regex["slices"][slice_name]
        s = spacy["slices"][slice_name]
        lines.extend(
            [
                f"### {label}",
                "",
                (
                    "| Engine | n | Exact | Completeness "
                    f"(n={r['completeness_n']}) | extract_ms mean | p50 | p95 |"
                ),
                "|--------|--:|------:|-----------------------------:|---------------:|----:|----:|",
                (
                    f"| regex | {r['n']} | {_fmt_pct(r['exact_rate'])} | "
                    f"{_fmt_pct(r['completeness_rate'])} | {_fmt_ms(r['extract_ms_mean'])} | "
                    f"{_fmt_ms(r['extract_ms_p50'])} | {_fmt_ms(r['extract_ms_p95'])} |"
                ),
                (
                    f"| spacy | {s['n']} | {_fmt_pct(s['exact_rate'])} | "
                    f"{_fmt_pct(s['completeness_rate'])} | {_fmt_ms(s['extract_ms_mean'])} | "
                    f"{_fmt_ms(s['extract_ms_p50'])} | {_fmt_ms(s['extract_ms_p95'])} |"
                ),
                "",
            ]
        )

    pc_r = regex["slices"]["place_clock"]["completeness_rate"]
    pc_s = spacy["slices"]["place_clock"]["completeness_rate"]
    strong_r = regex["slices"]["strong_rule"]["exact_rate"]
    strong_s = spacy["slices"]["strong_rule"]["exact_rate"]
    delta_pp = (pc_s - pc_r) * 100.0

    lines.extend(
        [
            "## Decision",
            "",
            "**Default extract engine:** `regex` (unchanged)",
            "",
            (
                f"**Notes:** place/clock completeness Δ = **{delta_pp:+.2f} pp** "
                f"(spacy {_fmt_pct(pc_s)} vs regex {_fmt_pct(pc_r)}); "
                f"strong-rule exact regex {_fmt_pct(strong_r)} / spacy {_fmt_pct(strong_s)}. "
                "Promote-or-opt-in deferred to INIT-009 W4."
            ),
            "",
            "Contact gold is thin; do not gate on contact-only delta.",
            "",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT_PATH.relative_to(REPO_ROOT)}")


def main() -> int:
    if _env_forces_skip():
        print("SKIP verify_extract_bakeoff (VERIFY_SPACY=0)")
        return 0

    if not GOLD_PATH.is_file():
        print(f"FAIL: missing gold {GOLD_PATH}", file=sys.stderr)
        return 1

    try:
        nlp = get_spacy_nlp()
    except SpacyUnavailableError as exc:
        print(f"SKIP verify_extract_bakeoff ({exc})")
        return 0

    try:
        schemas = load_arg_schemas(SCHEMAS_PATH, intents_path=INTENTS_PATH)
    except (ArgSchemaError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    with GOLD_PATH.open(encoding="utf-8", newline="") as fh:
        gold_rows = list(csv.DictReader(fh, delimiter="\t"))
    if not gold_rows:
        print("FAIL: args_gold.tsv has no data rows", file=sys.stderr)
        return 1

    slices = _intent_slices(schemas)
    summaries: list[dict[str, Any]] = []

    for engine in ENGINES:
        print(f"bake-off extract_engine={engine}")
        row_results = _run_engine(
            engine=engine,
            gold_rows=gold_rows,
            schemas=schemas,
            nlp=nlp if engine == "spacy" else None,
        )
        summary = _summarize(engine, row_results, slices)
        summaries.append(summary)
        overall = summary["slices"]["overall"]
        print(
            f"  exact={overall['exact_rate']:.1%} "
            f"completeness={overall['completeness_rate']:.1%} "
            f"extract_ms mean={overall['extract_ms_mean']:.2f} "
            f"p95={overall['extract_ms_p95']:.2f}"
        )

    host = platform.node() or "unknown"
    _write_report(summaries, host)

    RAW_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_JSON_PATH.write_text(
        json.dumps(
            {
                "host": host,
                "platform": platform.platform(),
                "n_rows": len(gold_rows),
                "summaries": summaries,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    print("PASS verify_extract_bakeoff default=regex (no promote this wave)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
