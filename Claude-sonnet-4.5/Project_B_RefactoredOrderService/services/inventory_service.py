"""
Inventory Service
Handles inventory checks and reservations
"""

from typing import Dict, Any
import logging

from domain.models import InventoryException

logger = logging.getLogger(__name__)


class InventoryService:
    """Service responsible for inventory management"""
    
    def __init__(self, inventory_data: Dict[str, Dict[str, Any]] = None):
        """Initialize with inventory data"""
        self.inventory = inventory_data or {
            "SKU_1": {"name": "Premium Widget", "price": 100.0, "stock": 100},
            "SKU_2": {"name": "Standard Widget", "price": 50.0, "stock": 200},
            "SKU_3": {"name": "Budget Widget", "price": 25.0, "stock": 500},
            "SKU_4": {"name": "Deluxe Widget", "price": 75.0, "stock": 150},
        }
    
    def check_sku_exists(self, sku: str) -> bool:
        """Check if SKU exists in inventory"""
        return sku in self.inventory
    
    def get_authoritative_price(self, sku: str) -> float:
        """Get the authoritative price for a SKU"""
        if sku not in self.inventory:
            raise InventoryException(f"Unknown SKU: {sku}")
        return self.inventory[sku]["price"]
    
    def check_availability(self, sku: str, quantity: int) -> bool:
        """Check if sufficient stock is available"""
        if sku not in self.inventory:
            raise InventoryException(f"Unknown SKU: {sku}")
        
        available_stock = self.inventory[sku]["stock"]
        return available_stock >= quantity
    
    def reserve_inventory(self, sku: str, quantity: int) -> None:
        """
        Reserve inventory for an order
        Raises InventoryException if insufficient stock
        """
        if sku not in self.inventory:
            raise InventoryException(f"Unknown SKU: {sku}")
        
        if not self.check_availability(sku, quantity):
            available = self.inventory[sku]["stock"]
            raise InventoryException(
                f"Insufficient inventory for {sku}: requested {quantity}, available {available}"
            )
        
        # Decrement stock
        self.inventory[sku]["stock"] -= quantity
        logger.info(f"Reserved {quantity} units of {sku}, remaining: {self.inventory[sku]['stock']}")
    
    def release_inventory(self, sku: str, quantity: int) -> None:
        """Release reserved inventory (rollback on failure)"""
        if sku not in self.inventory:
            logger.warning(f"Attempted to release inventory for unknown SKU: {sku}")
            return
        
        self.inventory[sku]["stock"] += quantity
        logger.info(f"Released {quantity} units of {sku}, new stock: {self.inventory[sku]['stock']}")
    
    def get_inventory_snapshot(self) -> Dict[str, Dict[str, Any]]:
        """Get current inventory state"""
        return self.inventory.copy()
