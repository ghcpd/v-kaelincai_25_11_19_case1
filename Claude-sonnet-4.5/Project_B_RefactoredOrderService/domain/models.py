"""
Domain Models for Order Service
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class OrderItem:
    """Represents a single item in an order"""
    sku: str
    quantity: int
    unit_price: float
    final_price: float = 0.0
    
    def calculate_final_price(self, authoritative_price: float) -> float:
        """Calculate final price for this item"""
        self.final_price = authoritative_price * self.quantity
        return self.final_price


@dataclass
class Coupon:
    """Represents a discount coupon"""
    code: str
    type: str  # 'percentage' or 'fixed'
    value: float
    min_amount: float
    expires: str
    
    def is_expired(self) -> bool:
        """Check if coupon has expired"""
        try:
            expiry_dt = datetime.strptime(self.expires, "%Y-%m-%d")
            return expiry_dt < datetime.now()
        except:
            return True
    
    def calculate_discount(self, total_amount: float) -> float:
        """Calculate discount amount"""
        if total_amount < self.min_amount:
            return 0.0
        
        if self.type == "percentage":
            discount = total_amount * (self.value / 100.0)
            # Cap at 95% of total to prevent negative payable amounts
            return min(discount, total_amount * 0.95)
        elif self.type == "fixed":
            return min(self.value, total_amount)
        else:
            return 0.0


@dataclass
class Order:
    """Represents a complete order"""
    order_id: str
    user_id: str
    items: List[OrderItem]
    total_amount: float
    discount_amount: float
    payable_amount: float
    coupon_code: Optional[str] = None
    shipping_address: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: str = "CREATED"
    created_at: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert order to dictionary"""
        return {
            "order_id": self.order_id,
            "user_id": self.user_id,
            "items": [
                {
                    "sku": item.sku,
                    "quantity": item.quantity,
                    "final_price": item.final_price
                }
                for item in self.items
            ],
            "total_amount": self.total_amount,
            "discount_amount": self.discount_amount,
            "payable_amount": self.payable_amount,
            "coupon_code": self.coupon_code,
            "shipping_address": self.shipping_address,
            "metadata": self.metadata,
            "status": self.status,
            "created_at": self.created_at
        }


@dataclass
class OrderRequest:
    """Request to create an order"""
    action: str
    user_id: str
    items: List[Dict[str, Any]]
    shipping_address: str
    coupon_code: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OrderResponse:
    """Response from order creation"""
    status: str
    order_id: Optional[str] = None
    total_amount: Optional[float] = None
    discount_amount: Optional[float] = None
    payable_amount: Optional[float] = None
    failure_reason: Optional[str] = None
    items: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert response to dictionary"""
        return {
            "status": self.status,
            "order_id": self.order_id,
            "total_amount": self.total_amount,
            "discount_amount": self.discount_amount,
            "payable_amount": self.payable_amount,
            "failure_reason": self.failure_reason,
            "items": self.items
        }
    
    @staticmethod
    def success(order: Order) -> 'OrderResponse':
        """Create success response from order"""
        return OrderResponse(
            status="SUCCESS",
            order_id=order.order_id,
            total_amount=order.total_amount,
            discount_amount=order.discount_amount,
            payable_amount=order.payable_amount,
            failure_reason=None,
            items=[
                {
                    "sku": item.sku,
                    "quantity": item.quantity,
                    "final_price": item.final_price
                }
                for item in order.items
            ]
        )
    
    @staticmethod
    def failure(reason: str) -> 'OrderResponse':
        """Create failure response"""
        return OrderResponse(
            status="FAILED",
            order_id=None,
            total_amount=None,
            discount_amount=None,
            payable_amount=None,
            failure_reason=reason,
            items=[]
        )


class OrderServiceException(Exception):
    """Base exception for order service errors"""
    def __init__(self, reason: str, message: str = ""):
        self.reason = reason
        self.message = message
        super().__init__(message or reason)


class ValidationException(OrderServiceException):
    """Exception for validation errors"""
    def __init__(self, message: str):
        super().__init__("VALIDATION_ERROR", message)


class InventoryException(OrderServiceException):
    """Exception for inventory errors"""
    def __init__(self, message: str):
        super().__init__("INSUFFICIENT_INVENTORY", message)


class PricingException(OrderServiceException):
    """Exception for pricing errors"""
    def __init__(self, reason: str, message: str):
        super().__init__(reason, message)


class CouponException(OrderServiceException):
    """Exception for coupon errors"""
    def __init__(self, message: str):
        super().__init__("INVALID_COUPON", message)
