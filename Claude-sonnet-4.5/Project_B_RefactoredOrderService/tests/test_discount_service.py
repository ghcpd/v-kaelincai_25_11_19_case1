"""
Unit tests for DiscountService
"""

import pytest
from services.discount_service import DiscountService
from domain.models import CouponException


class TestDiscountService:
    """Test suite for discount service"""
    
    @pytest.fixture
    def discount_service(self):
        return DiscountService()
    
    def test_validate_valid_coupon(self, discount_service):
        """Test validation of valid coupon"""
        coupon = discount_service.validate_and_get_coupon("WELCOME10")
        assert coupon.code == "WELCOME10"
        assert coupon.type == "percentage"
        assert coupon.value == 10
    
    def test_validate_invalid_coupon_code(self, discount_service):
        """Test validation fails for invalid coupon code"""
        with pytest.raises(CouponException) as exc_info:
            discount_service.validate_and_get_coupon("INVALID")
        assert "Invalid coupon" in str(exc_info.value)
    
    def test_validate_expired_coupon(self, discount_service):
        """Test validation fails for expired coupon"""
        with pytest.raises(CouponException) as exc_info:
            discount_service.validate_and_get_coupon("EXPIRED2023")
        assert "expired" in str(exc_info.value).lower()
    
    def test_calculate_discount_percentage(self, discount_service):
        """Test percentage discount calculation"""
        discount = discount_service.calculate_discount("WELCOME10", 100.0)
        assert discount == 10.0
    
    def test_calculate_discount_below_minimum(self, discount_service):
        """Test discount not applied when below minimum"""
        # BULK15 requires min_amount of 1000
        discount = discount_service.calculate_discount("BULK15", 500.0)
        assert discount == 0.0
    
    def test_calculate_discount_above_minimum(self, discount_service):
        """Test discount applied when above minimum"""
        # BULK15: 15% off with min 1000
        discount = discount_service.calculate_discount("BULK15", 2000.0)
        assert discount == 300.0
    
    def test_calculate_discount_capped(self, discount_service):
        """Test discount is capped at 95%"""
        # MEGA90 is 90% discount
        discount = discount_service.calculate_discount("MEGA90", 100.0)
        assert discount == 95.0  # Capped at 95% of total
    
    def test_calculate_discount_no_coupon(self, discount_service):
        """Test no discount when no coupon provided"""
        discount = discount_service.calculate_discount(None, 100.0)
        assert discount == 0.0
    
    def test_calculate_discount_empty_coupon(self, discount_service):
        """Test no discount when empty coupon string provided"""
        discount = discount_service.calculate_discount("", 100.0)
        assert discount == 0.0
