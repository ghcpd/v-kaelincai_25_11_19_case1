$ErrorActionPreference = "Stop"
$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Definition
$RESULTS_DIR = Join-Path $ROOT "results"
$LOG_DIR = Join-Path $ROOT "logs"
New-Item -ItemType Directory -Force -Path $RESULTS_DIR | Out-Null
New-Item -ItemType Directory -Force -Path $LOG_DIR | Out-Null

$env:PYTHONPATH = "$ROOT\src"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
python -m pytest -q --disable-warnings --maxfail=1 "$ROOT/tests" | Tee-Object "$LOG_DIR/pytest.log"
python "$ROOT/run_integration.py" | Tee-Object "$LOG_DIR/integration.log"
