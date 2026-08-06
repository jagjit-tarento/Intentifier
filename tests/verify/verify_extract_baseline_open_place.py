"""INIT-012: regex-only open-place extract baseline / W3 progress.

Default writes ``Open-Place-Progress-INIT-INTENTIFIER-012-W3.md`` so the W1
baseline file is not clobbered. Set ``INIT012_OPEN_PLACE_REPORT=w1`` only to
rewrite the historical baseline (discouraged after W1 lock).
"""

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
from intentifier.args.gold_metrics import is_exact, is_false_complete
from intentifier.args.schema import ArgSchemaBank
from intentifier.args.types import ArgsResult

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold_open_place.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"
REPORTS = REPO_ROOT / "docs" / "specification" / "reports"
REPORT_PATH_W1 = REPORTS / "Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md"
REPORT_PATH_W3 = REPORTS / "Open-Place-Progress-INIT-INTENTIFIER-012-W3.md"
# Back-compat alias for imports that still expect REPORT_PATH.
REPORT_PATH = REPORT_PATH_W3


def _report_path() -> Path:
    raw = (os.environ.get("INIT012_OPEN_PLACE_REPORT") or "w3").strip().lower()
    if raw == "w1":
        return REPORT_PATH_W1
    return REPORT_PATH_W3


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


def _slice_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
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
    exact_hits = sum(1 for r in rows if r["exact"])
    complete_denom = [r for r in rows if r["gold_args"] and not r["gold_missing"]]
    complete_hits = sum(1 for r in complete_denom if r["exact"])
    fc_denom = complete_denom
    fc_hits = sum(1 for r in fc_denom if r["false_complete"])
    times = sorted(float(r["extract_ms"]) for r in rows)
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


