#!/bin/bash
# Master test runner - executes tests for both projects and generates comparison report

echo "================================================================================"
echo "EVALUATION: E-COMMERCE ORDER SERVICE REFACTORING"
echo "Comparing Baseline Monolithic vs. Refactored Modular Architecture"
echo "================================================================================"

# Create results directory
mkdir -p results

echo ""
echo "================================================================================"
echo "PHASE 1: Running Project A - Baseline Monolithic Order Service"
echo "================================================================================"

cd Project_A_BaselineOrderService

if [ ! -d "venv" ]; then
    echo "Setting up Project A..."
    bash setup.sh
fi

echo "Executing Project A tests..."
bash run_tests.sh

# Check if results were generated
if [ ! -f "results/metrics_pre.json" ]; then
    echo "ERROR: Project A did not generate results"
    exit 1
fi

# Copy results to root
cp results/results_pre.json ../results/
cp results/metrics_pre.json ../results/
cp results/log_pre.txt ../results/

cd ..

echo ""
echo "================================================================================"
echo "PHASE 2: Running Project B - Refactored Modular Order Service"
echo "================================================================================"

cd Project_B_RefactoredOrderService

if [ ! -d "venv" ]; then
    echo "Setting up Project B..."
    bash setup.sh
fi

echo "Executing Project B tests..."
bash run_tests.sh

# Check if results were generated
if [ ! -f "results/metrics_post.json" ]; then
    echo "ERROR: Project B did not generate results"
    exit 1
fi

# Copy results to root
cp results/results_post.json ../results/
cp results/metrics_post.json ../results/
cp results/log_post.txt ../results/

cd ..

echo ""
echo "================================================================================"
echo "PHASE 3: Generating Comparison Report"
echo "================================================================================"

python generate_comparison_report.py

echo ""
echo "================================================================================"
echo "TEST EXECUTION COMPLETE"
echo "================================================================================"
echo ""
echo "Results available in:"
echo "  - results/results_pre.json       (Project A detailed results)"
echo "  - results/results_post.json      (Project B detailed results)"
echo "  - results/metrics_pre.json       (Project A metrics)"
echo "  - results/metrics_post.json      (Project B metrics)"
echo "  - results/log_pre.txt            (Project A execution log)"
echo "  - results/log_post.txt           (Project B execution log)"
echo "  - compare_report.md              (Comprehensive comparison)"
echo ""
echo "================================================================================"

# Check if comparison report was generated
if [ -f "compare_report.md" ]; then
    echo "✓ Comparison report generated successfully!"
    echo ""
    echo "Quick Summary:"
    tail -n 30 compare_report.md
else
    echo "⚠ Warning: Comparison report not generated"
fi

echo ""
echo "================================================================================"
