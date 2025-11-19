import pytest
from order_service.validation import OrderValidationService
from order_service.errors import BusinessError


@pytest.fixture
def svc():
    return OrderValidationService()


def test_missing_user_id(svc):
    with pytest.raises(BusinessError) as exc:
        svc.validate({"action": "create_order", "items": [], "shipping_address": "ADDR"})
    assert exc.value.code == "MISSING_FIELD"


def test_coupon_code_type_error(svc):
    payload = {
        "action": "create_order",
        "user_id": "u",
        "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}],
        "shipping_address": "ADDR",
        "coupon_code": 1234,
    }
    with pytest.raises(BusinessError) as exc:
        svc.validate(payload)
    assert exc.value.code == "INVALID_FIELD_TYPE"


def test_zero_quantity_invalid(svc):
    payload = {
        "action": "create_order",
        "user_id": "u",
        "items": [{"sku": "SKU_1", "quantity": 0, "unit_price": 100.0}],
        "shipping_address": "ADDR",
    }
    with pytest.raises(BusinessError) as exc:
        svc.validate(payload)
    assert exc.value.code == "INVALID_QUANTITY"


def test_items_must_be_list(svc):
    payload = {
        "action": "create_order",
        "user_id": "u",
        "items": "SKU_1",
        "shipping_address": "ADDR",
    }
    with pytest.raises(BusinessError) as exc:
        svc.validate(payload)
    assert exc.value.code == "INVALID_FIELD_TYPE"
