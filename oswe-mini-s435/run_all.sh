#!/usr/bin/env bash
set -e
rm -rf results || true
mkdir -p results
# Run baseline
pushd Project_A_BaselineOrderService
bash run_tests.sh || (echo 'Project A tests failed' && exit 1)
popd
# Copy its results to root
cp -r Project_A_BaselineOrderService/results results/pre || true
# Run refactored
pushd Project_B_RefactoredOrderService
bash run_tests.sh || (echo 'Project B tests failed' && exit 1)
popd
cp -r Project_B_RefactoredOrderService/results results/post || true
# Run comparison
python shared/compare_results.py
