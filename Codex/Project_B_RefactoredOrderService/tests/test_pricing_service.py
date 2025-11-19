from services.models import InventoryReservation, PricedOrderItem
from services.pricing import OrderPricingService


def test_shipping_threshold_and_totals():
    pricing = OrderPricingService()
    reservation = InventoryReservation(
        items=[PricedOrderItem(sku="SKU_1", quantity=1, unit_price=100.0, line_total=100.0)],
        subtotal=100.0,
    )
    shipping = pricing.calculate_shipping(reservation.subtotal)
    totals = pricing.finalize(reservation, shipping, discount_amount=0.0)
    assert shipping == 10.0
    assert totals.total_amount == 110.0
    assert totals.payable_amount == 110.0


def test_discount_not_exceeding_total():
    pricing = OrderPricingService()
    reservation = InventoryReservation(
        items=[PricedOrderItem(sku="SKU_2", quantity=2, unit_price=50.0, line_total=100.0)],
        subtotal=100.0,
    )
    totals = pricing.finalize(reservation, shipping_fee=0.0, discount_amount=200.0)
    assert totals.payable_amount == 0.0
