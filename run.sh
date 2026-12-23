#!/usr/bin/env bash
# One-command start: creates a virtualenv on first run, installs deps, starts the app.
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
(sleep 1.5 && open "http://localhost:${PORT:-8000}") &
exec .venv/bin/python app.py
