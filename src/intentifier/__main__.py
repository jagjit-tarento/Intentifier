"""python -m intentifier — launch Textual TUI."""

from __future__ import annotations

import sys

from intentifier.config import ConfigError, Settings
from intentifier.tui.app import IntentifierApp


def main() -> None:
    try:
        settings = Settings.load()
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    IntentifierApp(preload=settings.tui_preload).run()


if __name__ == "__main__":
    main()
