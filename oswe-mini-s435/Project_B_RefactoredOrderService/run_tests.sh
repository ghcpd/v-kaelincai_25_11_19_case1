#!/usr/bin/env bash
set -e
rm -rf results logs || true
mkdir -p results logs
pytest -q Project_B_RefactoredOrderService/tests --maxfail=1 || exit 1
# Run integration harness to produce results_post.json
python - <<'PY'
import json,copy
from Project_B_RefactoredOrderService.tests.test_integration import load_test_data
from Project_B_RefactoredOrderService import application

application.reset_state()
cases = load_test_data()
results = []
for c in cases:
    payload = copy.deepcopy(c['input'])
    out = application.create_order(payload)
    results.append({"id": c['id'], "input": payload, "output": out, "expected": c.get('expected')})

with open('results/results_post.json','w',encoding='utf-8') as f:
    json.dump(results,f,indent=2)

with open('results/log_post.txt','w',encoding='utf-8') as f:
    f.write('\n'.join(str(e) for e in application.publisher.get_events()))
print('Wrote results to results/')
PY
