#!/bin/bash
# macOS Finder launcher; delegates to the common Bash script.
PROJECT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)" || exit 1
exec /bin/bash "$PROJECT_DIR/run_training_and_report.sh" "$@"
