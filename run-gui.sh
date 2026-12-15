#!/usr/bin/env bash
# Launch the Fuck Data Brokers GUI on Linux or macOS.
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
    exec python3 gui_app.py "$@"
elif command -v python >/dev/null 2>&1; then
    exec python gui_app.py "$@"
else
    echo "Python not found. Install Python 3, then run this again." >&2
    exit 1
fi