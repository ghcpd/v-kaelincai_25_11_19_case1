import pytest
from pathlib import Path
from order_service.inventory import InventoryService
from order_service.errors import BusinessError


@pytest.fixture
def svc(tmp_path):
    # Use a temp inventory file to isolate tests
    inv_path = tmp_path / "inventory.json"
    inv_path.write_text('{"SKU_1": 2}', encoding="utf-8")
    svc = InventoryService(inv_path)
    return svc


def test_insufficient_inventory_raises(svc):
    class Item:
        def __init__(self, sku, quantity):
            self.sku = sku
            self.quantity = quantity
    with pytest.raises(BusinessError) as exc:
        svc.check_and_reserve([Item("SKU_1", 3)])
    assert exc.value.code == "INSUFFICIENT_INVENTORY"


def test_reserve_decrements_inventory(svc):
    class Item:
        def __init__(self, sku, quantity):
            self.sku = sku
            self.quantity = quantity
    svc.check_and_reserve([Item("SKU_1", 1)])
    assert svc.inventory["SKU_1"] == 1
    svc.reset()
    assert svc.inventory["SKU_1"] == 2
