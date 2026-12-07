import unittest

from arfix import fix, fix_line, has_arabic


class TestArabicCore(unittest.TestCase):

    def test_detect_arabic(self):
        self.assertTrue(has_arabic("مرحبا"))
        self.assertFalse(has_arabic("Hello NEXUS"))

    def test_english_unchanged(self):
        text = "Welcome to NEXUS"
        self.assertEqual(fix(text), text)

    def test_arabic_is_processed(self):
        text = "مرحبا بك في NEXUS"
        result = fix(text)
        self.assertNotEqual(result, text)
        self.assertTrue(result)

    def test_mixed_text(self):
        text = "مرحبا NEXUS version 2026"
        result = fix(text)
        self.assertTrue(result)
        self.assertIn("NEXUS", result)
        self.assertIn("2026", result)

    def test_numbers(self):
        text = "الإصدار 2026 جاهز"
        result = fix(text)
        self.assertIn("2026", result)

    def test_empty_text(self):
        self.assertEqual(fix(""), "")

    def test_multiple_lines(self):
        text = "مرحبا\nWelcome\nNEXUS"
        result = fix(text)
        self.assertEqual(len(result.split("\n")), 3)

    def test_fix_line_without_arabic(self):
        text = "Python 3.14"
        self.assertEqual(fix_line(text), text)

    def test_original_data_unchanged(self):
        text = "مرحبا بك في NEXUS"
        original = text[:]
        fix(text)
        self.assertEqual(text, original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
