import pytest

from services.exceptions import OrderValidationError
from services.validation import OrderValidationService


@pytest.fixture
def service():
    return OrderValidationService()


def test_validate_success_normal_case(service):
    payload = {
        "action": "create_order",
        "user_id": "user",
        "shipping_address": "ADDR",
        "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100}],
        "metadata": {"source": "app"},
    }
    result = service.validate(payload)
    assert result.user_id == "user"
    assert result.items[0].sku == "SKU_1"


def test_validate_rejects_missing_user(service):
    payload = {
        "action": "create_order",
        "shipping_address": "ADDR",
        "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100}],
    }
    with pytest.raises(OrderValidationError) as exc:
        service.validate(payload)
    assert exc.value.code == "INVALID_USER"


def test_validate_non_dict_metadata(service):
    payload = {
        "action": "create_order",
        "user_id": "user",
        "shipping_address": "ADDR",
        "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100}],
        "metadata": "oops",
    }
    with pytest.raises(OrderValidationError) as exc:
        service.validate(payload)
    assert exc.value.code == "INVALID_METADATA"


def test_validate_enforces_coupon_type(service):
    payload = {
        "action": "create_order",
        "user_id": "user",
        "shipping_address": "ADDR",
        "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100}],
        "coupon_code": 12345,
    }
    with pytest.raises(OrderValidationError) as exc:
        service.validate(payload)
    assert exc.value.code == "INVALID_COUPON_TYPE"
