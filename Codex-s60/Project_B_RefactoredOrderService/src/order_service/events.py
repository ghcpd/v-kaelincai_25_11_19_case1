from typing import List, Dict, Any


class OrderEventPublisher:
    def __init__(self):
        self.events: List[Dict[str, Any]] = []

    def reset(self):
        self.events.clear()

    def publish_order_created(self, order_id: str):
        self.events.append({"type": "order_created", "order_id": order_id})
