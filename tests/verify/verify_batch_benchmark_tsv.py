"""Verify batch benchmark writes runs + summary TSV (HF skippable; library API)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from intentifier.artifacts import hash_intents_file, save_artifacts_from_bank
from intentifier.batch import make_run_id, run_batch
from intentifier.config import ConfigError, Settings
from intentifier.data.gold import GoldDataError, GoldMap
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.data.sentences import SentenceBank, SentenceDataError
from intentifier.embedders.hf import HfEmbedder

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_INTENTS = REPO_ROOT / "tests" / "fixtures" / "intents_mini.yaml"
FIXTURE_SENTENCES = REPO_ROOT / "tests" / "fixtures" / "sentences_mini.txt"
FIXTURE_GOLD = REPO_ROOT / "tests" / "fixtures" / "sentences_gold_mini.tsv"
_OVERRIDE_KEYS = ("ARTIFACTS_DIR", "RESULTS_DIR", "INTENTS_PATH", "SENTENCES_PATH")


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

    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        enabled = verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    else:
        enabled = settings.verify_hf

    if not enabled:
        print("SKIP verify_batch_benchmark_tsv (VERIFY_HF=0)")
        return 0

    for path in (FIXTURE_INTENTS, FIXTURE_SENTENCES, FIXTURE_GOLD):
        if not path.is_file():
            print(f"FAIL: missing fixture {path}", file=sys.stderr)
            return 1

    saved = {key: os.environ.get(key) for key in _OVERRIDE_KEYS}

    try:
        intent_bank = IntentBank.load(FIXTURE_INTENTS)
        embedder = HfEmbedder(settings.embedding_model)
        intents_hash = hash_intents_file(FIXTURE_INTENTS)

        with tempfile.TemporaryDirectory(prefix="intentifier-batch-") as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            results = tmp_path / "results"
            save_artifacts_from_bank(
                artifacts,
                bank=intent_bank,
                embedder=embedder,
                intents_path=FIXTURE_INTENTS,
                intents_hash=intents_hash,
            )

            os.environ["ARTIFACTS_DIR"] = str(artifacts)
            os.environ["RESULTS_DIR"] = str(results)
            os.environ["INTENTS_PATH"] = str(FIXTURE_INTENTS)
            os.environ["SENTENCES_PATH"] = str(FIXTURE_SENTENCES)

            # Reload Settings so paths pick up env overrides
            batch_settings = Settings.load(env_path)
            sentence_bank = SentenceBank.load(FIXTURE_SENTENCES)
            gold_map = GoldMap.load(FIXTURE_GOLD)

            result = run_batch(
                sentence_bank.sentences,
                batch_settings,
                gold_map=gold_map,
                run_id=make_run_id(),
                artifacts_dir=artifacts,
                intents_path=FIXTURE_INTENTS,
                embedder=embedder,
            )

            runs = result.runs_path
            if not runs.is_file():
                print("FAIL: runs.tsv missing", file=sys.stderr)
                return 1
            run_lines = runs.read_text(encoding="utf-8").splitlines()
            if "predicted_capability" not in run_lines[0]:
                print(
                    f"FAIL: missing predicted_capability in header: {run_lines[0]!r}",
                    file=sys.stderr,
                )
                return 1
            for col in ("embed_ms", "classify_ms", "total_ms", "args_json", "missing_required"):
                if col not in run_lines[0]:
                    print(f"FAIL: missing {col} in header: {run_lines[0]!r}", file=sys.stderr)
                    return 1
            body = run_lines[1:]
            if len(body) < 3:
                print(f"FAIL: expected ≥3 batch rows, got {len(body)}", file=sys.stderr)
                return 1
            if not all("\tbatch\t" in row for row in body):
                print("FAIL: not all rows have input_mode=batch", file=sys.stderr)
                return 1

            summaries = list(results.glob("summary_*.tsv"))
            if len(summaries) != 1:
                print(f"FAIL: expected 1 summary file, got {len(summaries)}", file=sys.stderr)
                return 1
            summary_text = summaries[0].read_text(encoding="utf-8")
            if "__overall__" not in summary_text:
                print("FAIL: summary missing __overall__", file=sys.stderr)
                return 1
            overall_line = next(
                line for line in summary_text.splitlines() if line.startswith("__overall__")
            )
            parts = overall_line.split("\t")
            if len(parts) < 4 or parts[3] == "":
                print(f"FAIL: overall accuracy empty: {overall_line!r}", file=sys.stderr)
                return 1
            accuracy = float(parts[3])
            if not (0.0 < accuracy <= 1.0):
                print(f"FAIL: overall accuracy out of range: {accuracy}", file=sys.stderr)
                return 1

            print(
                f"PASS verify_batch_benchmark_tsv rows={len(body)} "
                f"summary={summaries[0].name} accuracy={accuracy}"
            )
            return 0

    except (
        ConfigError,
        GoldDataError,
        IntentDataError,
        SentenceDataError,
        OSError,
        ValueError,
        ImportError,
    ) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        for key in _OVERRIDE_KEYS:
            if saved[key] is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = saved[key]


if __name__ == "__main__":
    raise SystemExit(main())
