"""
Order Event Publisher
Handles publishing domain events to message queue
"""

from typing import List, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class OrderEventPublisher:
    """Publisher for order domain events"""
    
    def __init__(self):
        """Initialize event queue"""
        self.event_queue = []
        self.published_order_ids = set()
    
    def publish_order_created(self, order_id: str, user_id: str, 
                             total_amount: float, payable_amount: float) -> None:
        """
        Publish ORDER_CREATED event
        Implements idempotent publishing - only publishes once per order_id
        """
        # Idempotency check
        if order_id in self.published_order_ids:
            logger.info(f"Event already published for order {order_id}, skipping")
            return
        
        event = {
            "event_type": "ORDER_CREATED",
            "order_id": order_id,
            "user_id": user_id,
            "total_amount": total_amount,
            "payable_amount": payable_amount,
            "timestamp": datetime.now().isoformat()
        }
        
        self.event_queue.append(event)
        self.published_order_ids.add(order_id)
        logger.info(f"Published ORDER_CREATED event for order {order_id}")
    
    def publish_order_failed(self, user_id: str, reason: str, 
                            metadata: Dict[str, Any] = None) -> None:
        """Publish ORDER_FAILED event"""
        event = {
            "event_type": "ORDER_FAILED",
            "user_id": user_id,
            "reason": reason,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }
        
        self.event_queue.append(event)
        logger.info(f"Published ORDER_FAILED event for user {user_id}: {reason}")
    
    def get_events(self) -> List[Dict[str, Any]]:
        """Retrieve all published events"""
        return self.event_queue.copy()
    
    def clear_events(self) -> None:
        """Clear event queue (for testing)"""
        self.event_queue.clear()
        self.published_order_ids.clear()
