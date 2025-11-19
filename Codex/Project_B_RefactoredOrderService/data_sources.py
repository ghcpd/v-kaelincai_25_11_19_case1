from __future__ import annotations

from typing import Any, Dict

DEFAULT_INVENTORY: Dict[str, Dict[str, Any]] = {
    "SKU_1": {"stock": 20, "unit_price": 100.0},
    "SKU_2": {"stock": 10, "unit_price": 50.0},
    "SKU_3": {"stock": 5, "unit_price": 250.0},
    "SKU_4": {"stock": 50, "unit_price": 15.0},
}

DEFAULT_COUPONS: Dict[str, Dict[str, Any]] = {
    "WELCOME10": {"type": "percent", "value": 10.0, "active": True, "max_discount": 90.0},
    "VIP50": {"type": "amount", "value": 50.0, "active": True},
    "FREESHIP": {"type": "shipping", "value": 1.0, "active": True},
    "ZERODISC": {"type": "amount", "value": 0.0, "active": True},
    "OLD5": {"type": "percent", "value": 5.0, "active": False},
}
