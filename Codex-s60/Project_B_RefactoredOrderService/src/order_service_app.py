from pathlib import Path

from order_service.validation import OrderValidationService
from order_service.catalog import CatalogService
from order_service.inventory import InventoryService
from order_service.discount import DiscountService
from order_service.pricing import OrderPricingService
from order_service.repository import OrderRepository
from order_service.events import OrderEventPublisher
from order_service.application import OrderApplicationService

ROOT_DIR = Path(__file__).resolve().parent.parent
INVENTORY_PATH = ROOT_DIR / "inventory_data.json"
PRICING_PATH = ROOT_DIR / "pricing_data.json"
COUPON_PATH = ROOT_DIR / "coupon_data.json"

_validation = OrderValidationService()
_catalog = CatalogService(PRICING_PATH)
_inventory = InventoryService(INVENTORY_PATH)
_discount = DiscountService(COUPON_PATH)
_pricing = OrderPricingService()
_repository = OrderRepository()
_events = OrderEventPublisher()
_app = OrderApplicationService(_validation, _catalog, _inventory, _discount, _pricing, _repository, _events)


def reset_state():
    _app.reset()


def create_order(payload):
    return _app.create_order(payload)


def get_event_publisher():
    return _events


def get_repository():
    return _repository


def get_inventory_service():
    return _inventory
