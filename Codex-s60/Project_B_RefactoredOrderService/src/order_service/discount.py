import json
from pathlib import Path
from .errors import BusinessError, ERROR_CODES


class DiscountService:
    def __init__(self, coupon_path: Path):
        with coupon_path.open("r", encoding="utf-8") as f:
            self.coupons = json.load(f)

    def calculate_discount(self, total_items_amount: float, coupon_code: str | None) -> float:
        if not coupon_code:
            return 0.0
        coupon = self.coupons.get(coupon_code)
        if not coupon or coupon.get("expired"):
            raise BusinessError(ERROR_CODES["INVALID_COUPON"], "Coupon invalid or expired")
        ctype = coupon.get("type")
        value = float(coupon.get("value", 0))
        max_discount = float(coupon.get("max_discount", total_items_amount))
        if ctype == "percent":
            discount = total_items_amount * value
        elif ctype == "fixed":
            discount = value
        else:
            raise BusinessError(ERROR_CODES["INVALID_COUPON"], "Unknown coupon type")
        discount = min(discount, max_discount, total_items_amount)
        if discount < 0:
            discount = 0.0
        return discount
