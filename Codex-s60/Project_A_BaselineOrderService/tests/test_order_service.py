import json
from pathlib import Path

import pytest

from src import order_service

ROOT = Path(__file__).resolve().parents[2]
TEST_DATA_PATH = ROOT / "test_data_orders.json"

with TEST_DATA_PATH.open("r", encoding="utf-8") as f:
    TEST_CASES = {tc["id"]: tc for tc in json.load(f)}


def setup_function():
    order_service.reset_state()


def test_normal_order_success():
    tc = TEST_CASES["TC1"]
    resp = order_service.create_order(tc["input"])
    exp = tc["expected_project_b"]
    assert resp["status"] == "SUCCESS"
    assert resp["total_amount"] == exp["total_amount"]
    assert resp["discount_amount"] == exp["discount_amount"]
    assert resp["payable_amount"] == exp["payable_amount"]


def test_insufficient_inventory():
    tc = TEST_CASES["TC4"]
    resp = order_service.create_order(tc["input"])
    assert resp["status"] == "FAILED"
    assert resp["failure_reason"] == "INSUFFICIENT_INVENTORY"


def test_price_mismatch():
    tc = TEST_CASES["TC5"]
    resp = order_service.create_order(tc["input"])
    assert resp["status"] == "FAILED"
    assert resp["failure_reason"] == "PRICE_MISMATCH"


def test_invalid_coupon():
    tc = TEST_CASES["TC6"]
    resp = order_service.create_order(tc["input"])
    assert resp["status"] == "FAILED"
    assert resp["failure_reason"] == "INVALID_COUPON"


def test_idempotency_key_returns_same_order():
    tc = TEST_CASES["TC10"]
    before_inventory = order_service.INVENTORY.copy()
    first = order_service.create_order(tc["input"])
    second = order_service.create_order(tc["input"])
    assert first["status"] == "SUCCESS"
    assert second["status"] == "SUCCESS"
    assert first["order_id"] == second["order_id"]
    # Ensure inventory decremented only once
    sku = tc["input"]["items"][0]["sku"]
    assert before_inventory[sku] - order_service.INVENTORY[sku] == tc["input"]["items"][0]["quantity"]
