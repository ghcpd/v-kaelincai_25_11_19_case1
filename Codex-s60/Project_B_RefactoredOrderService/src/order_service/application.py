from typing import Dict, Any
from .validation import OrderValidationService
from .catalog import CatalogService
from .inventory import InventoryService
from .discount import DiscountService
from .pricing import OrderPricingService
from .repository import OrderRepository
from .events import OrderEventPublisher
from .errors import BusinessError, ERROR_CODES


class OrderApplicationService:
    def __init__(self, validation_service: OrderValidationService, catalog_service: CatalogService,
                 inventory_service: InventoryService, discount_service: DiscountService,
                 pricing_service: OrderPricingService, repository: OrderRepository,
                 event_publisher: OrderEventPublisher):
        self.validation_service = validation_service
        self.catalog_service = catalog_service
        self.inventory_service = inventory_service
        self.discount_service = discount_service
        self.pricing_service = pricing_service
        self.repository = repository
        self.event_publisher = event_publisher

    def reset(self):
        # Reset stateful dependencies
        self.inventory_service.reset()
        self.repository.reset()
        self.event_publisher.reset()

    def create_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            req = self.validation_service.validate(payload)
            idempotency_key = req.metadata.idempotency_key if req.metadata else None
            if idempotency_key:
                existing = self.repository.find_by_idempotency(idempotency_key)
                if existing:
                    # Do not republish event; return stored order
                    return existing.copy()
            # Validate catalog/prices
            self.catalog_service.validate_prices(req.items)
            # Inventory reserve
            self.inventory_service.check_and_reserve(req.items)
            # Discount
            discount_amount = self.discount_service.calculate_discount(
                sum(item.quantity * float(item.unit_price) for item in req.items), req.coupon_code
            )
            # Pricing
            pricing = self.pricing_service.compute(req.items, discount_amount)
            order_id = self.repository.next_order_id()
            order = {
                "status": "SUCCESS",
                "order_id": order_id,
                "total_amount": pricing["total_amount"],
                "discount_amount": pricing["discount_amount"],
                "payable_amount": pricing["payable_amount"],
                "failure_reason": None,
                "items": [item.dict() for item in pricing["items"]],
            }
            self.repository.save_order(order, idempotency_key=idempotency_key)
            self.event_publisher.publish_order_created(order_id)
            return order
        except BusinessError as e:
            return {
                "status": "FAILED",
                "order_id": None,
                "total_amount": None,
                "discount_amount": None,
                "payable_amount": None,
                "failure_reason": e.code,
                "items": None,
            }
        except Exception:
            return {
                "status": "FAILED",
                "order_id": None,
                "total_amount": None,
                "discount_amount": None,
                "payable_amount": None,
                "failure_reason": ERROR_CODES["INTERNAL_ERROR"],
                "items": None,
            }
