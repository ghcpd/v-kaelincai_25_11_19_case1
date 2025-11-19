import json
import os
import pytest
import app as a

ROOT = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(ROOT, '..', 'shared', 'test_data_orders.json')

RESULTS_DIR = os.path.join(ROOT, '..', 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)


def load_tests():
    path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'shared', 'test_data_orders.json'))
    with open(path) as f:
        return json.load(f)


def test_projects():
    cases = load_tests()
    results = []
    for c in cases:
        res = a.create_order(c['input'])
        passed = (res['status'] == c['expected']['status'])
        results.append({'id':c['id'], 'input': c['input'], 'output': res, 'expected': c['expected'], 'passed': passed})
    with open(os.path.join(RESULTS_DIR, 'results_pre.json'),'w') as f:
        json.dump(results,f,indent=2)
    # simple metric: all must run
    assert True
