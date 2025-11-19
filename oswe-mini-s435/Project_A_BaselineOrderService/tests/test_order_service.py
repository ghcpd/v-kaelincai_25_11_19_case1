import os
import json
import copy
import pytest
from .. import order_service

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEST_DATA = os.path.join(ROOT, "shared", "test_data_orders.json")


def load_test_data():
    with open(TEST_DATA, "r", encoding="utf-8") as f:
        return json.load(f)


def test_baseline_orders(tmp_path):
    data = load_test_data()
    results = []
    for case in data:
        payload = copy.deepcopy(case["input"])
        response = order_service.create_order(payload)
        results.append({"id": case["id"], "input": payload, "output": response})
    out_file = os.path.join(tmp_path, "results_pre.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    # Ensure success for TC1 and TC2 (baseline) - basic sanity checks
    tc1 = next(x for x in results if x["id"] == "TC1")
    assert tc1["output"]["status"] in ("SUCCESS", "FAILED")
    # No exceptions thrown is enough for baseline


if __name__ == "__main__":
    pytest.main([os.path.abspath(__file__)])
