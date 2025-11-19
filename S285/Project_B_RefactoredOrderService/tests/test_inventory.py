from services.inventory import InventoryService, INVENTORY


def test_inventory_reserve_and_release():
    svc=InventoryService()
    orig=INVENTORY.copy()
    payload=[{'sku':'SKU_1','quantity':1}]
    ok,reason=svc.check_and_reserve(payload)
    assert ok
    assert INVENTORY['SKU_1']==orig['SKU_1']-1
    svc.release(payload)
    assert INVENTORY['SKU_1']==orig['SKU_1']


def test_insufficient():
    svc=InventoryService()
    ok,reason=svc.check_and_reserve([{'sku':'SKU_1','quantity':9999}])
    assert not ok and reason=='INSUFFICIENT_INVENTORY'
