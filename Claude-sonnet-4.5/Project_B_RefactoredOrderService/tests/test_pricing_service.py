"""
Unit tests for OrderPricingService
"""

import pytest
from services.inventory_service import InventoryService
from services.pricing_service import OrderPricingService
from domain.models import PricingException


class TestOrderPricingService:
    """Test suite for pricing service"""
    
    @pytest.fixture
    def pricing_service(self):
        inventory_service = InventoryService()
        return OrderPricingService(inventory_service)
    
    def test_validate_and_calculate_items_success(self, pricing_service):
        """Test successful price validation and calculation"""
        items = [
            {"sku": "SKU_1", "quantity": 2, "unit_price": 100.0},
            {"sku": "SKU_2", "quantity": 1, "unit_price": 50.0}
        ]
        
        validated_items, total = pricing_service.validate_and_calculate_items(items)
        
        assert len(validated_items) == 2
        assert total == 250.0
        assert validated_items[0].final_price == 200.0
        assert validated_items[1].final_price == 50.0
    
    def test_price_mismatch_detected(self, pricing_service):
        """Test price mismatch is detected and rejected"""
        items = [
            {"sku": "SKU_1", "quantity": 1, "unit_price": 10.0}  # Should be 100.0
        ]
        
        with pytest.raises(PricingException) as exc_info:
            pricing_service.validate_and_calculate_items(items)
        assert exc_info.value.reason == "PRICE_MISMATCH"
    
    def test_calculate_payable_amount(self, pricing_service):
        """Test payable amount calculation"""
        payable = pricing_service.calculate_payable_amount(100.0, 10.0)
        assert payable == 90.0
    
    def test_calculate_payable_amount_prevents_negative(self, pricing_service):
        """Test payable amount is capped at 0"""
        payable = pricing_service.calculate_payable_amount(100.0, 150.0)
        assert payable == 0.0
    
    def test_validate_pricing_invariants_success(self, pricing_service):
        """Test pricing invariants validation passes for valid values"""
        # Should not raise
        pricing_service.validate_pricing_invariants(100.0, 10.0, 90.0)
    
    def test_validate_pricing_invariants_negative_total(self, pricing_service):
        """Test invariants check fails for negative total"""
        with pytest.raises(PricingException):
            pricing_service.validate_pricing_invariants(-100.0, 0.0, -100.0)
    
    def test_validate_pricing_invariants_excessive_discount(self, pricing_service):
        """Test invariants check fails when discount exceeds total"""
        with pytest.raises(PricingException):
            pricing_service.validate_pricing_invariants(100.0, 150.0, -50.0)
    
    def test_validate_pricing_invariants_calculation_mismatch(self, pricing_service):
        """Test invariants check fails for calculation errors"""
        with pytest.raises(PricingException):
            pricing_service.validate_pricing_invariants(100.0, 10.0, 85.0)  # Should be 90.0
