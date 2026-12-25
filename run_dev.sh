#!/usr/bin/env bash
# macOS, Linux, or Git Bash on Windows
set -e
cd "$(dirname "$0")"
PY=$(command -v python3 || command -v python)
[ -d .venv ] || "$PY" -m venv .venv
if [ -f .venv/bin/activate ]; then . .venv/bin/activate; else . .venv/Scripts/activate; fi
python -m pip install -q -r backend/requirements.txt
(cd frontend && npm install)
python -m uvicorn backend.main:app --port 8000 &
trap 'kill $!' EXIT
echo "Open http://localhost:5173"
cd frontend && npm run dev
