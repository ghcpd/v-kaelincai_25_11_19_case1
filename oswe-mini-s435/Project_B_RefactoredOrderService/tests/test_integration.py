import os
import json
import copy
import pytest
from Project_B_RefactoredOrderService import application

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEST_DATA = os.path.join(ROOT, "shared", "test_data_orders.json")


def load_test_data():
    with open(TEST_DATA, "r", encoding="utf-8") as f:
        return json.load(f)


def test_refactored_orders(tmp_path):
    application.reset_state()
    data = load_test_data()
    results = []
    for case in data:
        payload = copy.deepcopy(case["input"])
        response = application.create_order(payload)
        results.append({"id": case["id"], "input": payload, "output": response, "expected": case.get('expected')})
        # Additional idempotency check for TC7: call twice
        if case["id"] == "TC7":
            response2 = application.create_order(payload)
            assert response['status'] == response2['status']
            if response['status'] == 'SUCCESS':
                assert response['order_id'] == response2['order_id']
    out_file = os.path.join(tmp_path, "results_post.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    # Validate that invariant payable == total - discount
    for r in results:
        out = r['output']
        if out['status'] == 'SUCCESS':
            assert abs(out['payable_amount'] - (out['total_amount'] - out['discount_amount'])) < 0.001


if __name__ == "__main__":
    pytest.main([os.path.abspath(__file__)])
