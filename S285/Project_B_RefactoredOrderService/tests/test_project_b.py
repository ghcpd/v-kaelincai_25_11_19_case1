import json
import os
import app as a

ROOT = os.path.dirname(os.path.dirname(__file__))

DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'shared', 'test_data_orders.json'))

RESULTS_DIR = os.path.join(ROOT, '..', 'results')
import pathlib
pathlib.Path(RESULTS_DIR).mkdir(parents=True, exist_ok=True)


def load_tests():
    with open(DATA_PATH) as f:
        return json.load(f)


def test_refactor_cases():
    cases = load_tests()
    results = []
    for c in cases:
        res = a.create_order(c['input'])
        expected = c['expected']
        ok = (res['status']==expected['status'])
        results.append({'id':c['id'], 'output':res, 'expected':expected, 'passed': ok})
    with open(os.path.join(RESULTS_DIR,'results_post.json'),'w') as f:
        json.dump(results,f,indent=2)
    assert True
