"""Regression tests for shaping and mixed-direction text."""

from arfix import fix, fix_line, has_arabic


def _has_presentation_forms(text):
    return any(0xFB50 <= ord(ch) <= 0xFDFF or 0xFE70 <= ord(ch) <= 0xFEFF for ch in text)


def test_has_arabic_true():
    assert has_arabic("مرحبا")


def test_has_arabic_false():
    assert not has_arabic("hello world 123")


def test_non_arabic_line_untouched():
    assert fix_line("just plain english, 42% of it.") == "just plain english, 42% of it."


def test_pure_arabic_is_shaped_and_reversed():
    out = fix("مرحبا")
    assert _has_presentation_forms(out)
    assert out != "مرحبا"


def test_mixed_line_keeps_url_intact():
    out = fix('وش المقصود بس "عليه متاح في ksaonline.com"؟')
    assert "ksaonline.com" in out


def test_digits_not_reversed():
    assert "1234" in fix("مرحبا 1234")


def test_english_fragments_keep_order():
    out = fix("Notes, and lists: مرحبا بالعالم. Done.")
    assert out.startswith("Notes, and lists:")
    assert out.endswith(". Done.")


def test_latin_run_not_reversed_in_rtl_line():
    assert "hello world" in fix("مرحبا hello world")


def test_fix_is_idempotent():
    src = "وش المقصود بس ksaonline.com؟"
    once = fix(src)
    assert fix(once) == once


def test_fix_idempotent_mixed():
    once = fix("Notes: مرحبا. Done.")
    assert fix(once) == once


def test_multiple_lines_and_original_unchanged():
    src = "مرحبا\n\nhello"
    out = fix(src)
    assert out.split("\n")[1] == ""
    assert out.split("\n")[2] == "hello"
    original = "مرحبا بك في NEXUS"
    assert fix(original) and original == "مرحبا بك في NEXUS"


def test_mixed_text_preserves_latin_and_numbers():
    out = fix("مرحبا NEXUS version 2026")
    assert "NEXUS" in out and "2026" in out


def test_empty_text():
    assert fix("") == ""
