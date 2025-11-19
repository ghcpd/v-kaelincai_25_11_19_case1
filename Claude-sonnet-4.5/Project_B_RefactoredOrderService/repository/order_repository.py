"""
Order Repository
Handles order persistence and retrieval
"""

from typing import Dict, Any, Optional
import logging
from datetime import datetime

from domain.models import Order

logger = logging.getLogger(__name__)


class OrderRepository:
    """Repository for order persistence"""
    
    def __init__(self):
        """Initialize in-memory order storage"""
        self.orders = {}
        self.order_counter = 10000
        self.idempotency_keys = {}
    
    def generate_order_id(self) -> str:
        """Generate unique order ID"""
        self.order_counter += 1
        return f"ord_{self.order_counter}"
    
    def check_idempotency_key(self, idempotency_key: str) -> Optional[str]:
        """
        Check if idempotency key has been used
        Returns order_id if key exists, None otherwise
        """
        return self.idempotency_keys.get(idempotency_key)
    
    def save_order(self, order: Order, idempotency_key: Optional[str] = None) -> None:
        """
        Persist order to storage
        Optionally register idempotency key
        """
        # Add timestamp if not set
        if not order.created_at:
            order.created_at = datetime.now().isoformat()
        
        # Save order
        self.orders[order.order_id] = order
        logger.info(f"Saved order {order.order_id} to repository")
        
        # Register idempotency key if provided
        if idempotency_key:
            self.idempotency_keys[idempotency_key] = order.order_id
            logger.info(f"Registered idempotency key: {idempotency_key}")
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """Retrieve order by ID"""
        return self.orders.get(order_id)
    
    def get_all_orders(self) -> Dict[str, Order]:
        """Get all orders (for testing/debugging)"""
        return self.orders.copy()
