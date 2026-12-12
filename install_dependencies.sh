#!/usr/bin/env bash
set -u
PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$PROJECT_DIR" || exit 1
if [[ -x .venv/bin/python ]]; then
    PYTHON=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON="python3"
else
    printf '%s\n' "Python 3 was not found. Install Python from python.org and run setup again."
    if [[ "${1:-}" != "--no-pause" && -t 0 ]]; then read -r -p "Press Enter to close..." || true; fi
    exit 1
fi
"$PYTHON" -B scripts/setup_environment.py
RESULT=$?
if [[ $RESULT -ne 0 ]]; then printf '%s\n' "Setup failed. See the message above."; fi
if [[ "${1:-}" != "--no-pause" && -t 0 ]]; then read -r -p "Press Enter to close..." || true; fi
exit "$RESULT"
