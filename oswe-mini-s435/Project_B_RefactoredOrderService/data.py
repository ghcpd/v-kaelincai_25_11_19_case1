# In-memory authoritative prices, inventory and coupons for Project B (modular)

PRICES = {
    "SKU_1": 100.0,
    "SKU_2": 50.0,
}

INVENTORY = {
    "SKU_1": 100,
    "SKU_2": 50,
}

COUPONS = {
    "WELCOME10": {"type": "PERCENT", "value": 10, "active": True},
    "BIGSALE50": {"type": "PERCENT", "value": 50, "active": True},
    "ZERO": {"type": "AMOUNT", "value": 0, "active": True},
}
