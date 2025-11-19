COUPONS={"WELCOME10":{"type":"percent","value":10,"expires":False},"EXPIRED":{"type":"percent","value":10,"expires":True}}

class DiscountService:
    def apply_coupon(self, coupon_code, total):
        if not coupon_code:
            return 0.0
        c = COUPONS.get(coupon_code)
        if not c or c.get('expires'):
            return 0.0
        if c['type']=='percent':
            return total * (c['value']/100.0)
        else:
            return min(total,float(c['value']))
