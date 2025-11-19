"""
Order Pricing Service
Handles all pricing calculations and validations
"""

from typing import List, Dict, Any
import logging

from domain.models import OrderItem, PricingException

logger = logging.getLogger(__name__)


class OrderPricingService:
    """Service responsible for order pricing calculations"""
    
    def __init__(self, inventory_service):
        """Initialize with reference to inventory service for authoritative prices"""
        self.inventory_service = inventory_service
    
    def validate_and_calculate_items(self, items: List[Dict[str, Any]]) -> tuple[List[OrderItem], float]:
        """
        Validate item prices against authoritative prices and calculate totals
        Returns (validated_items, total_amount)
        Raises PricingException if price mismatch detected
        """
        validated_items = []
        total_amount = 0.0
        
        for item_data in items:
            sku = item_data["sku"]
            quantity = int(item_data["quantity"])
            client_unit_price = float(item_data["unit_price"])
            
            # Get authoritative price
            authoritative_price = self.inventory_service.get_authoritative_price(sku)
            
            # Strict price validation - no tolerance for manipulation
            if abs(client_unit_price - authoritative_price) > 0.01:
                raise PricingException(
                    "PRICE_MISMATCH",
                    f"Price mismatch for {sku}: client={client_unit_price}, server={authoritative_price}"
                )
            
            # Create OrderItem with authoritative price
            item = OrderItem(
                sku=sku,
                quantity=quantity,
                unit_price=authoritative_price
            )
            
            item_total = item.calculate_final_price(authoritative_price)
            total_amount += item_total
            validated_items.append(item)
            
            logger.debug(f"Item {sku}: qty={quantity}, price={authoritative_price}, total={item_total}")
        
        # Round to 2 decimal places
        total_amount = round(total_amount, 2)
        
        logger.info(f"Calculated total amount: {total_amount} for {len(validated_items)} items")
        return validated_items, total_amount
    
    def calculate_payable_amount(self, total_amount: float, discount_amount: float) -> float:
        """
        Calculate final payable amount
        Ensures non-negative result
        """
        payable = total_amount - discount_amount
        
        # Safety check: payable amount cannot be negative
        if payable < 0:
            logger.warning(f"Negative payable amount detected: {payable}, capping at 0")
            payable = 0.0
        
        return round(payable, 2)
    
    def validate_pricing_invariants(self, total_amount: float, discount_amount: float, 
                                   payable_amount: float) -> None:
        """
        Validate pricing invariants
        Raises PricingException if invariants are violated
        """
        # Total amount must be non-negative
        if total_amount < 0:
            raise PricingException("INVALID_TOTAL", "Total amount cannot be negative")
        
        # Discount cannot exceed total
        if discount_amount > total_amount:
            raise PricingException("INVALID_DISCOUNT", "Discount cannot exceed total amount")
        
        # Discount must be non-negative
        if discount_amount < 0:
            raise PricingException("INVALID_DISCOUNT", "Discount cannot be negative")
        
        # Payable amount must match calculation
        expected_payable = round(total_amount - discount_amount, 2)
        if abs(payable_amount - expected_payable) > 0.01:
            raise PricingException(
                "CALCULATION_ERROR",
                f"Payable amount mismatch: expected {expected_payable}, got {payable_amount}"
            )
        
        logger.debug("Pricing invariants validated")
