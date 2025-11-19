# Input validation and business rules

class ValidationError(Exception):
    def __init__(self, reason):
        self.reason = reason
        super().__init__(reason)


class OrderValidationService:
    def validate(self, payload):
        if not isinstance(payload, dict):
            raise ValidationError("INVALID_PAYLOAD")
        if not payload.get("user_id"):
            raise ValidationError("MISSING_REQUIRED_FIELDS")
        items = payload.get("items")
        if not isinstance(items, list) or len(items) == 0:
            raise ValidationError("MISSING_REQUIRED_FIELDS")
        shipping = payload.get("shipping_address")
        if not shipping:
            raise ValidationError("MISSING_REQUIRED_FIELDS")
        # Validate each item
        for it in items:
            sku = it.get("sku")
            qty = it.get("quantity")
            price = it.get("unit_price")
            if not sku or qty is None or price is None:
                raise ValidationError("INVALID_ITEM")
            if not isinstance(qty, int) or qty <= 0:
                raise ValidationError("INVALID_QUANTITY")
            if not (isinstance(price, int) or isinstance(price, float)):
                raise ValidationError("INVALID_PRICE_TYPE")
        return True
