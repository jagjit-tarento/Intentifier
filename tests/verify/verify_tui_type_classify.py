"""Verify TUI type classify → runs.tsv (HF skippable)."""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from pathlib import Path

from intentifier.artifacts import hash_intents_file, save_artifacts_from_bank
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank
from intentifier.embedders.hf import HfEmbedder
from intentifier.logging_tsv import runs_tsv_path

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "intents_mini.yaml"
PROBE = "How far is Mysore from here?"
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
        print("SKIP verify_tui_type_classify (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    saved = {key: os.environ.get(key) for key in _OVERRIDE_KEYS}

    try:
        bank = IntentBank.load(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        intents_hash = hash_intents_file(FIXTURE)

        with tempfile.TemporaryDirectory(prefix="intentifier-tui-type-") as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            results = tmp_path / "results"
            save_artifacts_from_bank(
                artifacts,
                bank=bank,
                embedder=embedder,
                intents_path=FIXTURE,
                intents_hash=intents_hash,
            )

            os.environ["ARTIFACTS_DIR"] = str(artifacts)
            os.environ["RESULTS_DIR"] = str(results)
            os.environ["INTENTS_PATH"] = str(FIXTURE)

            from .session_helpers import (
                assert_home_session_ready,
                session_from_precompute,
            )

            session = session_from_precompute(
                env_path=env_path,
                embedder=embedder,
                artifacts_dir=artifacts,
                intents_path=FIXTURE,
            )

            async def _run() -> None:
                from intentifier.tui.app import IntentifierApp
                from intentifier.tui.screens.type import TypeScreen

                app = IntentifierApp(session=session)
                async with app.run_test() as pilot:
                    await pilot.pause()
                    assert_home_session_ready(pilot.app)
                    await pilot.press("t")
                    await pilot.pause()
                    screen = pilot.app.screen
                    if not isinstance(screen, TypeScreen):
                        raise AssertionError(f"expected TypeScreen, got {type(screen)!r}")
                    screen.query_one("#probe-input").value = PROBE
                    await pilot.click("#btn-classify")
                    await pilot.app.workers.wait_for_complete()
                    await pilot.pause()
                    status = str(screen.query_one("#type-status").render())
                    if "Done" not in status:
                        raise AssertionError(f"expected Done status, got {status!r}")
                    intent = str(screen.query_one("#result-intent").render())
                    if "predicted_intent:" not in intent:
                        raise AssertionError(f"missing result intent: {intent!r}")
                    capability = str(screen.query_one("#result-capability").render())
                    if "predicted_capability:" not in capability:
                        raise AssertionError(f"missing result capability: {capability!r}")
                    embed_ms = str(screen.query_one("#result-embed-ms").render())
                    if "embed_ms:" not in embed_ms:
                        raise AssertionError(f"missing result embed_ms: {embed_ms!r}")
                    classify_ms = str(screen.query_one("#result-classify-ms").render())
                    if "classify_ms:" not in classify_ms:
                        raise AssertionError(f"missing result classify_ms: {classify_ms!r}")
                    args_label = str(screen.query_one("#result-args").render())
                    if "args:" not in args_label:
                        raise AssertionError(f"missing result args: {args_label!r}")
                    missing_label = str(screen.query_one("#result-missing").render())
                    if "missing_required:" not in missing_label:
                        raise AssertionError(f"missing result missing_required: {missing_label!r}")
                    if "extract_confidence:" not in str(
                        screen.query_one("#result-confidence").render()
                    ):
                        raise AssertionError("missing result confidence")
                    if "route:" not in str(screen.query_one("#result-route").render()):
                        raise AssertionError("missing result route")
                    if "outcome:" not in str(screen.query_one("#result-outcome").render()):
                        raise AssertionError("missing result outcome")
                    if "response:" not in str(screen.query_one("#result-response").render()):
                        raise AssertionError("missing result response")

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
            if len(rows) < 2:
                print(f"FAIL: expected TSV row, got {rows!r}", file=sys.stderr)
                return 1
            if "\ttype\t" not in rows[1]:
                print(f"FAIL: expected input_mode=type in {rows[1]!r}", file=sys.stderr)
                return 1
            if "predicted_capability" not in rows[0]:
                print(f"FAIL: missing predicted_capability in header: {rows[0]!r}", file=sys.stderr)
                return 1
            for col in (
                "embed_ms",
                "classify_ms",
                "total_ms",
                "args_json",
                "missing_required",
                "llm_used",
                "response_text",
            ):
                if col not in rows[0]:
                    print(f"FAIL: missing {col} in header: {rows[0]!r}", file=sys.stderr)
                    return 1
            if PROBE not in rows[1]:
                print(f"FAIL: probe missing from TSV row: {rows[1]!r}", file=sys.stderr)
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

    print("PASS verify_tui_type_classify input_mode=type capability+intent+timing+args")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
