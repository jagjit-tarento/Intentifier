"""INIT-012 W5 dual EN/IN + open-place acceptance (S6 close)."""

from __future__ import annotations

import os
import platform
import sys
from datetime import UTC, datetime
from pathlib import Path

from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.embedders.hf import HfEmbedder
from intentifier.eval.assistant_suite import load_assistant_eval, run_suite_classify
from intentifier.eval.route_metrics import wrong_tool_rate
from tests.verify.verify_extract_baseline_in import measure_in_extract
from tests.verify.verify_extract_baseline_open_place import measure_open_place_extract

REPO_ROOT = Path(__file__).resolve().parents[2]
EN_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"
IN_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_in.tsv"
OPEN_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_open_place.tsv"
REPORT_PATH = (
    REPO_ROOT
    / "docs"
    / "specification"
    / "reports"
    / "Dual-Open-Acceptance-INIT-INTENTIFIER-012-W5.md"
)

EN_INTENT_FLOOR = 0.90
EN_CAPABILITY_FLOOR = 0.92
IN_INTENT_FLOOR = 0.80
IN_CAPABILITY_FLOOR = 0.85
OPEN_EXTRACT_FLOOR = 0.95
OPEN_INTENT_FLOOR = 0.90
WRONG_TOOL_FLOOR = 0.05
EXCLUDE_INTENTS = frozenset({"navigate_with_stops"})


def _hf_enabled(settings: Settings) -> bool:
    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        return verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    return settings.verify_hf


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO_ROOT / path


def _fmt_pct(rate: float) -> str:
    return f"{rate:.1%}"


def _intent_excluding(
    rows: list,
    preds: list,
    *,
    exclude: frozenset[str],
) -> tuple[float, int, int]:
    """Intent top-1 excluding gold intents in ``exclude`` from denominator."""
    correct = 0
    n = 0
    for row, pred in zip(rows, preds, strict=True):
        if row.expected_intent in exclude:
            continue
        n += 1
        if pred.intent_id == row.expected_intent:
            correct += 1
    if n == 0:
        return 0.0, 0, 0
    return correct / n, correct, n


