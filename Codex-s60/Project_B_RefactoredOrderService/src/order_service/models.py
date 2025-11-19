from typing import Optional, List, Dict, Any
from pydantic import BaseModel, validator


class ItemInput(BaseModel):
    sku: str
    quantity: int
    unit_price: float

    @validator("sku")
    def sku_not_empty(cls, v):
        if not isinstance(v, str):
            raise ValueError("sku must be a string")
        if not v:
            raise ValueError("sku cannot be empty")
        return v

    @validator("quantity")
    def quantity_positive(cls, v):
        if not isinstance(v, int):
            raise ValueError("quantity must be an int")
        if v <= 0:
            raise ValueError("quantity must be > 0")
        return v

    @validator("unit_price")
    def price_non_negative(cls, v):
        if not isinstance(v, (int, float)):
            raise ValueError("unit_price must be numeric")
        if v < 0:
            raise ValueError("unit_price must be >= 0")
        return float(v)


class Metadata(BaseModel):
    idempotency_key: Optional[str] = None
    # Accept arbitrary additional metadata
    class Config:
        extra = "allow"


class OrderRequest(BaseModel):
    action: str
    user_id: str
    items: List[ItemInput]
    shipping_address: str
    coupon_code: Optional[str] = None
    metadata: Optional[Metadata] = None

    @validator("action")
    def action_must_be_create(cls, v):
        if v != "create_order":
            raise ValueError("Unsupported action")
        return v

    @validator("user_id")
    def user_id_not_empty(cls, v):
        if not isinstance(v, str):
            raise ValueError("user_id must be a string")
        if not v:
            raise ValueError("user_id cannot be empty")
        return v

    @validator("items")
    def items_not_empty(cls, v):
        if not v:
            raise ValueError("items cannot be empty")
        return v

    @validator("shipping_address")
    def shipping_address_not_empty(cls, v):
        if not isinstance(v, str):
            raise ValueError("shipping_address must be a string")
        if not v:
            raise ValueError("shipping_address cannot be empty")
        return v

    @validator("coupon_code")
    def coupon_code_str(cls, v):
        if v is not None and not isinstance(v, str):
            raise ValueError("coupon_code must be a string if provided")
        return v

    class Config:
        extra = "forbid"


class ItemResult(BaseModel):
    sku: str
    quantity: int
    final_price: float


class OrderResponse(BaseModel):
    status: str
    order_id: Optional[str]
    total_amount: Optional[float]
    discount_amount: Optional[float]
    payable_amount: Optional[float]
    failure_reason: Optional[str]
    items: Optional[List[ItemResult]]

    class Config:
        extra = "allow"
