import pytest

from data_sources import DEFAULT_INVENTORY
from services.exceptions import InventoryError
from services.inventory import InventoryService
from services.models import OrderItemRequest


@pytest.fixture
def service():
    return InventoryService(DEFAULT_INVENTORY)


def test_reserve_success_and_commit(service):
    reservation = service.reserve([OrderItemRequest(sku="SKU_1", quantity=1, client_unit_price=100.0)])
    assert reservation.subtotal == 100.0
    service.commit(reservation)
    snapshot = service.snapshot
    assert snapshot["SKU_1"]["stock"] == DEFAULT_INVENTORY["SKU_1"]["stock"] - 1


def test_reserve_detects_insufficient_stock(service):
    with pytest.raises(InventoryError) as exc:
        service.reserve([OrderItemRequest(sku="SKU_3", quantity=999, client_unit_price=250.0)])
    assert exc.value.code == "INSUFFICIENT_INVENTORY"


def test_reserve_detects_price_mismatch(service):
    with pytest.raises(InventoryError) as exc:
        service.reserve([OrderItemRequest(sku="SKU_2", quantity=1, client_unit_price=99.0)])
    assert exc.value.code == "PRICE_MISMATCH"