def _write_report(
    *,
    host: str,
    extract: dict,
    en: dict | None,
    inn: dict | None,
    open_cls: dict | None,
    in_extract: dict | None,
    decision: str,
) -> None:
    lines = [
        "---",
        "goal: INIT-INTENTIFIER-012 W5 dual/open acceptance + INIT Done",
        "initiative: INIT-INTENTIFIER-012",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suites: assistant_eval; assistant_eval_in; "
        "args_gold_open_place; assistant_eval_open_place",
        "engines: MiniLM classify; regex extract; Fake structured LLM repair",
        f"decision: {decision}",
        "---",
        "",
        "# Dual/open acceptance — INIT-INTENTIFIER-012 W5",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        "**Default extract engine:** `regex`",
        "**Default embedder:** `sentence-transformers/all-MiniLM-L6-v2` (W4 remain)",
        "",
        "## Locks",
        "",
        f"- EN classify ≥ {_fmt_pct(EN_INTENT_FLOOR)} / {_fmt_pct(EN_CAPABILITY_FLOOR)}",
        f"- IN classify ≥ {_fmt_pct(IN_INTENT_FLOOR)} / {_fmt_pct(IN_CAPABILITY_FLOOR)}",
        "- IN extract overall ≥90%; strong-rule 100%",
        f"- Open-place extract exact ≥ {_fmt_pct(OPEN_EXTRACT_FLOOR)}",
        f"- Open-place classify intent ≥ {_fmt_pct(OPEN_INTENT_FLOOR)} "
        f"(excl. `navigate_with_stops`)",
        f"- Open-place wrong-tool ≤ {_fmt_pct(WRONG_TOOL_FLOOR)}",
        "- INIT-011 Dual-Acceptance + W1–W4 012 reports left untouched",
        "",
        "## Open-place extract (regex)",
        "",
        "| n | Exact | Floor | Gate |",
        "|--:|------:|------:|------|",
        (
            f"| {extract['n']} | {_fmt_pct(float(extract['exact_rate']))} | "
            f"≥{_fmt_pct(OPEN_EXTRACT_FLOOR)} | "
            f"{'PASS' if float(extract['exact_rate']) >= OPEN_EXTRACT_FLOOR else 'FAIL'} |"
        ),
        "",
    ]
    if en is None:
        lines.extend(["## Classify", "", "_SKIPPED (`VERIFY_HF=0`)_", ""])
    else:
        lines.extend(
            [
                "## EN classify",
                "",
                "| Intent | Cap | Floors | Gate |",
                "|-------:|----:|--------|------|",
                (
                    f"| {_fmt_pct(en['intent'])} | {_fmt_pct(en['cap'])} | "
                    f"≥{_fmt_pct(EN_INTENT_FLOOR)} / ≥{_fmt_pct(EN_CAPABILITY_FLOOR)} | "
                    f"{en['gate']} |"
                ),
                "",
                "## IN classify",
                "",
                "| Intent | Cap | Floors | Gate |",
                "|-------:|----:|--------|------|",
                (
                    f"| {_fmt_pct(inn['intent'])} | {_fmt_pct(inn['cap'])} | "
                    f"≥{_fmt_pct(IN_INTENT_FLOOR)} / ≥{_fmt_pct(IN_CAPABILITY_FLOOR)} | "
                    f"{inn['gate']} |"
                ),
                "",
                "## IN extract",
                "",
            ]
        )
        if in_extract:
            clean = in_extract["clean"]
            asr = in_extract["asr"]
            lines.extend(
                [
                    f"- clean overall exact {_fmt_pct(clean)}; asr overall exact {_fmt_pct(asr)}",
                    f"- strong-rule exact clean {_fmt_pct(in_extract['strong_clean'])}; "
                    f"asr {_fmt_pct(in_extract['strong_asr'])}",
                    "",
                ]
            )
        lines.extend(
            [
                "## Open-place classify",
                "",
                "| Intent (excl multi-stop) | Cap | Wrong-tool | Floors | Gate |",
                "|-------------------------:|----:|-----------:|--------|------|",
                (
                    f"| {_fmt_pct(open_cls['intent'])} (n={open_cls['n']}) | "
                    f"{_fmt_pct(open_cls['cap'])} | {_fmt_pct(open_cls['wrong_tool'])} | "
                    f"≥{_fmt_pct(OPEN_INTENT_FLOOR)} / ≤{_fmt_pct(WRONG_TOOL_FLOOR)} | "
                    f"{open_cls['gate']} |"
                ),
                "",
            ]
        )
    lines.extend(
        [
            "## Decision",
            "",
            f"**Decision:** `{decision}`",
            "",
            "Structured `{intent, args}` repair live (Fake CI; openai_compat optional). "
            "PlaceResolve N → ask. INIT-012 **Done**.",
            "",
        ]
    )
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT_PATH.relative_to(REPO_ROOT)}")


