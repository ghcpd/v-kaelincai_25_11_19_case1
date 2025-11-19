import json
import uuid
import time
from .data import INVENTORY, PRICES, COUPONS
from .repository import InMemoryRepository
from .event_publisher import MockEventPublisher

repo = InMemoryRepository()
publisher = MockEventPublisher()

# Monolithic controller-style create_order implementation

def create_order(payload):
    """
    Monolithic order creation logic in one function.

    Expected payload is a dict with required fields:
    - action: string 'create_order'
    - user_id: str
    - items: list of {sku, quantity, unit_price}
    - shipping_address
    - coupon_code (optional)
    - client_reference (optional)
    - metadata (optional)
    """
    start = time.time()
    # Inline validation
    if not isinstance(payload, dict):
        return failure(None, "INVALID_PAYLOAD")
    user_id = payload.get("user_id")
    items = payload.get("items")
    shipping = payload.get("shipping_address")
    coupon_code = payload.get("coupon_code")
    client_reference = payload.get("client_reference")
    metadata = payload.get("metadata") or {}

    if not user_id or not items or not shipping:
        return failure(None, "MISSING_REQUIRED_FIELDS")

    # Validate items inline
    order_items = []
    total_amount = 0.0
    for it in items:
        sku = it.get("sku")
        qty = it.get("quantity")
        uprice = it.get("unit_price")
        if not sku or qty is None or uprice is None:
            return failure(None, "INVALID_ITEM")
        if not isinstance(qty, int) or qty <= 0:
            return failure(None, "INVALID_QUANTITY")
        # Price mismatch check
        server_price = PRICES.get(sku)
        if server_price is None:
            return failure(None, "UNKNOWN_SKU")
        # Baseline is lenient: allow client price to differ but record mismatch flag
        if uprice != server_price:
            return failure(None, "PRICE_MISMATCH")
        line_total = server_price * qty
        total_amount += line_total
        order_items.append({"sku": sku, "quantity": qty, "final_price": line_total})

    # Inventory check and reservation
    insufficient = []
    for it in items:
        sku = it.get("sku")
        qty = it.get("quantity")
        if INVENTORY.get(sku, 0) < qty:
            insufficient.append(sku)
    if insufficient:
        return failure(None, "INSUFFICIENT_INVENTORY")

    # Reserve inventory (decrement)
    for it in items:
        sku = it.get("sku")
        qty = it.get("quantity")
        INVENTORY[sku] -= qty

    # Coupon/discount inline
    discount_amount = 0.0
    if coupon_code:
        coupon = COUPONS.get(coupon_code)
        if coupon and coupon.get("active"):
            if coupon.get("type") == "PERCENT":
                discount_amount = total_amount * coupon.get("value") / 100.0
            elif coupon.get("type") == "AMOUNT":
                discount_amount = min(total_amount, coupon.get("value"))
        else:
            # Baseline returns failure for invalid/expired coupons
            return failure(None, "INVALID_COUPON")

    # Pricing (no taxes/shipping for simplicity)
    payable = max(0.0, total_amount - discount_amount)

    # Persist order
    order_id = "ord_" + str(uuid.uuid4())
    order = {
        "order_id": order_id,
        "client_reference": client_reference,
        "user_id": user_id,
        "items": order_items,
        "total_amount": total_amount,
        "discount_amount": discount_amount,
        "payable_amount": payable,
        "shipping_address": shipping,
        "status": "CREATED",
        "metadata": metadata,
    }
    repo.save_order(order)

    # Publish event
    publisher.publish({"event": "order_created", "order_id": order_id, "payload": order})

    duration = time.time() - start
    log_line = f"Created order {order_id} user={user_id} total={total_amount} payable={payable} duration={duration:.3f}"
    publisher.log(log_line)
    # Return response schema
    response = {
        "status": "SUCCESS",
        "order_id": order_id,
        "total_amount": total_amount,
        "discount_amount": discount_amount,
        "payable_amount": payable,
        "failure_reason": None,
        "items": order_items,
    }
    return response


def failure(order_id, reason):
    return {
        "status": "FAILED",
        "order_id": order_id,
        "total_amount": None,
        "discount_amount": None,
        "payable_amount": None,
        "failure_reason": reason,
        "items": None,
    }
