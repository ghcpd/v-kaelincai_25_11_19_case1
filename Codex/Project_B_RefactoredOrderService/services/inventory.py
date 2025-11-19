from __future__ import annotations

import copy
from typing import Dict, Iterable

from .exceptions import InventoryError
from .models import InventoryReservation, OrderItemRequest, PricedOrderItem


class InventoryService:
    """Responsible for validating availability and reserving stock."""

    def __init__(self, inventory_snapshot: Dict[str, Dict[str, float]]):
        self._inventory = copy.deepcopy(inventory_snapshot)

    def reserve(self, items: Iterable[OrderItemRequest]) -> InventoryReservation:
        priced_items = []
        subtotal = 0.0
        for item in items:
            sku_data = self._inventory.get(item.sku)
            if not sku_data:
                raise InventoryError("UNKNOWN_SKU", f"SKU {item.sku} is not tracked")
            authoritative_price = float(sku_data["unit_price"])
            if item.client_unit_price is not None:
                if round(float(item.client_unit_price), 2) != round(authoritative_price, 2):
                    raise InventoryError("PRICE_MISMATCH", f"SKU {item.sku} price mismatch")
            available = int(sku_data["stock"])
            if item.quantity > available:
                raise InventoryError("INSUFFICIENT_INVENTORY", f"SKU {item.sku} requires {item.quantity}, only {available}")
            line_total = authoritative_price * item.quantity
            priced_item = PricedOrderItem(
                sku=item.sku,
                quantity=item.quantity,
                unit_price=authoritative_price,
                line_total=line_total,
            )
            priced_items.append(priced_item)
            subtotal += line_total
        if subtotal <= 0:
            raise InventoryError("INVALID_TOTAL", "Order subtotal must be positive")
        return InventoryReservation(items=priced_items, subtotal=round(subtotal, 2))

    def commit(self, reservation: InventoryReservation) -> None:
        for item in reservation.items:
            self._inventory[item.sku]["stock"] -= item.quantity

    @property
    def snapshot(self) -> Dict[str, Dict[str, float]]:
        return copy.deepcopy(self._inventory)
