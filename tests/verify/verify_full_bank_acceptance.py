"""INIT-010 W6 full-bank acceptance report (per-capability classify + extract rollup)."""

from __future__ import annotations

import json
import os
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.embedders.hf import HfEmbedder
from intentifier.eval.assistant_suite import (
    load_assistant_eval,
    run_suite_classify,
    score_by_capability,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"
REPORT_PATH = (
    REPO_ROOT
    / "docs"
    / "specification"
    / "reports"
    / "Full-Bank-Acceptance-INIT-INTENTIFIER-010-W6.md"
)
BAKEOFF_RAW = REPO_ROOT / "results" / "extract_bakeoff_raw.json"
BAKEOFF_DECISION = REPO_ROOT / "results" / "extract_bakeoff_decision.json"
BAKEOFF_REPORT = (
    REPO_ROOT / "docs" / "specification" / "reports" / "Extract-Bakeoff-INIT-INTENTIFIER-010-W6.md"
)

INTENT_FLOOR = 0.90
CAPABILITY_FLOOR = 0.92


def _hf_enabled(settings: Settings) -> bool:
    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        return verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    return settings.verify_hf


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO_ROOT / path


def _fmt_pct(rate: float) -> str:
    return f"{rate:.1%}"


def _fmt_ms(val: float) -> str:
    return f"{val:.2f}"


def _load_bakeoff() -> dict[str, Any] | None:
    if not BAKEOFF_RAW.is_file():
        return None
    return json.loads(BAKEOFF_RAW.read_text(encoding="utf-8"))


def _load_decision() -> dict[str, Any] | None:
    if not BAKEOFF_DECISION.is_file():
        return None
    return json.loads(BAKEOFF_DECISION.read_text(encoding="utf-8"))


def _extract_rollup_lines(raw: dict[str, Any] | None) -> list[str]:
    if raw is None:
        return [
            "_Extract bake-off raw missing — run "
            "`poetry run python -m tests.verify.verify_extract_bakeoff` first._",
            "",
        ]
    engines = list(raw.get("engines") or [])
    summaries = raw.get("summaries") or {}
    lines: list[str] = [
        f"**Engines:** {', '.join(engines) if engines else '(none)'}",
        "",
    ]
    for suite_name in ("clean", "asr"):
        suite = summaries.get(suite_name) or []
        by_engine = {s["engine"]: s for s in suite}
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
                    ("| Engine | Exact | Completeness | False-complete | extract_ms p95 |"),
                    "|--------|------:|-------------:|---------------:|---------------:|",
                ]
            )
            for engine in engines:
                if engine not in by_engine:
                    continue
                m = by_engine[engine]["slices"][slice_name]
                lines.append(
                    f"| {engine} | {_fmt_pct(m['exact_rate'])} | "
                    f"{_fmt_pct(m['completeness_rate'])} | "
                    f"{_fmt_pct(m['false_complete_rate'])} | "
                    f"{_fmt_ms(m['extract_ms_p95'])} |"
                )
            lines.append("")
    return lines


def _write_report(
    *,
    host: str,
    classify_status: str,
    overall_lines: list[str],
    per_cap_lines: list[str],
    extract_lines: list[str],
    decision_lines: list[str],
    report_path: Path = REPORT_PATH,
) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    body = [
        "---",
        "goal: INIT-INTENTIFIER-010 W6 full-bank acceptance",
        "initiative: INIT-INTENTIFIER-010",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        f"classify: {classify_status}",
        "---",
        "",
        "# Full-bank acceptance — INIT-INTENTIFIER-010 W6",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        "**Shape (plan lock A):** MiniLM `assistant_eval` per-capability classify "
        "+ extract bake-off rollup. Floors intent ≥90% / capability ≥92% (no raise).",
        "",
        "## Classify (assistant_eval)",
        "",
        *overall_lines,
        "",
        "### Per-capability",
        "",
        *per_cap_lines,
        "",
        "## Extract rollup (W6 bake-off)",
        "",
        *extract_lines,
        "",
        "## Default engine decision",
        "",
        *decision_lines,
        "",
        f"Bake-off report: `{BAKEOFF_REPORT.relative_to(REPO_ROOT)}`",
        "",
    ]
    report_path.write_text("\n".join(body), encoding="utf-8")
    print(f"Wrote {report_path.relative_to(REPO_ROOT)}")


