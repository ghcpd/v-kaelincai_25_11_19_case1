import json
from pathlib import Path

import pytest

from order_service_app import create_order, reset_state, get_event_publisher, get_inventory_service

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = PROJECT_ROOT.parent
TEST_DATA_PATH = REPO_ROOT / "test_data_orders.json"

with TEST_DATA_PATH.open("r", encoding="utf-8") as f:
    TEST_CASES = {tc["id"]: tc for tc in json.load(f)}


def setup_function():
    reset_state()


def test_normal_order_success():
    tc = TEST_CASES["TC1"]
    resp = create_order(tc["input"])
    exp = tc["expected_project_b"]
    assert resp["status"] == "SUCCESS"
    assert resp["total_amount"] == exp["total_amount"]
    assert resp["discount_amount"] == exp["discount_amount"]
    assert resp["payable_amount"] == exp["payable_amount"]


def test_insufficient_inventory():
    tc = TEST_CASES["TC4"]
    resp = create_order(tc["input"])
    assert resp["status"] == "FAILED"
    assert resp["failure_reason"] == "INSUFFICIENT_INVENTORY"


def test_price_mismatch():
    tc = TEST_CASES["TC5"]
    resp = create_order(tc["input"])
    assert resp["status"] == "FAILED"
    assert resp["failure_reason"] == "PRICE_MISMATCH"


def test_invalid_coupon():
    tc = TEST_CASES["TC6"]
    resp = create_order(tc["input"])
    assert resp["status"] == "FAILED"
    assert resp["failure_reason"] == "INVALID_COUPON"


def test_idempotency_not_double_reserving_inventory():
    tc = TEST_CASES["TC10"]
    inv_before = get_inventory_service().inventory.copy()
    first = create_order(tc["input"])
    second = create_order(tc["input"])
    assert first["order_id"] == second["order_id"]
    sku = tc["input"]["items"][0]["sku"]
    assert inv_before[sku] - get_inventory_service().inventory[sku] == tc["input"]["items"][0]["quantity"]
    # Event published once
    assert len(get_event_publisher().events) == 1
