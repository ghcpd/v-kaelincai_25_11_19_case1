# Master test runner for Windows PowerShell
# Executes tests for both projects and generates comparison report

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "EVALUATION: E-COMMERCE ORDER SERVICE REFACTORING" -ForegroundColor Cyan
Write-Host "Comparing Baseline Monolithic vs. Refactored Modular Architecture" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Create results directory
New-Item -ItemType Directory -Path "results" -Force | Out-Null

Write-Host "================================================================================" -ForegroundColor Yellow
Write-Host "PHASE 1: Running Project A - Baseline Monolithic Order Service" -ForegroundColor Yellow
Write-Host "================================================================================" -ForegroundColor Yellow
Write-Host ""

Set-Location -Path "Project_A_BaselineOrderService"

# Setup Project A
if (-not (Test-Path "venv")) {
    Write-Host "Setting up Project A..." -ForegroundColor Green
    python -m venv venv
}

Write-Host "Activating Project A environment..." -ForegroundColor Green
.\venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..." -ForegroundColor Green
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

Write-Host "Executing Project A tests..." -ForegroundColor Green

# Create directories
New-Item -ItemType Directory -Path "results" -Force | Out-Null
New-Item -ItemType Directory -Path "logs" -Force | Out-Null
New-Item -ItemType Directory -Path "tests" -Force | Out-Null
New-Item -ItemType File -Path "tests\__init__.py" -Force | Out-Null

# Run unit tests
Write-Host "  Running unit tests..." -ForegroundColor Cyan
python -m pytest tests/test_order_controller.py -v --tb=short > logs/unit_tests.log 2>&1

# Run integration tests
Write-Host "  Running integration tests..." -ForegroundColor Cyan
python run_integration_tests.py > logs/integration_tests.log 2>&1

# Check if results were generated
if (-not (Test-Path "results\metrics_pre.json")) {
    Write-Host "ERROR: Project A did not generate results" -ForegroundColor Red
    deactivate
    Set-Location -Path ".."
    exit 1
}

Write-Host "✓ Project A tests completed" -ForegroundColor Green

# Copy results to root
Copy-Item "results\results_pre.json" -Destination "..\results\" -Force
Copy-Item "results\metrics_pre.json" -Destination "..\results\" -Force
Copy-Item "results\log_pre.txt" -Destination "..\results\" -Force

deactivate
Set-Location -Path ".."

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Yellow
Write-Host "PHASE 2: Running Project B - Refactored Modular Order Service" -ForegroundColor Yellow
Write-Host "================================================================================" -ForegroundColor Yellow
Write-Host ""

Set-Location -Path "Project_B_RefactoredOrderService"

# Setup Project B
if (-not (Test-Path "venv")) {
    Write-Host "Setting up Project B..." -ForegroundColor Green
    python -m venv venv
}

Write-Host "Activating Project B environment..." -ForegroundColor Green
.\venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..." -ForegroundColor Green
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

# Create directories and __init__.py files
Write-Host "Creating package structure..." -ForegroundColor Green
New-Item -ItemType Directory -Path "results" -Force | Out-Null
New-Item -ItemType Directory -Path "logs" -Force | Out-Null
New-Item -ItemType Directory -Path "domain" -Force | Out-Null
New-Item -ItemType Directory -Path "services" -Force | Out-Null
New-Item -ItemType Directory -Path "repository" -Force | Out-Null
New-Item -ItemType Directory -Path "infrastructure" -Force | Out-Null
New-Item -ItemType Directory -Path "application" -Force | Out-Null
New-Item -ItemType Directory -Path "tests" -Force | Out-Null

New-Item -ItemType File -Path "domain\__init__.py" -Force | Out-Null
New-Item -ItemType File -Path "services\__init__.py" -Force | Out-Null
New-Item -ItemType File -Path "repository\__init__.py" -Force | Out-Null
New-Item -ItemType File -Path "infrastructure\__init__.py" -Force | Out-Null
New-Item -ItemType File -Path "application\__init__.py" -Force | Out-Null
New-Item -ItemType File -Path "tests\__init__.py" -Force | Out-Null

Write-Host "Executing Project B tests..." -ForegroundColor Green

# Run unit tests
Write-Host "  Running unit tests..." -ForegroundColor Cyan
python -m pytest tests/ -v --tb=short -k "not test_integration" > logs/unit_tests.log 2>&1

# Run integration tests
Write-Host "  Running integration tests..." -ForegroundColor Cyan
python -m pytest tests/test_integration.py -v --tb=short > logs/integration_pytest.log 2>&1
python run_integration_tests.py > logs/integration_tests.log 2>&1

# Check if results were generated
if (-not (Test-Path "results\metrics_post.json")) {
    Write-Host "ERROR: Project B did not generate results" -ForegroundColor Red
    deactivate
    Set-Location -Path ".."
    exit 1
}

Write-Host "✓ Project B tests completed" -ForegroundColor Green

# Copy results to root
Copy-Item "results\results_post.json" -Destination "..\results\" -Force
Copy-Item "results\metrics_post.json" -Destination "..\results\" -Force
Copy-Item "results\log_post.txt" -Destination "..\results\" -Force

deactivate
Set-Location -Path ".."

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Yellow
Write-Host "PHASE 3: Generating Comparison Report" -ForegroundColor Yellow
Write-Host "================================================================================" -ForegroundColor Yellow
Write-Host ""

python generate_comparison_report.py

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "TEST EXECUTION COMPLETE" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Results available in:" -ForegroundColor Green
Write-Host "  - results\results_pre.json       (Project A detailed results)" -ForegroundColor White
Write-Host "  - results\results_post.json      (Project B detailed results)" -ForegroundColor White
Write-Host "  - results\metrics_pre.json       (Project A metrics)" -ForegroundColor White
Write-Host "  - results\metrics_post.json      (Project B metrics)" -ForegroundColor White
Write-Host "  - results\log_pre.txt            (Project A execution log)" -ForegroundColor White
Write-Host "  - results\log_post.txt           (Project B execution log)" -ForegroundColor White
Write-Host "  - compare_report.md              (Comprehensive comparison)" -ForegroundColor Yellow
Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan

# Check if comparison report was generated
if (Test-Path "compare_report.md") {
    Write-Host "✓ Comparison report generated successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Opening comparison report..." -ForegroundColor Cyan
    
    # Display summary
    $reportContent = Get-Content "compare_report.md" -Raw
    if ($reportContent -match "(?s)## Quantitative Summary.*?(?=##|\z)") {
        Write-Host ""
        Write-Host "Quick Summary:" -ForegroundColor Yellow
        Write-Host $matches[0] -ForegroundColor White
    }
} else {
    Write-Host "⚠ Warning: Comparison report not generated" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "To view the full comparison report, run:" -ForegroundColor Green
Write-Host "  cat compare_report.md" -ForegroundColor White
Write-Host "or open it in your preferred editor" -ForegroundColor White
Write-Host "================================================================================" -ForegroundColor Cyan
