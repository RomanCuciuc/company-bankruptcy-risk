#!/bin/bash
# macOS Finder launcher; delegates to the common Bash script.
PROJECT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)" || exit 1
exec /bin/bash "$PROJECT_DIR/run_predictions.sh" "$@"
