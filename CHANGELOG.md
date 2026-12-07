# Changelog

All notable changes to this project are documented in this file.

## [1.0.0] - 2026-12-07

### Added
- Arabic text reshaping using `arabic-reshaper`.
- Bidirectional text handling using `python-bidi`.
- `arfix` command-line interface.
- `smartcat` command for processing command output.
- Optional shell helper functions.
- Debian and Termux package support.
- Offline dependency installation using bundled Python wheels.
- Package-specific virtual environments.
- Automated tests for core functionality, CLI behavior, and uninstall handling.

### Improved
- Improved Arabic text handling in terminal output.
- Preserved command exit codes in `smartcat`.
- Improved handling of output with and without trailing newlines.
- Safer installation and uninstallation behavior.
- Removed automatic replacement of standard shell commands.

### Packaging
- Built and tested Debian and Termux packages.
- Verified package installation and command execution on both environments.
- Added package removal scripts using `postrm`.

### Validation
- Core test suite passed.
- Debian package installation and command checks passed.
- Termux package installation and command checks passed.
- `git diff --check` completed without reported issues.
