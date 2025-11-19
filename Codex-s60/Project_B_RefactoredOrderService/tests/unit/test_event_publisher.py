from order_service.events import OrderEventPublisher


def test_publish_and_reset():
    pub = OrderEventPublisher()
    pub.publish_order_created("ord_1")
    assert pub.events == [{"type": "order_created", "order_id": "ord_1"}]
    pub.reset()
    assert pub.events == []
