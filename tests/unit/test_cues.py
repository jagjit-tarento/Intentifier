"""High-precision lexical intent cues."""

from __future__ import annotations

from intentifier.cues import match_intent_cue


def test_distance_cues() -> None:
    assert match_intent_cue("how far church street") == ("navigation", "distance")
    assert match_intent_cue("How far is church street") == ("navigation", "distance")
    assert match_intent_cue("how far is church street from here") == (
        "navigation",
        "distance",
    )
    assert match_intent_cue("What's the distance to the airport") == (
        "navigation",
        "distance",
    )


def test_navigate_cues() -> None:
    assert match_intent_cue("lets go koramangala") == ("navigation", "navigate_direct")
    assert match_intent_cue("take me koramangala") == ("navigation", "navigate_direct")
    assert match_intent_cue("navigate me to the airport") == (
        "navigation",
        "navigate_direct",
    )


def test_reminder_cue() -> None:
    assert match_intent_cue("remind me to call mom tomorrow") == (
        "reminders",
        "set_reminder",
    )


def test_no_cue_for_unrelated() -> None:
    assert match_intent_cue("play Believer on Spotify") is None
    assert match_intent_cue("find nearby restaurants") is None
    assert match_intent_cue("Call Priya") is None
