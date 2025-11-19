"""
Test suite for Project A - Baseline Monolithic Order Service
Tests both the functionality and exposes design weaknesses
"""

import pytest
import json
import os
import sys
from typing import Dict, Any, List

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from order_controller import OrderController, get_controller


class TestMonolithicOrderController:
    """Test suite for baseline monolithic order controller"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Reset controller state before each test"""
        # Create fresh controller instance
        import order_controller
        order_controller._controller_instance = None
        self.controller = OrderController()
    
    def test_standard_order_with_coupon(self):
        """TC001: Standard order with valid coupon"""
        request = {
            "action": "create_order",
            "user_id": "u_123",
            "items": [
                {"sku": "SKU_1", "quantity": 2, "unit_price": 100.0},
                {"sku": "SKU_2", "quantity": 1, "unit_price": 50.0}
            ],
            "coupon_code": "WELCOME10",
            "shipping_address": "ADDR_001",
            "metadata": {"source": "app", "channel": "mobile"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "SUCCESS"
        assert response["order_id"] is not None
        assert response["total_amount"] == 250.0
        assert response["discount_amount"] == 25.0
        assert response["payable_amount"] == 225.0
    
    def test_minimal_valid_order(self):
        """TC002: Minimal valid order"""
        request = {
            "action": "create_order",
            "user_id": "u_456",
            "items": [
                {"sku": "SKU_3", "quantity": 1, "unit_price": 25.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_002",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "SUCCESS"
        assert response["total_amount"] == 25.0
        assert response["discount_amount"] == 0.0
    
    def test_insufficient_inventory(self):
        """TC004: Order fails due to insufficient inventory"""
        request = {
            "action": "create_order",
            "user_id": "u_111",
            "items": [
                {"sku": "SKU_1", "quantity": 1000, "unit_price": 100.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_004",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "INSUFFICIENT_INVENTORY"
    
    def test_expired_coupon(self):
        """TC005: Expired coupon should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_222",
            "items": [
                {"sku": "SKU_2", "quantity": 2, "unit_price": 50.0}
            ],
            "coupon_code": "EXPIRED2023",
            "shipping_address": "ADDR_005",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "INVALID_COUPON"
    
    def test_missing_user_id(self):
        """TC006: Missing user_id should fail"""
        request = {
            "action": "create_order",
            "items": [
                {"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_006",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_non_string_coupon_code(self):
        """TC007: Non-string coupon code should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_333",
            "items": [
                {"sku": "SKU_3", "quantity": 1, "unit_price": 25.0}
            ],
            "coupon_code": 12345,
            "shipping_address": "ADDR_007",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_zero_quantity(self):
        """TC008: Zero quantity should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_444",
            "items": [
                {"sku": "SKU_1", "quantity": 0, "unit_price": 100.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_008",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_price_mismatch_app_source(self):
        """TC010: Price mismatch with app source should fail (strict validation)"""
        request = {
            "action": "create_order",
            "user_id": "u_666",
            "items": [
                {"sku": "SKU_1", "quantity": 2, "unit_price": 10.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_010",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "PRICE_MISMATCH"
    
    def test_price_mismatch_no_source_vulnerability(self):
        """TC010_vuln: Price mismatch without source - VULNERABILITY in baseline"""
        request = {
            "action": "create_order",
            "user_id": "u_666",
            "items": [
                {"sku": "SKU_1", "quantity": 2, "unit_price": 10.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_010",
            "metadata": {}  # No source - vulnerable code path!
        }
        
        response = self.controller.create_order(request)
        
        # VULNERABILITY: Baseline accepts client price when source is not specified!
        assert response["status"] == "SUCCESS"
        assert response["total_amount"] == 20.0  # Uses client's manipulated price!
    
    def test_complex_nested_metadata(self):
        """TC011: Complex nested metadata should be handled"""
        request = {
            "action": "create_order",
            "user_id": "u_777",
            "items": [
                {"sku": "SKU_4", "quantity": 1, "unit_price": 75.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_011",
            "metadata": {
                "source": "mobile_app",
                "device": {
                    "type": "smartphone",
                    "os": {"name": "iOS", "version": "16.1"}
                },
                "__proto__": {"polluted": "value"}
            }
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "SUCCESS"
    
    def test_missing_items_array(self):
        """TC012: Missing items array should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_888",
            "coupon_code": None,
            "shipping_address": "ADDR_012",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_empty_items_array(self):
        """TC013: Empty items array should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_999",
            "items": [],
            "coupon_code": None,
            "shipping_address": "ADDR_013",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_items_as_string(self):
        """TC014: Items as string should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_1001",
            "items": "not_an_array",
            "coupon_code": None,
            "shipping_address": "ADDR_014",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_unknown_sku(self):
        """TC017: Unknown SKU should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_1004",
            "items": [
                {"sku": "SKU_NONEXISTENT", "quantity": 1, "unit_price": 99.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_017",
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "INVALID_SKU"
    
    def test_missing_shipping_address(self):
        """TC018: Missing shipping address should fail"""
        request = {
            "action": "create_order",
            "user_id": "u_1005",
            "items": [
                {"sku": "SKU_3", "quantity": 2, "unit_price": 25.0}
            ],
            "coupon_code": None,
            "metadata": {"source": "app"}
        }
        
        response = self.controller.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"


class TestIntegration:
    """Integration tests for baseline order service"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Reset controller state"""
        import order_controller
        order_controller._controller_instance = None
        self.controller = OrderController()
    
    def test_end_to_end_order_flow(self):
        """Test complete order flow from creation to event publishing"""
        request = {
            "action": "create_order",
            "user_id": "u_integration",
            "items": [
                {"sku": "SKU_1", "quantity": 2, "unit_price": 100.0}
            ],
            "coupon_code": "WELCOME10",
            "shipping_address": "ADDR_INT",
            "metadata": {"source": "app"}
        }
        
        # Create order
        response = self.controller.create_order(request)
        assert response["status"] == "SUCCESS"
        order_id = response["order_id"]
        
        # Verify order persisted
        order = self.controller.get_order(order_id)
        assert order is not None
        assert order["user_id"] == "u_integration"
        
        # Verify inventory updated
        inventory = self.controller.get_inventory()
        assert inventory["SKU_1"]["stock"] == 98  # Started at 100, reserved 2
        
        # Verify event published
        events = self.controller.get_events()
        assert len(events) == 1
        assert events[0]["event_type"] == "ORDER_CREATED"
        assert events[0]["order_id"] == order_id
    
    def test_idempotent_order_creation(self):
        """Test idempotency handling"""
        request = {
            "action": "create_order",
            "user_id": "u_idemp",
            "items": [
                {"sku": "SKU_3", "quantity": 1, "unit_price": 25.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_IDEMP",
            "metadata": {
                "source": "app",
                "idempotency_key": "unique_key_001"
            }
        }
        
        # First request
        response1 = self.controller.create_order(request)
        assert response1["status"] == "SUCCESS"
        order_id_1 = response1["order_id"]
        
        # Second request with same idempotency key
        response2 = self.controller.create_order(request)
        assert response2["status"] == "SUCCESS"
        order_id_2 = response2["order_id"]
        
        # Should return same order
        assert order_id_1 == order_id_2
        
        # Verify inventory only decremented once
        inventory = self.controller.get_inventory()
        assert inventory["SKU_3"]["stock"] == 499  # Started at 500, reserved 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
