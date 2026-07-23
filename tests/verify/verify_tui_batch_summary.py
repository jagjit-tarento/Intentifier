"""Verify TUI batch → runs.tsv + summary (HF skippable)."""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from pathlib import Path

from intentifier.artifacts import hash_intents_file, save_artifacts_from_bank
from intentifier.batch import OVERALL_ID
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank
from intentifier.embedders.hf import HfEmbedder
from intentifier.logging_tsv import runs_tsv_path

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
        print("SKIP verify_tui_batch_summary (VERIFY_HF=0)")
        return 0

    for path in (FIXTURE_INTENTS, FIXTURE_SENTENCES, FIXTURE_GOLD):
        if not path.is_file():
            print(f"FAIL: missing fixture {path}", file=sys.stderr)
            return 1

    saved = {key: os.environ.get(key) for key in _OVERRIDE_KEYS}

    try:
        bank = IntentBank.load(FIXTURE_INTENTS)
        embedder = HfEmbedder(settings.embedding_model)
        intents_hash = hash_intents_file(FIXTURE_INTENTS)

        with tempfile.TemporaryDirectory(prefix="intentifier-tui-batch-") as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            results = tmp_path / "results"
            save_artifacts_from_bank(
                artifacts,
                bank=bank,
                embedder=embedder,
                intents_path=FIXTURE_INTENTS,
                intents_hash=intents_hash,
            )

            os.environ["ARTIFACTS_DIR"] = str(artifacts)
            os.environ["RESULTS_DIR"] = str(results)
            os.environ["INTENTS_PATH"] = str(FIXTURE_INTENTS)
            os.environ["SENTENCES_PATH"] = str(FIXTURE_SENTENCES)

            from .session_helpers import (
                assert_home_session_ready,
                session_from_precompute,
            )

            session = session_from_precompute(
                env_path=env_path,
                embedder=embedder,
                artifacts_dir=artifacts,
                intents_path=FIXTURE_INTENTS,
            )

            async def _run() -> None:
                from intentifier.tui.app import IntentifierApp
                from intentifier.tui.screens.batch import BatchScreen

                app = IntentifierApp(session=session)
                async with app.run_test() as pilot:
                    await pilot.pause()
                    assert_home_session_ready(pilot.app)
                    await pilot.press("b")
                    await pilot.pause()
                    screen = pilot.app.screen
                    if not isinstance(screen, BatchScreen):
                        raise AssertionError(f"expected BatchScreen, got {type(screen)!r}")
                    screen.query_one("#gold-path").value = str(FIXTURE_GOLD)
                    await pilot.click("#btn-run")
                    await pilot.app.workers.wait_for_complete()
                    await pilot.pause()
                    status = str(screen.query_one("#batch-status").render())
                    if "Done" not in status:
                        raise AssertionError(f"expected Done, got {status!r}")
                    summary = str(screen.query_one("#batch-summary").render())
                    if OVERALL_ID not in summary:
                        raise AssertionError(f"missing {OVERALL_ID} in {summary!r}")
                    if "overall_accuracy:" not in summary:
                        raise AssertionError(f"missing overall_accuracy in {summary!r}")

            prev_cwd = Path.cwd()
            try:
                os.chdir(REPO_ROOT)
                asyncio.run(_run())
            finally:
                os.chdir(prev_cwd)

            tsv = runs_tsv_path(results)
            if not tsv.is_file():
                print(f"FAIL: missing {tsv}", file=sys.stderr)
                return 1
            rows = tsv.read_text(encoding="utf-8").splitlines()
            body = rows[1:]
            if len(body) < 3:
                print(f"FAIL: expected ≥3 batch rows, got {len(body)}", file=sys.stderr)
                return 1
            if not all("\tbatch\t" in row for row in body):
                print("FAIL: not all rows have input_mode=batch", file=sys.stderr)
                return 1
            summaries = list(results.glob("summary_*.tsv"))
            if len(summaries) != 1:
                print(f"FAIL: expected 1 summary, got {summaries}", file=sys.stderr)
                return 1
            if OVERALL_ID not in summaries[0].read_text(encoding="utf-8"):
                print(f"FAIL: {OVERALL_ID} missing from summary", file=sys.stderr)
                return 1

    except Exception as exc:  # noqa: BLE001 — verify surfaces any failure
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    print("PASS verify_tui_batch_summary input_mode=batch + summary")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
