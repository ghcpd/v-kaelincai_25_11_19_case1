# Simple in-memory repository for Project A baseline

class InMemoryRepository:
    def __init__(self):
        self._orders = {}

    def save_order(self, order):
        self._orders[order["order_id"]] = order

    def get_order_by_id(self, order_id):
        return self._orders.get(order_id)

    def find_by_client_reference(self, client_reference):
        for o in self._orders.values():
            if o.get("client_reference") == client_reference:
                return o
        return None

    def all_orders(self):
        return list(self._orders.values())
