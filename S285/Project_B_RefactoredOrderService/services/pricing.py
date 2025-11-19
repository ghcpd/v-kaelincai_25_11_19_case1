PRICES={"SKU_1":100.0,"SKU_2":50.0}

class OrderPricingService:
    def calc_totals(self, items):
        total=0.0
        detailed=[]
        for it in items:
            sku = it['sku']
            qty = int(it['quantity'])
            price = PRICES.get(sku)
            if price is None:
                raise ValueError('UNKNOWN_SKU')
            final = price*qty
            total += final
            detailed.append({'sku':sku,'quantity':qty,'final_price':final})
        return total,detailed
