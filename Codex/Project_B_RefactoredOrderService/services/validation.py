from __future__ import annotations

from typing import Any, Dict, List, Optional

from .exceptions import OrderValidationError
from .models import OrderItemRequest, ValidatedOrderRequest


class OrderValidationService:
    """Performs structural and business rule validation for incoming requests."""

    REQUIRED_ACTION = "create_order"

    def validate(self, payload: Dict[str, Any]) -> ValidatedOrderRequest:
        if not isinstance(payload, dict):
            raise OrderValidationError("INVALID_REQUEST_FORMAT", "Payload must be a JSON object")

        action = payload.get("action")
        if action != self.REQUIRED_ACTION:
            raise OrderValidationError("UNSUPPORTED_ACTION", "Only create_order is supported")

        user_id = payload.get("user_id")
        if not isinstance(user_id, str) or not user_id.strip():
            raise OrderValidationError("INVALID_USER", "user_id is required")

        shipping_address = payload.get("shipping_address")
        if not isinstance(shipping_address, str) or not shipping_address.strip():
            raise OrderValidationError("INVALID_SHIPPING_ADDRESS", "shipping_address is required")

        items_payload = payload.get("items")
        if not isinstance(items_payload, list) or not items_payload:
            raise OrderValidationError("INVALID_ITEMS", "items must be a non-empty list")

        metadata = payload.get("metadata") or {}
        if metadata and not isinstance(metadata, dict):
            raise OrderValidationError("INVALID_METADATA", "metadata must be a dictionary when provided")

        coupon_code = payload.get("coupon_code")
        if coupon_code is not None and not isinstance(coupon_code, str):
            raise OrderValidationError("INVALID_COUPON_TYPE", "coupon_code must be a string when provided")
        normalized_coupon = coupon_code.strip().upper() if isinstance(coupon_code, str) and coupon_code.strip() else None

        normalized_items: List[OrderItemRequest] = []
        for item in items_payload:
            if not isinstance(item, dict):
                raise OrderValidationError("INVALID_ITEM_FORMAT", "Each item must be an object")
            sku = item.get("sku")
            quantity = item.get("quantity")
            unit_price = item.get("unit_price")
            if not isinstance(sku, str) or not sku.strip():
                raise OrderValidationError("INVALID_SKU", "sku must be a non-empty string")
            if not isinstance(quantity, (int, float)) or quantity <= 0:
                raise OrderValidationError("INVALID_QUANTITY", "quantity must be a positive integer")
            if isinstance(quantity, float) and not quantity.is_integer():
                raise OrderValidationError("INVALID_QUANTITY", "quantity must be a whole number")
            if unit_price is not None and not isinstance(unit_price, (int, float)):
                raise OrderValidationError("INVALID_PRICE", "unit_price must be numeric when supplied")
            normalized_items.append(
                OrderItemRequest(
                    sku=sku.strip(),
                    quantity=int(quantity),
                    client_unit_price=float(unit_price) if unit_price is not None else None,
                )
            )

        client_reference = payload.get("client_reference")
        if not client_reference and isinstance(metadata, dict):
            client_reference = metadata.get("client_reference") or metadata.get("order_ref")
        if client_reference is not None and not isinstance(client_reference, str):
            raise OrderValidationError("INVALID_REFERENCE", "client_reference must be a string")

        return ValidatedOrderRequest(
            action=action,
            user_id=user_id.strip(),
            shipping_address=shipping_address.strip(),
            items=normalized_items,
            coupon_code=normalized_coupon,
            metadata=metadata if isinstance(metadata, dict) else {},
            client_reference=client_reference.strip() if isinstance(client_reference, str) and client_reference.strip() else None,
        )
