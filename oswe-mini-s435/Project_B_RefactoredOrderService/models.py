from dataclasses import dataclass
from typing import List, Optional, Any

@dataclass
class Item:
    sku: str
    quantity: int
    unit_price: float

@dataclass
class Order:
    order_id: str
    client_reference: Optional[str]
    user_id: str
    items: List[Any]
    total_amount: float
    discount_amount: float
    payable_amount: float
    shipping_address: str
    status: str
    metadata: Optional[dict]
