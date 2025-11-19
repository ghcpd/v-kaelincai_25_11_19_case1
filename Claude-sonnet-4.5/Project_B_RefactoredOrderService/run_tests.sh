#!/bin/bash
# Test execution script for Project B

echo "========================================="
echo "PROJECT B - REFACTORED ORDER SERVICE"
echo "Running all tests"
echo "========================================="

# Ensure we're in the project directory
cd "$(dirname "$0")"

# Create results directory
mkdir -p results
mkdir -p logs

# Run unit tests with pytest
echo ""
echo "Running unit tests..."
python -m pytest tests/ -v --tb=short -k "not test_integration" > logs/unit_tests.log 2>&1
UNIT_TEST_EXIT=$?

if [ $UNIT_TEST_EXIT -eq 0 ]; then
    echo "✓ Unit tests passed"
else
    echo "✗ Some unit tests failed"
fi

# Run integration tests
echo ""
echo "Running integration tests with pytest..."
python -m pytest tests/test_integration.py -v --tb=short > logs/integration_pytest.log 2>&1
INTEGRATION_PYTEST_EXIT=$?

if [ $INTEGRATION_PYTEST_EXIT -eq 0 ]; then
    echo "✓ Integration tests (pytest) passed"
else
    echo "✗ Integration tests (pytest) had failures"
fi

# Run integration tests from test_data_orders.json
echo ""
echo "Running integration tests from test_data_orders.json..."
python run_integration_tests.py > logs/integration_tests.log 2>&1
INTEGRATION_EXIT=$?

if [ $INTEGRATION_EXIT -eq 0 ]; then
    echo "✓ Integration tests completed successfully"
else
    echo "✗ Integration tests had failures"
fi

# Copy logs to results directory
cp logs/*.log results/

echo ""
echo "========================================="
echo "Test execution complete!"
echo "Results saved to: ./results/"
echo "Logs saved to: ./logs/"
echo "========================================="

# Exit with error if critical tests failed
if [ $INTEGRATION_EXIT -ne 0 ]; then
    exit 1
fi

exit 0
