"""Skip-or-pass MiniLM measure of assistant_eval_open_place (INIT-012 W1; report-only)."""

from __future__ import annotations

import os
import platform
import sys
from pathlib import Path

from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.embedders.hf import HfEmbedder
from intentifier.eval.assistant_suite import load_assistant_eval, run_suite_classify
from tests.verify.verify_extract_baseline_open_place import (
    measure_open_place_extract,
    write_open_place_baseline_report,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_open_place.tsv"


def _hf_enabled(settings: Settings) -> bool:
    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        return verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    return settings.verify_hf


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO_ROOT / path


def _fmt_pct(rate: float) -> str:
    return f"{rate:.1%}"


def main() -> int:
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        print(
            f"FAIL: required .env missing at {env_path}. Run: cp -n .env.example .env",
            file=sys.stderr,
        )
        return 1

    try:
        settings = Settings.load(env_path)
    except ConfigError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if not _hf_enabled(settings):
        print("SKIP verify_assistant_eval_open_place (VERIFY_HF=0)")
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
        extract_metrics, extract_rows = measure_open_place_extract()
    except (ConfigError, ClassifyError, OSError, ValueError, ImportError, FileNotFoundError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    miss_lines: list[str] = []
    for row, pred in zip(rows, preds, strict=True):
        if pred.intent_id != row.expected_intent:
            miss_lines.append(
                f"| `{row.utterance}` | `{row.expected_intent}` | `{pred.intent_id}` | "
                f"`{pred.capability_id}` |"
            )
    if not miss_lines:
        miss_lines = ["| _(none)_ | — | — | — |"]

    classify_block = "\n".join(
        [
            "## Classify (MiniLM)",
            "",
            f"**Suite:** `tests/fixtures/assistant_eval_open_place.tsv` (n={metrics.n})",
            "",
            "| Metric | Rate | Floor |",
            "|--------|-----:|------:|",
            f"| intent top-1 | {_fmt_pct(metrics.intent_top1)} | _(none — W3 progress)_ |",
            f"| capability top-1 | {_fmt_pct(metrics.capability_top1)} | _(none — W3 progress)_ |",
            "",
            "### Intent misses",
            "",
            "| Utterance | Expected intent | Pred intent | Pred capability |",
            "|-----------|-----------------|-------------|-----------------|",
            *miss_lines,
            "",
        ]
    )

    host = platform.node() or "unknown"
    write_open_place_baseline_report(
        extract_metrics=extract_metrics,
        extract_rows=extract_rows,
        host=host,
        classify_block=classify_block,
    )

    print(
        f"PASS verify_assistant_eval_open_place n={metrics.n} "
        f"intent_top1={metrics.intent_top1:.1%} "
        f"capability_top1={metrics.capability_top1:.1%} "
        f"(report-only; no floor)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
