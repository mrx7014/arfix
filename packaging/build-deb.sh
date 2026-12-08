#!/usr/bin/env bash
set -Eeuo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python3}"
BUILD_DIR="$(mktemp -d)"

cleanup() {
    rm -rf "$BUILD_DIR"
}
trap cleanup EXIT

if ! command -v dpkg-deb >/dev/null 2>&1; then
    echo "Error: dpkg-deb is required."
    exit 1
fi

if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "Error: Python not found: $PYTHON"
    exit 1
fi

WHEEL_DIR="$BUILD_DIR/wheels"
mkdir -p "$WHEEL_DIR"

echo "==> Building project and dependency wheels..."
"$PYTHON" -m pip wheel \
    --wheel-dir "$WHEEL_DIR" \
    "$REPO_ROOT"

if ! compgen -G "$WHEEL_DIR/*.whl" >/dev/null; then
    echo "Error: no wheels were generated."
    exit 1
fi

build_variant() {
    local variant="$1"
    local bin_dir="$2"
    local share_dir="$3"
    local venv_dir="$4"
    local pkg_root="$BUILD_DIR/$variant"

    echo
    echo "==> Building $variant package..."

    mkdir -p "$pkg_root/DEBIAN"
    mkdir -p "$pkg_root/$bin_dir"
    mkdir -p "$pkg_root/$share_dir/wheels"

    cp "$WHEEL_DIR"/*.whl "$pkg_root/$share_dir/wheels/"
    chmod 644 "$pkg_root/$share_dir/wheels/"*.whl

    for file in control postinst postrm; do
        cp "$REPO_ROOT/packaging/deb-$variant/DEBIAN/$file" \
           "$pkg_root/DEBIAN/$file"
    done

    # Command wrappers point only to arfix's private environment.
    cat > "$pkg_root/$bin_dir/arfix" <<WRAPPER
#!/bin/sh
exec "$venv_dir/bin/arfix" "\$@"
WRAPPER

    cat > "$pkg_root/$bin_dir/smartcat" <<WRAPPER
#!/bin/sh
exec "$venv_dir/bin/smartcat" "\$@"
WRAPPER

    chmod 755 "$pkg_root/DEBIAN/postinst"
    chmod 755 "$pkg_root/DEBIAN/postrm"
    chmod 755 "$pkg_root/$bin_dir/arfix"
    chmod 755 "$pkg_root/$bin_dir/smartcat"

    find "$pkg_root" -type d -exec chmod 755 {} \;

    dpkg-deb --build --root-owner-group \
        "$pkg_root" "$REPO_ROOT/arfix-$variant.deb"

    echo "==> Built arfix-$variant.deb"
}

build_variant \
    "debian" \
    "usr/bin" \
    "usr/share/arfix" \
    "/opt/arfix/venv"

build_variant \
    "termux" \
    "data/data/com.termux/files/usr/bin" \
    "data/data/com.termux/files/usr/share/arfix" \
    "/data/data/com.termux/files/usr/opt/arfix/venv"

echo
echo "==> Both package builds completed."
