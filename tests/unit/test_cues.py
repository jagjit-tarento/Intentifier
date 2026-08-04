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


def test_hinglish_distance_cues() -> None:
    assert match_intent_cue("mysore se bangalore kitna door") == (
        "navigation",
        "distance",
    )
    assert match_intent_cue("bangalore se chennai kitna door hai") == (
        "navigation",
        "distance",
    )
    assert match_intent_cue("kitna door hai Cubbon Park") == ("navigation", "distance")


def test_hinglish_navigate_cues() -> None:
    assert match_intent_cue("le chalo Indiranagar") == ("navigation", "navigate_direct")
    assert match_intent_cue("chalo Cubbon Park") == ("navigation", "navigate_direct")
    assert match_intent_cue("mujhe airport le chalo") == ("navigation", "navigate_direct")


def test_hinglish_reminder_cues() -> None:
    assert match_intent_cue("kal subah 7 baje yaad dilana call mom") == (
        "reminders",
        "set_reminder",
    )
    assert match_intent_cue("aaj shaam ko yaad dilana buy milk") == (
        "reminders",
        "set_reminder",
    )


def test_hinglish_music_weather_cues() -> None:
    assert match_intent_cue("gaana chalao Tum Hi Ho") == ("media", "music_play")
    assert match_intent_cue("bangalore mein mausam kaisa hai") == (
        "weather",
        "current_weather",
    )
    assert match_intent_cue("kal bangalore mein barish hogi kya") == (
        "weather",
        "rain_forecast",
    )


def test_open_place_where_is_and_kahan_hai_cues() -> None:
    assert match_intent_cue("where is Gandhi Nagar?") == ("places", "places_search_text")
    assert match_intent_cue("Where is Koramangala?") == ("places", "places_search_text")
    assert match_intent_cue("where's Indiranagar") == ("places", "places_search_text")
    assert match_intent_cue("Gandhi Nagar kahan hai") == ("places", "places_search_text")
    assert match_intent_cue("find Gandhi Nagar near me") == ("places", "places_search_text")
    assert match_intent_cue("nazdeek hospital kahan hai") == (
        "places",
        "places_search_type",
    )
    assert match_intent_cue("where is the nearest hospital?") == (
        "places",
        "places_search_type",
    )
    assert match_intent_cue("Where can I find a petrol pump?") == (
        "places",
        "places_search_type",
    )


def test_no_cue_for_unrelated() -> None:
    assert match_intent_cue("play Believer on Spotify") is None
    assert match_intent_cue("find nearby restaurants") is None
    assert match_intent_cue("Call Priya") is None
    assert match_intent_cue("Neha ko call karo") is None
    assert match_intent_cue("paas mein restaurants dikhao") is None
    assert match_intent_cue("Spotify pe Believer chalao") is None
    # Navigate / distance still win over places kahan hai / where-is
    assert match_intent_cue("how far is Gandhi Nagar") == ("navigation", "distance")
    assert match_intent_cue("Navigate me to Gandhi Nagar") == (
        "navigation",
        "navigate_direct",
    )
    assert match_intent_cue("le chalo Indiranagar") == ("navigation", "navigate_direct")
