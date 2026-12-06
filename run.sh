#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv || { echo "need python3 + venv"; exit 1; }
fi
# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt || { echo "dependency install failed"; exit 1; }

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "created .env from .env.example (edit YT_PROXIES if you have your own)"
fi

export PYTHONPATH="$(pwd)"
export FLASK_HOST="${FLASK_HOST:-127.0.0.1}"
export FLASK_PORT="${FLASK_PORT:-8000}"
exec python app.py