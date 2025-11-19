from application_service import OrderApplicationService

svc = OrderApplicationService()

create_order = svc.create_order

if __name__=='__main__':
    import json
    import sys
    payload={"action":"create_order","user_id":"u_123","items":[{"sku":"SKU_1","quantity":2}],"coupon_code":"WELCOME10"}
    print(json.dumps(create_order(payload), indent=2))
