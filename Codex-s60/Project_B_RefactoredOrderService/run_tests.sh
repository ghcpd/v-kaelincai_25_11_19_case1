#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
RESULTS_DIR="$ROOT_DIR/results"
LOG_DIR="$ROOT_DIR/logs"
mkdir -p "$RESULTS_DIR" "$LOG_DIR"

export PYTHONPATH="$ROOT_DIR/src:${PYTHONPATH:-}"
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q --disable-warnings --maxfail=1 "$ROOT_DIR/tests" | tee "$LOG_DIR/pytest.log"
python "$ROOT_DIR/run_integration.py" | tee "$LOG_DIR/integration.log"
