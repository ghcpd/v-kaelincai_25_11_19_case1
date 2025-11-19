INVENTORY={"SKU_1":10,"SKU_2":5}

class InventoryService:
    def check_and_reserve(self, items):
        # items: list of {sku, quantity}
        for it in items:
            sku = it['sku']; qty = int(it['quantity'])
            if INVENTORY.get(sku,0) < qty:
                return False, 'INSUFFICIENT_INVENTORY'
        # reserve
        for it in items:
            sku = it['sku']; qty = int(it['quantity'])
            INVENTORY[sku] -= qty
        return True, None

    def release(self, items):
        for it in items:
            sku = it['sku']; qty = int(it['quantity'])
            INVENTORY[sku] = INVENTORY.get(sku,0) + qty
