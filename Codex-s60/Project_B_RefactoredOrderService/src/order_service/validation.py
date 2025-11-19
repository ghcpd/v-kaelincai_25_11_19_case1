from pydantic import ValidationError
from .models import OrderRequest
from .errors import BusinessError, ERROR_CODES


class OrderValidationService:
    def validate(self, payload) -> OrderRequest:
        # Pre-check required fields for clearer error codes
        required_fields = ["action", "user_id", "items", "shipping_address"]
        if not isinstance(payload, dict):
            raise BusinessError(ERROR_CODES["INVALID_FIELD_TYPE"], "Payload must be a dict")
        for field in required_fields:
            if field not in payload:
                raise BusinessError(ERROR_CODES["MISSING_FIELD"], f"{field} is required")
        try:
            return OrderRequest.parse_obj(payload)
        except ValidationError as e:
            # Map pydantic errors to business codes
            for err in e.errors():
                if err.get("type") == "value_error.missing":
                    raise BusinessError(ERROR_CODES["MISSING_FIELD"], err.get("msg"))
                loc = err.get("loc", [])
                msg = err.get("msg", "")
                if "quantity" in loc and "> 0" in msg:
                    raise BusinessError(ERROR_CODES["INVALID_QUANTITY"], msg)
            # Otherwise type/value errors
            raise BusinessError(ERROR_CODES["INVALID_FIELD_TYPE"], str(e))
