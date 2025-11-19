from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class OrderItemRequest:
    sku: str
    quantity: int
    client_unit_price: Optional[float]


@dataclass
class ValidatedOrderRequest:
    action: str
    user_id: str
    shipping_address: str
    items: List[OrderItemRequest]
    coupon_code: Optional[str]
    metadata: Dict[str, Any]
    client_reference: Optional[str] = None


@dataclass
class PricedOrderItem:
    sku: str
    quantity: int
    unit_price: float
    line_total: float


@dataclass
class InventoryReservation:
    items: List[PricedOrderItem]
    subtotal: float


@dataclass
class PricingResult:
    subtotal: float
    shipping_fee: float
    total_amount: float
    discount_amount: float
    payable_amount: float


@dataclass
class OrderRecord:
    order_id: str
    user_id: str
    shipping_address: str
    items: List[PricedOrderItem]
    total_amount: float
    discount_amount: float
    payable_amount: float
    coupon_code: Optional[str]
    metadata: Dict[str, Any] = field(default_factory=dict)
