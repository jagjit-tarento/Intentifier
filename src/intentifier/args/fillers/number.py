"""Number-type filler (volume, temperature, fan level)."""

from __future__ import annotations

import re

from intentifier.args.schema import ArgDef

_WORD_NUMBERS = {
    "zero": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "eleven": "11",
    "twelve": "12",
    "fifteen": "15",
    "twenty": "20",
    "twenty five": "25",
    "thirty": "30",
    "forty": "40",
    "fifty": "50",
    "sixty": "60",
    "seventy": "70",
    "eighty": "80",
    "ninety": "90",
    "hundred": "100",
}

_PERCENT = re.compile(
    r"(?i)(?:set\s+(?:the\s+)?volume\s+to\s+|volume\s+to\s+|to\s+)"
    r"(\d{1,3})\s*(?:%|percent)\b"
)
_DIGIT = re.compile(
    r"(?i)(?:set\s+(?:the\s+)?(?:volume|temperature|temp|fan(?:\s+speed)?)\s+to\s+|"
    r"volume\s+to\s+|temperature\s+to\s+|temp\s+to\s+|fan\s+to\s+(?:level\s+)?|"
    r"set\s+fan\s+to\s+(?:level\s+)?|"
    r"to\s+)"
    r"(\d{1,3})\b"
)
_DEGREES = re.compile(r"(?i)(?:to\s+)?(\d{1,2})\s*degrees?\b")
_WORD = re.compile(
    r"(?i)(?:volume\s+to\s+|set\s+(?:the\s+)?volume\s+to\s+)(fifty|ten|twenty|thirty|forty|"
    r"sixty|seventy|eighty|ninety|hundred|fifteen|twenty five)\b"
)
_LEVEL_N = re.compile(r"(?i)(?:level|fan)\s+(\d{1,2})\b")


def fill_number(text: str, _arg: ArgDef, *, name: str = "") -> str | None:
    del name  # reserved for future name-specific cues
    text = text.strip()
    for pattern in (_PERCENT, _DEGREES, _DIGIT, _LEVEL_N):
        m = pattern.search(text)
        if m:
            return m.group(1)
    m = _WORD.search(text)
    if m:
        key = m.group(1).lower().replace("-", " ")
        return _WORD_NUMBERS.get(key)
    # bare "volume up/down" — no absolute level
    return None
