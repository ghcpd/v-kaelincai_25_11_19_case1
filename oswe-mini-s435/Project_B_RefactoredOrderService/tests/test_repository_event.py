from Project_B_RefactoredOrderService.repository import InMemoryRepository
from Project_B_RefactoredOrderService.event_publisher import MockEventPublisher


def test_repo_save_and_find():
    repo = InMemoryRepository()
    order = {"order_id": "ord_1", "client_reference": "c1"}
    repo.save_order(order)
    assert repo.get_order_by_id("ord_1") is not None
    assert repo.find_by_client_reference("c1") is not None


def test_event_publisher_idempotent():
    pub = MockEventPublisher()
    pub.publish({'event': 'created', 'order_id': 'ord_x'})
    pub.publish({'event': 'created', 'order_id': 'ord_x'})
    assert len(pub.get_events()) == 1

