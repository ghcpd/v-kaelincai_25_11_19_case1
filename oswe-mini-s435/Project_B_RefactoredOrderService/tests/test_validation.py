from Project_B_RefactoredOrderService.validation import OrderValidationService, ValidationError


def test_validation_success():
    svc = OrderValidationService()
    payload = {"user_id": "u1", "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}], "shipping_address": "addr"}
    assert svc.validate(payload) is True


def test_validation_missing_fields():
    svc = OrderValidationService()
    try:
        svc.validate({})
        assert False
    except ValidationError as e:
        assert e.reason == 'MISSING_REQUIRED_FIELDS'


def test_validation_invalid_quantity():
    svc = OrderValidationService()
    payload = {"user_id": "u1", "items": [{"sku": "SKU_1", "quantity": 0, "unit_price": 100.0}], "shipping_address": "addr"}
    try:
        svc.validate(payload)
        assert False
    except ValidationError as e:
        assert e.reason == 'INVALID_QUANTITY'

