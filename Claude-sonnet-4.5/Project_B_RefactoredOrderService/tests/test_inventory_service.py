"""
Unit tests for InventoryService
"""

import pytest
from services.inventory_service import InventoryService
from domain.models import InventoryException


class TestInventoryService:
    """Test suite for inventory service"""
    
    @pytest.fixture
    def inventory_service(self):
        return InventoryService()
    
    def test_check_sku_exists(self, inventory_service):
        """Test SKU existence check"""
        assert inventory_service.check_sku_exists("SKU_1") is True
        assert inventory_service.check_sku_exists("SKU_NONEXISTENT") is False
    
    def test_get_authoritative_price(self, inventory_service):
        """Test retrieving authoritative price"""
        price = inventory_service.get_authoritative_price("SKU_1")
        assert price == 100.0
        
        price = inventory_service.get_authoritative_price("SKU_2")
        assert price == 50.0
    
    def test_get_authoritative_price_unknown_sku(self, inventory_service):
        """Test exception raised for unknown SKU"""
        with pytest.raises(InventoryException):
            inventory_service.get_authoritative_price("SKU_NONEXISTENT")
    
    def test_check_availability_sufficient_stock(self, inventory_service):
        """Test availability check with sufficient stock"""
        available = inventory_service.check_availability("SKU_1", 10)
        assert available is True
    
    def test_check_availability_insufficient_stock(self, inventory_service):
        """Test availability check with insufficient stock"""
        available = inventory_service.check_availability("SKU_1", 1000)
        assert available is False
    
    def test_reserve_inventory_success(self, inventory_service):
        """Test successful inventory reservation"""
        initial_stock = inventory_service.inventory["SKU_1"]["stock"]
        inventory_service.reserve_inventory("SKU_1", 5)
        
        assert inventory_service.inventory["SKU_1"]["stock"] == initial_stock - 5
    
    def test_reserve_inventory_insufficient(self, inventory_service):
        """Test inventory reservation fails with insufficient stock"""
        with pytest.raises(InventoryException) as exc_info:
            inventory_service.reserve_inventory("SKU_1", 1000)
        assert "Insufficient inventory" in str(exc_info.value)
    
    def test_reserve_inventory_unknown_sku(self, inventory_service):
        """Test inventory reservation fails for unknown SKU"""
        with pytest.raises(InventoryException):
            inventory_service.reserve_inventory("SKU_NONEXISTENT", 1)
    
    def test_release_inventory(self, inventory_service):
        """Test inventory release (rollback)"""
        initial_stock = inventory_service.inventory["SKU_2"]["stock"]
        
        # Reserve then release
        inventory_service.reserve_inventory("SKU_2", 10)
        inventory_service.release_inventory("SKU_2", 10)
        
        assert inventory_service.inventory["SKU_2"]["stock"] == initial_stock
    
    def test_get_inventory_snapshot(self, inventory_service):
        """Test getting inventory snapshot"""
        snapshot = inventory_service.get_inventory_snapshot()
        
        assert "SKU_1" in snapshot
        assert snapshot["SKU_1"]["price"] == 100.0
        
        # Verify it's a copy
        snapshot["SKU_1"]["stock"] = 0
        assert inventory_service.inventory["SKU_1"]["stock"] != 0
