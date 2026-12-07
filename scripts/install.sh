#!/usr/bin/env bash

set -Eeuo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python}"

echo "==> Checking Python..."

if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "Error: Python interpreter not found: $PYTHON"
    exit 1
fi

if ! "$PYTHON" -c 'import sys; sys.exit(0 if sys.prefix != sys.base_prefix else 1)'; then
    echo "Error: Please activate a Python virtual environment first."
    echo "Example: source ~/nexus-arabic/venv/bin/activate"
    exit 1
fi

echo "==> Checking pip..."

if ! "$PYTHON" -m pip --version >/dev/null 2>&1; then
    echo "Error: pip is not available in this Python environment."
    exit 1
fi

echo "==> Installing arfix..."

"$PYTHON" -m pip install -e "$REPO_ROOT"

SCRIPTS_DIR="$("$PYTHON" -c 'import sysconfig; print(sysconfig.get_path("scripts"))')"

echo "==> Verifying installation..."

for executable in arfix smartcat; do
    if [ ! -x "$SCRIPTS_DIR/$executable" ]; then
        echo "Error: $executable was not found in $SCRIPTS_DIR"
        exit 1
    fi
done

"$SCRIPTS_DIR/arfix" --help >/dev/null

echo "==> Installation successful!"
echo "Python: $("$PYTHON" --version)"
echo "Scripts: $SCRIPTS_DIR"

echo ""
echo "Try:"
echo '  arfix "hello مرحبا"'
echo '  smartcat cat somefile.txt'
