"""spaCy entity helpers for type fillers (INIT-009)."""

from __future__ import annotations

from typing import Any

_PLACE_LABELS = frozenset({"GPE", "LOC", "FAC"})
_TIME_LABELS = frozenset({"DATE", "TIME"})


def ent_texts(doc: Any, labels: frozenset[str]) -> list[str]:
    return [ent.text.strip() for ent in doc.ents if ent.label_ in labels and ent.text.strip()]


def first_place(doc: Any) -> str | None:
    places = ent_texts(doc, _PLACE_LABELS)
    return places[0] if places else None


def first_time(doc: Any) -> str | None:
    times = ent_texts(doc, _TIME_LABELS)
    return times[0] if times else None


def first_person(doc: Any) -> str | None:
    for ent in doc.ents:
        if ent.label_ == "PERSON" and ent.text.strip():
            return ent.text.strip()
    return None


def pobj_after_prep(doc: Any, preps: frozenset[str]) -> str | None:
    """Return the subtree text of a prepositional object after ``to``/``from``/…"""
    prep_set = {p.lower() for p in preps}
    for token in doc:
        if token.dep_ == "prep" and token.text.lower() in prep_set:
            for child in token.children:
                if child.dep_ == "pobj":
                    span = doc[child.left_edge.i : child.right_edge.i + 1]
                    text = span.text.strip()
                    if text:
                        return text
    return None
