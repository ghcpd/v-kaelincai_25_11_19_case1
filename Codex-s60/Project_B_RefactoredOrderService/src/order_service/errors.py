class BusinessError(Exception):
    def __init__(self, code: str, message: str | None = None):
        super().__init__(message or code)
        self.code = code
        self.message = message or code


ERROR_CODES = {
    "INVALID_ACTION": "INVALID_ACTION",
    "MISSING_FIELD": "MISSING_FIELD",
    "INVALID_FIELD_TYPE": "INVALID_FIELD_TYPE",
    "INVALID_QUANTITY": "INVALID_QUANTITY",
    "UNKNOWN_SKU": "UNKNOWN_SKU",
    "PRICE_MISMATCH": "PRICE_MISMATCH",
    "INVALID_COUPON": "INVALID_COUPON",
    "INSUFFICIENT_INVENTORY": "INSUFFICIENT_INVENTORY",
    "INTERNAL_ERROR": "INTERNAL_ERROR",
}
