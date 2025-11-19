from Project_B_RefactoredOrderService.inventory import InventoryService, InventoryError
from Project_B_RefactoredOrderService import data

def test_inventory_reserve_success():
    s = InventoryService(inventory={"SKU_1": 10})
    s.check_and_reserve([{"sku": "SKU_1", "quantity": 2}])
    assert s.inventory["SKU_1"] == 8


def test_inventory_insufficient():
    s = InventoryService(inventory={"SKU_1": 1})
    try:
        s.check_and_reserve([{"sku": "SKU_1", "quantity": 2}])
        assert False
    except InventoryError as e:
        assert e.reason == 'INSUFFICIENT_INVENTORY'