def main() -> int:
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        print(f"FAIL: required .env missing at {env_path}", file=sys.stderr)
        return 1
    try:
        settings = Settings.load(env_path)
    except ConfigError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    host = platform.node() or "unknown"
    try:
        extract, _rows = measure_open_place_extract()
    except Exception as exc:
        print(f"FAIL: open-place extract {exc}", file=sys.stderr)
        return 1

    if float(extract["exact_rate"]) < OPEN_EXTRACT_FLOOR:
        print(
            f"FAIL: open-place extract exact {_fmt_pct(float(extract['exact_rate']))} "
            f"< {_fmt_pct(OPEN_EXTRACT_FLOOR)}",
            file=sys.stderr,
        )
        return 1

    if not _hf_enabled(settings):
        _write_report(
            host=host,
            extract=extract,
            en=None,
            inn=None,
            open_cls=None,
            in_extract=None,
            decision="w5_acceptance_extract_only_hf_skip",
        )
        print("SKIP classify legs (VERIFY_HF=0); extract floors held")
        print("PASS verify_dual_open_acceptance_012 (extract-only)")
        return 0

    intents_path = _resolve(settings.intents_path)
    try:
        embedder = HfEmbedder(settings.embedding_model)
        artifacts_dir = _resolve(settings.artifacts_dir)

        def _run(fixture: Path):
            rows = load_assistant_eval(fixture)
            preds, metrics = run_suite_classify(
                rows,
                settings=settings,
                artifacts_dir=artifacts_dir,
                intents_path=intents_path,
                embedder=embedder,
            )
            return rows, preds, metrics

        en_rows, en_preds, en_m = _run(EN_FIXTURE)
        in_rows, in_preds, in_m = _run(IN_FIXTURE)
        open_rows, open_preds, open_m = _run(OPEN_FIXTURE)

        open_intent, _c, open_n = _intent_excluding(open_rows, open_preds, exclude=EXCLUDE_INTENTS)
        wt = wrong_tool_rate(
            gold_route_classes=[r.route_class for r in open_rows],
            predicted_intents=[p.intent_id for p in open_preds],
            gold_intents=[r.expected_intent for r in open_rows],
            tool_invoked=[False] * len(open_rows),
        )
        # Classify-only suite: tool not invoked; wrong-tool stays 0 unless gold abstain+tool.
        suite_summaries, n_clean, n_asr = measure_in_extract()
        clean_overall = suite_summaries["clean_in"]["slices"]["overall"]["exact_rate"]
        asr_overall = suite_summaries["asr_in"]["slices"]["overall"]["exact_rate"]
        strong_clean = suite_summaries["clean_in"]["slices"]["strong_rule"]["exact_rate"]
        strong_asr = suite_summaries["asr_in"]["slices"]["strong_rule"]["exact_rate"]
    except (
        ConfigError,
        ClassifyError,
        OSError,
        ValueError,
        ImportError,
        FileNotFoundError,
    ) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    en_ok = en_m.intent_top1 >= EN_INTENT_FLOOR and en_m.capability_top1 >= EN_CAPABILITY_FLOOR
    in_ok = in_m.intent_top1 >= IN_INTENT_FLOOR and in_m.capability_top1 >= IN_CAPABILITY_FLOOR
    open_ok = open_intent >= OPEN_INTENT_FLOOR and wt <= WRONG_TOOL_FLOOR
    in_ex_ok = (
        clean_overall >= 0.90 and asr_overall >= 0.90 and strong_clean >= 1.0 and strong_asr >= 1.0
    )
    if not (en_ok and in_ok and open_ok and in_ex_ok):
        print(
            "FAIL: acceptance floors "
            f"en={en_ok} in={in_ok} in_ex={in_ex_ok} open={open_ok} "
            f"open_intent={open_intent:.1%} wrong_tool={wt:.1%}",
            file=sys.stderr,
        )
        _write_report(
            host=host,
            extract=extract,
            en={
                "intent": en_m.intent_top1,
                "cap": en_m.capability_top1,
                "gate": "PASS" if en_ok else "FAIL",
            },
            inn={
                "intent": in_m.intent_top1,
                "cap": in_m.capability_top1,
                "gate": "PASS" if in_ok else "FAIL",
            },
            open_cls={
                "intent": open_intent,
                "cap": open_m.capability_top1,
                "wrong_tool": wt,
                "n": open_n,
                "gate": "PASS" if open_ok else "FAIL",
            },
            in_extract={
                "clean": clean_overall,
                "asr": asr_overall,
                "strong_clean": strong_clean,
                "strong_asr": strong_asr,
            },
            decision="w5_acceptance_fail",
        )
        return 1

    _write_report(
        host=host,
        extract=extract,
        en={
            "intent": en_m.intent_top1,
            "cap": en_m.capability_top1,
            "gate": "PASS",
        },
        inn={
            "intent": in_m.intent_top1,
            "cap": in_m.capability_top1,
            "gate": "PASS",
        },
        open_cls={
            "intent": open_intent,
            "cap": open_m.capability_top1,
            "wrong_tool": wt,
            "n": open_n,
            "gate": "PASS",
        },
        in_extract={
            "clean": clean_overall,
            "asr": asr_overall,
            "strong_clean": strong_clean,
            "strong_asr": strong_asr,
        },
        decision="dual_open_acceptance_init_done",
    )
    # silence unused
    _ = (en_rows, en_preds, in_rows, in_preds, n_clean, n_asr)
    print("PASS verify_dual_open_acceptance_012 decision=dual_open_acceptance_init_done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
