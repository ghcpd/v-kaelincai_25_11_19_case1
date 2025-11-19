#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
chmod +x Project_A_BaselineOrderService/run_tests.sh Project_B_RefactoredOrderService/run_tests.sh || true
bash Project_A_BaselineOrderService/run_tests.sh
bash Project_B_RefactoredOrderService/run_tests.sh
python compare_orders.py
