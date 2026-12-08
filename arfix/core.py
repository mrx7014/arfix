"""
NEXUS Arabic Engine
Arabic shaping and Unicode BiDi processing.
"""

import re
import arabic_reshaper

ARABIC_RANGE = re.compile(
    r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]"
)

# Presentation forms only. Their presence means the text has already been
# shaped by a previous arfix pass, so it must not be processed again.
PRESENTATION_FORMS = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")

_RTL = "R"
_LTR = "L"
_NEUTRAL = "N"


def has_arabic(text: str) -> bool:
    return bool(ARABIC_RANGE.search(text))


def _char_dir(ch: str) -> str:
    """Classify a reshaped character by display direction."""
    if ch.isdigit():
        return _LTR
    if ARABIC_RANGE.match(ch):
        return _RTL
    if ch.isalpha():
        return _LTR
    return _NEUTRAL


def _base_direction(dirs) -> str:
    """Return the direction of the first strong character, defaulting LTR."""
    for direction in dirs:
        if direction != _NEUTRAL:
            return direction
    return _LTR


def _resolve_neutrals(dirs, base: str):
    """Resolve neutral runs against matching neighbours or paragraph base."""
    resolved = list(dirs)
    i = 0
    while i < len(resolved):
        if resolved[i] != _NEUTRAL:
            i += 1
            continue
        j = i
        while j < len(resolved) and resolved[j] == _NEUTRAL:
            j += 1
        prev = resolved[i - 1] if i else None
        nxt = resolved[j] if j < len(resolved) else None
        direction = prev if prev is not None and prev == nxt else base
        resolved[i:j] = [direction] * (j - i)
        i = j
    return resolved


def _reorder(text: str, dirs, base: str) -> str:
    """Produce terminal-friendly visual order without reversing Latin runs."""
    runs = []
    current_direction = dirs[0]
    current = text[0]
    for char, direction in zip(text[1:], dirs[1:]):
        if direction == current_direction:
            current += char
        else:
            runs.append((current_direction, current))
            current_direction, current = direction, char
    runs.append((current_direction, current))

    if base == _RTL:
        runs.reverse()
    return "".join(chunk[::-1] if direction == _RTL else chunk
                   for direction, chunk in runs)


def fix_line(line: str) -> str:
    """Shape Arabic and apply terminal-friendly BiDi visual ordering."""
    if not has_arabic(line):
        return line
    if PRESENTATION_FORMS.search(line):
        return line

    reshaped = arabic_reshaper.reshape(line)
    dirs = [_char_dir(char) for char in reshaped]
    if not dirs:
        return reshaped
    base = _base_direction(dirs)
    return _reorder(reshaped, _resolve_neutrals(dirs, base), base)


def fix(text: str) -> str:
    """Process text line by line, preserving line breaks."""
    return "\n".join(fix_line(line) for line in text.split("\n"))
