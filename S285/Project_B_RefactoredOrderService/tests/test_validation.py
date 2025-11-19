from services.validation import validate_payload


def test_valid_payload():
    payload={'action':'create_order','user_id':'u_1','items':[{'sku':'SKU_1','quantity':1}]}
    ok,reason=validate_payload(payload)
    assert ok


def test_missing_user():
    payload={'action':'create_order','items':[{'sku':'SKU_1','quantity':1}]}
    ok,reason=validate_payload(payload)
    assert not ok and reason=='INVALID_USER'


def test_nonstring_coupon():
    payload={'action':'create_order','user_id':'u_1','items':[{'sku':'SKU_1','quantity':1}], 'coupon_code':123}
    ok,reason=validate_payload(payload)
    assert ok
