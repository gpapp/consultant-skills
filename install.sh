#!/usr/bin/env sh
# Install the consultant skills pack on macOS or Linux.
# Thin wrapper around install.py; arguments pass through.
set -eu
dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$dir/install.py" "$@"