def main() -> int:
    env_path = REPO_ROOT / ".env"
    host = platform.node() or "unknown"
    bakeoff = _load_bakeoff()
    decision = _load_decision()
    extract_lines = _extract_rollup_lines(bakeoff)

    if decision is None:
        decision_lines = [
            "_Decision JSON missing — run extract bake-off first._",
        ]
    else:
        decision_lines = [
            f"**Decision:** `{decision.get('decision')}`",
            "",
            f"**Default extract engine:** `{decision.get('default_extract_engine')}`",
            "",
            f"**Reason:** {decision.get('reason')}",
        ]

    if not env_path.is_file():
        print(
            f"FAIL: required .env missing at {env_path}. Run: cp .env.example .env",
            file=sys.stderr,
        )
        return 1

    try:
        settings = Settings.load(env_path)
    except ConfigError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if not _hf_enabled(settings):
        skip_path = REPO_ROOT / "results" / "full_bank_acceptance_skip.md"
        _write_report(
            host=host,
            classify_status="SKIP (VERIFY_HF=0)",
            overall_lines=[
                "SKIP classify remeasure (`VERIFY_HF=0`).",
                "Prior W2 floors Met at 100%/100% — see `Bank-Hygiene-INIT-INTENTIFIER-010-W2.md`.",
            ],
            per_cap_lines=["_Skipped — no live MiniLM run._"],
            extract_lines=extract_lines,
            decision_lines=decision_lines,
            report_path=skip_path,
        )
        print(
            "SKIP verify_full_bank_acceptance classify (VERIFY_HF=0); "
            "docs report left intact if present"
        )
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    intents_path = _resolve(settings.intents_path)
    artifacts_dir = _resolve(settings.artifacts_dir)

    try:
        rows = load_assistant_eval(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        preds, metrics = run_suite_classify(
            rows,
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents_path,
            embedder=embedder,
        )
        by_cap = score_by_capability(rows, preds)
    except (ConfigError, ClassifyError, OSError, ValueError, ImportError, FileNotFoundError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    overall_lines = [
        f"**n:** {metrics.n}",
        f"**Intent top-1:** {_fmt_pct(metrics.intent_top1)} (floor ≥{_fmt_pct(INTENT_FLOOR)})",
        (
            f"**Capability top-1:** {_fmt_pct(metrics.capability_top1)} "
            f"(floor ≥{_fmt_pct(CAPABILITY_FLOOR)})"
        ),
    ]
    per_cap_lines = [
        "| Capability | n | Cap top-1 | Intent top-1 |",
        "|------------|--:|----------:|-------------:|",
    ]
    for score in by_cap:
        per_cap_lines.append(
            f"| {score.capability_id} | {score.n} | "
            f"{_fmt_pct(score.capability_top1)} | {_fmt_pct(score.intent_top1)} |"
        )

    floors_ok = metrics.intent_top1 >= INTENT_FLOOR and metrics.capability_top1 >= CAPABILITY_FLOOR
    overall_lines.append(
        f"**Floors:** {'Met' if floors_ok else 'FAILED'}",
    )

    _write_report(
        host=host,
        classify_status="PASS" if floors_ok else "FAIL",
        overall_lines=overall_lines,
        per_cap_lines=per_cap_lines,
        extract_lines=extract_lines,
        decision_lines=decision_lines,
    )

    print(
        f"assistant_eval n={metrics.n} intent_top1={metrics.intent_top1:.1%} "
        f"capability_top1={metrics.capability_top1:.1%}"
    )
    if not floors_ok:
        print("FAIL: assistant_eval floors not met", file=sys.stderr)
        return 1

    print("PASS verify_full_bank_acceptance")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
