"""
Unit tests for OrderValidationService
"""

import pytest
from services.validation_service import OrderValidationService
from domain.models import ValidationException


class TestOrderValidationService:
    """Test suite for validation service"""
    
    @pytest.fixture
    def validation_service(self):
        return OrderValidationService()
    
    def test_valid_request(self, validation_service):
        """Test validation passes for valid request"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [
                {"sku": "SKU_1", "quantity": 2, "unit_price": 100.0}
            ],
            "shipping_address": "ADDR_001",
            "coupon_code": "WELCOME10",
            "metadata": {}
        }
        
        # Should not raise
        validation_service.validate_order_request(request)
    
    def test_missing_user_id(self, validation_service):
        """Test validation fails when user_id is missing"""
        request = {
            "action": "create_order",
            "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}],
            "shipping_address": "ADDR_001"
        }
        
        with pytest.raises(ValidationException) as exc_info:
            validation_service.validate_order_request(request)
        assert "user_id" in str(exc_info.value)
    
    def test_invalid_action(self, validation_service):
        """Test validation fails for invalid action"""
        request = {
            "action": "delete_order",
            "user_id": "u_123",
            "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}],
            "shipping_address": "ADDR_001"
        }
        
        with pytest.raises(ValidationException) as exc_info:
            validation_service.validate_order_request(request)
        assert "action" in str(exc_info.value).lower()
    
    def test_items_not_array(self, validation_service):
        """Test validation fails when items is not an array"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": "not_an_array",
            "shipping_address": "ADDR_001"
        }
        
        with pytest.raises(ValidationException) as exc_info:
            validation_service.validate_order_request(request)
        assert "array" in str(exc_info.value).lower()
    
    def test_empty_items_array(self, validation_service):
        """Test validation fails for empty items array"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [],
            "shipping_address": "ADDR_001"
        }
        
        with pytest.raises(ValidationException):
            validation_service.validate_order_request(request)
    
    def test_zero_quantity(self, validation_service):
        """Test validation fails for zero quantity"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [{"sku": "SKU_1", "quantity": 0, "unit_price": 100.0}],
            "shipping_address": "ADDR_001"
        }
        
        with pytest.raises(ValidationException) as exc_info:
            validation_service.validate_order_request(request)
        assert "positive" in str(exc_info.value).lower()
    
    def test_negative_quantity(self, validation_service):
        """Test validation fails for negative quantity"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [{"sku": "SKU_1", "quantity": -5, "unit_price": 100.0}],
            "shipping_address": "ADDR_001"
        }
        
        with pytest.raises(ValidationException):
            validation_service.validate_order_request(request)
    
    def test_non_string_coupon_code(self, validation_service):
        """Test validation fails for non-string coupon code"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}],
            "shipping_address": "ADDR_001",
            "coupon_code": 12345
        }
        
        with pytest.raises(ValidationException) as exc_info:
            validation_service.validate_order_request(request)
        assert "coupon_code" in str(exc_info.value)
    
    def test_missing_shipping_address(self, validation_service):
        """Test validation fails when shipping_address is missing"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [{"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}]
        }
        
        with pytest.raises(ValidationException) as exc_info:
            validation_service.validate_order_request(request)
        assert "shipping_address" in str(exc_info.value)
    
    def test_sanitize_metadata_removes_dangerous_keys(self, validation_service):
        """Test metadata sanitization removes dangerous keys"""
        metadata = {
            "safe_key": "value",
            "__proto__": {"polluted": "value"},
            "constructor": "dangerous",
            "nested": {
                "safe": "ok",
                "__proto__": "should_be_removed"
            }
        }
        
        sanitized = validation_service.sanitize_metadata(metadata)
        
        assert "safe_key" in sanitized
        assert "__proto__" not in sanitized
        assert "constructor" not in sanitized
        assert "nested" in sanitized
        assert "__proto__" not in sanitized["nested"]
