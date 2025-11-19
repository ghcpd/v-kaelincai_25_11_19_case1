import app as application


def test_full_flow():
    payload={'action':'create_order','user_id':'u_int','items':[{'sku':'SKU_1','quantity':1}], 'coupon_code':'WELCOME10'}
    res=application.create_order(payload)
    assert res['status']=='SUCCESS'
    assert res['discount_amount']>0


def test_failed_inventory():
    payload={'action':'create_order','user_id':'u_int','items':[{'sku':'SKU_1','quantity':999}], 'coupon_code':None}
    res=application.create_order(payload)
    assert res['status']=='FAILED' and res['failure_reason']=='INSUFFICIENT_INVENTORY'
