"""Baseline monolithic order creation logic.
"""
from __future__ import annotations

import copy
import itertools
from typing import Any, Dict, List, Optional

# Default inventory snapshot used by the monolithic controller.
DEFAULT_INVENTORY: Dict[str, Dict[str, Any]] = {
    "SKU_1": {"stock": 20, "unit_price": 100.0},
    "SKU_2": {"stock": 10, "unit_price": 50.0},
    "SKU_3": {"stock": 5, "unit_price": 250.0},
    "SKU_4": {"stock": 50, "unit_price": 15.0},
}

# Coupon definitions stored inline within the controller to simulate the legacy structure.
DEFAULT_COUPONS: Dict[str, Dict[str, Any]] = {
    "WELCOME10": {"type": "percent", "value": 10, "active": True, "max_discount": 90.0},
    "VIP50": {"type": "amount", "value": 50.0, "active": True},
    "FREESHIP": {"type": "shipping", "value": 1.0, "active": True},
    "ZERODISC": {"type": "amount", "value": 0.0, "active": True},
    "OLD5": {"type": "percent", "value": 5.0, "active": False},
}


class OrderController:
    """Simulates the legacy controller that performs all business logic inline."""

    def __init__(self, inventory: Optional[Dict[str, Dict[str, Any]]] = None,
                 coupons: Optional[Dict[str, Dict[str, Any]]] = None) -> None:
        # Keep local, mutable copies of shared state.
        self.inventory = copy.deepcopy(inventory or DEFAULT_INVENTORY)
        self.coupons = copy.deepcopy(coupons or DEFAULT_COUPONS)
        self._id_sequence = itertools.count(10000)
        self._processed_references: Dict[str, Dict[str, Any]] = {}

    def _failure(self, reason: str) -> Dict[str, Any]:
        return {
            "status": "FAILED",
            "order_id": None,
            "total_amount": None,
            "discount_amount": None,
            "payable_amount": None,
            "failure_reason": reason,
            "items": [],
        }

    def create_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # All logic sits inside the controller to reflect the problematic baseline.
        if not isinstance(payload, dict):
            return self._failure("INVALID_REQUEST_FORMAT")

        action = payload.get("action")
        if action != "create_order":
            return self._failure("UNSUPPORTED_ACTION")

        user_id = payload.get("user_id")
        shipping_address = payload.get("shipping_address")
        items = payload.get("items")
        coupon_code = payload.get("coupon_code")
        metadata = payload.get("metadata") or {}

        if not isinstance(user_id, str) or not user_id.strip():
            return self._failure("INVALID_USER")
        if not isinstance(shipping_address, str) or not shipping_address.strip():
            return self._failure("INVALID_SHIPPING_ADDRESS")
        if not isinstance(items, list) or not items:
            return self._failure("INVALID_ITEMS")
        if metadata and not isinstance(metadata, dict):
            return self._failure("INVALID_METADATA")

        client_reference = payload.get("client_reference")
        if not client_reference and isinstance(metadata, dict):
            client_reference = metadata.get("client_reference") or metadata.get("order_ref")
        if client_reference:
            cached = self._processed_references.get(str(client_reference))
            if cached:
                return copy.deepcopy(cached)

        normalized_items: List[Dict[str, Any]] = []
        running_total = 0.0
        for item in items:
            if not isinstance(item, dict):
                return self._failure("INVALID_ITEM_FORMAT")
            sku = item.get("sku")
            quantity = item.get("quantity")
            unit_price = item.get("unit_price")
            if not isinstance(sku, str) or not sku:
                return self._failure("INVALID_SKU")
            if not isinstance(quantity, (int, float)) or quantity <= 0:
                return self._failure("INVALID_QUANTITY")
            if isinstance(quantity, float) and not quantity.is_integer():
                return self._failure("INVALID_QUANTITY")
            quantity = int(quantity)
            if sku not in self.inventory:
                return self._failure("UNKNOWN_SKU")
            authoritative_price = self.inventory[sku]["unit_price"]
            if unit_price is None:
                unit_price = authoritative_price
            if not isinstance(unit_price, (int, float)):
                return self._failure("INVALID_PRICE")
            if round(float(unit_price), 2) != round(float(authoritative_price), 2):
                return self._failure("PRICE_MISMATCH")
            available = self.inventory[sku]["stock"]
            if quantity > available:
                return self._failure("INSUFFICIENT_INVENTORY")
            line_total = authoritative_price * quantity
            running_total += line_total
            normalized_items.append({
                "sku": sku,
                "quantity": quantity,
                "unit_price": authoritative_price,
                "final_price": line_total,
            })

        if running_total <= 0:
            return self._failure("INVALID_TOTAL")

        shipping_fee = 0.0 if running_total >= 200 else 10.0
        total_before_discount = running_total + shipping_fee

        discount_amount = 0.0
        applied_coupon = None
        if coupon_code:
            if not isinstance(coupon_code, str):
                return self._failure("INVALID_COUPON_TYPE")
            coupon_code = coupon_code.strip().upper()
            coupon = self.coupons.get(coupon_code)
            if not coupon or not coupon.get("active"):
                return self._failure("INVALID_COUPON")
            applied_coupon = coupon_code
            coupon_type = coupon.get("type")
            value = float(coupon.get("value", 0.0))
            if coupon_type == "percent":
                discount_amount = (value / 100.0) * total_before_discount
                max_discount = coupon.get("max_discount")
                if max_discount is not None:
                    discount_amount = min(discount_amount, float(max_discount))
            elif coupon_type == "amount":
                discount_amount = value
            elif coupon_type == "shipping":
                discount_amount = min(shipping_fee, shipping_fee * value)
            else:
                return self._failure("INVALID_COUPON")
        discount_amount = max(0.0, min(discount_amount, total_before_discount))
        payable_amount = round(total_before_discount - discount_amount, 2)
        if payable_amount < 0:
            payable_amount = 0.0

        order_id = f"ord_{next(self._id_sequence)}"

        # Persist order by mutating inventory and caching references.
        for normalized_item in normalized_items:
            sku = normalized_item["sku"]
            self.inventory[sku]["stock"] -= normalized_item["quantity"]
        response = {
            "status": "SUCCESS",
            "order_id": order_id,
            "total_amount": round(total_before_discount, 2),
            "discount_amount": round(discount_amount, 2),
            "payable_amount": payable_amount,
            "failure_reason": None,
            "items": [{
                "sku": itm["sku"],
                "quantity": itm["quantity"],
                "final_price": round(itm["final_price"], 2),
            } for itm in normalized_items],
        }
        if client_reference:
            self._processed_references[str(client_reference)] = copy.deepcopy(response)
        return response


def build_controller() -> OrderController:
    """Factory used by tests to obtain a controller with default state."""
    return OrderController()
