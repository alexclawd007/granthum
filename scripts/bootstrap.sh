#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [[ ! -f .env ]]; then
  cp .env.example .env
fi

echo "Done. Start neo4j: docker compose up -d neo4j"
echo "Start API:      make api"
echo "Start UI:       make ui"
