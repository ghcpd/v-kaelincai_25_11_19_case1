# In-memory repository with idempotency support
class InMemoryRepository:
    def __init__(self):
        self._orders = {}
        self._by_client_ref = {}

    def save_order(self, order):
        self._orders[order["order_id"]] = order
        if order.get("client_reference"):
            self._by_client_ref[order["client_reference"]] = order

    def get_order_by_id(self, order_id):
        return self._orders.get(order_id)

    def find_by_client_reference(self, client_reference):
        return self._by_client_ref.get(client_reference)

    def all_orders(self):
        return list(self._orders.values())

    def clear(self):
        self._orders.clear()
        self._by_client_ref.clear()
