"""
arfix.uninstall - safely remove arfix from its current environment.
"""

import os
import shutil
import subprocess
import sys


def _remove_hook_from_bashrc() -> bool:
    """Remove only the arfix auto-wrap block from ~/.bashrc."""
    bashrc = os.path.expanduser("~/.bashrc")

    if not os.path.isfile(bashrc):
        return False

    with open(bashrc, encoding="utf-8") as fh:
        content = fh.read()

    start_marker = "# ==== arfix auto-wrap"
    end_marker = "# ==== end arfix auto-wrap ===="

    start = content.find(start_marker)
    if start == -1:
        return False

    end = content.find(end_marker, start)
    if end == -1:
        return False

    end += len(end_marker)
    new_start = start

    if (
        new_start >= 2
        and content[new_start - 1] == "\n"
        and content[new_start - 2] == "\n"
    ):
        new_start -= 1

    new_content = content[:new_start] + content[end:]

    with open(bashrc, "w", encoding="utf-8") as fh:
        fh.write(new_content)

    return True


def _is_virtual_env() -> bool:
    """Return True when running inside a virtual environment."""
    return sys.prefix != sys.base_prefix


def _package_venv_kind():
    """Identify an arfix package-managed virtual environment."""
    current = os.path.realpath(sys.prefix)

    debian_venv = os.path.realpath("/opt/arfix/venv")
    if current == debian_venv:
        return "debian"

    termux_prefix = os.environ.get(
        "PREFIX", "/data/data/com.termux/files/usr"
    )
    termux_venv = os.path.realpath(
        os.path.join(termux_prefix, "opt", "arfix", "venv")
    )

    if current == termux_venv:
        return "termux"

    return None


def _uninstall_pip_package() -> bool:
    """Uninstall arfix using the current Python interpreter."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "uninstall",
            "-y",
            "arfix",
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        print("arfix: Python package uninstalled")
        return True

    print("arfix: could not uninstall the Python package")
    if result.stderr.strip():
        print(result.stderr.strip())

    return False


def _is_installed_via_deb() -> bool:
    """Check whether a Debian/Termux package is installed."""
    if not shutil.which("dpkg-query"):
        return False

    result = subprocess.run(
        ["dpkg-query", "-W", "-f=${Status}", "arfix"],
        capture_output=True,
        text=True,
    )

    return result.returncode == 0 and result.stdout.strip() == (
        "install ok installed"
    )


def _remove_deb_package() -> bool:
    """Remove the Debian/Termux package synchronously."""
    dpkg = shutil.which("dpkg")

    if not dpkg:
        print("arfix: dpkg not found")
        return False

    command = [dpkg, "-r", "arfix"]
    package_kind = _package_venv_kind()

    if (
        package_kind != "termux"
        and hasattr(os, "geteuid")
        and os.geteuid() != 0
    ):
        sudo = shutil.which("sudo")

        if not sudo:
            print("arfix: sudo not found. Run: sudo dpkg -r arfix")
            return False

        command.insert(0, sudo)

    result = subprocess.run(command)

    if result.returncode == 0:
        print("arfix: system package removed")
        return True

    print("arfix: system package removal failed")
    return False


def uninstall_self():
    """Remove arfix using the package manager that owns its installation."""
    print("arfix: uninstalling...")

    package_kind = _package_venv_kind()
    removed = False

    if package_kind:
        print(f"arfix: {package_kind} package environment detected")

        if _is_installed_via_deb():
            removed = _remove_deb_package()
        else:
            print("arfix: package registration was not found")
            print("arfix: refusing to remove files manually")

    elif _is_virtual_env():
        print("arfix: development virtual environment detected")
        print("arfix: system packages will not be touched")
        removed = _uninstall_pip_package()

    elif _is_installed_via_deb():
        print("arfix: system package detected")
        removed = _remove_deb_package()

    else:
        removed = _uninstall_pip_package()

    if removed:
        if _remove_hook_from_bashrc():
            print("arfix: removed old auto-wrap block from ~/.bashrc")

    print("")
    print("arfix: uninstall process finished")

    if removed:
        print("Restart your terminal to refresh the shell environment.")


__all__ = [
    "_remove_hook_from_bashrc",
    "_is_virtual_env",
    "_package_venv_kind",
    "_uninstall_pip_package",
    "_is_installed_via_deb",
    "_remove_deb_package",
    "uninstall_self",
]
