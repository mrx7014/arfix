# arfix

**Version:** `1.1.0`

**Maintainer:** MOHAMED SAYED AHMED
**Contact:** ghost.bmg2011@gmail.com

<img src="assets/banner.jpg">

**Fix broken Arabic text rendering in the terminal — built for Termux and every Debian-based Linux distribution.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Termux%20%7C%20Debian--based%20Linux-lightgrey.svg)](#supported-platforms)
**Languages:** [العربية](README-AR.md)

---

## The Problem

Termux and many minimal Linux terminal environments do not implement two things that Arabic (and other RTL scripts) require to display correctly:

1. **Contextual shaping** — Arabic letters change shape depending on their position in a word (isolated, initial, medial, final). A terminal that doesn't shape text prints each letter in its isolated form, disconnected from its neighbors.
2. **Bidirectional (BiDi) reordering** — Arabic is read right-to-left, but the underlying text is stored left-to-right in memory (logical order). A terminal that doesn't implement the Unicode BiDi algorithm prints characters in the wrong visual order.

The result: text that should read as a connected word instead prints as disconnected, reversed letters — unreadable and visually broken.

This isn't a font problem, and installing a "better" font does not fix it. The terminal itself needs shaping/BiDi support it simply doesn't have. Termux in particular runs on Android's Bionic libc rather than glibc, and lacks the locale infrastructure and rendering pipeline that desktop Linux terminals normally rely on for this.

## The Solution

`arfix` performs shaping and BiDi reordering **in software, before printing**, so the terminal never has to do it. By the time text reaches the terminal, it's already in its correct, connected, visually-ordered form — the terminal just prints it like any other string of characters.

This works with **any regular font** that includes Arabic Unicode glyphs. No special font, no system locale configuration, no terminal emulator switch required.

### Dependencies and compatibility

The current implementation uses two Python dependencies:

- `arabic-reshaper` for Arabic contextual glyph shaping.
- `python-bidi==0.4.2` for Unicode bidirectional text processing.

The project does not implement its own complete BiDi algorithm. The pinned
`python-bidi` version is used to keep the dependency version explicit.

Installation requirements and compatibility depend on the Python environment
and the availability of the required dependency packages.

## Features

- **`arfix`** — process Arabic text supplied as an argument, through stdin, or from a file.
- **`smartcat`** — run a command and process its combined output line by line while preserving its exit status.
- **Optional shell helpers** — provide `arfix_cat`, `arfix_grep`, `arfix_head`, and `arfix_tail`; load them manually when needed.
- **Non-Arabic text remains unchanged** — lines without Arabic characters pass through without modification.
- **Python-based implementation** — uses `arabic-reshaper` and `python-bidi==0.4.2`.
- **Dedicated `.deb` packages** — separate packages for Termux and Debian-based systems, with bundled dependencies and an isolated Python environment.
- **Package-aware uninstall** — removes the package-managed installation, or the development installation from its active virtual environment.

## Supported Platforms

`arfix` provides dedicated `.deb` packages for:

- **Termux** (Android).
- **Debian-based Linux distributions** using `dpkg`.

The source code can also be installed in a Python virtual environment on other systems where the required Python dependencies are available.

## Installation

### Option 1 — Install prebuilt .deb packages

Ready-to-install packages are available in the `packages/` directory:

- [arfix-debian.deb](packages/arfix-debian.deb) — Debian-based Linux.
- [arfix-termux.deb](packages/arfix-termux.deb) — Termux on Android.

On Debian-based Linux:

```bash
sudo apt install ./packages/arfix-debian.deb
```

On Termux:

```bash
dpkg -i ./packages/arfix-termux.deb
```

Each package includes the required Python wheels and installs arfix in a dedicated virtual environment.

### Option 2 — Install script

The install script requires an active Python virtual environment.

```bash
git clone https://github.com/MRX7014/arfix.git
cd arfix
python3 -m venv .venv
source .venv/bin/activate
bash scripts/install.sh
```

### Option 3 — Install with pip

You can also install the project manually inside a virtual environment:

```bash
git clone https://github.com/MRX7014/arfix.git
cd arfix
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

## Usage

### Command line

```bash
arfix "some arabic text here"          # fix and print text directly
echo "some arabic text here" | arfix   # fix text piped from another command
cat notes.txt | arfix                  # fix text piped from a file
arfix -f notes.txt                     # fix and print a file's contents directly
arfix -h                               # show full usage help
arfix -u                               # uninstall arfix (behavior depends on installation type)
```

### `smartcat` — wrap any command automatically

Runs a command and fixes Arabic in its output live, as each line is produced:

```bash
smartcat cat notes.txt
smartcat ./my_script.sh
smartcat ping example.com
```

### Optional shell helpers

`arfix` provides optional shell helper functions (`arfix_cat`, `arfix_grep`, `arfix_head`, `arfix_tail`) that can be loaded manually when needed (e.g., by running `source scripts/arfix-shell-hook.sh` from the project directory). They do not replace system commands automatically.

### As a Python library

```python
from arfix import fix

print(fix("some arabic text here"))
```

`fix()` processes text line by line, so existing line breaks are preserved and lines without Arabic content are returned unchanged.

## Uninstalling

```bash
arfix -u
```

Uninstallation behavior depends on how `arfix` was installed:

1. For pip/development installations in a virtual environment, it uninstalls the Python package and removes the legacy auto-wrap block from `~/.bashrc` only when both start and end markers exist.
2. For Debian/Termux package installations (`.deb`), package removal is handled via the system package manager (`sudo dpkg -r arfix` or `dpkg -r arfix`).

## Project Structure

```
arfix/
├── arfix/
│   ├── __init__.py              # Thin public API re-export (fix, main, etc.)
│   ├── core.py                  # Arabic detection, shaping, and BiDi logic
│   ├── cli.py                   # `arfix` / `smartcat` command-line entry points
│   └── uninstall.py             # Removal logic for `arfix -u` depending on installation type
├── scripts/
│   ├── install.sh                # One-command installer
│   └── arfix-shell-hook.sh       # Optional shell helper function definitions
├── packaging/
│   ├── build-deb.sh             # Builds both .deb variants from source
│   ├── deb-termux/DEBIAN/       # control / postinst / postrm for the Termux build
│   └── deb-debian/DEBIAN/       # control / postinst / postrm for the Debian-based build
├── pyproject.toml               # Package metadata and entry points
├── LICENSE
├── README.md
└── README-AR.md                 # Arabic translation of this README
```

### Code organization

The `arfix` package is split by concern rather than kept as one file:

- **`core.py`** has no knowledge of the CLI or installation — it's the reusable library part (`fix`, `fix_line`, `has_arabic`), safe to import on its own.
- **`cli.py`** owns argument parsing and the `arfix`/`smartcat` entry points, and imports from `core.py`.
- **`uninstall.py`** owns the `.bashrc` cleanup, pip uninstall, and `.deb` removal logic for `arfix -u`, independent of argument parsing.
- **`__init__.py`** just re-exports the public API, so `from arfix import fix` and the `pyproject.toml` console-script entry points (`arfix:main`, `arfix:run_wrapped`) keep working unchanged.


```text
arfix/
├── arfix/
│   ├── __init__.py
│   ├── cli.py
│   ├── core.py
│   └── uninstall.py
├── assets/
│   └── banner.jpg
├── packaging/
│   └── build-deb.sh
├── packages/
│   ├── arfix-debian.deb
│   └── arfix-termux.deb
├── scripts/
│   ├── arfix-shell-hook.sh
│   └── install.sh
├── tests/
│   ├── test_cli.py
│   ├── test_core.py
│   └── test_uninstall.py
├── CHANGELOG.md
├── LICENSE
├── README.md
├── README-AR.md
└── pyproject.toml
```

## How It Works

1. **Detection** — each line is scanned for characters in the Arabic Unicode blocks (Arabic, Arabic Supplement, Arabic Extended-A, Arabic Presentation Forms). Lines with no Arabic characters are returned untouched.
2. **Shaping** — for lines containing Arabic, `arabic_reshaper.reshape()` converts each letter into its correct contextual form (isolated, initial, medial, or final) and joins them.
3. **BiDi reordering** — the shaped line is split into runs of Arabic-or-neutral text versus Latin/digit/symbol text. Run order is reversed for right-to-left visual display, and characters within each Arabic run are reversed (since reshaped glyphs are still stored in logical/typing order). This covers the common terminal-output case without implementing the full Unicode Bidirectional Algorithm.

## Limitations

- Covers line-based text output (`cat`, `echo`, script output, etc.). It does not — and cannot — fix interactive, full-screen terminal applications (`vim`, `nano`, `htop`) that control the screen directly rather than printing lines.
- The `.deb` packages are built specifically for Termux and Debian-based systems (`dpkg`/`apt`). They will not work on Arch Linux (`pacman`), Fedora/RHEL (`rpm`), or other non-Debian-based distributions — use the `pip` install method on those instead.
- The BiDi implementation handles the common case (Arabic text, optionally mixed with Latin text or digits) rather than the complete Unicode Bidirectional Algorithm. This covers virtually all real-world terminal output but is not a general-purpose BiDi engine for complex mixed-script documents.

## License

MIT — see [LICENSE](LICENSE).
