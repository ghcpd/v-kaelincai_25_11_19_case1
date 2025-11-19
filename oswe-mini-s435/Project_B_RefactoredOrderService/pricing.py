from .data import PRICES

class PricingError(Exception):
    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)

class OrderPricingService:
    def __init__(self, prices=None):
        self.prices = prices if prices is not None else PRICES

    def calculate_totals(self, items):
        total = 0.0
        line_items = []
        for it in items:
            sku = it['sku']
            qty = it['quantity']
            unit_price = it['unit_price']
            server_price = self.prices.get(sku)
            if server_price is None:
                raise PricingError('UNKNOWN_SKU')
            # Strict server price check
            if unit_price != server_price:
                raise PricingError('PRICE_MISMATCH')
            line_total = server_price * qty
            line_items.append({'sku': sku, 'quantity': qty, 'final_price': line_total})
            total += line_total
        return total, line_items
