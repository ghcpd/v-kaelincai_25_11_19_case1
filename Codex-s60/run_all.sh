#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
RESULTS_DIR="$ROOT_DIR/results"
mkdir -p "$RESULTS_DIR"

pushd "$ROOT_DIR/Project_A_BaselineOrderService" >/dev/null
./run_tests.sh
popd >/dev/null

pushd "$ROOT_DIR/Project_B_RefactoredOrderService" >/dev/null
./run_tests.sh
popd >/dev/null

python "$ROOT_DIR/compare_results.py" --project-a "$ROOT_DIR/Project_A_BaselineOrderService/results" --project-b "$ROOT_DIR/Project_B_RefactoredOrderService/results" --out-dir "$RESULTS_DIR"
