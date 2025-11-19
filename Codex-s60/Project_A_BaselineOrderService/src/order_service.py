import json
import itertools
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List

ROOT_DIR = Path(__file__).resolve().parent.parent
INVENTORY_PATH = ROOT_DIR / "inventory_data.json"
PRICING_PATH = ROOT_DIR / "pricing_data.json"
COUPON_PATH = ROOT_DIR / "coupon_data.json"

# Load static data
with INVENTORY_PATH.open("r", encoding="utf-8") as f:
    _INITIAL_INVENTORY = json.load(f)
with PRICING_PATH.open("r", encoding="utf-8") as f:
    _PRICING = json.load(f)
with COUPON_PATH.open("r", encoding="utf-8") as f:
    _COUPONS = json.load(f)

# Mutable state simulating legacy global state
INVENTORY = deepcopy(_INITIAL_INVENTORY)
ORDERS: Dict[str, Dict[str, Any]] = {}
IDEMPOTENCY_MAP: Dict[str, Dict[str, Any]] = {}
EVENTS: List[Dict[str, Any]] = []

_order_counter = itertools.count(10001)


class OrderError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code
        self.message = message or code


ERROR_CODES = {
    "INVALID_ACTION": "INVALID_ACTION",
    "MISSING_FIELD": "MISSING_FIELD",
    "INVALID_FIELD_TYPE": "INVALID_FIELD_TYPE",
    "INVALID_QUANTITY": "INVALID_QUANTITY",
    "UNKNOWN_SKU": "UNKNOWN_SKU",
    "PRICE_MISMATCH": "PRICE_MISMATCH",
    "INVALID_COUPON": "INVALID_COUPON",
    "INSUFFICIENT_INVENTORY": "INSUFFICIENT_INVENTORY",
    "INTERNAL_ERROR": "INTERNAL_ERROR",
}


def reset_state():
    global INVENTORY, ORDERS, IDEMPOTENCY_MAP, EVENTS, _order_counter
    INVENTORY = deepcopy(_INITIAL_INVENTORY)
    ORDERS = {}
    IDEMPOTENCY_MAP = {}
    EVENTS = []
    _order_counter = itertools.count(10001)


def _validate_payload(payload: Dict[str, Any]):
    if not isinstance(payload, dict):
        raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "Payload must be a dict")
    if payload.get("action") != "create_order":
        raise OrderError(ERROR_CODES["INVALID_ACTION"], "Unsupported action")
    if "user_id" not in payload:
        raise OrderError(ERROR_CODES["MISSING_FIELD"], "user_id is required")
    if not isinstance(payload.get("user_id"), str):
        raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "user_id must be a string")

    items = payload.get("items")
    if items is None:
        raise OrderError(ERROR_CODES["MISSING_FIELD"], "items is required")
    if not isinstance(items, list):
        raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "items must be a list")
    if len(items) == 0:
        raise OrderError(ERROR_CODES["MISSING_FIELD"], "items cannot be empty")

    for item in items:
        if not isinstance(item, dict):
            raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "each item must be a dict")
        sku = item.get("sku")
        qty = item.get("quantity")
        price = item.get("unit_price")
        if not isinstance(sku, str):
            raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "sku must be a string")
        if not isinstance(qty, int):
            raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "quantity must be an int")
        if qty <= 0:
            raise OrderError(ERROR_CODES["INVALID_QUANTITY"], "quantity must be > 0")
        if not isinstance(price, (int, float)):
            raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "unit_price must be a number")

    if "shipping_address" not in payload:
        raise OrderError(ERROR_CODES["MISSING_FIELD"], "shipping_address is required")
    if not isinstance(payload.get("shipping_address"), str):
        raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "shipping_address must be a string")

    coupon_code = payload.get("coupon_code")
    if coupon_code is not None and not isinstance(coupon_code, str):
        raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "coupon_code must be a string if provided")

    metadata = payload.get("metadata")
    if metadata is not None and not isinstance(metadata, dict):
        raise OrderError(ERROR_CODES["INVALID_FIELD_TYPE"], "metadata must be a dict if provided")


