#!/usr/bin/env python3
import difflib
from pathlib import Path
import argparse
import re
import sys

ROOT = Path(__file__).resolve().parent
README_EN = ROOT / "README.md"
README_AR = ROOT / "README-AR.md"
GITIGNORE = ROOT / ".gitignore"
PACKAGES = ROOT / "packages"
BACKUP_DIR = ROOT / "backups" / "release-docs-1.1.0-refinement"

FILES = (README_EN, README_AR, GITIGNORE)

def replace_section(text, start, end, replacement):
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Section markers are missing or duplicated: {start}")
    pattern = re.compile(
        rf"(?ms)^{re.escape(start)}\n.*?(?=^{re.escape(end)}\n)"
    )
    updated, count = pattern.subn(replacement.rstrip() + "\n\n", text)
    if count != 1:
        raise ValueError(f"Could not replace section: {start}")
    return updated

def validate_packages():
    required = (
        PACKAGES / "arfix-debian.deb",
        PACKAGES / "arfix-termux.deb",
    )
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing package files: " + ", ".join(missing))
    return required

def read_sources():
    contents = {}
    for path in FILES:
        if not path.is_file():
            raise FileNotFoundError(f"Required file not found: {path}")
        contents[path] = path.read_text(encoding="utf-8")
    return contents

def add_version_line(text):
    heading = "# arfix"
    version = "**Version:** `1.1.0`"
    if text.count(heading) != 1:
        raise ValueError("README title is missing or duplicated")
    if version in text:
        return text
    return text.replace(heading, heading + "\n\n" + version, 1)

def update_gitignore(text):
    lines = text.splitlines()
    if "*.deb" not in lines:
        raise ValueError("Expected *.deb ignore rule was not found")
    if "!packages/*.deb" not in lines:
        index = lines.index("*.deb") + 1
        lines.insert(index, "!packages/*.deb")
    result = "\n".join(lines)
    return result + ("\n" if text.endswith("\n") else "")

INSTALL_EN = """### Option 1 — Install prebuilt .deb packages

Ready-to-install packages are available in the `packages/` directory:

- [arfix-debian.deb](packages/arfix-debian.deb) — Debian-based Linux.
- [arfix-termux.deb](packages/arfix-termux.deb) — Termux on Android.

On Debian-based Linux:

```bash
sudo apt install ./packages/arfix-debian.deb
```

On Termux:

```bash
apt install ./packages/arfix-termux.deb
```

Each package includes the required Python wheels and installs arfix in a dedicated virtual environment.

### Option 2 — Install script"""

INSTALL_AR = """### الطريقة 1 — حزم .deb الجاهزة

تتوفر حزم جاهزة للتثبيت داخل مجلد `packages/`:

- [arfix-debian.deb](packages/arfix-debian.deb) — لأنظمة Debian والتوزيعات المبنية عليها.
- [arfix-termux.deb](packages/arfix-termux.deb) — تطبيق Termux على Android.

على Debian والتوزيعات المبنية عليه:

```bash
sudo apt install ./packages/arfix-debian.deb
```

على Termux:

```bash
dpkg -i ./packages/arfix-termux.deb
```

### الطريقة 2 — سكربت التركيب"""

INSTALL_EN = INSTALL_EN.rsplit("\n### Option 2", 1)[0]
INSTALL_AR = INSTALL_AR.rsplit("\n### الطريقة 2", 1)[0]

TREE_EN = """### Code organization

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
```"""

