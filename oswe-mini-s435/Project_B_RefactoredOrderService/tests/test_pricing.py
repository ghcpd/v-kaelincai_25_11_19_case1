from Project_B_RefactoredOrderService.pricing import OrderPricingService, PricingError


def test_pricing_success():
    svc = OrderPricingService(prices={"SKU_1": 100.0})
    total, items = svc.calculate_totals([{"sku":"SKU_1","quantity":2,"unit_price":100.0}])
    assert total == 200.0


def test_pricing_price_mismatch():
    svc = OrderPricingService(prices={"SKU_1": 100.0})
    try:
        svc.calculate_totals([{"sku":"SKU_1","quantity":1,"unit_price":90.0}])
        assert False
    except PricingError as e:
        assert e.reason == 'PRICE_MISMATCH'

