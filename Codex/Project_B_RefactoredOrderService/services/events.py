from __future__ import annotations

from typing import Dict, List

from .models import OrderRecord


class OrderEventPublisher:
    """Mock publisher that records emitted events for observability."""

    def __init__(self) -> None:
        self._events: List[Dict[str, str]] = []

    def publish_order_created(self, record: OrderRecord, metadata) -> None:
        self._events.append({
            "type": "order_created",
            "order_id": record.order_id,
            "channel": (metadata or {}).get("channel"),
        })

    @property
    def published_events(self) -> List[Dict[str, str]]:
        return list(self._events)
