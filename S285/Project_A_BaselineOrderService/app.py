import json
import uuid

# Monolithic OrderController (single create_order function)
INVENTORY = {"SKU_1": 10, "SKU_2": 5}
PRICES = {"SKU_1": 100.0, "SKU_2": 50.0}
COUPONS = {"WELCOME10": {"type":"percent","value":10,"expires":False}, "EXPIRED": {"type":"percent","value":10,"expires":True}}
ORDERS = {}


def create_order(payload):
    # Inline validation, inventory, discount, pricing, persistence, publishing
    try:
        if payload.get("action") != "create_order":
            return {"status":"FAILED","failure_reason":"INVALID_ACTION"}
        user_id = payload.get("user_id")
        items = payload.get("items")
        if not user_id or not items or not isinstance(items, list):
            return {"status":"FAILED","failure_reason":"INVALID_INPUT"}
        # Validate quantities
        total = 0.0
        detailed = []
        for it in items:
            sku = it.get("sku")
            qty = int(it.get("quantity")) if it.get("quantity") is not None else 0
            if qty <= 0:
                return {"status":"FAILED","failure_reason":"INVALID_QUANTITY"}
            if sku not in PRICES:
                return {"status":"FAILED","failure_reason":"UNKNOWN_SKU"}
            # Inventory inline
            if INVENTORY.get(sku,0) < qty:
                return {"status":"FAILED","failure_reason":"INSUFFICIENT_INVENTORY"}
            price = PRICES[sku]*qty
            total += price
            detailed.append({"sku":sku,"quantity":qty,"final_price":price})
        # Apply coupon inline
        coupon_code = payload.get("coupon_code")
        discount_amount = 0.0
        if coupon_code:
            c = COUPONS.get(coupon_code)
            if c and not c.get("expires"):
                if c["type"]=="percent":
                    discount_amount = total * (c["value"]/100.0)
                else:
                    discount_amount = min(total, float(c["value"]))
            else:
                # silent ignore on expired
                discount_amount = 0.0
        payable = max(0.0, total - discount_amount)
        # Save order
        order_id = "ord_" + str(uuid.uuid4())
        ORDERS[order_id] = {"user_id":user_id, "items":items, "total":total, "discount":discount_amount}
        # Deduct inventory
        for it in items:
            sku = it.get("sku")
            INVENTORY[sku] = INVENTORY[sku] - int(it.get("quantity"))
        # Simulate publish
        event = {"type":"order.created","order_id":order_id}
        # return response
        return {"status":"SUCCESS","order_id":order_id,"total_amount":total,"discount_amount":discount_amount,"payable_amount":payable,"failure_reason":None,"items":detailed}
    except Exception as e:
        return {"status":"FAILED","failure_reason":"EXCEPTION"}

if __name__ == "__main__":
    import sys
    sample={"action":"create_order","user_id":"u_123","items":[{"sku":"SKU_1","quantity":2,"unit_price":100.0}],"coupon_code":"WELCOME10","shipping_address":"ADDR_001"}
    print(json.dumps(create_order(sample), indent=2))
