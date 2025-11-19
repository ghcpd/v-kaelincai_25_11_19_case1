"""
Integration tests for Project B - Refactored Order Service
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from application.order_service import create_order_service, OrderApplicationService


class TestOrderServiceIntegration:
    """Integration tests for complete order flow"""
    
    @pytest.fixture
    def order_service(self):
        """Create fresh order service for each test"""
        return create_order_service()
    
    def test_end_to_end_successful_order(self, order_service):
        """Test complete successful order flow"""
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
        
        response = order_service.create_order(request)
        
        assert response["status"] == "SUCCESS"
        assert response["total_amount"] == 200.0
        assert response["discount_amount"] == 20.0
        assert response["payable_amount"] == 180.0
        
        order_id = response["order_id"]
        assert order_id is not None
        
        # Verify order persisted
        order = order_service.get_order(order_id)
        assert order is not None
        assert order["user_id"] == "u_integration"
        
        # Verify inventory updated
        inventory = order_service.get_inventory()
        assert inventory["SKU_1"]["stock"] == 98
        
        # Verify event published
        events = order_service.get_events()
        assert len(events) >= 1
        created_events = [e for e in events if e["event_type"] == "ORDER_CREATED"]
        assert len(created_events) == 1
        assert created_events[0]["order_id"] == order_id
    
    def test_order_with_multiple_items(self, order_service):
        """Test order with multiple items"""
        request = {
            "action": "create_order",
            "user_id": "u_multi",
            "items": [
                {"sku": "SKU_1", "quantity": 1, "unit_price": 100.0},
                {"sku": "SKU_2", "quantity": 2, "unit_price": 50.0},
                {"sku": "SKU_3", "quantity": 3, "unit_price": 25.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_MULTI",
            "metadata": {}
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "SUCCESS"
        assert response["total_amount"] == 275.0
        assert len(response["items"]) == 3
    
    def test_price_validation_prevents_manipulation(self, order_service):
        """Test that price manipulation is prevented"""
        request = {
            "action": "create_order",
            "user_id": "u_hacker",
            "items": [
                {"sku": "SKU_1", "quantity": 1, "unit_price": 1.0}  # Try to pay $1 instead of $100
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_HACK",
            "metadata": {}
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "PRICE_MISMATCH"
        
        # Verify inventory NOT updated
        inventory = order_service.get_inventory()
        assert inventory["SKU_1"]["stock"] == 100  # Unchanged
    
    def test_insufficient_inventory_prevents_order(self, order_service):
        """Test that insufficient inventory prevents order creation"""
        request = {
            "action": "create_order",
            "user_id": "u_bulk",
            "items": [
                {"sku": "SKU_1", "quantity": 1000, "unit_price": 100.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_BULK",
            "metadata": {}
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "INSUFFICIENT_INVENTORY"
        
        # Verify inventory NOT updated
        inventory = order_service.get_inventory()
        assert inventory["SKU_1"]["stock"] == 100  # Unchanged
    
    def test_invalid_coupon_prevents_order(self, order_service):
        """Test that invalid coupon prevents order"""
        request = {
            "action": "create_order",
            "user_id": "u_coupon",
            "items": [
                {"sku": "SKU_2", "quantity": 1, "unit_price": 50.0}
            ],
            "coupon_code": "INVALID_CODE",
            "shipping_address": "ADDR_COUPON",
            "metadata": {}
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "INVALID_COUPON"
    
    def test_expired_coupon_prevents_order(self, order_service):
        """Test that expired coupon prevents order"""
        request = {
            "action": "create_order",
            "user_id": "u_expired",
            "items": [
                {"sku": "SKU_2", "quantity": 1, "unit_price": 50.0}
            ],
            "coupon_code": "EXPIRED2023",
            "shipping_address": "ADDR_EXPIRED",
            "metadata": {}
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "INVALID_COUPON"
    
    def test_idempotent_order_creation(self, order_service):
        """Test idempotency of order creation"""
        request = {
            "action": "create_order",
            "user_id": "u_idemp",
            "items": [
                {"sku": "SKU_3", "quantity": 1, "unit_price": 25.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_IDEMP",
            "metadata": {"idempotency_key": "unique_key_123"}
        }
        
        # First request
        response1 = order_service.create_order(request)
        assert response1["status"] == "SUCCESS"
        order_id_1 = response1["order_id"]
        
        # Second request with same key
        response2 = order_service.create_order(request)
        assert response2["status"] == "SUCCESS"
        order_id_2 = response2["order_id"]
        
        # Should return same order
        assert order_id_1 == order_id_2
        
        # Inventory should only be decremented once
        inventory = order_service.get_inventory()
        assert inventory["SKU_3"]["stock"] == 499
    
    def test_validation_errors_prevent_order(self, order_service):
        """Test that validation errors prevent order creation"""
        # Missing user_id
        request = {
            "action": "create_order",
            "items": [
                {"sku": "SKU_1", "quantity": 1, "unit_price": 100.0}
            ],
            "shipping_address": "ADDR_VAL",
            "metadata": {}
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "FAILED"
        assert response["failure_reason"] == "VALIDATION_ERROR"
    
    def test_complex_metadata_handled_safely(self, order_service):
        """Test complex nested metadata is handled safely"""
        request = {
            "action": "create_order",
            "user_id": "u_meta",
            "items": [
                {"sku": "SKU_4", "quantity": 1, "unit_price": 75.0}
            ],
            "coupon_code": None,
            "shipping_address": "ADDR_META",
            "metadata": {
                "source": "mobile",
                "device": {
                    "os": {"name": "iOS", "version": "16.1"}
                },
                "__proto__": {"dangerous": "value"},  # Should be sanitized
                "nested": {"safe": "ok"}
            }
        }
        
        response = order_service.create_order(request)
        
        assert response["status"] == "SUCCESS"
        
        # Verify order created despite dangerous metadata
        order = order_service.get_order(response["order_id"])
        assert order is not None
        # Dangerous keys should be removed
        assert "__proto__" not in order["metadata"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