def measure_open_place_extract() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return overall metrics + per-row results (for report miss list)."""
    schemas = load_arg_schemas(SCHEMAS_PATH)
    gold = _load_gold(GOLD_PATH)
    rows = _run_regex(gold, schemas)
    return _slice_metrics(rows), rows


def _merge_classify_section(existing: str | None) -> str:
    """Keep prior classify section if present; else placeholder."""
    marker = "## Classify (MiniLM)"
    if existing and marker in existing:
        start = existing.index(marker)
        rest = existing[start:]
        if "\n## Decision\n" in rest:
            rest = rest[: rest.index("\n## Decision\n")]
        return rest.rstrip() + "\n"
    return (
        "## Classify (MiniLM)\n\n"
        "_Pending — run "
        "`VERIFY_HF=1 poetry run python -m tests.verify.verify_assistant_eval_open_place` "
        "to fill._\n"
    )


def write_open_place_baseline_report(
    *,
    extract_metrics: dict[str, Any],
    extract_rows: list[dict[str, Any]],
    host: str,
    classify_block: str | None = None,
) -> Path:
    """Write W3 progress (default) or W1 baseline when ``INIT012_OPEN_PLACE_REPORT=w1``."""
    path = _report_path()
    is_w3 = path == REPORT_PATH_W3
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    classify_section = (
        classify_block if classify_block is not None else _merge_classify_section(existing)
    )

    misses = [r for r in extract_rows if not r["exact"]]
    miss_lines = []
    for r in misses:
        pred = json.dumps(r["pred_args"], ensure_ascii=False)
        missing = ";".join(r["pred_missing"]) or "-"
        miss_lines.append(f"| `{r['utterance']}` | `{r['intent_id']}` | `{pred}` | `{missing}` |")
    if not miss_lines:
        miss_lines = ["| _(none)_ | — | — | — |"]

    m = extract_metrics
    if is_w3:
        front = [
            "---",
            "goal: INIT-INTENTIFIER-012 W3 open-place progress",
            "initiative: INIT-INTENTIFIER-012",
            f"date: {datetime.now(UTC).date().isoformat()}",
            f"host: {host}",
            "suites: tests/fixtures/args_gold_open_place.tsv; "
            "tests/fixtures/assistant_eval_open_place.tsv",
            "engines: MiniLM classify; regex extract",
            "decision: w3_progress",
            "---",
            "",
            "# Open-place progress — INIT-INTENTIFIER-012 W3",
            "",
            f"**Host:** `{host}` (`{platform.platform()}`)",
            f"**Suites:** open-place extract `args_gold_open_place.tsv` (n={m['n']}) + "
            "`assistant_eval_open_place.tsv`",
            "**Engines:** regex extract; MiniLM classify (when HF on)",
            "",
            "## Locks (W3)",
            "",
            "- Exact = `args` + `missing_required` match gold",
            "- Ambiguous (Gandhi Nagar) → missing required + PlaceResolve ask candidates",
            "- Unique locality `kahan hai` / where-is → filled `query`",
            "- Report-only vs W1 baseline (75% extract / 33.3% intent); no open-place floors",
            "- W1 baseline file left untouched",
            "- EN + INIT-011 IN floors held separately",
            "",
        ]
        decision = [
            "## Decision",
            "",
            "**Decision:** `w3_progress`",
            "",
            "**Default extract engine:** `regex`",
            "",
            "W3 bank/cues/`kahan hai` frames + ask-gold for ambiguous places. "
            "Compare to [Open-Place-Baseline W1](Open-Place-Baseline-INIT-INTENTIFIER-012-W1.md). "
            "Numeric open-place acceptance floors remain W5.",
            "",
            "INIT-011 Dual-Acceptance / IN baseline reports left untouched.",
            "",
        ]
    else:
        front = [
            "---",
            "goal: INIT-INTENTIFIER-012 W1 open-place baseline",
            "initiative: INIT-INTENTIFIER-012",
            f"date: {datetime.now(UTC).date().isoformat()}",
            f"host: {host}",
            "suites: tests/fixtures/args_gold_open_place.tsv; "
            "tests/fixtures/assistant_eval_open_place.tsv",
            "engines: MiniLM classify; regex extract",
            "decision: measurement_baseline",
            "---",
            "",
            "# Open-place baseline — INIT-INTENTIFIER-012 W1",
            "",
            f"**Host:** `{host}` (`{platform.platform()}`)",
            f"**Suites:** open-place extract `args_gold_open_place.tsv` (n={m['n']}) + "
            "`assistant_eval_open_place.tsv`",
            "**Engines:** regex extract; MiniLM classify (when HF on)",
            "",
            "## Locks (W1)",
            "",
            "- Exact = `args` + `missing_required` match gold",
            "- Completeness = exact on gold rows expecting no missing",
            "- False-complete = wrong value on gold-complete nonempty args (report-only)",
            "- Gold `args_json` = **utterance surface** desired fills (PlaceResolve W2+)",
            "- `where is <locality>?` → `places_search_text` + `query` surface span",
            "- No open-place acceptance floors this wave (measure only)",
            "- EN + INIT-011 IN suites / reports untouched",
            "- Default `EXTRACT_ENGINE` unchanged (`regex`)",
            "",
        ]
        decision = [
            "## Decision",
            "",
            "**Decision:** `measurement_baseline`",
            "",
            "**Default extract engine:** `regex` (unchanged — W1 measurement only)",
            "",
            "Open-place Hinglish `kahan hai` frames and classify cascade on open localities "
            "are the primary miss classes before W2 PlaceResolve / W3 hygiene. "
            "No promote gate. Canonical place resolve deferred to W2.",
            "",
            "INIT-011 Dual-Acceptance / IN baseline reports left untouched.",
            "",
        ]

    lines = [
        *front,
        "## Extract (regex)",
        "",
        "### Overall",
        "",
        "| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |",
        "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
        (
            f"| regex | {m['n']} | {_fmt_pct(m['exact_rate'])} | "
            f"{_fmt_pct(m['completeness_rate'])} (n={m['completeness_n']}) | "
            f"{_fmt_pct(m['false_complete_rate'])} (n={m['false_complete_n']}) | "
            f"{_fmt_ms(m['extract_ms_mean'])} | {_fmt_ms(m['extract_ms_p50'])} | "
            f"{_fmt_ms(m['extract_ms_p95'])} |"
        ),
        "",
        "### Extract misses (non-exact)",
        "",
        "| Utterance | Gold intent | Pred args | Pred missing |",
        "|-----------|-------------|-----------|--------------|",
        *miss_lines,
        "",
        classify_section.rstrip(),
        "",
        *decision,
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {path.relative_to(REPO_ROOT)}")
    return path


def main() -> int:
    if not GOLD_PATH.is_file():
        print(f"FAIL: missing fixture {GOLD_PATH}", file=sys.stderr)
        return 1
    try:
        metrics, rows = measure_open_place_extract()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    host = platform.node() or "unknown"
    path = write_open_place_baseline_report(
        extract_metrics=metrics,
        extract_rows=rows,
        host=host,
    )
    print(
        f"PASS verify_extract_baseline_open_place n={metrics['n']} "
        f"exact={_fmt_pct(metrics['exact_rate'])} "
        f"report={path.name} (report-only; no floor)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
