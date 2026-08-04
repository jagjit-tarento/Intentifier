"""Response template helpers (INIT-007 W5)."""

from __future__ import annotations

from intentifier.response import (
    format_abstain_message,
    format_ask_message,
    format_direct_response,
    format_knowledge_phrase,
    format_phrase,
)


def test_format_direct_response() -> None:
    assert (
        format_direct_response("navigation.distance", {"destination": "Mysore"})
        == 'Invoked navigation.distance with {"destination":"Mysore"}'
    )


def test_format_ask_message() -> None:
    assert format_ask_message(("query", "artist")) == "Missing required: query;artist"


def test_format_ask_message_with_place_candidates() -> None:
    msg = format_ask_message(
        ("destination",),
        ("Gandhi Nagar (Bengaluru)", "Gandhi Nagar (Delhi)"),
    )
    assert msg.startswith("Missing required: destination")
    assert "did you mean:" in msg
    assert "Gandhi Nagar (Bengaluru)" in msg


def test_format_abstain_message() -> None:
    assert format_abstain_message() == "Weak match — please rephrase"


def test_format_knowledge_phrase() -> None:
    assert (
        format_knowledge_phrase("trivia", {"query": "science"}, "Give me a fact")
        == "Knowledge (trivia): science"
    )


def test_format_phrase() -> None:
    assert (
        format_phrase("media.play", {"query": "jazz"}, {"ok": True})
        == 'Completed media.play with {"query":"jazz"}'
    )
