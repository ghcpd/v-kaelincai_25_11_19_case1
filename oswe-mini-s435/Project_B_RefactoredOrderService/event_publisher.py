# Mock event publisher for Project B modular

class MockEventPublisher:
    def __init__(self):
        self.events = []
        self.published_ids = set()

    def publish(self, event):
        # idempotent publishing guard
        order_id = event.get('order_id')
        if order_id in self.published_ids:
            return
        self.published_ids.add(order_id)
        self.events.append(event)

    def get_events(self):
        return list(self.events)

    def clear(self):
        self.events.clear()
        self.published_ids.clear()
