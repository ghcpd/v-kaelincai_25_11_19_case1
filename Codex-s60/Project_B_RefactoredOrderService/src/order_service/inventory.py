import json
from pathlib import Path
from copy import deepcopy
from .errors import BusinessError, ERROR_CODES


class InventoryService:
    def __init__(self, inventory_path: Path):
        with inventory_path.open("r", encoding="utf-8") as f:
            self._initial_inventory = json.load(f)
        self.inventory = deepcopy(self._initial_inventory)

    def reset(self):
        self.inventory = deepcopy(self._initial_inventory)

    def check_and_reserve(self, items):
        # Validate availability first
        for item in items:
            available = self.inventory.get(item.sku, 0)
            if item.quantity > available:
                raise BusinessError(ERROR_CODES["INSUFFICIENT_INVENTORY"], f"Insufficient inventory for {item.sku}")
        # Reserve
        for item in items:
            self.inventory[item.sku] -= item.quantity

    def release(self, items):
        # In a real system we'd ensure not to exceed initial; here simple add back
        for item in items:
            self.inventory[item.sku] = self.inventory.get(item.sku, 0) + item.quantity
