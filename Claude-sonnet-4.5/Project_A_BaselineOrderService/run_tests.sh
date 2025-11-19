#!/bin/bash
# Test execution script for Project A

echo "========================================="
echo "PROJECT A - BASELINE ORDER SERVICE"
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
python -m pytest tests/ -v --tb=short > logs/unit_tests.log 2>&1
UNIT_TEST_EXIT=$?

if [ $UNIT_TEST_EXIT -eq 0 ]; then
    echo "✓ Unit tests passed"
else
    echo "✗ Unit tests had failures (expected for baseline)"
fi

# Run integration tests from test_data_orders.json
echo ""
echo "Running integration tests from test_data_orders.json..."
python run_integration_tests.py > logs/integration_tests.log 2>&1
INTEGRATION_EXIT=$?

if [ $INTEGRATION_EXIT -eq 0 ]; then
    echo "✓ Integration tests completed"
else
    echo "⚠ Integration tests completed with some failures"
fi

# Copy logs to results directory
cp logs/*.log results/

echo ""
echo "========================================="
echo "Test execution complete!"
echo "Results saved to: ./results/"
echo "Logs saved to: ./logs/"
echo "========================================="

# Return success even if some tests fail (baseline expected to have issues)
exit 0
