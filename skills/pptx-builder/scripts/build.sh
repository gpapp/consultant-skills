#!/usr/bin/env sh
# Build a deck from Markdown on macOS or Linux.
# POSIX wrapper around the bundled compiler; arguments pass through.
#
#   ./build.sh --source deck.md --check
#   ./build.sh --source deck.md --build
#   ./build.sh --source deck.md --render
#
# Python selection: UV_PROJECT_ENVIRONMENT/bin/python when set, otherwise the
# first python3 or python on PATH. Rendering (--render) additionally needs
# LibreOffice (soffice) and Poppler (pdftoppm); building and checking do not.

set -eu
dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$dir"

if [ -n "${UV_PROJECT_ENVIRONMENT:-}" ] && [ -x "$UV_PROJECT_ENVIRONMENT/bin/python" ]; then
    python="$UV_PROJECT_ENVIRONMENT/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    python=python3
elif command -v python >/dev/null 2>&1; then
    python=python
else
    echo "No Python interpreter found. Set UV_PROJECT_ENVIRONMENT to a virtual" >&2
    echo "environment, or put python3 on PATH." >&2
    exit 127
fi

exec "$python" -m pptx_builder "$@"
