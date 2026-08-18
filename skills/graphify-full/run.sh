#!/bin/bash
# Wrapper script for graphify-full skill
# Invoked by Claude Code via: /graphify-full

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_PATH="${1:-.}"

python3 "$SCRIPT_DIR/graphify-full.py" "$REPO_PATH"
exit $?
