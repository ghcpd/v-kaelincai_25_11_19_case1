import json
from pathlib import Path
from .errors import BusinessError, ERROR_CODES


class CatalogService:
    def __init__(self, pricing_path: Path):
        with pricing_path.open("r", encoding="utf-8") as f:
            self.pricing = json.load(f)

    def validate_prices(self, items):
        for item in items:
            sku = item.sku
            if sku not in self.pricing:
                raise BusinessError(ERROR_CODES["UNKNOWN_SKU"], f"Unknown SKU {sku}")
            authoritative_price = float(self.pricing[sku])
            if abs(float(item.unit_price) - authoritative_price) > 1e-9:
                raise BusinessError(ERROR_CODES["PRICE_MISMATCH"], f"Price mismatch for {sku}")

    def get_price(self, sku: str) -> float:
        if sku not in self.pricing:
            raise BusinessError(ERROR_CODES["UNKNOWN_SKU"], f"Unknown SKU {sku}")
        return float(self.pricing[sku])
