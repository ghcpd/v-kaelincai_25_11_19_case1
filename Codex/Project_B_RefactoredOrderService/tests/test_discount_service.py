import pytest

from data_sources import DEFAULT_COUPONS
from services.discount import DiscountService
from services.exceptions import DiscountError


def test_percentage_discount_with_cap():
    service = DiscountService(DEFAULT_COUPONS)
    discount = service.calculate("WELCOME10", total_amount=500.0, shipping_fee=0.0)
    assert discount == 50.0


def test_amount_discount_applied():
    service = DiscountService(DEFAULT_COUPONS)
    discount = service.calculate("VIP50", total_amount=100.0, shipping_fee=0.0)
    assert discount == 50.0


def test_shipping_coupon_applies_only_shipping_fee():
    service = DiscountService(DEFAULT_COUPONS)
    discount = service.calculate("FREESHIP", total_amount=120.0, shipping_fee=10.0)
    assert discount == 10.0


def test_invalid_coupon_rejected():
    service = DiscountService(DEFAULT_COUPONS)
    with pytest.raises(DiscountError):
        service.calculate("UNKNOWN", total_amount=100.0, shipping_fee=0.0)
