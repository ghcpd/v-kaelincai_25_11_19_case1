import pytest
from pathlib import Path
from order_service.discount import DiscountService
from order_service.errors import BusinessError


@pytest.fixture
def svc(tmp_path):
    coupon_path = tmp_path / "coupons.json"
    coupon_path.write_text(
        '{"P10": {"type": "percent", "value": 0.1, "max_discount": 50, "expired": false},'
        ' "FIX5": {"type": "fixed", "value": 5, "max_discount": 5, "expired": false},'
        ' "EXP": {"type": "percent", "value": 0.2, "max_discount": 10, "expired": true}}',
        encoding="utf-8",
    )
    return DiscountService(coupon_path)


def test_percent_coupon(svc):
    disc = svc.calculate_discount(100.0, "P10")
    assert disc == 10.0


def test_fixed_coupon_cap(svc):
    disc = svc.calculate_discount(3.0, "FIX5")
    assert disc == 3.0


def test_expired_coupon_raises(svc):
    with pytest.raises(BusinessError) as exc:
        svc.calculate_discount(50.0, "EXP")
    assert exc.value.code == "INVALID_COUPON"
