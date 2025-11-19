from .data import INVENTORY

class InventoryError(Exception):
    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)

class InventoryService:
    def __init__(self, inventory=None):
        self.inventory = inventory if inventory is not None else INVENTORY

    def check_and_reserve(self, items):
        insufficient = []
        for it in items:
            sku = it['sku']
            qty = it['quantity']
            if self.inventory.get(sku, 0) < qty:
                insufficient.append(sku)
        if insufficient:
            raise InventoryError('INSUFFICIENT_INVENTORY')
        # Reserve (atomic style in this simple impl)
        for it in items:
            sku = it['sku']
            qty = it['quantity']
            self.inventory[sku] -= qty
        return True

    def release(self, items):
        for it in items:
            sku = it['sku']
            qty = it['quantity']
            self.inventory[sku] = self.inventory.get(sku, 0) + qty
