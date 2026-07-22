"""python -m intentifier — launch Textual TUI."""

from intentifier.tui.app import IntentifierApp


def main() -> None:
    IntentifierApp().run()


if __name__ == "__main__":
    main()
