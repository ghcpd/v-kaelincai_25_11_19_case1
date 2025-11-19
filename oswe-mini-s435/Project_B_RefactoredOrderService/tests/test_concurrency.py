import threading
from Project_B_RefactoredOrderService import application


def worker(payload, outputs, idx):
    out = application.create_order(payload)
    outputs[idx] = out


def test_concurrency_inventory(tmp_path):
    application.reset_state()
    application.repository.clear()
    # Two threads buying SKU_2 of quantity 30 each while inventory is 50
    p1 = {"action":"create_order","user_id":"u_a","client_reference":"c_conc1","items":[{"sku":"SKU_2","quantity":30,"unit_price":50.0}],"shipping_address":"ADDR_C"}
    p2 = {"action":"create_order","user_id":"u_b","client_reference":"c_conc2","items":[{"sku":"SKU_2","quantity":30,"unit_price":50.0}],"shipping_address":"ADDR_C"}
    outputs = [None, None]
    t1 = threading.Thread(target=worker, args=(p1, outputs, 0))
    t2 = threading.Thread(target=worker, args=(p2, outputs, 1))
    t1.start(); t2.start()
    t1.join(); t2.join()
    # Exactly one should succeed, the other should fail with insufficient inventory
    success_count = sum(1 for o in outputs if o and o['status'] == 'SUCCESS')
    assert success_count == 1

