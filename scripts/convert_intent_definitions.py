#!/usr/bin/env python3
"""One-shot: convert legacy intent_definitions .txt dict → data/intents.yaml.

Stdlib only (W0 has no PyYAML). Safe to re-run after editing the source file.
"""

from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path


def load_intent_definitions(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"intent_definitions\s*=\s*(\{.*\})\s*\Z", text, re.DOTALL)
    if not match:
        raise SystemExit(f"Could not find intent_definitions assignment in {path}")
    data = ast.literal_eval(match.group(1))
    if not isinstance(data, dict):
        raise SystemExit("intent_definitions is not a dict")
    return data


def to_document(raw: dict) -> dict:
    intents: dict[str, dict] = {}
    for intent_id, body in raw.items():
        if not isinstance(body, dict):
            raise SystemExit(f"Intent {intent_id!r} body must be a dict")
        description = body.get("description")
        examples = body.get("examples")
        if not isinstance(description, str) or not description.strip():
            raise SystemExit(f"Intent {intent_id!r} missing description")
        if not isinstance(examples, list) or not examples:
            raise SystemExit(f"Intent {intent_id!r} needs a non-empty examples list")
        cleaned: list[str] = []
        seen: set[str] = set()
        for ex in examples:
            if not isinstance(ex, str):
                raise SystemExit(f"Intent {intent_id!r} has non-string example")
            s = ex.strip()
            if not s or s in seen:
                continue
            seen.add(s)
            cleaned.append(s)
        if not cleaned:
            raise SystemExit(f"Intent {intent_id!r} has no usable examples")
        intents[str(intent_id)] = {"description": description.strip(), "examples": cleaned}
    return {"version": 1, "intents": intents}


def yaml_escape(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def dump_intents_yaml(doc: dict) -> str:
    lines = ["version: 1", "intents:"]
    for intent_id, body in doc["intents"].items():
        lines.append(f"  {intent_id}:")
        lines.append(f"    description: {yaml_escape(body['description'])}")
        lines.append("    examples:")
        for ex in body["examples"]:
            lines.append(f"      - {yaml_escape(ex)}")
    lines.append("")
    return "\n".join(lines)


def seed_sentences(doc: dict, limit: int = 40) -> list[str]:
    lines: list[str] = []
    for body in doc["intents"].values():
        for ex in body["examples"]:
            lines.append(ex)
            if len(lines) >= limit:
                return lines
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        type=Path,
        nargs="?",
        default=Path("/home/vigil/Downloads/intent_definitions.txt"),
    )
    parser.add_argument("--intents-out", type=Path, default=Path("data/intents.yaml"))
    parser.add_argument("--sentences-out", type=Path, default=Path("data/sentences.txt"))
    parser.add_argument("--sentence-limit", type=int, default=40)
    args = parser.parse_args()

    doc = to_document(load_intent_definitions(args.source))
    args.intents_out.parent.mkdir(parents=True, exist_ok=True)
    args.intents_out.write_text(dump_intents_yaml(doc), encoding="utf-8")
    sentences = seed_sentences(doc, limit=args.sentence_limit)
    header = (
        "# Probe sentence bank for Intentifier CLI (select / random)\n"
        "# One sentence per line. Blank lines and # comments are ignored at runtime (W1+).\n"
    )
    args.sentences_out.write_text(header + "\n".join(sentences) + "\n", encoding="utf-8")
    print(f"Wrote {args.intents_out} ({len(doc['intents'])} intents)")
    print(f"Wrote {args.sentences_out} ({len(sentences)} sentences)")


if __name__ == "__main__":
    main()
