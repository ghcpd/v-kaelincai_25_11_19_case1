#!/usr/bin/env bash
set -e
python -m pytest -q || exit 1
mkdir -p results
cp -n tests/results_post.json results/results_post.json || true
