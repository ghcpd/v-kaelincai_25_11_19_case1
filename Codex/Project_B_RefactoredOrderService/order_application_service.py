from __future__ import annotations

from typing import Any, Dict

from data_sources import DEFAULT_COUPONS, DEFAULT_INVENTORY
from services.discount import DiscountService
from services.events import OrderEventPublisher
from services.exceptions import DiscountError, InventoryError, OrderValidationError, RepositoryError
from services.inventory import InventoryService
from services.pricing import OrderPricingService
from services.repository import OrderRepository
from services.validation import OrderValidationService


class OrderApplicationService:
    """Coordinates validation, inventory, pricing, repository, and events."""

    def __init__(self,
                 validation_service: OrderValidationService,
                 inventory_service: InventoryService,
                 discount_service: DiscountService,
                 pricing_service: OrderPricingService,
                 repository: OrderRepository,
                 event_publisher: OrderEventPublisher) -> None:
        self.validation = validation_service
        self.inventory = inventory_service
        self.discount = discount_service
        self.pricing = pricing_service
        self.repository = repository
        self.events = event_publisher

    def create_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            request = self.validation.validate(payload)
        except OrderValidationError as exc:
            return self._failure(exc.code)

        cached = self.repository.find_by_reference(request.client_reference)
        if cached:
            return self._success(cached)

        try:
            reservation = self.inventory.reserve(request.items)
        except InventoryError as exc:
            return self._failure(exc.code)

        shipping_fee = self.pricing.calculate_shipping(reservation.subtotal)
        total_before_discount = reservation.subtotal + shipping_fee
        try:
            discount_amount = self.discount.calculate(request.coupon_code, total_before_discount, shipping_fee)
        except DiscountError as exc:
            return self._failure(exc.code)

        try:
            totals = self.pricing.finalize(reservation, shipping_fee, discount_amount)
        except ValueError as exc:  # pragma: no cover - defensive branch
            return self._failure("PRICING_ERROR")

        try:
            record = self.repository.persist(request, reservation, totals)
        except RepositoryError as exc:
            return self._failure(exc.code)

        self.inventory.commit(reservation)
        self.events.publish_order_created(record, request.metadata)
        return self._success(record)

    def _success(self, record) -> Dict[str, Any]:
        return {
            "status": "SUCCESS",
            "order_id": record.order_id,
            "total_amount": round(record.total_amount, 2),
            "discount_amount": round(record.discount_amount, 2),
            "payable_amount": round(record.payable_amount, 2),
            "failure_reason": None,
            "items": [
                {"sku": item.sku, "quantity": item.quantity, "final_price": round(item.line_total, 2)}
                for item in record.items
            ],
        }

    def _failure(self, reason: str) -> Dict[str, Any]:
        return {
            "status": "FAILED",
            "order_id": None,
            "total_amount": None,
            "discount_amount": None,
            "payable_amount": None,
            "failure_reason": reason,
            "items": [],
        }


def build_application_service() -> OrderApplicationService:
    return OrderApplicationService(
        validation_service=OrderValidationService(),
        inventory_service=InventoryService(DEFAULT_INVENTORY),
        discount_service=DiscountService(DEFAULT_COUPONS),
        pricing_service=OrderPricingService(),
        repository=OrderRepository(),
        event_publisher=OrderEventPublisher(),
    )
