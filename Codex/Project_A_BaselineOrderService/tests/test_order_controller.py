import json
import pathlib

import pytest

from order_controller import build_controller

TEST_DATA_PATH = pathlib.Path(__file__).resolve().parents[2] / "test_data_orders.json"
with TEST_DATA_PATH.open("r", encoding="utf-8") as handle:
    TEST_CASES = {entry["name"]: entry for entry in json.load(handle)}


def _expected(name: str):
    return TEST_CASES[name]["expected_post"]


def _payloads(name: str):
    return TEST_CASES[name]["payloads"]


def test_happy_path_matches_expected_totals():
    controller = build_controller()
    payload = _payloads("normal_valid_coupon")[0]
    expected = _expected("normal_valid_coupon")[0]
    response = controller.create_order(payload)
    assert response == expected


def test_validation_failure_missing_user():
    controller = build_controller()
    payload = _payloads("invalid_missing_user")[0]
    expected = _expected("invalid_missing_user")[0]
    response = controller.create_order(payload)
    assert response == expected


def test_idempotent_request_returns_cached_response():
    controller = build_controller()
    payload_one, payload_two = _payloads("idempotent_repeat")
    expected_one, expected_two = _expected("idempotent_repeat")
    first = controller.create_order(payload_one)
    second = controller.create_order(payload_two)
    assert first == expected_one
    assert second == expected_two


def test_price_mismatch_guard():
    controller = build_controller()
    payload = _payloads("price_mismatch_case")[0]
    expected = _expected("price_mismatch_case")[0]
    response = controller.create_order(payload)
    assert response == expected


def test_parallel_inventory_pressure_second_request_fails():
    controller = build_controller()
    first_payload, second_payload = _payloads("parallel_inventory_pressure")
    expected_success, expected_failure = _expected("parallel_inventory_pressure")
    first_response = controller.create_order(first_payload)
    second_response = controller.create_order(second_payload)
    assert first_response == expected_success
    assert second_response == expected_failure
