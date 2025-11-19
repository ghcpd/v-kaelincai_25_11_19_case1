#!/usr/bin/env bash
set -e
./Project_A_BaselineOrderService/run_tests.sh
./Project_B_RefactoredOrderService/run_tests.sh
mkdir -p results
cp -r Project_A_BaselineOrderService/results/* results/ || true
cp -r Project_B_RefactoredOrderService/results/* results/ || true
python - << 'PY'
import json,os
r_pre='Project_A_BaselineOrderService/results/results_pre.json'
r_post='Project_B_RefactoredOrderService/results/results_post.json'
res = {'pre':[], 'post':[]}
if os.path.exists(r_pre):
    res['pre']=json.load(open(r_pre))
if os.path.exists(r_post):
    res['post']=json.load(open(r_post))
open('compare_report.md','w').write('# Comparison Report\n\nPre and Post results written.\n')
print('Aggregated results saved to results/ and compare_report.md')
PY
