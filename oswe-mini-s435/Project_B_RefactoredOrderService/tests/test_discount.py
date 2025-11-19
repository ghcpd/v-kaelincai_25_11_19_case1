from Project_B_RefactoredOrderService.discount import DiscountService, DiscountError


def test_discount_percent():
    s = DiscountService(coupons={"X": {"type":"PERCENT","value":10,"active":True}})
    assert s.calculate("X", 100.0) == 10.0


def test_discount_invalid_code():
    s = DiscountService(coupons={})
    try:
        s.calculate("BAD", 100.0)
        assert False
    except DiscountError as e:
        assert e.reason == 'INVALID_COUPON'


def test_discount_amount_cap():
    s = DiscountService(coupons={"A": {"type":"AMOUNT","value":50, "active": True}})
    assert s.calculate("A", 30.0) == 30.0

