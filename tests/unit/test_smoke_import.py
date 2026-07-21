"""Smoke tests for package scaffold (W0)."""

from intentifier import __version__


def test_package_importable() -> None:
    assert isinstance(__version__, str)
    assert __version__ == "0.1.0"
