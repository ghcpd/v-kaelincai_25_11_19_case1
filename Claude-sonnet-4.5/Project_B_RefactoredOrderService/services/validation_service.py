"""
Order Validation Service
Handles all validation logic for order creation requests
"""

from typing import Dict, Any, List
import logging

from domain.models import ValidationException, OrderRequest

logger = logging.getLogger(__name__)


class OrderValidationService:
    """Service responsible for validating order creation requests"""
    
    def validate_order_request(self, request: Dict[str, Any]) -> None:
        """
        Validate order creation request
        Raises ValidationException if validation fails
        """
        # Validate action
        action = request.get("action")
        if action != "create_order":
            raise ValidationException(f"Invalid action: {action}")
        
        # Validate user_id
        user_id = request.get("user_id")
        if not user_id or not isinstance(user_id, str):
            raise ValidationException("user_id is required and must be a string")
        
        # Validate items
        items = request.get("items")
        if items is None:
            raise ValidationException("items field is required")
        
        if not isinstance(items, list):
            raise ValidationException("items must be an array")
        
        if len(items) == 0:
            raise ValidationException("items array cannot be empty")
        
        # Validate each item
        for idx, item in enumerate(items):
            self._validate_item(item, idx)
        
        # Validate shipping address
        shipping_address = request.get("shipping_address")
        if not shipping_address or not isinstance(shipping_address, str):
            raise ValidationException("shipping_address is required and must be a string")
        
        # Validate coupon code if provided
        coupon_code = request.get("coupon_code")
        if coupon_code is not None and not isinstance(coupon_code, str):
            raise ValidationException("coupon_code must be a string or null")
        
        # Validate metadata (must be dict if provided)
        metadata = request.get("metadata", {})
        if not isinstance(metadata, dict):
            raise ValidationException("metadata must be an object")
        
        logger.info(f"Request validation passed for user {user_id}")
    
    def _validate_item(self, item: Dict[str, Any], index: int) -> None:
        """Validate a single order item"""
        if not isinstance(item, dict):
            raise ValidationException(f"Item {index} must be an object")
        
        # Validate SKU
        sku = item.get("sku")
        if not sku or not isinstance(sku, str):
            raise ValidationException(f"Item {index}: sku is required and must be a string")
        
        # Validate quantity
        quantity = item.get("quantity")
        if quantity is None:
            raise ValidationException(f"Item {index}: quantity is required")
        
        if not isinstance(quantity, (int, float)):
            raise ValidationException(f"Item {index}: quantity must be a number")
        
        if quantity <= 0:
            raise ValidationException(f"Item {index}: quantity must be positive")
        
        if isinstance(quantity, float) and quantity != int(quantity):
            raise ValidationException(f"Item {index}: quantity must be a whole number")
        
        # Validate unit_price
        unit_price = item.get("unit_price")
        if unit_price is None:
            raise ValidationException(f"Item {index}: unit_price is required")
        
        if not isinstance(unit_price, (int, float)):
            raise ValidationException(f"Item {index}: unit_price must be a number")
        
        if unit_price < 0:
            raise ValidationException(f"Item {index}: unit_price cannot be negative")
    
    def sanitize_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize metadata to prevent injection attacks
        Remove potentially dangerous keys like __proto__, constructor, etc.
        """
        dangerous_keys = ["__proto__", "constructor", "prototype"]
        sanitized = {}
        
        for key, value in metadata.items():
            if key in dangerous_keys:
                logger.warning(f"Removed dangerous key from metadata: {key}")
                continue
            
            # Recursively sanitize nested dictionaries
            if isinstance(value, dict):
                sanitized[key] = self.sanitize_metadata(value)
            else:
                sanitized[key] = value
        
        return sanitized
