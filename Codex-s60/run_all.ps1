$ErrorActionPreference = "Stop"
$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Definition
$RESULTS_DIR = Join-Path $ROOT "results"

Push-Location (Join-Path $ROOT "Project_A_BaselineOrderService")
./run_tests.ps1
Pop-Location

Push-Location (Join-Path $ROOT "Project_B_RefactoredOrderService")
./run_tests.ps1
Pop-Location

python "$ROOT/compare_results.py" --project-a "$ROOT/Project_A_BaselineOrderService/results" --project-b "$ROOT/Project_B_RefactoredOrderService/results" --out-dir "$RESULTS_DIR"