def _check_inventory_and_price(items: List[Dict[str, Any]]):
    # Validate SKUs exist and price matches authoritative pricing
    for item in items:
        sku = item["sku"]
        qty = item["quantity"]
        price = item["unit_price"]
        if sku not in _PRICING:
            raise OrderError(ERROR_CODES["UNKNOWN_SKU"], f"Unknown SKU {sku}")
        authoritative_price = _PRICING[sku]
        if abs(float(price) - float(authoritative_price)) > 1e-9:
            raise OrderError(ERROR_CODES["PRICE_MISMATCH"], f"Price mismatch for {sku}")
        available = INVENTORY.get(sku, 0)
        if qty > available:
            raise OrderError(ERROR_CODES["INSUFFICIENT_INVENTORY"], f"Insufficient inventory for {sku}")


def _apply_discount(total_items_amount: float, coupon_code: str | None) -> float:
    if not coupon_code:
        return 0.0
    coupon = _COUPONS.get(coupon_code)
    if not coupon or coupon.get("expired"):
        raise OrderError(ERROR_CODES["INVALID_COUPON"], "Coupon invalid or expired")
    ctype = coupon.get("type")
    value = float(coupon.get("value", 0))
    max_discount = float(coupon.get("max_discount", total_items_amount))
    if ctype == "percent":
        discount = total_items_amount * value
    elif ctype == "fixed":
        discount = value
    else:
        raise OrderError(ERROR_CODES["INVALID_COUPON"], "Unknown coupon type")
    discount = min(discount, max_discount, total_items_amount)
    if discount < 0:
        discount = 0.0
    return discount


def _compute_shipping_fee(total_items_amount: float) -> float:
    return 0.0 if total_items_amount >= 200.0 else 10.0


def _generate_order_id() -> str:
    return f"ord_{next(_order_counter)}"


def _persist_order(order: Dict[str, Any]):
    ORDERS[order["order_id"]] = order


def _publish_event(event: Dict[str, Any]):
    EVENTS.append(event)


def create_order(payload: Dict[str, Any]) -> Dict[str, Any]:
    try:
        _validate_payload(payload)
        items = payload["items"]
        metadata = payload.get("metadata") or {}
        idempotency_key = metadata.get("idempotency_key")

        if idempotency_key and idempotency_key in IDEMPOTENCY_MAP:
            return deepcopy(IDEMPOTENCY_MAP[idempotency_key])

        _check_inventory_and_price(items)
        total_items_amount = sum(item["quantity"] * float(item["unit_price"]) for item in items)
        discount_amount = _apply_discount(total_items_amount, payload.get("coupon_code"))
        shipping_fee = _compute_shipping_fee(total_items_amount)
        total_amount = total_items_amount + shipping_fee
        payable_amount = total_amount - discount_amount
        if payable_amount < 0:
            payable_amount = 0.0

        order_id = _generate_order_id()
        # Decrement inventory
        for item in items:
            sku = item["sku"]
            INVENTORY[sku] -= item["quantity"]

        order = {
            "status": "SUCCESS",
            "order_id": order_id,
            "total_amount": round(total_amount, 2),
            "discount_amount": round(discount_amount, 2),
            "payable_amount": round(payable_amount, 2),
            "failure_reason": None,
            "items": [
                {
                    "sku": item["sku"],
                    "quantity": item["quantity"],
                    "final_price": round(item["quantity"] * float(item["unit_price"]), 2),
                }
                for item in items
            ],
        }

        _persist_order(order)
        if idempotency_key:
            IDEMPOTENCY_MAP[idempotency_key] = deepcopy(order)

        _publish_event({"type": "order_created", "order_id": order_id})

        return order
    except OrderError as e:
        return {
            "status": "FAILED",
            "order_id": None,
            "total_amount": None,
            "discount_amount": None,
            "payable_amount": None,
            "failure_reason": e.code,
            "items": None,
        }
    except Exception:
        # Simulate generic monolithic failure
        return {
            "status": "FAILED",
            "order_id": None,
            "total_amount": None,
            "discount_amount": None,
            "payable_amount": None,
            "failure_reason": ERROR_CODES["INTERNAL_ERROR"],
            "items": None,
        }
