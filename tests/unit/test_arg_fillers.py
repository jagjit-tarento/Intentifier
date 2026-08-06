"""Unit tests for type fillers (INIT-008 W3)."""

from __future__ import annotations

from intentifier.args.fillers.clock import fill_clock_or_datetime
from intentifier.args.fillers.number import fill_number
from intentifier.args.fillers.place import fill_place
from intentifier.args.fillers.text import fill_text
from intentifier.args.schema import ArgDef


def _arg(type_: str, name: str = "x") -> ArgDef:
    return ArgDef(name=name, type=type_, required=True)


def test_fill_number_percent() -> None:
    assert fill_number("Set the volume to 50 percent", _arg("number"), name="level") == "50"


def test_fill_number_word_fifty() -> None:
    assert fill_number("Set volume to fifty", _arg("number"), name="level") == "50"


def test_fill_number_degrees() -> None:
    assert (
        fill_number("Set the temperature to 22 degrees", _arg("number"), name="temperature") == "22"
    )


def test_fill_number_volume_up_none() -> None:
    assert fill_number("Volume up", _arg("number"), name="level") is None


def test_fill_place_how_far() -> None:
    assert (
        fill_place("How far is church street from here?", _arg("place"), name="destination")
        == "church street"
    )


def test_fill_place_near_me_none() -> None:
    assert fill_place("Find Tesla nearby", _arg("place"), name="near") is None


def test_fill_text_contact() -> None:
    assert fill_text("Call Neha", _arg("text"), name="contact") == "Neha"


def test_fill_text_contact_digit() -> None:
    assert fill_text("Call 9876543210", _arg("text"), name="contact") == "9876543210"


def test_fill_text_place_type_charging() -> None:
    assert (
        fill_text("Find charging stations near me", _arg("text"), name="place_type")
        == "charging stations"
    )


def test_fill_text_query_tesla() -> None:
    assert fill_text("Find Tesla nearby", _arg("text"), name="query") == "Tesla"


def test_fill_text_music_structured() -> None:
    text = "Play Believer by Imagine Dragons on Spotify"
    assert fill_text(text, _arg("text"), name="track") == "Believer"
    assert fill_text(text, _arg("text"), name="artist") == "Imagine Dragons"
    assert fill_text(text, _arg("text"), name="platform") == "spotify"
    assert fill_text(text, _arg("text"), name="query") is None


def test_fill_text_music_gaana_chalao() -> None:
    text = "gaana chalao Tum Hi Ho"
    assert fill_text(text, _arg("text"), name="track") == "Tum Hi Ho"
    assert fill_text(text, _arg("text"), name="query") is None
    asr = "gaana chalao tum hi ho"
    assert fill_text(asr, _arg("text"), name="track") == "tum hi ho"
    pe = "Spotify pe Believer chalao"
    assert fill_text(pe, _arg("text"), name="track") == "Believer"
    assert fill_text(pe, _arg("text"), name="platform") == "spotify"


def test_fill_text_music_vague_query() -> None:
    text = "Play some jazz"
    assert fill_text(text, _arg("text"), name="track") is None
    assert fill_text(text, _arg("text"), name="query") == "jazz"


def test_fill_clock_tomorrow() -> None:
    assert (
        fill_clock_or_datetime("flights to Delhi tomorrow", _arg("clock_or_datetime")) == "tomorrow"
    )


def test_fill_place_mein_location() -> None:
    assert (
        fill_place("bangalore mein mausam kaisa hai", _arg("place"), name="location") == "bangalore"
    )
    assert (
        fill_place("kal bangalore mein barish hogi kya", _arg("place"), name="location")
        == "bangalore"
    )


def test_fill_place_ke_paas_near() -> None:
    assert (
        fill_place("Cubbon Park ke paas restaurants dikhao", _arg("place"), name="near")
        == "Cubbon Park"
    )


def test_fill_place_ka_traffic_destination() -> None:
    assert (
        fill_place("Whitefield ka traffic kaisa hai", _arg("place"), name="destination")
        == "Whitefield"
    )


def test_fill_text_ko_call_contact() -> None:
    assert fill_text("Neha ko call karo", _arg("text"), name="contact") == "Neha"


def test_fill_text_ke_paas_query() -> None:
    assert (
        fill_text("Cubbon Park ke paas restaurants dikhao", _arg("text"), name="query")
        == "restaurants"
    )


def test_fill_text_kahan_hai_query() -> None:
    assert fill_text("Koramangala kahan hai", _arg("text"), name="query") == "Koramangala"
    assert fill_text("Gandhi Nagar kahan hai", _arg("text"), name="query") == "Gandhi Nagar"
    assert fill_text("nazdeek hospital kahan hai", _arg("text"), name="query") is None


def test_fill_place_nazdeek_does_not_pollute_near() -> None:
    assert fill_place("nazdeek hospital kahan hai", _arg("place"), name="near") is None
    assert fill_text("nazdeek hospital kahan hai", _arg("text"), name="place_type") == "hospital"


def test_fill_clock_kal_subah() -> None:
    assert (
        fill_clock_or_datetime("remind me kal subah", _arg("clock_or_datetime"))
        == "tomorrow morning"
    )
