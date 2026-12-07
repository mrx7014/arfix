import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestCLI(unittest.TestCase):

    def run_arfix(self, *args, input_text=None):
        return subprocess.run(
            ["arfix", *args],
            input=input_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_help(self):
        result = self.run_arfix("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("arfix", result.stdout)

    def test_direct_text(self):
        result = self.run_arfix("مرحبا", "NEXUS")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.strip())

    def test_english_text(self):
        result = self.run_arfix("Hello NEXUS")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "Hello NEXUS")

    def test_stdin(self):
        result = self.run_arfix(input_text="مرحبا بك في NEXUS")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.strip())

    def test_file_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "arabic.txt"
            path.write_text("مرحبا بك في NEXUS", encoding="utf-8")

            result = self.run_arfix("-f", str(path))

            self.assertEqual(result.returncode, 0)
            self.assertTrue(result.stdout.strip())

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.txt"
            result = self.run_arfix("-f", str(path))

            self.assertNotEqual(result.returncode, 0)


class TestSmartcat(unittest.TestCase):

    def test_english_output(self):
        result = subprocess.run(
            ["smartcat", "echo", "Hello NEXUS"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "Hello NEXUS")

    def test_arabic_output(self):
        result = subprocess.run(
            ["smartcat", "echo", "مرحبا بك في NEXUS"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.strip())

    def test_command_exit_code(self):
        result = subprocess.run(
            ["smartcat", "false"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
