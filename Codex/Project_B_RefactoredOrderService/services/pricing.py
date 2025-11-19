from __future__ import annotations

from .models import InventoryReservation, PricingResult


class OrderPricingService:
    """Computes shipping fees, totals, and payable amount invariants."""

    def calculate_shipping(self, subtotal: float) -> float:
        return 0.0 if subtotal >= 200 else 10.0

    def finalize(self, reservation: InventoryReservation, shipping_fee: float, discount_amount: float) -> PricingResult:
        subtotal = round(reservation.subtotal, 2)
        total_amount = round(subtotal + shipping_fee, 2)
        discount = min(max(discount_amount, 0.0), total_amount)
        payable = round(total_amount - discount, 2)
        return PricingResult(
            subtotal=subtotal,
            shipping_fee=round(shipping_fee, 2),
            total_amount=total_amount,
            discount_amount=round(discount, 2),
            payable_amount=payable if payable >= 0 else 0.0,
        )
