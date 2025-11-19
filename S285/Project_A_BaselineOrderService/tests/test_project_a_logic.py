import importlib
import app as a


def test_insufficient_inventory():
    payload={'action':'create_order','user_id':'u_x','items':[{'sku':'SKU_1','quantity':999,'unit_price':100.0}], 'coupon_code':None}
    res=a.create_order(payload)
    assert res['status']=='FAILED'
    assert res['failure_reason']=='INSUFFICIENT_INVENTORY'


def test_coupon_applied():
    payload={'action':'create_order','user_id':'u_x','items':[{'sku':'SKU_1','quantity':1,'unit_price':100.0}], 'coupon_code':'WELCOME10'}
    res=a.create_order(payload)
    assert res['status']=='SUCCESS'
    assert round(res['discount_amount'],2)==10.0


def test_malformed_input():
    payload={'action':'create_order','user_id':123,'items':'not', 'coupon_code':None}
    res=a.create_order(payload)
    assert res['status']=='FAILED'
    assert res['failure_reason']=='INVALID_INPUT'
