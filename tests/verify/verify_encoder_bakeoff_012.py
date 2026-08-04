"""Skip-or-pass multilingual encoder bake-off (INIT-012 W4).

Does not mutate INIT-008 ``verify_embedder_bakeoff`` or its report.
"""

from __future__ import annotations

import json
import os
import platform
import resource
import sys
import tempfile
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from intentifier.artifacts import hash_intents_file, load_artifacts, save_artifacts_from_bank
from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.embedders.hf import HfEmbedder
from intentifier.eval.assistant_suite import load_assistant_eval, run_suite_classify
from intentifier.eval.encoder_promote import (
    BASELINE_MODEL,
    CANDIDATE_MODEL,
    DECISION_PROMOTE,
    DECISION_REMAIN,
    LATENCY_MEAN_MULT,
    LATENCY_P95_MULT,
    OPEN_PLACE_INTENT_HOLD,
    RSS_BUDGET_MIB,
    decide_encoder_default,
    open_place_intent_floor,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
EN_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"
IN_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_in.tsv"
OPEN_FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_open_place.tsv"
REPORT_PATH = (
    REPO_ROOT / "docs" / "specification" / "reports" / "Embedder-Bakeoff-INIT-INTENTIFIER-012-W4.md"
)
RAW_JSON_PATH = REPO_ROOT / "results" / "encoder_bakeoff_012_raw.json"

MODELS = (BASELINE_MODEL, CANDIDATE_MODEL)


def _hf_enabled(settings: Settings) -> bool:
    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        return verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    return settings.verify_hf


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO_ROOT / path


def _peak_rss_mib() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def _evaluate_model(
    *,
    settings: Settings,
    model_id: str,
    en_rows: list,
    in_rows: list,
    open_rows: list,
    intents_path: Path,
    bank: IntentBank,
) -> dict:
    model_settings = replace(settings, embedding_model=model_id)
    embedder = HfEmbedder(model_id)

    reuse_dir = _resolve(settings.artifacts_dir)
    artifacts_dir: Path
    tmp_ctx = None
    try:
        can_reuse = False
        if reuse_dir.is_dir() and (reuse_dir / "meta.json").is_file():
            try:
                bundle = load_artifacts(reuse_dir)
                meta = bundle.meta
                can_reuse = (
                    meta.get("embedding_model") == model_id
                    and meta.get("embedder") == model_settings.embedder
                    and meta.get("intents_hash") == hash_intents_file(intents_path)
                )
            except (OSError, ValueError, FileNotFoundError):
                can_reuse = False

        if can_reuse:
            artifacts_dir = reuse_dir
            print(f"  reusing artifacts at {artifacts_dir}")
        else:
            slug = model_id.rsplit("/", maxsplit=1)[-1]
            tmp_ctx = tempfile.TemporaryDirectory(prefix=f"intentifier-012-bakeoff-{slug}-")
            artifacts_dir = Path(tmp_ctx.name)
            print(f"  precomputing centroids → {artifacts_dir}")
            save_artifacts_from_bank(
                artifacts_dir,
                bank=bank,
                embedder=embedder,
                intents_path=intents_path,
                intents_hash=hash_intents_file(intents_path),
            )

        suite_metrics: dict[str, object] = {}
        for name, rows in (
            ("en", en_rows),
            ("in", in_rows),
            ("open_place", open_rows),
        ):
            print(f"  suite={name} n={len(rows)}")
            _preds, metrics = run_suite_classify(
                rows,
                settings=model_settings,
                artifacts_dir=artifacts_dir,
                intents_path=intents_path,
                embedder=embedder,
            )
            suite_metrics[name] = metrics
            print(
                f"    intent={metrics.intent_top1:.1%} cap={metrics.capability_top1:.1%} "
                f"embed_ms mean={metrics.embed_ms_mean:.1f} p95={metrics.embed_ms_p95:.1f}"
            )
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()

    en_m = suite_metrics["en"]
    in_m = suite_metrics["in"]
    op_m = suite_metrics["open_place"]
    # Latency gate uses EN suite timings (canonical largest suite; same host).
    return {
        "model_id": model_id,
        "en_n": en_m.n,
        "en_intent_top1": en_m.intent_top1,
        "en_capability_top1": en_m.capability_top1,
        "in_n": in_m.n,
        "in_intent_top1": in_m.intent_top1,
        "in_capability_top1": in_m.capability_top1,
        "open_place_n": op_m.n,
        "open_place_intent_top1": op_m.intent_top1,
        "open_place_capability_top1": op_m.capability_top1,
        "embed_ms_mean": en_m.embed_ms_mean,
        "embed_ms_p50": en_m.embed_ms_p50,
        "embed_ms_p95": en_m.embed_ms_p95,
        "en_embed_ms_mean": en_m.embed_ms_mean,
        "en_embed_ms_p95": en_m.embed_ms_p95,
        "in_embed_ms_mean": in_m.embed_ms_mean,
        "in_embed_ms_p95": in_m.embed_ms_p95,
        "open_place_embed_ms_mean": op_m.embed_ms_mean,
        "open_place_embed_ms_p95": op_m.embed_ms_p95,
    }


def _fmt_pct(rate: float) -> str:
    return f"{rate * 100:.1f}%"


def _write_report(
    *,
    results: list[dict],
    decision: str,
    reason: str,
    peak_rss_mib: float | None,
    host: str,
) -> None:
    by_model = {r["model_id"]: r for r in results}
    baseline = by_model[BASELINE_MODEL]
    candidate = by_model[CANDIDATE_MODEL]
    op_floor = open_place_intent_floor(float(baseline["open_place_intent_top1"]))

    lines = [
        "---",
        "goal: INIT-INTENTIFIER-012 W4 multilingual encoder bake-off",
        "initiative: INIT-INTENTIFIER-012",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suites: assistant_eval.tsv; assistant_eval_in.tsv; assistant_eval_open_place.tsv",
        f"decision: {decision}",
        "---",
        "",
        "# Embedder bake-off — INIT-INTENTIFIER-012 W4",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        f"**Baseline:** `{BASELINE_MODEL}`",
        f"**Candidate:** `{CANDIDATE_MODEL}`",
        "",
        "## Gates (locked)",
        "",
        "- EN intent ≥ **90%** / capability ≥ **92%**",
        "- IN intent ≥ **80%** / capability ≥ **85%**",
        (
            f"- Open-place intent ≥ **min({OPEN_PLACE_INTENT_HOLD:.1%}, "
            f"MiniLM same-run)** (this run floor = {_fmt_pct(op_floor)})"
        ),
        (
            f"- Mean / p95 `embed_ms` (EN suite) ≤ **{LATENCY_MEAN_MULT}×** / "
            f"**{LATENCY_P95_MULT}×** MiniLM"
        ),
        f"- Peak RSS ≤ **{RSS_BUDGET_MIB:.0f} MiB**",
        "- Absolute p95 ≤ 150 ms: **report-only** (not sole disqualify)",
        "",
        "## Results",
        "",
        "### EN (`assistant_eval.tsv`)",
        "",
        "| Model | Intent | Cap | embed_ms mean | p50 | p95 |",
        "|-------|-------:|----:|--------------:|----:|----:|",
    ]
    for mid in MODELS:
        r = by_model[mid]
        lines.append(
            "| `{mid}` | {intent} | {cap} | {mean:.1f} | {p50:.1f} | {p95:.1f} |".format(
                mid=mid,
                intent=_fmt_pct(float(r["en_intent_top1"])),
                cap=_fmt_pct(float(r["en_capability_top1"])),
                mean=float(r["en_embed_ms_mean"] or 0),
                p50=float(r["embed_ms_p50"] or 0),
                p95=float(r["en_embed_ms_p95"] or 0),
            )
        )

    lines.extend(
        [
            "",
            "### IN (`assistant_eval_in.tsv`)",
            "",
            "| Model | Intent | Cap | embed_ms mean | p95 |",
            "|-------|-------:|----:|--------------:|----:|",
        ]
    )
    for mid in MODELS:
        r = by_model[mid]
        lines.append(
            "| `{mid}` | {intent} | {cap} | {mean:.1f} | {p95:.1f} |".format(
                mid=mid,
                intent=_fmt_pct(float(r["in_intent_top1"])),
                cap=_fmt_pct(float(r["in_capability_top1"])),
                mean=float(r["in_embed_ms_mean"] or 0),
                p95=float(r["in_embed_ms_p95"] or 0),
            )
        )

    lines.extend(
        [
            "",
            "### Open-place (`assistant_eval_open_place.tsv`)",
            "",
            "| Model | Intent | Cap | embed_ms mean | p95 |",
            "|-------|-------:|----:|--------------:|----:|",
        ]
    )
    for mid in MODELS:
        r = by_model[mid]
        lines.append(
            "| `{mid}` | {intent} | {cap} | {mean:.1f} | {p95:.1f} |".format(
                mid=mid,
                intent=_fmt_pct(float(r["open_place_intent_top1"])),
                cap=_fmt_pct(float(r["open_place_capability_top1"])),
                mean=float(r["open_place_embed_ms_mean"] or 0),
                p95=float(r["open_place_embed_ms_p95"] or 0),
            )
        )

    base_mean = float(baseline["embed_ms_mean"] or 0)
    base_p95 = float(baseline["embed_ms_p95"] or 0)
    cand_mean = float(candidate["embed_ms_mean"] or 0)
    cand_p95 = float(candidate["embed_ms_p95"] or 0)
    lat_ok = (
        cand_mean <= LATENCY_MEAN_MULT * base_mean and cand_p95 <= LATENCY_P95_MULT * base_p95
        if base_mean > 0 and base_p95 > 0
        else False
    )
    abs_note = (
        f"MiniLM EN p95={base_p95:.1f} ms; candidate p95={cand_p95:.1f} ms "
        "(absolute ≤150 ms is report-only)."
    )
    rss_line = (
        f"**Peak RSS:** {peak_rss_mib:.1f} MiB (budget ≤ {RSS_BUDGET_MIB:.0f} MiB)"
        if peak_rss_mib is not None
        else "**Peak RSS:** not recorded"
    )

    default_model = CANDIDATE_MODEL if decision == DECISION_PROMOTE else BASELINE_MODEL
    lines.extend(
        [
            "",
            "## Latency / RSS",
            "",
            f"- Relative latency OK: **{'yes' if lat_ok else 'no'}** "
            f"(candidate mean {cand_mean:.1f} / MiniLM {base_mean:.1f}; "
            f"p95 {cand_p95:.1f} / {base_p95:.1f})",
            f"- {abs_note}",
            f"- {rss_line}",
            "",
            "## Decision",
            "",
            f"**Decision:** `{decision}`",
            "",
            f"**Default embedder:** `{default_model}`",
            "",
            f"**Reason:** {reason}",
            "",
            "`.env.example` / committed artifacts updated **only if** decision is promote.",
            "",
            "INIT-008 Embedder-Bakeoff and INIT-011 Dual-Acceptance reports left untouched.",
            "",
        ]
    )
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT_PATH.relative_to(REPO_ROOT)}")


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
        print("SKIP verify_encoder_bakeoff_012 (VERIFY_HF=0)")
        return 0

    for path in (EN_FIXTURE, IN_FIXTURE, OPEN_FIXTURE):
        if not path.is_file():
            print(f"FAIL: missing fixture {path}", file=sys.stderr)
            return 1

    intents_path = _resolve(settings.intents_path)
    try:
        en_rows = load_assistant_eval(EN_FIXTURE)
        in_rows = load_assistant_eval(IN_FIXTURE)
        open_rows = load_assistant_eval(OPEN_FIXTURE)
        bank = IntentBank.load(intents_path)
        results: list[dict] = []
        for model_id in MODELS:
            print(f"bake-off model={model_id}")
            results.append(
                _evaluate_model(
                    settings=settings,
                    model_id=model_id,
                    en_rows=en_rows,
                    in_rows=in_rows,
                    open_rows=open_rows,
                    intents_path=intents_path,
                    bank=bank,
                )
            )
        peak_rss = _peak_rss_mib()
        by_model = {r["model_id"]: r for r in results}
        decision, reason = decide_encoder_default(
            candidate_available=True,
            baseline=by_model[BASELINE_MODEL],
            candidate=by_model[CANDIDATE_MODEL],
            peak_rss_mib=peak_rss,
        )
    except (
        ConfigError,
        IntentDataError,
        ClassifyError,
        OSError,
        ValueError,
        ImportError,
        FileNotFoundError,
    ) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    host = platform.node() or "unknown"
    _write_report(
        results=results,
        decision=decision,
        reason=reason,
        peak_rss_mib=peak_rss,
        host=host,
    )

    RAW_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_JSON_PATH.write_text(
        json.dumps(
            {
                "host": host,
                "results": results,
                "decision": decision,
                "reason": reason,
                "peak_rss_mib": peak_rss,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    assert decision in {DECISION_PROMOTE, DECISION_REMAIN}
    print(f"PASS verify_encoder_bakeoff_012 decision={decision!r} ({reason})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
