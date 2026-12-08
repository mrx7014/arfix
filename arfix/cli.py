"""
arfix.cli - command-line entry points: `arfix` and `smartcat`.

Argument parsing lives here, separate from the fixing logic in
arfix.core and the removal logic in arfix.uninstall.
"""

import sys
import subprocess

from arfix.core import fix, fix_line
from arfix.uninstall import uninstall_self

HELP_TEXT = """\
arfix - Fix Arabic text rendering (reshaping + BiDi) in terminals
        that don't support it natively (e.g. Termux)

WHY:
    Terminals like Termux print Arabic letters one by one, disconnected
    and in the wrong (left-to-right) order. arfix reshapes the letters
    into their connected forms and reorders them for correct display.

USAGE:
    arfix <text>            Fix and print the given text
    echo "..." | arfix     Fix text piped from another command
    cat file.txt | arfix   Fix text piped from a file
    arfix -f <file>        Fix and print a file's contents
    arfix -h, --help       Show this help message
    arfix -u, --uninstall  Remove arfix completely

EXAMPLES:
    arfix "some arabic text here"
    echo "some arabic text here" | arfix
    arfix -f notes.txt

RELATED COMMAND:
    smartcat <command> [args...]
        Runs any command and fixes its output automatically, line by
        line, as it's produced.

OPTIONAL SHELL HELPERS:
    scripts/arfix-shell-hook.sh provides optional commands such as
    arfix_cat, arfix_grep, arfix_head, and arfix_tail.

UNINSTALLING:
    arfix -u removes the arfix shell-hook block and the package owned
    by the current installer. It will not remove unrelated files.
"""

USAGE_LINE = (
    "usage: arfix <text>  |  echo text | arfix  |  arfix -f <file>  |  arfix -h"
)


def _fix_file(path: str):
    with open(path, encoding="utf-8") as fh:
        content = fh.read()
    sys.stdout.write(fix(content))


def _fix_stdin():
    content = sys.stdin.read()
    sys.stdout.write(fix(content))


def main():
    """Entry point for the `arfix` command."""
    args = sys.argv[1:]

    if args and args[0] in ("-h", "--help"):
        print(HELP_TEXT)
        return

    if args and args[0] in ("-u", "--uninstall"):
        uninstall_self()
        return

    if args and args[0] in ("-f", "--file"):
        if len(args) < 2:
            print("usage: arfix -f <file>", file=sys.stderr)
            sys.exit(1)
        _fix_file(args[1])
        return

    if args:
        print(fix(" ".join(args)))
        return

    if not sys.stdin.isatty():
        _fix_stdin()
        return

    print(USAGE_LINE, file=sys.stderr)
    sys.exit(1)


def run_wrapped():
    """Run a command and fix its combined output line by line."""
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("usage: smartcat <command> [args...]")
        print("Runs <command> and fixes Arabic text in its output live, line by line.")
        print("Example: smartcat cat notes.txt")
        sys.exit(0 if len(sys.argv) >= 2 else 1)

    proc = subprocess.Popen(
        sys.argv[1:],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        sys.stdout.write(fix_line(line.rstrip("\r\n")))
        if line.endswith("\n") or line.endswith("\r"):
            sys.stdout.write("\n")
        sys.stdout.flush()
    proc.wait()
    sys.exit(proc.returncode)
