from services.models import InventoryReservation, OrderItemRequest, PricedOrderItem, ValidatedOrderRequest
from services.repository import OrderRepository


def _reservation():
    return InventoryReservation(
        items=[PricedOrderItem(sku="SKU_1", quantity=1, unit_price=100.0, line_total=100.0)],
        subtotal=100.0,
    )


def _request(reference=None):
    return ValidatedOrderRequest(
        action="create_order",
        user_id="user",
        shipping_address="ADDR",
        items=[OrderItemRequest(sku="SKU_1", quantity=1, client_unit_price=100.0)],
        coupon_code=None,
        metadata={"client_reference": reference} if reference else {},
        client_reference=reference,
    )


def test_repo_persists_and_retrieves_by_reference():
    repo = OrderRepository()
    reservation = _reservation()
    request = _request(reference="abc")
    record = repo.persist(request, reservation, totals=type("Totals", (), {"total_amount": 110.0, "discount_amount": 0.0, "payable_amount": 110.0}))
    assert record.order_id.startswith("ord_")
    cached = repo.find_by_reference("abc")
    assert cached.order_id == record.order_id
