#!/usr/bin/env sh
# Start SocialNinja on macOS / Linux:  ./start.sh
set -e
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Install Python 3 first: https://www.python.org/downloads/"; exit 1; }
if [ ! -x .venv/bin/python ]; then
  echo "First start: getting things ready. This takes a minute, only once."
  python3 -m venv .venv
fi
if [ ! -f .venv/.installed-local ]; then
  .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements-local.txt
  touch .venv/.installed-local
fi
if [ ! -f frontend/dist/index.html ] && command -v npm >/dev/null; then
  (cd frontend && npm install --silent && npm run build)
fi
exec .venv/bin/python run.py
