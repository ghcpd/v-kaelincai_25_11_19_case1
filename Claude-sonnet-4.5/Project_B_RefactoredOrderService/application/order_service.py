"""
Order Application Service
Orchestrates the order creation use case by coordinating domain services
"""

from typing import Dict, Any
import logging

from domain.models import Order, OrderItem, OrderResponse, OrderServiceException
from services.validation_service import OrderValidationService
from services.inventory_service import InventoryService
from services.discount_service import DiscountService
from services.pricing_service import OrderPricingService
from repository.order_repository import OrderRepository
from infrastructure.event_publisher import OrderEventPublisher

logger = logging.getLogger(__name__)


class OrderApplicationService:
    """
    Application service that orchestrates the order creation use case
    This is the refactored equivalent of the monolithic OrderController
    """
    
    def __init__(self,
                 validation_service: OrderValidationService,
                 inventory_service: InventoryService,
                 discount_service: DiscountService,
                 pricing_service: OrderPricingService,
                 repository: OrderRepository,
                 event_publisher: OrderEventPublisher):
        """Initialize with all required services"""
        self.validation_service = validation_service
        self.inventory_service = inventory_service
        self.discount_service = discount_service
        self.pricing_service = pricing_service
        self.repository = repository
        self.event_publisher = event_publisher
    
    def create_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create order - main orchestration method
        This method is clean and readable, delegating to specialized services
        """
        logger.info("=" * 80)
        logger.info("ORDER CREATION REQUEST RECEIVED")
        logger.info("=" * 80)
        
        try:
            # Step 1: Validate request structure and contents
            logger.info("Step 1: Validating request...")
            self.validation_service.validate_order_request(request)
            
            # Extract validated data
            user_id = request["user_id"]
            items = request["items"]
            coupon_code = request.get("coupon_code")
            shipping_address = request["shipping_address"]
            metadata = self.validation_service.sanitize_metadata(request.get("metadata", {}))
            
            # Step 2: Check idempotency
            logger.info("Step 2: Checking idempotency...")
            idempotency_key = metadata.get("idempotency_key")
            if idempotency_key:
                existing_order_id = self.repository.check_idempotency_key(idempotency_key)
                if existing_order_id:
                    logger.info(f"Idempotent request detected, returning existing order {existing_order_id}")
                    existing_order = self.repository.get_order(existing_order_id)
                    if existing_order:
                        return OrderResponse.success(existing_order).to_dict()
            
            # Step 3: Validate SKUs and check inventory availability
            logger.info("Step 3: Checking inventory...")
            for item in items:
                sku = item["sku"]
                quantity = int(item["quantity"])
                
                # Validate SKU exists
                if not self.inventory_service.check_sku_exists(sku):
                    raise OrderServiceException("INVALID_SKU", f"Unknown SKU: {sku}")
                
                # Check inventory availability (but don't reserve yet)
                if not self.inventory_service.check_availability(sku, quantity):
                    available = self.inventory_service.inventory[sku]["stock"]
                    raise OrderServiceException(
                        "INSUFFICIENT_INVENTORY",
                        f"Insufficient inventory for {sku}: requested {quantity}, available {available}"
                    )
            
            # Step 4: Validate prices and calculate total
            logger.info("Step 4: Calculating pricing...")
            validated_items, total_amount = self.pricing_service.validate_and_calculate_items(items)
            
            # Step 5: Apply discount if coupon provided
            logger.info("Step 5: Applying discounts...")
            discount_amount = self.discount_service.calculate_discount(coupon_code, total_amount)
            
            # Step 6: Calculate final payable amount
            logger.info("Step 6: Calculating payable amount...")
            payable_amount = self.pricing_service.calculate_payable_amount(total_amount, discount_amount)
            
            # Validate pricing invariants
            self.pricing_service.validate_pricing_invariants(total_amount, discount_amount, payable_amount)
            
            # Step 7: Reserve inventory (point of no return)
            logger.info("Step 7: Reserving inventory...")
            reserved_items = []
            try:
                for item in validated_items:
                    self.inventory_service.reserve_inventory(item.sku, item.quantity)
                    reserved_items.append(item)
            except Exception as e:
                # Rollback inventory reservations on failure
                logger.error(f"Inventory reservation failed, rolling back: {e}")
                for item in reserved_items:
                    self.inventory_service.release_inventory(item.sku, item.quantity)
                raise
            
            # Step 8: Generate order ID and create order object
            logger.info("Step 8: Creating order...")
            order_id = self.repository.generate_order_id()
            
            order = Order(
                order_id=order_id,
                user_id=user_id,
                items=validated_items,
                total_amount=total_amount,
                discount_amount=discount_amount,
                payable_amount=payable_amount,
                coupon_code=coupon_code,
                shipping_address=shipping_address,
                metadata=metadata,
                status="CREATED"
            )
            
            # Step 9: Persist order
            logger.info("Step 9: Persisting order...")
            self.repository.save_order(order, idempotency_key)
            
            # Step 10: Publish domain event
            logger.info("Step 10: Publishing events...")
            self.event_publisher.publish_order_created(
                order_id, user_id, total_amount, payable_amount
            )
            
            logger.info(f"✓ Order {order_id} created successfully for user {user_id}")
            logger.info("=" * 80)
            
            # Return success response
            return OrderResponse.success(order).to_dict()
            
        except OrderServiceException as e:
            # Handle known business exceptions
            logger.error(f"Order creation failed: {e.reason} - {e.message}")
            self.event_publisher.publish_order_failed(
                request.get("user_id", "unknown"),
                e.reason,
                {"message": e.message}
            )
            return OrderResponse.failure(e.reason).to_dict()
        
        except Exception as e:
            # Handle unexpected exceptions
            logger.exception(f"Unexpected error during order creation: {e}")
            self.event_publisher.publish_order_failed(
                request.get("user_id", "unknown"),
                "SYSTEM_ERROR",
                {"message": str(e)}
            )
            return OrderResponse.failure("SYSTEM_ERROR").to_dict()
    
    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Retrieve order by ID"""
        order = self.repository.get_order(order_id)
        if order:
            return order.to_dict()
        return None
    
    def get_events(self):
        """Get all published events"""
        return self.event_publisher.get_events()
    
    def get_inventory(self):
        """Get current inventory state"""
        return self.inventory_service.get_inventory_snapshot()


# Factory function to create configured application service
def create_order_service() -> OrderApplicationService:
    """
    Factory function to create a fully configured OrderApplicationService
    with all dependencies
    """
    # Create services
    validation_service = OrderValidationService()
    inventory_service = InventoryService()
    discount_service = DiscountService()
    pricing_service = OrderPricingService(inventory_service)
    repository = OrderRepository()
    event_publisher = OrderEventPublisher()
    
    # Create and return application service
    return OrderApplicationService(
        validation_service=validation_service,
        inventory_service=inventory_service,
        discount_service=discount_service,
        pricing_service=pricing_service,
        repository=repository,
        event_publisher=event_publisher
    )


# Global singleton instance (for compatibility with test harness)
_service_instance = None

def get_order_service() -> OrderApplicationService:
    """Get or create singleton order service instance"""
    global _service_instance
    if _service_instance is None:
        _service_instance = create_order_service()
    return _service_instance
