from .data import COUPONS

class DiscountError(Exception):
    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)

class DiscountService:
    def __init__(self, coupons=None):
        self.coupons = coupons if coupons is not None else COUPONS

    def calculate(self, coupon_code, total_amount):
        if not coupon_code:
            return 0.0
        if not isinstance(coupon_code, str):
            raise DiscountError('INVALID_COUPON')
        coupon = self.coupons.get(coupon_code)
        if not coupon or not coupon.get('active'):
            raise DiscountError('INVALID_COUPON')
        if coupon.get('type') == 'PERCENT':
            return total_amount * coupon.get('value') / 100.0
        elif coupon.get('type') == 'AMOUNT':
            return min(total_amount, coupon.get('value'))
        return 0.0
