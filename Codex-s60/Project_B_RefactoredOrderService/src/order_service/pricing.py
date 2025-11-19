from typing import List
from .models import ItemInput, ItemResult


class OrderPricingService:
    def compute(self, items: List[ItemInput], discount_amount: float):
        total_items_amount = sum(item.quantity * float(item.unit_price) for item in items)
        shipping_fee = 0.0 if total_items_amount >= 200.0 else 10.0
        total_amount = total_items_amount + shipping_fee
        payable_amount = total_amount - discount_amount
        if payable_amount < 0:
            payable_amount = 0.0
        result_items = [
            ItemResult(sku=item.sku, quantity=item.quantity, final_price=round(item.quantity * float(item.unit_price), 2))
            for item in items
        ]
        return {
            "total_items_amount": round(total_items_amount, 2),
            "shipping_fee": round(shipping_fee, 2),
            "total_amount": round(total_amount, 2),
            "discount_amount": round(discount_amount, 2),
            "payable_amount": round(payable_amount, 2),
            "items": result_items,
        }
