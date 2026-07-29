"""Skip-or-pass HF embedder bake-off on assistant_eval (INIT-008 W1)."""

from __future__ import annotations

import json
import os
import platform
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

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"
REPORT_PATH = (
    REPO_ROOT / "docs" / "specification" / "reports" / "Embedder-Bakeoff-INIT-INTENTIFIER-008.md"
)
RAW_JSON_PATH = REPO_ROOT / "results" / "embedder_bakeoff_raw.json"

BASELINE_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CANDIDATES = (
    BASELINE_MODEL,
    "BAAI/bge-small-en-v1.5",
    "thenlper/gte-small",
)

# Locked plan gates (Implementation-Plan W1).
LATENCY_MEAN_MULT = 1.5
LATENCY_P95_MAX_MS = 150.0
ACCURACY_DELTA_PP = 2.0


def _hf_enabled(settings: Settings) -> bool:
    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        return verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    return settings.verify_hf


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO_ROOT / path


def _evaluate_model(
    *,
    settings: Settings,
    model_id: str,
    rows: list,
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
            tmp_ctx = tempfile.TemporaryDirectory(prefix=f"intentifier-bakeoff-{slug}-")
            artifacts_dir = Path(tmp_ctx.name)
            print(f"  precomputing centroids → {artifacts_dir}")
            save_artifacts_from_bank(
                artifacts_dir,
                bank=bank,
                embedder=embedder,
                intents_path=intents_path,
                intents_hash=hash_intents_file(intents_path),
            )

        _preds, metrics = run_suite_classify(
            rows,
            settings=model_settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents_path,
            embedder=embedder,
        )
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()

    return {
        "model_id": model_id,
        "n": metrics.n,
        "capability_top1": metrics.capability_top1,
        "intent_top1": metrics.intent_top1,
        "capability_correct": metrics.capability_correct,
        "intent_correct": metrics.intent_correct,
        "embed_ms_p50": metrics.embed_ms_p50,
        "embed_ms_p95": metrics.embed_ms_p95,
        "embed_ms_mean": metrics.embed_ms_mean,
    }


def _decide(results: list[dict]) -> dict:
    by_model = {r["model_id"]: r for r in results}
    baseline = by_model[BASELINE_MODEL]
    base_intent = float(baseline["intent_top1"])
    base_mean = float(baseline["embed_ms_mean"] or 0.0)

    decisions = []
    winner = BASELINE_MODEL
    winner_reason = "baseline keep (default)"

    for r in results:
        mid = r["model_id"]
        mean_ms = float(r["embed_ms_mean"] or 0.0)
        p95_ms = float(r["embed_ms_p95"] or 0.0)
        intent = float(r["intent_top1"])
        delta_pp = (intent - base_intent) * 100.0

        latency_ok = mean_ms <= LATENCY_MEAN_MULT * base_mean and p95_ms <= LATENCY_P95_MAX_MS
        accuracy_ok = delta_pp >= ACCURACY_DELTA_PP
        promote = mid != BASELINE_MODEL and latency_ok and accuracy_ok

        decisions.append(
            {
                "model_id": mid,
                "delta_pp": delta_pp,
                "latency_ok": latency_ok,
                "accuracy_ok": accuracy_ok,
                "promote_eligible": promote,
            }
        )
        if promote and (winner == BASELINE_MODEL or intent > by_model[winner]["intent_top1"]):
            winner = mid
            winner_reason = f"promote: intent +{delta_pp:.2f} pp vs MiniLM and latency gate passed"

    if winner == BASELINE_MODEL:
        winner_reason = (
            "keep MiniLM — no candidate met +2 pp intent top-1 and latency gate; "
            "prefer bank/extract (W2+)"
        )

    return {
        "default_model": winner,
        "reason": winner_reason,
        "candidates": decisions,
    }


def _write_report(results: list[dict], decision: dict, host: str) -> None:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "---",
        "goal: INIT-INTENTIFIER-008 W1 embedder bake-off",
        "initiative: INIT-INTENTIFIER-008",
        f"date: {datetime.now(UTC).date().isoformat()}",
        f"host: {host}",
        "suite: tests/fixtures/assistant_eval.tsv",
        "---",
        "",
        "# Embedder bake-off — INIT-INTENTIFIER-008 W1",
        "",
        f"**Host:** `{host}` (`{platform.platform()}`)",
        f"**Suite:** `{FIXTURE.relative_to(REPO_ROOT)}` ({results[0]['n']} rows)",
        "",
        "## Gates (locked)",
        "",
        f"- Mean `embed_ms` ≤ **{LATENCY_MEAN_MULT}×** MiniLM",
        f"- p95 `embed_ms` ≤ **{LATENCY_P95_MAX_MS} ms**",
        (
            f"- Promote only if intent top-1 ≥ MiniLM "
            f"**+{ACCURACY_DELTA_PP} pp** (absolute) and latency OK"
        ),
        "",
        "## Results",
        "",
        (
            "| Model | Intent top-1 | Cap top-1 | embed_ms mean | p50 | p95 | "
            "Δ pp vs MiniLM | Latency OK |"
        ),
        (
            "|-------|-------------:|----------:|--------------:|----:|----:|"
            "---------------:|:----------:|"
        ),
    ]
    base_intent = next(r["intent_top1"] for r in results if r["model_id"] == BASELINE_MODEL)
    base_mean = next(
        float(r["embed_ms_mean"] or 0) for r in results if r["model_id"] == BASELINE_MODEL
    )
    for r in results:
        delta = (float(r["intent_top1"]) - float(base_intent)) * 100.0
        mean_ms = float(r["embed_ms_mean"] or 0)
        p95 = float(r["embed_ms_p95"] or 0)
        lat_ok = mean_ms <= LATENCY_MEAN_MULT * base_mean and p95 <= LATENCY_P95_MAX_MS
        lines.append(
            "| `{mid}` | {intent:.1%} | {cap:.1%} | {mean:.1f} | {p50:.1f} | {p95:.1f} | "
            "{delta:+.2f} | {lat} |".format(
                mid=r["model_id"],
                intent=r["intent_top1"],
                cap=r["capability_top1"],
                mean=mean_ms,
                p50=float(r["embed_ms_p50"] or 0),
                p95=p95,
                delta=delta,
                lat="yes" if lat_ok else "no",
            )
        )

    lines.extend(
        [
            "",
            "## Decision",
            "",
            f"**Default embedder:** `{decision['default_model']}`",
            "",
            f"**Reason:** {decision['reason']}",
            "",
            "`.env.example` / committed artifacts updated **only if** default ≠ MiniLM.",
            "",
        ]
    )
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
        print("SKIP verify_embedder_bakeoff (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    intents_path = _resolve(settings.intents_path)
    try:
        rows = load_assistant_eval(FIXTURE)
        bank = IntentBank.load(intents_path)
        results: list[dict] = []
        for model_id in CANDIDATES:
            print(f"bake-off model={model_id}")
            results.append(
                _evaluate_model(
                    settings=settings,
                    model_id=model_id,
                    rows=rows,
                    intents_path=intents_path,
                    bank=bank,
                )
            )
            r = results[-1]
            print(
                f"  intent_top1={r['intent_top1']:.1%} "
                f"cap_top1={r['capability_top1']:.1%} "
                f"embed_ms mean={r['embed_ms_mean']:.1f} p95={r['embed_ms_p95']:.1f}"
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

    decision = _decide(results)
    host = platform.node() or "unknown"
    _write_report(results, decision, host)

    RAW_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_JSON_PATH.write_text(
        json.dumps({"host": host, "results": results, "decision": decision}, indent=2),
        encoding="utf-8",
    )

    print(
        f"PASS verify_embedder_bakeoff default={decision['default_model']!r} ({decision['reason']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
