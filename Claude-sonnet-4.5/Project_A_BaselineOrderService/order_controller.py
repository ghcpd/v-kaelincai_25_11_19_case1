"""
Monolithic Order Controller - Baseline Implementation (Project A)
This simulates a legacy ~1500+ line controller with all logic inline.
Pain points:
- Single giant method handling all order creation logic
- Duplicated validation and pricing logic across branches
- Tight coupling between concerns
- Difficult to test, modify, or debug
- No clear separation of responsibilities
"""

import json
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OrderController:
    """Monolithic order controller with all logic in a single massive method"""
    
    def __init__(self):
        # Simulated in-memory database
        self.orders_db = {}
        self.order_counter = 10000
        
        # Simulated inventory data
        self.inventory = {
            "SKU_1": {"name": "Premium Widget", "price": 100.0, "stock": 100},
            "SKU_2": {"name": "Standard Widget", "price": 50.0, "stock": 200},
            "SKU_3": {"name": "Budget Widget", "price": 25.0, "stock": 500},
            "SKU_4": {"name": "Deluxe Widget", "price": 75.0, "stock": 150},
        }
        
        # Simulated coupon data
        self.coupons = {
            "WELCOME10": {"type": "percentage", "value": 10, "min_amount": 0, "expires": "2026-12-31"},
            "BULK15": {"type": "percentage", "value": 15, "min_amount": 1000, "expires": "2026-12-31"},
            "MEGA90": {"type": "percentage", "value": 90, "min_amount": 0, "expires": "2026-12-31"},
            "EXPIRED2023": {"type": "percentage", "value": 20, "min_amount": 0, "expires": "2023-12-31"},
        }
        
        # Message queue simulation
        self.event_queue = []
        
        # Idempotency tracking (poorly implemented in baseline)
        self.processed_keys = {}
    
    def create_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        MASSIVE MONOLITHIC METHOD - handles everything inline
        This simulates the problematic legacy design with ~1500+ lines of mixed concerns
        """
        logger.info(f"Processing order creation request")
        
        # ============================================================
        # SECTION 1: Basic request extraction (lines 1-50)
        # ============================================================
        action = request.get("action")
        user_id = request.get("user_id")
        items = request.get("items")
        coupon_code = request.get("coupon_code")
        shipping_address = request.get("shipping_address")
        metadata = request.get("metadata", {})
        
        # ============================================================
        # SECTION 2: Validation logic (lines 51-300)
        # Duplicated and inconsistent across different code paths
        # ============================================================
        
        # Check action (sometimes forgotten in some branches)
        if action != "create_order":
            logger.error(f"Invalid action: {action}")
            return {
                "status": "FAILED",
                "order_id": None,
                "total_amount": None,
                "discount_amount": None,
                "payable_amount": None,
                "failure_reason": "INVALID_ACTION"
            }
        
        # Validation branch 1: Standard orders
        if metadata.get("source") in ["app", "web", "mobile_app"]:
            # Validate user_id (but not consistently)
            if not user_id:
                # Sometimes crashes, sometimes returns error
                logger.error("Missing user_id")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
            
            # Validate items (inconsistent type checking)
            if not items:
                logger.error("Missing items")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
            
            # Sometimes check if items is a list, sometimes don't
            try:
                if not isinstance(items, list):
                    logger.error("Items must be a list")
                    return {
                        "status": "FAILED",
                        "order_id": None,
                        "total_amount": None,
                        "discount_amount": None,
                        "payable_amount": None,
                        "failure_reason": "VALIDATION_ERROR"
                    }
            except Exception as e:
                # Generic error handling
                logger.error(f"Error validating items: {e}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "SYSTEM_ERROR"
                }
            
            # Check for empty items array
            if len(items) == 0:
                logger.error("Empty items array")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
            
            # Validate shipping address (but only for standard orders)
            if not shipping_address:
                logger.error("Missing shipping address")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
        
        # Validation branch 2: Bulk orders (different validation rules)
        elif metadata.get("bulk_order"):
            # Less strict validation for bulk orders (inconsistent)
            if not user_id:
                logger.warning("Bulk order without user_id - allowing")
                user_id = "BULK_USER"
            
            if not items or not isinstance(items, list):
                logger.error("Invalid bulk order items")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
        
        # Default validation path (minimal checks)
        else:
            # Minimal validation - prone to errors
            if not items:
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
        
        # ============================================================
        # SECTION 3: Inventory checks (lines 301-550)
        # Different logic for different order types
        # ============================================================
        
        validated_items = []
        total_amount = 0.0
        
        # Item validation loop with inline business logic
        for item in items:
            sku = item.get("sku")
            quantity = item.get("quantity")
            unit_price = item.get("unit_price")
            
            # Validate SKU (sometimes)
            if sku not in self.inventory:
                logger.error(f"Unknown SKU: {sku}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "INVALID_SKU"
                }
            
            # Validate quantity (inconsistent validation)
            if quantity is None:
                logger.error(f"Missing quantity for {sku}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
            
            # Check for zero/negative quantity (sometimes forgotten)
            if quantity <= 0:
                logger.error(f"Invalid quantity {quantity} for {sku}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
            
            # Check inventory stock
            if self.inventory[sku]["stock"] < quantity:
                logger.error(f"Insufficient inventory for {sku}: requested {quantity}, available {self.inventory[sku]['stock']}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "INSUFFICIENT_INVENTORY"
                }
            
            # Price validation (CRITICAL VULNERABILITY - sometimes skipped!)
            authoritative_price = self.inventory[sku]["price"]
            
            # Price check logic varies by order source
            if metadata.get("source") == "app":
                # Mobile app: strict price check
                if abs(unit_price - authoritative_price) > 0.01:
                    logger.error(f"Price mismatch for {sku}: client={unit_price}, server={authoritative_price}")
                    return {
                        "status": "FAILED",
                        "order_id": None,
                        "total_amount": None,
                        "discount_amount": None,
                        "payable_amount": None,
                        "failure_reason": "PRICE_MISMATCH"
                    }
                item_total = authoritative_price * quantity
            elif metadata.get("source") == "web":
                # Web: less strict (WARNING: vulnerability)
                if unit_price < authoritative_price * 0.5:  # Only check if suspiciously low
                    logger.warning(f"Suspicious price for {sku}: {unit_price}")
                    item_total = authoritative_price * quantity
                else:
                    # Accept client price if within range (DANGEROUS!)
                    item_total = unit_price * quantity
            else:
                # Other sources: no price validation (CRITICAL VULNERABILITY!)
                logger.warning(f"No price validation for source: {metadata.get('source')}")
                item_total = unit_price * quantity
            
            total_amount += item_total
            
            validated_items.append({
                "sku": sku,
                "quantity": quantity,
                "unit_price": unit_price,
                "final_price": item_total
            })
        
        # ============================================================
        # SECTION 4: Coupon and discount calculation (lines 551-800)
        # Complex nested conditionals, duplicated logic
        # ============================================================
        
        discount_amount = 0.0
        
        if coupon_code:
            # Type validation (sometimes forgotten)
            if not isinstance(coupon_code, str):
                logger.error(f"Invalid coupon_code type: {type(coupon_code)}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "VALIDATION_ERROR"
                }
            
            # Check if coupon exists
            if coupon_code in self.coupons:
                coupon = self.coupons[coupon_code]
                
                # Check expiry (date parsing inline)
                expiry_date = coupon.get("expires")
                if expiry_date:
                    try:
                        expiry_dt = datetime.strptime(expiry_date, "%Y-%m-%d")
                        if expiry_dt < datetime.now():
                            logger.error(f"Expired coupon: {coupon_code}")
                            return {
                                "status": "FAILED",
                                "order_id": None,
                                "total_amount": None,
                                "discount_amount": None,
                                "payable_amount": None,
                                "failure_reason": "INVALID_COUPON"
                            }
                    except Exception as e:
                        logger.error(f"Error parsing coupon expiry: {e}")
                        # Continue anyway (inconsistent error handling)
                
                # Check minimum amount
                min_amount = coupon.get("min_amount", 0)
                if total_amount < min_amount:
                    logger.warning(f"Order total {total_amount} below coupon minimum {min_amount}")
                    # Don't apply discount but don't fail order
                    discount_amount = 0.0
                else:
                    # Calculate discount based on type
                    if coupon["type"] == "percentage":
                        discount_amount = total_amount * (coupon["value"] / 100.0)
                        
                        # Discount capping logic (sometimes inconsistent)
                        max_discount = total_amount * 0.95  # Cap at 95% (sometimes 90%, sometimes not capped)
                        if discount_amount > max_discount:
                            logger.info(f"Capping discount from {discount_amount} to {max_discount}")
                            discount_amount = max_discount
                    
                    elif coupon["type"] == "fixed":
                        discount_amount = min(coupon["value"], total_amount)
                    
                    else:
                        logger.warning(f"Unknown coupon type: {coupon['type']}")
                        discount_amount = 0.0
            
            else:
                logger.error(f"Invalid coupon code: {coupon_code}")
                return {
                    "status": "FAILED",
                    "order_id": None,
                    "total_amount": None,
                    "discount_amount": None,
                    "payable_amount": None,
                    "failure_reason": "INVALID_COUPON"
                }
        
        # Check for additional coupons in metadata (inconsistent stacking rules)
        if metadata.get("additional_coupons"):
            logger.warning("Additional coupons in metadata - ignoring (no stacking)")
            # In some code branches, this might accidentally stack discounts!
        
        # ============================================================
        # SECTION 5: Final pricing calculation (lines 801-950)
        # Duplicated calculation logic
        # ============================================================
        
        payable_amount = total_amount - discount_amount
        
        # Safety check (sometimes forgotten)
        if payable_amount < 0:
            logger.warning(f"Negative payable amount {payable_amount}, setting to 0")
            payable_amount = 0.0
            discount_amount = total_amount
        
        # Rounding (inconsistent precision)
        total_amount = round(total_amount, 2)
        discount_amount = round(discount_amount, 2)
        payable_amount = round(payable_amount, 2)
        
        # ============================================================
        # SECTION 6: Order ID generation and idempotency (lines 951-1100)
        # Poorly implemented idempotency
        # ============================================================
        
        # Check for idempotency key in metadata
        idempotency_key = metadata.get("idempotency_key")
        if idempotency_key:
            if idempotency_key in self.processed_keys:
                # Return existing order (but implementation is inconsistent)
                existing_order_id = self.processed_keys[idempotency_key]
                logger.info(f"Idempotent request detected, returning existing order {existing_order_id}")
                
                # Fetch existing order (may crash if not found)
                existing_order = self.orders_db.get(existing_order_id)
                if existing_order:
                    return existing_order.get("response", {})
                else:
                    # Inconsistent behavior: sometimes create new order, sometimes fail
                    logger.warning(f"Idempotency key exists but order not found")
        
        # Generate new order ID
        self.order_counter += 1
        order_id = f"ord_{self.order_counter}"
        
        # ============================================================
        # SECTION 7: Inventory reservation (lines 1101-1250)
        # Inventory update logic inline with order creation
        # ============================================================
        
        # Reserve inventory (no rollback mechanism on failure!)
        for item in validated_items:
            sku = item["sku"]
            quantity = item["quantity"]
            
            # Decrement stock
            self.inventory[sku]["stock"] -= quantity
            logger.info(f"Reserved {quantity} units of {sku}, remaining: {self.inventory[sku]['stock']}")
        
        # ============================================================
        # SECTION 8: Database persistence (lines 1251-1400)
        # Direct database writes inline
        # ============================================================
        
        # Create order record
        order_record = {
            "order_id": order_id,
            "user_id": user_id,
            "items": validated_items,
            "total_amount": total_amount,
            "discount_amount": discount_amount,
            "payable_amount": payable_amount,
            "coupon_code": coupon_code,
            "shipping_address": shipping_address,
            "metadata": metadata,
            "created_at": datetime.now().isoformat(),
            "status": "CREATED"
        }
        
        # Prepare response
        response = {
            "status": "SUCCESS",
            "order_id": order_id,
            "total_amount": total_amount,
            "discount_amount": discount_amount,
            "payable_amount": payable_amount,
            "failure_reason": None,
            "items": validated_items
        }
        
        order_record["response"] = response
        
        # Save to database (no transaction management)
        self.orders_db[order_id] = order_record
        
        # Update idempotency tracking
        if idempotency_key:
            self.processed_keys[idempotency_key] = order_id
        
        logger.info(f"Order {order_id} persisted to database")
        
        # ============================================================
        # SECTION 9: Event publishing (lines 1401-1500)
        # Message queue publishing inline
        # ============================================================
        
        # Publish order created event
        event = {
            "event_type": "ORDER_CREATED",
            "order_id": order_id,
            "user_id": user_id,
            "total_amount": total_amount,
            "payable_amount": payable_amount,
            "timestamp": datetime.now().isoformat()
        }
        
        self.event_queue.append(event)
        logger.info(f"Published ORDER_CREATED event for {order_id}")
        
        # ============================================================
        # SECTION 10: Final response (lines 1501-1550)
        # Return response with inline formatting
        # ============================================================
        
        logger.info(f"Successfully created order {order_id} for user {user_id}")
        
        return response
    
    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve order by ID"""
        return self.orders_db.get(order_id)
    
    def get_events(self) -> List[Dict[str, Any]]:
        """Retrieve all published events"""
        return self.event_queue
    
    def get_inventory(self) -> Dict[str, Any]:
        """Get current inventory state"""
        return self.inventory.copy()


# Global controller instance (anti-pattern)
_controller_instance = None

def get_controller():
    """Get or create singleton controller instance"""
    global _controller_instance
    if _controller_instance is None:
        _controller_instance = OrderController()
    return _controller_instance
