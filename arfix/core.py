"""
NEXUS Arabic Engine
Arabic shaping and Unicode BiDi processing.
"""

import re
import arabic_reshaper
from bidi.algorithm import get_display

ARABIC_RANGE = re.compile(
    r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]'
)


def has_arabic(text: str) -> bool:
    return bool(ARABIC_RANGE.search(text))


def fix_line(line: str) -> str:
    """Shape Arabic and apply Unicode BiDi visual ordering."""
    if not has_arabic(line):
        return line

    reshaped = arabic_reshaper.reshape(line)
    return get_display(reshaped)


def fix(text: str) -> str:
    """Process text line by line, preserving line breaks."""
    return "\n".join(
        fix_line(line) for line in text.split("\n")
    )
