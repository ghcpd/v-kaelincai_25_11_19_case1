from Project_B_RefactoredOrderService import application
from Project_B_RefactoredOrderService.repository import InMemoryRepository


def test_no_order_persisted_on_failure():
    application.reset_state()
    # Provide a payload that will fail inventory
    payload = {"action":"create_order","user_id":"u_fail","client_reference":"ref_fail","items":[{"sku":"SKU_1","quantity":9999,"unit_price":100.0}],"shipping_address":"ADDR_F"}
    res = application.create_order(payload)
    assert res['status'] == 'FAILED'
    # repo should have no orders
    assert application.repository.all_orders() == []

