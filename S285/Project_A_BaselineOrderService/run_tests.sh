#!/usr/bin/env bash
set -e
python -m pytest -q || exit 1
mkdir -p results
cp -n tests/results_pre.json results/results_pre.json || true
