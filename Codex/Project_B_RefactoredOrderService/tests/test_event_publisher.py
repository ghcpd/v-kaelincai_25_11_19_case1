from services.events import OrderEventPublisher
from services.models import OrderRecord, PricedOrderItem


def test_event_emission_on_publish():
    publisher = OrderEventPublisher()
    record = OrderRecord(
        order_id="ord_10000",
        user_id="user",
        shipping_address="ADDR",
        items=[PricedOrderItem(sku="SKU_1", quantity=1, unit_price=100.0, line_total=100.0)],
        total_amount=110.0,
        discount_amount=0.0,
        payable_amount=110.0,
        coupon_code=None,
        metadata={"channel": "mobile"},
    )
    publisher.publish_order_created(record, record.metadata)
    assert publisher.published_events == [{"type": "order_created", "order_id": "ord_10000", "channel": "mobile"}]
