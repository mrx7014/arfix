"""Tests for arfix.cli and the installed command entry points."""

import io
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from arfix import cli
from arfix.core import fix


def test_main_fixes_argument(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["arfix", "مرحبا"])
    cli.main()
    assert capsys.readouterr().out.rstrip("\n") == fix("مرحبا")


def test_main_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["arfix"])
    monkeypatch.setattr(sys, "stdin", io.StringIO("مرحبا"))
    cli.main()
    assert capsys.readouterr().out == fix("مرحبا")


def test_main_no_args_no_stdin_errors(monkeypatch, capsys):
    class _Tty(io.StringIO):
        def isatty(self):
            return True
    monkeypatch.setattr(sys, "argv", ["arfix"])
    monkeypatch.setattr(sys, "stdin", _Tty(""))
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code == 1


def test_run_wrapped_streams_fixed_output(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["smartcat", "python3", "-c", "print('مرحبا')"])
    with pytest.raises(SystemExit) as exc:
        cli.run_wrapped()
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == fix("مرحبا").strip()


def _run_arfix(*args, input_text=None):
    return subprocess.run(["arfix", *args], input=input_text, capture_output=True, text=True, encoding="utf-8")


def test_help_command():
    result = _run_arfix("--help")
    assert result.returncode == 0 and "arfix" in result.stdout


def test_file_input_and_missing_file():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "arabic.txt"
        path.write_text("مرحبا بك في NEXUS", encoding="utf-8")
        assert _run_arfix("-f", str(path)).returncode == 0
        assert _run_arfix("-f", str(Path(tmp) / "missing.txt")).returncode != 0


def test_smartcat_exit_code():
    result = subprocess.run(["smartcat", "false"], capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 1
