"""python -m intentifier — launch Textual TUI."""

from __future__ import annotations

import sys

from intentifier.config import ConfigError, Settings
from intentifier.tui.app import boot_tui


def main() -> None:
    try:
        settings = Settings.load()
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    boot_tui(settings)


if __name__ == "__main__":
    main()
