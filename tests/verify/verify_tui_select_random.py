"""Verify TUI select + random classify → runs.tsv (HF skippable)."""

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
        print("SKIP verify_tui_select_random (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    saved = {key: os.environ.get(key) for key in _OVERRIDE_KEYS}

    try:
        bank = IntentBank.load(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        intents_hash = hash_intents_file(FIXTURE)

        with tempfile.TemporaryDirectory(prefix="intentifier-tui-sr-") as tmp:
            tmp_path = Path(tmp)
            artifacts = tmp_path / "artifacts"
            results = tmp_path / "results"
            sentences = tmp_path / "sentences.txt"
            sentences.write_text(
                f"{PROBE}\nPlay a song on Spotify\nWhat time is it?\n",
                encoding="utf-8",
            )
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
            os.environ["SENTENCES_PATH"] = str(sentences)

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
                from intentifier.tui.screens.random import RandomScreen
                from intentifier.tui.screens.select import SelectScreen

                app = IntentifierApp(session=session)
                async with app.run_test() as pilot:
                    await pilot.pause()
                    assert_home_session_ready(pilot.app)
                    await pilot.press("s")
                    await pilot.pause()
                    select = pilot.app.screen
                    if not isinstance(select, SelectScreen):
                        raise AssertionError(f"expected SelectScreen, got {type(select)!r}")
                    select.query_one("#sentence-list").highlighted = 0
                    await pilot.click("#btn-classify")
                    await pilot.app.workers.wait_for_complete()
                    await pilot.pause()
                    if "Done" not in str(select.query_one("#select-status").render()):
                        raise AssertionError("select classify did not finish")
                    cap = str(select.query_one("#result-capability").render())
                    if "predicted_capability:" not in cap:
                        raise AssertionError(f"missing select capability: {cap!r}")
                    if "embed_ms:" not in str(select.query_one("#result-embed-ms").render()):
                        raise AssertionError("missing select embed_ms")
                    if "classify_ms:" not in str(select.query_one("#result-classify-ms").render()):
                        raise AssertionError("missing select classify_ms")
                    if "args:" not in str(select.query_one("#result-args").render()):
                        raise AssertionError("missing select args")
                    if "missing_required:" not in str(select.query_one("#result-missing").render()):
                        raise AssertionError("missing select missing_required")
                    if "route:" not in str(select.query_one("#result-route").render()):
                        raise AssertionError("missing select route")
                    if "response:" not in str(select.query_one("#result-response").render()):
                        raise AssertionError("missing select response")

                    await pilot.press("escape")
                    await pilot.pause()
                    await pilot.press("r")
                    await pilot.pause()
                    random_screen = pilot.app.screen
                    if not isinstance(random_screen, RandomScreen):
                        raise AssertionError(f"expected RandomScreen, got {type(random_screen)!r}")
                    random_screen.query_one("#seed-input").value = "1"
                    await pilot.click("#btn-classify")
                    await pilot.app.workers.wait_for_complete()
                    await pilot.pause()
                    if "Done" not in str(random_screen.query_one("#random-status").render()):
                        raise AssertionError("random classify did not finish")
                    cap = str(random_screen.query_one("#result-capability").render())
                    if "predicted_capability:" not in cap:
                        raise AssertionError(f"missing random capability: {cap!r}")
                    if "embed_ms:" not in str(random_screen.query_one("#result-embed-ms").render()):
                        raise AssertionError("missing random embed_ms")
                    if "classify_ms:" not in str(
                        random_screen.query_one("#result-classify-ms").render()
                    ):
                        raise AssertionError("missing random classify_ms")
                    if "args:" not in str(random_screen.query_one("#result-args").render()):
                        raise AssertionError("missing random args")
                    if "missing_required:" not in str(
                        random_screen.query_one("#result-missing").render()
                    ):
                        raise AssertionError("missing random missing_required")
                    if "route:" not in str(random_screen.query_one("#result-route").render()):
                        raise AssertionError("missing random route")
                    if "response:" not in str(random_screen.query_one("#result-response").render()):
                        raise AssertionError("missing random response")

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
            if len(rows) < 3:
                print(f"FAIL: expected ≥2 data rows, got {rows!r}", file=sys.stderr)
                return 1
            if "predicted_capability" not in rows[0]:
                print(f"FAIL: missing predicted_capability in header: {rows[0]!r}", file=sys.stderr)
                return 1
            for col in ("embed_ms", "classify_ms", "total_ms", "args_json", "missing_required"):
                if col not in rows[0]:
                    print(f"FAIL: missing {col} in header: {rows[0]!r}", file=sys.stderr)
                    return 1
            modes = set()
            for row in rows[1:]:
                parts = row.split("\t")
                if len(parts) > 4:
                    modes.add(parts[4])
            if modes != {"select", "random"}:
                print(
                    f"FAIL: expected select+random modes, got {modes!r} rows={rows!r}",
                    file=sys.stderr,
                )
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

    print("PASS verify_tui_select_random modes=select,random timing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
