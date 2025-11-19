from __future__ import annotations

import copy
from typing import Dict, Optional

from .exceptions import DiscountError


class DiscountService:
    """Encapsulates coupon lookup and discount calculation rules."""

    def __init__(self, coupon_table: Dict[str, Dict[str, float]]):
        self._coupons = copy.deepcopy(coupon_table)

    def calculate(self, coupon_code: Optional[str], total_amount: float, shipping_fee: float) -> float:
        if not coupon_code:
            return 0.0
        coupon = self._coupons.get(coupon_code.upper())
        if not coupon or not coupon.get("active"):
            raise DiscountError("INVALID_COUPON", "Coupon missing or inactive")
        coupon_type = coupon.get("type")
        value = float(coupon.get("value", 0.0))
        discount = 0.0
        if coupon_type == "percent":
            discount = (value / 100.0) * total_amount
            max_discount = coupon.get("max_discount")
            if max_discount is not None:
                discount = min(discount, float(max_discount))
        elif coupon_type == "amount":
            discount = value
        elif coupon_type == "shipping":
            discount = min(shipping_fee, shipping_fee * value)
        else:
            raise DiscountError("INVALID_COUPON", "Unsupported coupon type")
        return max(0.0, round(min(discount, total_amount), 2))
