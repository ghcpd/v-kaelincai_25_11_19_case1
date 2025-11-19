from services.pricing import OrderPricingService
from services.discount import DiscountService


def test_pricing():
    svc=OrderPricingService()
    total,detailed=svc.calc_totals([{'sku':'SKU_1','quantity':2},{'sku':'SKU_2','quantity':1}])
    assert total==250.0


def test_discount():
    svc=DiscountService()
    assert round(svc.apply_coupon('WELCOME10',250.0),2)==25.0
    assert svc.apply_coupon('EXPIRED',250.0)==0.0
    assert svc.apply_coupon(None,250.0)==0.0
