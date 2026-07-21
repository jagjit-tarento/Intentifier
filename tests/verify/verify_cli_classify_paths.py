"""Verify CLI type / select / random paths (HF skippable)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from typer.testing import CliRunner

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.centroid import compute_centroids
from intentifier.cli import app
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.embedders.hf import HfEmbedder

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "intents_mini.yaml"
PROBE = "How far is Mysore from here?"
_OVERRIDE_KEYS = ("ARTIFACTS_DIR", "RESULTS_DIR", "INTENTS_PATH", "SENTENCES_PATH")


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

    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        enabled = verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    else:
        enabled = settings.verify_hf

    if not enabled:
        print("SKIP verify_cli_classify_paths (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    runner = CliRunner()
    saved = {key: os.environ.get(key) for key in _OVERRIDE_KEYS}

    try:
        bank = IntentBank.load(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        intent_ids, centroids, counts = compute_centroids(bank, embedder)
        intents_hash = hash_intents_file(FIXTURE)

        with tempfile.TemporaryDirectory(prefix="intentifier-cli-") as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            results = tmp_path / "results"
            sentences = tmp_path / "sentences.txt"
            sentences.write_text(
                f"{PROBE}\nPlay a song on Spotify\nWhat time is it?\n",
                encoding="utf-8",
            )
            save_artifacts(
                artifacts,
                intent_ids=intent_ids,
                centroids=centroids,
                example_counts=counts,
                embedder=embedder,
                intents_path=FIXTURE,
                intents_hash=intents_hash,
                example_count=int(counts.sum()),
            )

            os.environ["ARTIFACTS_DIR"] = str(artifacts)
            os.environ["RESULTS_DIR"] = str(results)
            os.environ["INTENTS_PATH"] = str(FIXTURE)
            os.environ["SENTENCES_PATH"] = str(sentences)

            prev_cwd = Path.cwd()
            try:
                os.chdir(REPO_ROOT)
                modes = [
                    (["type", PROBE], "type"),
                    (["select", "--index", "0"], "select"),
                    (["random", "--seed", "1"], "random"),
                ]
                for args, mode in modes:
                    result = runner.invoke(app, args)
                    if result.exit_code != 0:
                        print(
                            f"FAIL: CLI {mode} exit={result.exit_code} output={result.output!r}",
                            file=sys.stderr,
                        )
                        return 1
            finally:
                os.chdir(prev_cwd)

            tsv = results / "runs.tsv"
            if not tsv.is_file():
                print("FAIL: results/runs.tsv was not created", file=sys.stderr)
                return 1
            lines = tsv.read_text(encoding="utf-8").splitlines()
            if len(lines) < 4:
                print(
                    f"FAIL: expected header + 3 rows, got {len(lines)} lines",
                    file=sys.stderr,
                )
                return 1
            body = lines[1:]
            modes_seen = {row.split("\t")[4] for row in body}
            expected_modes = {"type", "select", "random"}
            if modes_seen != expected_modes:
                print(
                    f"FAIL: expected input_modes {expected_modes}, got {modes_seen}",
                    file=sys.stderr,
                )
                return 1

            print(f"PASS verify_cli_classify_paths rows={len(body)} modes={sorted(modes_seen)}")
            return 0

    except (ConfigError, IntentDataError, OSError, ValueError, ImportError) as exc:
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
