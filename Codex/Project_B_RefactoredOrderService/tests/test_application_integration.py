import json
import pathlib

import pytest

from order_application_service import build_application_service

TEST_DATA_PATH = pathlib.Path(__file__).resolve().parents[2] / "test_data_orders.json"
with TEST_DATA_PATH.open("r", encoding="utf-8") as handle:
    TEST_CASES = json.load(handle)


@pytest.mark.parametrize("case", TEST_CASES, ids=[case["name"] for case in TEST_CASES])
def test_application_service_matches_expected(case):
    service = build_application_service()
    responses = []
    for payload in case["payloads"]:
        responses.append(service.create_order(payload))
    assert responses == case["expected_post"]
