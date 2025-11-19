"""
Discount Service
Handles coupon validation and discount calculations
"""

from typing import Dict, Any, Optional
import logging

from domain.models import Coupon, CouponException

logger = logging.getLogger(__name__)


class DiscountService:
    """Service responsible for discount and coupon management"""
    
    def __init__(self, coupon_data: Optional[Dict[str, Dict[str, Any]]] = None):
        """Initialize with coupon data"""
        self.coupons = coupon_data or {
            "WELCOME10": {"type": "percentage", "value": 10, "min_amount": 0, "expires": "2026-12-31"},
            "BULK15": {"type": "percentage", "value": 15, "min_amount": 1000, "expires": "2026-12-31"},
            "MEGA90": {"type": "percentage", "value": 90, "min_amount": 0, "expires": "2026-12-31"},
            "EXPIRED2023": {"type": "percentage", "value": 20, "min_amount": 0, "expires": "2023-12-31"},
        }
    
    def validate_and_get_coupon(self, coupon_code: str) -> Coupon:
        """
        Validate coupon code and return Coupon object
        Raises CouponException if invalid
        """
        if coupon_code not in self.coupons:
            raise CouponException(f"Invalid coupon code: {coupon_code}")
        
        coupon_data = self.coupons[coupon_code]
        coupon = Coupon(
            code=coupon_code,
            type=coupon_data["type"],
            value=coupon_data["value"],
            min_amount=coupon_data["min_amount"],
            expires=coupon_data["expires"]
        )
        
        if coupon.is_expired():
            raise CouponException(f"Coupon {coupon_code} has expired")
        
        logger.info(f"Validated coupon: {coupon_code}")
        return coupon
    
    def calculate_discount(self, coupon_code: Optional[str], total_amount: float) -> float:
        """
        Calculate discount amount for given coupon and total
        Returns 0.0 if no coupon or coupon not applicable
        """
        if not coupon_code:
            return 0.0
        
        try:
            coupon = self.validate_and_get_coupon(coupon_code)
            discount = coupon.calculate_discount(total_amount)
            logger.info(f"Calculated discount: {discount} for coupon {coupon_code} on total {total_amount}")
            return discount
        except CouponException:
            # Re-raise coupon exceptions
            raise
        except Exception as e:
            logger.error(f"Error calculating discount: {e}")
            return 0.0
