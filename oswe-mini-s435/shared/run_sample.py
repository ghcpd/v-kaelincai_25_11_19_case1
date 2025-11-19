import json
import sys
sys.path.append('c:\\chatWorkspace')

from Project_A_BaselineOrderService import order_service as a_service
from Project_B_RefactoredOrderService import application as b_app

payload = {"action":"create_order","user_id":"u_sample","client_reference":"ref-sample","items":[{"sku":"SKU_1","quantity":2,"unit_price":100.0}],"coupon_code":"WELCOME10","shipping_address":"ADDR_SAMPLE","metadata":{"source":"cli"}}

print('=== Project A (Baseline) ===')
print(json.dumps(a_service.create_order(payload), indent=2))

print('=== Project B (Refactored) ===')
# ensure reset
b_app.reset_state()
print(json.dumps(b_app.create_order(payload), indent=2))
