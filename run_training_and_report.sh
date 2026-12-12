#!/usr/bin/env bash
# Run with bash run_training_and_report.sh; --no-pause is useful for automation.
set -u
PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$PROJECT_DIR" || exit 1

if [[ -x ".venv/bin/python" ]]; then
    PYTHON=".venv/bin/python"
elif [[ -f ".venv/Scripts/python.exe" ]]; then
    PYTHON=".venv/Scripts/python.exe"
else
    printf '%s\n' "Project environment not found." "Create it on this computer first:" \
        "  python3 -m venv .venv" \
        "  .venv/bin/python -m pip install -r requirements.txt"
    if [[ "${1:-}" != "--no-pause" && -t 0 ]]; then read -r -p "Press Enter to close..." || true; fi
    exit 1
fi

"$PYTHON" -B scripts/train_one_year.py --report
RESULT=$?
if [[ $RESULT -eq 0 ]]; then
    printf '\nPDF saved to: %s/reports/analysis.pdf\n' "$PROJECT_DIR"
else
    printf '\nTraining or report generation failed (exit code %s). See the message above.\n' "$RESULT"
fi
if [[ "${1:-}" != "--no-pause" && -t 0 ]]; then read -r -p "Press Enter to close..." || true; fi
exit "$RESULT"
