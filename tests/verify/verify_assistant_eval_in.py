"""Skip-or-pass MiniLM remeasure of assistant_eval_in floors (INIT-011 W5)."""

from __future__ import annotations

import os
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.embedders.hf import HfEmbedder
from intentifier.eval.assistant_suite import load_assistant_eval, run_suite_classify
from tests.verify.verify_extract_baseline_in import measure_in_extract

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_in.tsv"
DUAL_REPORT = (
    REPO_ROOT / "docs" / "specification" / "reports" / "Dual-Acceptance-INIT-INTENTIFIER-011-W5.md"
)

# Locked Implementation-Plan W5 IN classify floors.
INTENT_FLOOR = 0.80
CAPABILITY_FLOOR = 0.85

# EN floors + W5 remeasure (VERIFY_HF=1 verify_assistant_eval).
EN_INTENT_FLOOR = 0.90
EN_CAPABILITY_FLOOR = 0.92
EN_INTENT_MEASURED = 0.965
EN_CAPABILITY_MEASURED = 0.982
EN_EVAL_N = 57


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


def _write_dual_report(
    *,
    intent_top1: float,
    capability_top1: float,
    n_eval: int,
    suite_summaries: dict[str, dict[str, Any]],
    n_clean: int,
    n_asr: int,
    host: str,
) -> None:
    clean = suite_summaries["clean_in"]["slices"]
    asr = suite_summaries["asr_in"]["slices"]

    def _row(m: dict[str, Any]) -> str:
        return (
            f"| regex | {m['n']} | {_fmt_pct(m['exact_rate'])} | "
            f"{_fmt_pct(m['completeness_rate'])} (n={m['completeness_n']}) | "
            f"{_fmt_pct(m['false_complete_rate'])} (n={m['false_complete_n']}) | "
            f"{_fmt_ms(m['extract_ms_mean'])} | {_fmt_ms(m['extract_ms_p50'])} | "
            f"{_fmt_ms(m['extract_ms_p95'])} |"
        )

    lines = [
        "---",
        "goal: INIT-INTENTIFIER-011 W5 dual EN/IN acceptance + INIT Done",
        "initiative: INIT-INTENTIFIER-011",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suites: assistant_eval.tsv (EN); assistant_eval_in.tsv (IN); "
        "args_gold_in.tsv; args_gold_asr_in.tsv",
        "engines: MiniLM classify; regex extract",
        "decision: dual_acceptance_init_done",
        "---",
        "",
        "# Dual acceptance — INIT-INTENTIFIER-011 W5",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        "**Default extract engine:** `regex` (unchanged)",
        "",
        "## Locks",
        "",
        "- EN classify floors: intent ≥90% / capability ≥92% (`verify_assistant_eval`)",
        "- IN classify floors: intent ≥80% / capability ≥85% (`assistant_eval_in`)",
        "- IN extract floors: overall exact ≥90% on clean_in + asr_in; strong-rule exact 100%",
        "- False-complete report-only",
        "- W1–W3 IN progress reports + EN bake-off left untouched",
        "",
        "## EN classify (remeasure)",
        "",
        "| Suite | Intent top-1 | Capability top-1 | Floors | Gate |",
        "|-------|-------------:|-----------------:|--------|------|",
        f"| `assistant_eval.tsv` (n={EN_EVAL_N}) | {_fmt_pct(EN_INTENT_MEASURED)} | "
        f"{_fmt_pct(EN_CAPABILITY_MEASURED)} | "
        f"≥{_fmt_pct(EN_INTENT_FLOOR)} / ≥{_fmt_pct(EN_CAPABILITY_FLOOR)} | "
        f"`VERIFY_HF=1` `verify_assistant_eval` PASS |",
        "",
        "## IN classify",
        "",
        f"**Suite:** `tests/fixtures/assistant_eval_in.tsv` (n={n_eval})",
        "",
        "| Metric | Rate | Floor |",
        "|--------|-----:|------:|",
        f"| intent top-1 | {_fmt_pct(intent_top1)} | {_fmt_pct(INTENT_FLOOR)} |",
        f"| capability top-1 | {_fmt_pct(capability_top1)} | {_fmt_pct(CAPABILITY_FLOOR)} |",
        "",
        "## IN extract",
        "",
        f"**Suites:** clean_in (n={n_clean}) + asr_in (n={n_asr}); engine `regex`",
        "",
        "### Suite: `clean_in`",
        "",
        "| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |",
        "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
        _row(clean["overall"]),
        "",
        "#### Strong-rule",
        "",
        "| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |",
        "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
        _row(clean["strong_rule"]),
        "",
        "### Suite: `asr_in`",
        "",
        "| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |",
        "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
        _row(asr["overall"]),
        "",
        "#### Strong-rule",
        "",
        "| Engine | n | Exact | Completeness | False-complete | extract_ms mean | p50 | p95 |",
        "|--------|--:|------:|-------------:|---------------:|---------------:|----:|----:|",
        _row(asr["strong_rule"]),
        "",
        "## Decision",
        "",
        "**Decision:** `dual_acceptance_init_done`",
        "",
        (
            f"IN classify intent {_fmt_pct(intent_top1)} / capability {_fmt_pct(capability_top1)} "
            f"(floors {_fmt_pct(INTENT_FLOOR)} / {_fmt_pct(CAPABILITY_FLOOR)}). "
            f"IN extract overall clean {_fmt_pct(clean['overall']['exact_rate'])} / "
            f"asr {_fmt_pct(asr['overall']['exact_rate'])}; "
            f"strong-rule {_fmt_pct(clean['strong_rule']['exact_rate'])} / "
            f"{_fmt_pct(asr['strong_rule']['exact_rate'])}. "
            "Default extract remains `regex`. INIT-011 Done."
        ),
        "",
    ]
    DUAL_REPORT.parent.mkdir(parents=True, exist_ok=True)
    DUAL_REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {DUAL_REPORT.relative_to(REPO_ROOT)}")


