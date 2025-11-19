import json
import copy
from Project_A_BaselineOrderService.tests.test_order_service import load_test_data
from Project_A_BaselineOrderService import order_service
import os

if __name__ == '__main__':
    os.makedirs('results', exist_ok=True)
    # reset inventory
    from Project_A_BaselineOrderService import data
    data.INVENTORY['SKU_1'] = 100
    data.INVENTORY['SKU_2'] = 50

    cases = load_test_data()
    results = []
    for c in cases:
        payload = copy.deepcopy(c['input'])
        out = order_service.create_order(payload)
        results.append({'id': c['id'], 'input': payload, 'output': out, 'expected': c.get('expected')})

    with open('results/results_pre.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    with open('results/log_pre.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(order_service.publisher.get_logs()))
    print('Project A results written to results/')
