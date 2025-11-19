from order_service.pricing import OrderPricingService
from order_service.models import ItemInput


def test_shipping_fee_threshold():
    svc = OrderPricingService()
    items = [ItemInput(sku="SKU", quantity=2, unit_price=100.0)]
    res = svc.compute(items, discount_amount=0.0)
    assert res["shipping_fee"] == 0.0
    assert res["total_amount"] == 200.0


def test_non_negative_payable():
    svc = OrderPricingService()
    items = [ItemInput(sku="SKU", quantity=1, unit_price=50.0)]
    res = svc.compute(items, discount_amount=100.0)
    assert res["payable_amount"] == 0.0