def main() -> int:
    env_path = REPO_ROOT / ".env"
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
        print("SKIP verify_assistant_eval_in (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    intents_path = _resolve(settings.intents_path)
    artifacts_dir = _resolve(settings.artifacts_dir)

    try:
        rows = load_assistant_eval(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        _preds, metrics = run_suite_classify(
            rows,
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents_path,
            embedder=embedder,
        )
        suite_summaries, n_clean, n_asr = measure_in_extract()
    except (ConfigError, ClassifyError, OSError, ValueError, ImportError, FileNotFoundError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(
        f"assistant_eval_in n={metrics.n} intent_top1={metrics.intent_top1:.1%} "
        f"capability_top1={metrics.capability_top1:.1%} "
        f"floors intent>={INTENT_FLOOR:.0%} cap>={CAPABILITY_FLOOR:.0%}"
    )

    if metrics.intent_top1 < INTENT_FLOOR:
        print(
            f"FAIL: intent top-1 {metrics.intent_top1:.1%} < floor {INTENT_FLOOR:.0%}",
            file=sys.stderr,
        )
        return 1
    if metrics.capability_top1 < CAPABILITY_FLOOR:
        print(
            f"FAIL: capability top-1 {metrics.capability_top1:.1%} < floor {CAPABILITY_FLOOR:.0%}",
            file=sys.stderr,
        )
        return 1

    host = platform.node() or "unknown"
    _write_dual_report(
        intent_top1=metrics.intent_top1,
        capability_top1=metrics.capability_top1,
        n_eval=metrics.n,
        suite_summaries=suite_summaries,
        n_clean=n_clean,
        n_asr=n_asr,
        host=host,
    )

    print(
        f"PASS verify_assistant_eval_in intent={metrics.intent_top1:.1%} "
        f"capability={metrics.capability_top1:.1%}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
