# Project A - Baseline Monolithic Order Service

## Overview

This project represents the **baseline** implementation of an E-commerce Order Service with a monolithic architecture. It simulates a legacy system with a single, massive controller method (~1500 lines) that handles all order creation logic inline.

## Architecture Issues

### Pain Points

1. **Monolithic Controller**: Single `OrderController.createOrder()` method containing:
   - Parameter validation
   - Inventory checks and reservations
   - Coupon and discount calculation
   - Order pricing and shipping fee calculation
   - Database persistence
   - Message queue publishing

2. **Tight Coupling**: All concerns are interleaved in a single method with no clear separation

3. **Duplicated Logic**: Different code branches for different order types with duplicated validation and pricing logic

4. **Inconsistent Validation**: Validation rules vary based on metadata fields (source, bulk_order, etc.)

5. **Hidden Vulnerabilities**:
   - Price validation skipped for certain order sources
   - Inconsistent type checking for input fields
   - Poor handling of malformed or nested data

6. **Poor Testability**: Difficult to test individual components; mostly relies on end-to-end testing

7. **Low Maintainability**: New engineers are afraid to modify the code; small changes risk breaking production

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- bash shell (for running setup and test scripts)

## Setup

### Option 1: Using setup script (Linux/Mac/WSL)

```bash
chmod +x setup.sh
./setup.sh
source venv/bin/activate
```

### Option 2: Manual setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p results logs tests
```

## Running Tests

### Option 1: Using test script (Linux/Mac/WSL)

```bash
chmod +x run_tests.sh
./run_tests.sh
```

### Option 2: Manual execution

```bash
# Run unit tests
python -m pytest tests/ -v

# Run integration tests with test_data_orders.json
python run_integration_tests.py
```

### Option 3: Windows PowerShell

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run unit tests
python -m pytest tests/ -v

# Run integration tests
python run_integration_tests.py
```

## Test Data

Tests are driven by `test_data_orders.json` (in parent directory) containing 20 comprehensive test cases covering:

- **Normal flows**: Standard orders with valid inputs
- **Boundary cases**: Minimal orders, large orders, edge values
- **Error cases**: Invalid inputs, insufficient inventory, expired coupons
- **Malformed inputs**: Missing fields, wrong types, unexpected structures
- **Hidden vulnerabilities**: Price manipulation, injection attempts
- **Complex nested data**: Deep metadata structures with suspicious keys

## Expected Behavior

The baseline implementation is **expected to have issues**:

- ✗ Inconsistent validation across different code paths
- ✗ Price manipulation vulnerability when `metadata.source` is not "app"
- ✗ Poor handling of complex nested metadata
- ✗ Inconsistent error messages
- ✗ Difficult to debug and trace execution flow

These issues are intentional to demonstrate the problems with monolithic architecture.

## Results

After running tests, results are saved to:

- `results/results_pre.json` - Detailed test results
- `results/metrics_pre.json` - Aggregated metrics
- `logs/log_pre.txt` - Execution summary
- `logs/unit_tests.log` - Unit test output
- `logs/integration_tests.log` - Integration test output

## Key Files

- `order_controller.py` - Monolithic order controller (simulated ~1500 lines)
- `tests/test_order_controller.py` - Pytest unit tests
- `run_integration_tests.py` - Integration test runner using test_data_orders.json
- `requirements.txt` - Python dependencies
- `setup.sh` - Environment setup script
- `run_tests.sh` - Test execution script

## Known Issues (By Design)

1. **Price Validation Vulnerability**: Orders without `metadata.source="app"` skip strict price validation
2. **Inconsistent Validation**: Different validation rules for different order sources
3. **Poor Error Messages**: Generic error messages make debugging difficult
4. **Tight Coupling**: Impossible to test validation, inventory, pricing, or persistence logic in isolation
5. **No Transaction Management**: Inventory is decremented even if order creation fails later
6. **Inconsistent Idempotency**: Idempotency handling is poorly implemented
7. **No Rollback Mechanism**: Failed orders may leave system in inconsistent state

## Comparison with Project B

See `compare_report.md` (generated after running both projects) for detailed comparison with the refactored modular implementation (Project B).

## Metrics

The baseline implementation typically achieves:

- **Accuracy**: 60-75% (intentionally flawed)
- **Edge Case Coverage**: Poor (many edge cases not handled properly)
- **Maintainability**: Low (monolithic, hard to modify)
- **Testability**: Low (difficult to isolate components)
- **Security**: Vulnerable (price manipulation possible)

These metrics serve as a baseline for comparison with the refactored implementation.
