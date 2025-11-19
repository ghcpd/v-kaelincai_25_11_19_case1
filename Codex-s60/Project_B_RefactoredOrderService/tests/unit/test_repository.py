from order_service.repository import OrderRepository


def test_save_and_idempotency_lookup():
    repo = OrderRepository()
    order = {"order_id": "ord_10001"}
    repo.save_order(order, idempotency_key="key1")
    found = repo.find_by_idempotency("key1")
    assert found == order


def test_reset_clears_state():
    repo = OrderRepository()
    repo.save_order({"order_id": "ord_10001"}, idempotency_key="k")
    repo.reset()
    assert repo.find_by_idempotency("k") is None
    assert repo.next_order_id() == "ord_10001"