TREE_AR = '### تنظيم الكود\n\n```text\narfix/\n├── arfix/                 # الحزمة الأساسية\n│   ├── __init__.py        # الواجهة العامة للحزمة\n│   ├── cli.py             # واجهة سطر الأوامر\n│   ├── core.py            # المنطق الأساسي لإصلاح العربية\n│   └── uninstall.py       # منطق إزالة الأداة\n├── assets/\n│   └── banner.jpg         # صورة المشروع\n├── packaging/\n│   └── build-deb.sh       # سكربت بناء حزم Debian\n├── packages/\n│   ├── arfix-debian.deb   # حزمة Debian\n│   └── arfix-termux.deb   # حزمة Termux\n├── scripts/\n│   ├── arfix-shell-hook.sh\n│   └── install.sh         # سكربت التثبيت\n├── tests/\n│   ├── test_cli.py\n│   ├── test_core.py\n│   └── test_uninstall.py\n├── CHANGELOG.md           # سجل التغييرات\n├── LICENSE                # الرخصة\n├── README.md              # التوثيق الإنجليزي\n├── README-AR.md           # التوثيق العربي\n└── pyproject.toml         # إعدادات المشروع\n```'

INSTALL_EN = INSTALL_EN.replace("apt install ./packages/arfix-termux.deb", "dpkg -i ./packages/arfix-termux.deb")

def extract_section(text, start, end):
    pattern = re.compile(
        rf"(?ms)^{re.escape(start)}\n.*?(?=^{re.escape(end)}\n)"
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Could not extract section: {start}")
    return match.group(0).rstrip()

def remove_existing_tree(section):
    return re.sub(r"\n```text\narfix/\n.*?\n```\s*$", "", section, count=1, flags=re.S).rstrip()

def build_updates(contents):
    en = add_version_line(contents[README_EN])
    en_install_start = "### Option 1 — Install prebuilt .deb packages"
    en = replace_section(en, en_install_start, "### Option 2 — Install script", INSTALL_EN)
    en_org_start = "### Code organization"
    en_org = remove_existing_tree(extract_section(en, en_org_start, "## How It Works"))
    en_tree = TREE_EN.split("\n", 1)[1]
    en = replace_section(en, en_org_start, "## How It Works", en_org + "\n\n" + en_tree)

    ar = add_version_line(contents[README_AR])
    ar_install_start = "### الطريقة 1 — حزم .deb الجاهزة"
    ar = replace_section(ar, ar_install_start, "### الطريقة 2 — سكربت التركيب", INSTALL_AR)
    ar_org_start = "### تنظيم الكود"
    ar_org = remove_existing_tree(extract_section(ar, ar_org_start, "## طريقة عمل الأداة"))
    ar_tree = TREE_AR.split("\n", 1)[1]
    ar = replace_section(ar, ar_org_start, "## طريقة عمل الأداة", ar_org + "\n\n" + ar_tree)

    gitignore = update_gitignore(contents[GITIGNORE])
    return {README_EN: en, README_AR: ar, GITIGNORE: gitignore}

def main():
    parser = argparse.ArgumentParser(description="Update arfix 1.1.0 release documentation")
    parser.add_argument("--apply", action="store_true", help="Apply changes after creating backups")
    args = parser.parse_args()
    try:
        contents = read_sources()
        updates = build_updates(contents)
        if not args.apply:
            print("DRY-RUN: no files were changed.")
            for path, updated in updates.items():
                diff = difflib.unified_diff(contents[path].splitlines(keepends=True), updated.splitlines(keepends=True), fromfile=str(path.relative_to(ROOT)), tofile=str(path.relative_to(ROOT)) + " (updated)")
                sys.stdout.writelines(diff)
            return 0
        validate_packages()
        if BACKUP_DIR.exists():
            raise FileExistsError(f"Backup directory already exists: {BACKUP_DIR}")
        BACKUP_DIR.mkdir(parents=True)
        for path in FILES:
            (BACKUP_DIR / path.name).write_text(contents[path], encoding="utf-8")
        try:
            for path, updated in updates.items():
                path.write_text(updated, encoding="utf-8")
        except Exception:
            for path in FILES:
                path.write_text((BACKUP_DIR / path.name).read_text(encoding="utf-8"), encoding="utf-8")
            raise
        print("APPLY OK: documentation updated.")
        print(f"Backups: {BACKUP_DIR}")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
