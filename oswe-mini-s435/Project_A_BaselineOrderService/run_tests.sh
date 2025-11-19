#!/usr/bin/env bash
set -e
rm -rf results logs || true
mkdir -p results logs
# run pytest
pytest -q Project_A_BaselineOrderService/tests --maxfail=1 || exit 1
# reset inventory
python - <<'PY'
from Project_A_BaselineOrderService import data
data.INVENTORY['SKU_1'] = 100
data.INVENTORY['SKU_2'] = 50
PY
# run test harness to produce results_pre.json in results
python - <<'PY'
import json,copy
from Project_A_BaselineOrderService.tests.test_order_service import load_test_data
from Project_A_BaselineOrderService import order_service

cases = load_test_data()
results = []
for c in cases:
    payload = copy.deepcopy(c['input'])
    out = order_service.create_order(payload)
    results.append({"id": c['id'], "input": payload, "output": out, "expected": c.get('expected')})

with open('results/results_pre.json','w',encoding='utf-8') as f:
    json.dump(results,f,indent=2)

with open('results/log_pre.txt','w',encoding='utf-8') as f:
    f.write('\n'.join(order_service.publisher.get_logs()))
print('Wrote results to results/')
PY
