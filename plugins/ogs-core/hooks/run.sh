#!/usr/bin/env bash
# Run a hook script with whichever Python 3.9+ is available; do nothing if none is.
# Windows may pass the path with backslashes.
dir="$(cd "$(dirname "${BASH_SOURCE[0]//\\//}")" && pwd)"
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1 &&
    "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
    exec "$py" "$dir/$1.py"
  fi
done
exit 0
