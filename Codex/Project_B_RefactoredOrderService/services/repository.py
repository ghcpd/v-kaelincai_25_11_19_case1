from __future__ import annotations

import copy
import itertools
from typing import Dict, Optional

from .exceptions import RepositoryError
from .models import InventoryReservation, OrderRecord, ValidatedOrderRequest


class OrderRepository:
    """Simulates persistence and idempotent retrieval."""

    def __init__(self) -> None:
        self._orders: Dict[str, OrderRecord] = {}
        self._reference_index: Dict[str, str] = {}
        self._sequence = itertools.count(10000)

    def find_by_reference(self, reference: Optional[str]) -> Optional[OrderRecord]:
        if not reference:
            return None
        order_id = self._reference_index.get(reference)
        if not order_id:
            return None
        return copy.deepcopy(self._orders[order_id])

    def persist(self, request: ValidatedOrderRequest, reservation: InventoryReservation, totals) -> OrderRecord:
        order_id = f"ord_{next(self._sequence)}"
        record = OrderRecord(
            order_id=order_id,
            user_id=request.user_id,
            shipping_address=request.shipping_address,
            items=reservation.items,
            total_amount=totals.total_amount,
            discount_amount=totals.discount_amount,
            payable_amount=totals.payable_amount,
            coupon_code=request.coupon_code,
            metadata=copy.deepcopy(request.metadata),
        )
        self._orders[order_id] = copy.deepcopy(record)
        if request.client_reference:
            self._reference_index[request.client_reference] = order_id
        return copy.deepcopy(record)

    def clear(self) -> None:
        self._orders.clear()
        self._reference_index.clear()
