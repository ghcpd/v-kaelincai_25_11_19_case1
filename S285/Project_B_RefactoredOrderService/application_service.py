from services.validation import validate_payload
from services.inventory import InventoryService
from services.discount import DiscountService
from services.pricing import OrderPricingService
from services.repository import OrderRepository
from services.events import OrderEventPublisher

class OrderApplicationService:
    def __init__(self):
        self.validator = validate_payload
        self.inventory = InventoryService()
        self.discount = DiscountService()
        self.pricing = OrderPricingService()
        self.repo = OrderRepository()
        self.publisher = OrderEventPublisher()

    def create_order(self, payload):
        ok, reason = self.validator(payload)
        if not ok:
            return {"status":"FAILED","failure_reason":reason}
        try:
            total, detailed = self.pricing.calc_totals(payload['items'])
        except Exception as e:
            return {"status":"FAILED","failure_reason":str(e)}
        # discount
        discount_amount = self.discount.apply_coupon(payload.get('coupon_code'), total)
        payable = max(0.0, total - discount_amount)
        # inventory check and reserve
        ok, inv_reason = self.inventory.check_and_reserve(payload['items'])
        if not ok:
            return {"status":"FAILED","failure_reason":inv_reason}
        # persist
        order_obj = {"user_id":payload['user_id'],"items":payload['items'],"total_amount":total,"discount_amount":discount_amount}
        order_id = self.repo.save(order_obj)
        # publish
        self.publisher.publish({"type":"order.created","order_id":order_id})
        return {"status":"SUCCESS","order_id":order_id,"total_amount":total,"discount_amount":discount_amount,"payable_amount":payable,"failure_reason":None,"items":detailed}

if __name__ == '__main__':
    import json
    svc = OrderApplicationService()
    payload={"action":"create_order","user_id":"u_123","items":[{"sku":"SKU_1","quantity":2,"unit_price":100.0}],"coupon_code":"WELCOME10","shipping_address":"ADDR_001"}
    print(json.dumps(svc.create_order(payload), indent=2))
