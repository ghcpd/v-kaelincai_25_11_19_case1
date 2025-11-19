import uuid
from .validation import OrderValidationService, ValidationError
from .pricing import OrderPricingService, PricingError
from .discount import DiscountService, DiscountError
from .inventory import InventoryService, InventoryError
from .repository import InMemoryRepository
from .event_publisher import MockEventPublisher

# Instantiate default components
validation_service = OrderValidationService()
pricing_service = OrderPricingService()
discount_service = DiscountService()
inventory_service = InventoryService()
repository = InMemoryRepository()
publisher = MockEventPublisher()


def create_order(payload):
    try:
        validation_service.validate(payload)
        client_reference = payload.get('client_reference')
        # idempotency: if client_reference exists, return existing order
        if client_reference:
            existing = repository.find_by_client_reference(client_reference)
            if existing:
                return success(existing)
        # pricing
        total_amount, line_items = pricing_service.calculate_totals(payload['items'])
        # discount
        try:
            discount_amount = discount_service.calculate(payload.get('coupon_code'), total_amount)
        except DiscountError as de:
            return failure(None, de.reason)
        payable = max(0.0, total_amount - discount_amount)
        # inventory reserve
        try:
            inventory_service.check_and_reserve(payload['items'])
        except InventoryError as ie:
            return failure(None, ie.reason)
        # persist
        order_id = 'ord_' + str(uuid.uuid4())
        order = {
            'order_id': order_id,
            'client_reference': client_reference,
            'user_id': payload.get('user_id'),
            'items': line_items,
            'total_amount': total_amount,
            'discount_amount': discount_amount,
            'payable_amount': payable,
            'shipping_address': payload.get('shipping_address'),
            'status': 'CREATED',
            'metadata': payload.get('metadata') or {}
        }
        repository.save_order(order)
        publisher.publish({'event': 'order_created', 'order_id': order_id, 'payload': order})
        return success(order)
    except ValidationError as e:
        return failure(None, e.reason)
    except PricingError as e:
        return failure(None, e.reason)
    except Exception as e:
        return failure(None, 'INTERNAL_ERROR')


def success(order):
    return {
        'status': 'SUCCESS',
        'order_id': order['order_id'],
        'total_amount': order['total_amount'],
        'discount_amount': order['discount_amount'],
        'payable_amount': order['payable_amount'],
        'failure_reason': None,
        'items': order['items']
    }


def failure(order_id, reason):
    return {
        'status': 'FAILED',
        'order_id': order_id,
        'total_amount': None,
        'discount_amount': None,
        'payable_amount': None,
        'failure_reason': reason,
        'items': None
    }


# Helper reset function for tests
def reset_state():
    repository.clear()
    publisher.clear()
    # Reset inventory in data module (not a best practice but simple for test harness)
    from . import data
    data.INVENTORY['SKU_1'] = 100
    data.INVENTORY['SKU_2'] = 50

