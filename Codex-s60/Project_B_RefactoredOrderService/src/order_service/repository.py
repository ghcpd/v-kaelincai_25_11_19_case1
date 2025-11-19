from typing import Dict, Any, Optional


class OrderRepository:
    def __init__(self):
        self.orders: Dict[str, Dict[str, Any]] = {}
        self.idempotency_map: Dict[str, Dict[str, Any]] = {}
        self._counter = 10001

    def reset(self):
        self.orders.clear()
        self.idempotency_map.clear()
        self._counter = 10001

    def next_order_id(self) -> str:
        oid = f"ord_{self._counter}"
        self._counter += 1
        return oid

    def save_order(self, order: Dict[str, Any], idempotency_key: Optional[str] = None):
        self.orders[order["order_id"]] = order
        if idempotency_key:
            self.idempotency_map[idempotency_key] = order
        return order

    def find_by_idempotency(self, key: str) -> Optional[Dict[str, Any]]:
        return self.idempotency_map.get(key)
