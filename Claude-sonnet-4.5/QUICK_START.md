# Quick Start Guide

## What You Have

Two complete E-commerce Order Service implementations:

1. **Project A (Baseline)**: Monolithic controller with ~1500 lines, multiple design issues
2. **Project B (Refactored)**: Modular architecture with separated services, clean design

## Running Everything (Simplest Option)

### Windows PowerShell

```powershell
# Navigate to workspace
cd c:\chatWorkspace

# Project A
cd Project_A_BaselineOrderService
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest tests/ -v
python run_integration_tests.py
deactivate
cd ..

# Project B  
cd Project_B_RefactoredOrderService
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest tests/ -v
python run_integration_tests.py
deactivate
cd ..

# Generate comparison
python generate_comparison_report.py

# View results
cat compare_report.md
```

### Linux/Mac/WSL

```bash
cd /path/to/chatWorkspace
chmod +x run_all.sh
./run_all.sh
```

## What Gets Generated

After running tests, you'll have:

1. **compare_report.md** - Main comparison document showing:
   - Overall metrics (accuracy, pass/fail rates)
   - Category breakdown
   - Test-by-test comparison
   - Key improvements
   - Security vulnerability analysis
   - Recommendations

2. **results/** directory with:
   - `results_pre.json` - Project A detailed results
   - `results_post.json` - Project B detailed results
   - `metrics_pre.json` - Project A metrics
   - `metrics_post.json` - Project B metrics
   - `log_pre.txt` - Project A execution log
   - `log_post.txt` - Project B execution log

## Key Files to Review

### Understanding the Problem
- `README.md` (main) - Overview and problem statement
- `Project_A_BaselineOrderService/README.md` - Baseline issues
- `Project_A_BaselineOrderService/order_controller.py` - Monolithic code

### Understanding the Solution
- `Project_B_RefactoredOrderService/README.md` - Refactored architecture
- `Project_B_RefactoredOrderService/application/order_service.py` - Clean orchestration
- `Project_B_RefactoredOrderService/services/` - Individual services

### Understanding the Tests
- `test_data_orders.json` - 20 comprehensive test cases
- `Project_A_BaselineOrderService/tests/` - Baseline tests
- `Project_B_RefactoredOrderService/tests/` - Refactored tests

### Understanding the Results
- `compare_report.md` - Generated comparison (after running tests)

## Expected Outcomes

### Project A (Baseline)
- ⚠️ 60-75% accuracy (intentionally flawed)
- ❌ Price manipulation vulnerability
- ❌ Inconsistent validation
- ❌ Poor error messages
- ❌ Hard to maintain

### Project B (Refactored)
- ✅ 95-100% accuracy
- ✅ Secure price validation
- ✅ Consistent validation
- ✅ Clear error messages
- ✅ Easy to maintain

## Testing Individual Projects

### Project A Only

```powershell
cd Project_A_BaselineOrderService
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Unit tests
python -m pytest tests/test_order_controller.py -v

# Integration tests
python run_integration_tests.py

# View results
cat results\metrics_pre.json
```

### Project B Only

```powershell
cd Project_B_RefactoredOrderService
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Unit tests (individual services)
python -m pytest tests/test_validation_service.py -v
python -m pytest tests/test_inventory_service.py -v
python -m pytest tests/test_discount_service.py -v
python -m pytest tests/test_pricing_service.py -v

# Integration tests
python -m pytest tests/test_integration.py -v
python run_integration_tests.py

# View results
cat results\metrics_post.json
```

## Troubleshooting

### Import Errors in Project B

Make sure `__init__.py` files exist:

```powershell
# Windows
New-Item -ItemType File -Path Project_B_RefactoredOrderService\domain\__init__.py -Force
New-Item -ItemType File -Path Project_B_RefactoredOrderService\services\__init__.py -Force
New-Item -ItemType File -Path Project_B_RefactoredOrderService\repository\__init__.py -Force
New-Item -ItemType File -Path Project_B_RefactoredOrderService\infrastructure\__init__.py -Force
New-Item -ItemType File -Path Project_B_RefactoredOrderService\application\__init__.py -Force
New-Item -ItemType File -Path Project_B_RefactoredOrderService\tests\__init__.py -Force
```

```bash
# Linux/Mac
touch Project_B_RefactoredOrderService/{domain,services,repository,infrastructure,application,tests}/__init__.py
```

### Python Version

Requires Python 3.8+. Check with:
```bash
python --version
```

### Virtual Environment Not Activating

Windows requires execution policy change:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Next Steps After Running Tests

1. **Review compare_report.md** - Main findings
2. **Check metrics** - Accuracy improvements
3. **Review failed tests** - Understand remaining issues
4. **Examine code** - See refactoring in action
5. **Run individual tests** - Deep dive into specific scenarios

## Key Takeaways

This project demonstrates:

1. **Monolithic → Modular**: How to refactor legacy code
2. **Testing Strategy**: Comprehensive test coverage
3. **Security**: Finding and fixing vulnerabilities
4. **Maintainability**: Clear separation of concerns
5. **Production Readiness**: Complete automated testing

## Questions?

- Check `README.md` files in each project directory
- Review test files to understand expected behavior
- Examine service implementations to see clean architecture
- Read `compare_report.md` for detailed analysis
