"""
arfix.cli - command-line entry points: `arfix` and `smartcat`.

Argument parsing lives here, separate from the fixing logic in
arfix.core and the removal logic in arfix.uninstall.
"""

import sys
import subprocess

from arfix.core import fix, fix_line
from arfix.uninstall import uninstall_self

HELP_TEXT = 'arfix - Fix Arabic text rendering in terminals\n\nDESCRIPTION:\n    Reshapes Arabic letters and applies right-to-left text ordering\n    so Arabic can display correctly in terminals.\n\nUSAGE:\n    arfix <text>              Fix and print text\n    arfix -f <file>            Fix and print a file\n    arfix                       Read text from standard input\n    arfix --help                Show this help\n    arfix --uninstall           Uninstall arfix\n\nEXAMPLES:\n    arfix "مرحبا بالعالم"\n    echo "مرحبا" | arfix\n    cat notes.txt | arfix\n    arfix -f notes.txt\n\nSMARTCAT:\n    smartcat <command> [args...]\n\n    Runs a command and fixes Arabic in its output line by line.\n    Standard output and standard error are combined.\n\n    Examples:\n        smartcat cat notes.txt\n        smartcat ./my_script.sh\n\nOPTIONAL SHELL HELPERS:\n    The file scripts/arfix-shell-hook.sh provides optional commands:\n        arfix_cat\n        arfix_grep\n        arfix_head\n        arfix_tail\n\n    They are not enabled automatically.\n    Load them manually with:\n        source scripts/arfix-shell-hook.sh\n\nUNINSTALLING:\n    arfix --uninstall\n\n    In a virtual environment, this removes arfix from that environment.\n    It does not remove system Debian packages.\n    Outside a virtual environment, the installer type is checked\n    before attempting package removal.\n'
USAGE_LINE = "usage: arfix <text>  |  echo text | arfix  |  arfix -f <file>  |  arfix -h"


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

    # No arguments: read from stdin if it's piped, e.g.
    # `echo "..." | arfix` or `cat file | arfix`
    if not sys.stdin.isatty():
        _fix_stdin()
        return

    print(USAGE_LINE, file=sys.stderr)
    sys.exit(1)


def run_wrapped():
    """
    Entry point for the `smartcat` command: runs an arbitrary command,
    passing its stdout+stderr through the Arabic fixer line by line,
    live (streaming), so output shows up fixed as it's produced.

    Usage:
        smartcat cat somefile.txt
        smartcat ./some_script.sh
        smartcat echo "some text"
    """
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("usage: smartcat <command> [args...]")
        print("Runs <command> and fixes Arabic text in its output live, line by line.")
        print("Example: smartcat cat notes.txt")
        sys.exit(0 if len(sys.argv) >= 2 else 1)

    cmd = sys.argv[1:]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    for line in proc.stdout:
        if line.endswith("\n"):
            sys.stdout.write(fix_line(line[:-1]) + "\n")
        else:
            sys.stdout.write(fix_line(line))
        sys.stdout.flush()
    proc.wait()
    sys.exit(proc.returncode)
