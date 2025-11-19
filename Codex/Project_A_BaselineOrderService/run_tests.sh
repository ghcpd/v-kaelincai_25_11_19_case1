#!/usr/bin/env bash
set -euo pipefail
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_ROOT"
if [ ! -d ".venv" ]; then
  ./setup.sh
fi
if [ -f ".venv/bin/activate" ]; then
  source .venv/bin/activate
else
  source .venv/Scripts/activate
fi
mkdir -p results logs
pytest -q --maxfail=1 --disable-warnings --junitxml="results/pytest_results.xml" | tee "logs/pytest.log"
