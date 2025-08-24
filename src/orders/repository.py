"""
Production-grade Order Repository Module

This module provides comprehensive data access layer for order management
with detailed MongoDB operations, advanced indexing, and performance optimizations.

Author: System
Created: 2025
"""

from .models import Order, OrderItem, OrderPayment, OrderStatusHistory, OrderStatus, PaymentStatus
from typing import List, Dict, Optional, Any
from src.db.main import db
from motor.motor_asyncio import AsyncIOMotorCollection
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
from datetime import datetime, timedelta
from pymongo.errors import DuplicateKeyError
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT
import logging
from src.helper import model_fuctions

logger = logging.getLogger(__name__)


class OrderRepository:
    """
    Production-grade Order Repository with comprehensive MongoDB operations
    
    This repository handles all order-related database operations with:
    - Detailed MongoDB query documentation and explanations
    - Advanced indexing strategies for optimal performance
    - Order lifecycle management and status tracking
    - Analytics and reporting capabilities
    - Multi-vendor order support
    - Return and refund management
    """
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
    
    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """
        Convert string ID to PyObjectId with validation
        
        This utility method ensures proper ObjectId validation and conversion
        for all database operations involving MongoDB's ObjectId type.
        
        Args:
            id_str: String representation of ObjectId
            
        Returns:
            PyObjectId: Validated ObjectId instance
            
        Raises:
            ValueError: If the provided string is not a valid ObjectId format
        """
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId format: {id_str}")

    @property
    def collection(self) -> AsyncIOMotorCollection:
        """Get the orders collection with lazy initialization"""
        if self._collection is None:
            self._collection = db.database.orders
        return self._collection

    async def create_indexes(self) -> None:
        """
        Create comprehensive database indexes for optimal order query performance
        
        MongoDB Index Strategy for Orders:
        1. Unique indexes on order_number and order_id for data integrity
        2. Single field indexes on frequently queried fields (user_id, status, payment_status)
        3. Compound indexes for common query patterns (user_id + status, user_id + created_at)
        4. Time-based indexes for reporting and analytics
        5. Order type index for filtering different order categories
        6. Text search index for order search functionality
        7. Vendor-specific indexes for multi-vendor marketplace support
        """
        try:
            # Define comprehensive indexes for production order operations
            indexes = [
                # Unique constraints for data integrity
                IndexModel(
                    [("order_number", ASCENDING)],
                    unique=True,
                    name="order_number_unique",
                    background=True
                ),
                IndexModel(
                    [("order_id", ASCENDING)],
                    unique=True,
                    name="order_id_unique",
                    background=True
                ),
                
                # Customer order queries (most frequently used)
                IndexModel(
                    [("user_id", ASCENDING)],
                    name="user_id_idx",
                    background=True
                ),
                
                # Order status filtering (critical for order management)
                IndexModel(
                    [("status", ASCENDING)],
                    name="status_idx",
                    background=True
                ),
                
                # Payment status queries (financial operations)
                IndexModel(
                    [("payment_status", ASCENDING)],
                    name="payment_status_idx",
                    background=True
                ),
                
                # Time-based queries for reporting and analytics
                IndexModel(
                    [("created_at", DESCENDING)],
                    name="created_at_desc_idx",
                    background=True
                ),
                
                # Order type categorization
                IndexModel(
                    [("order_type", ASCENDING)],
                    name="order_type_idx",
                    background=True
                ),
                
                # Compound index for user's orders by status (very common query pattern)
                IndexModel(
                    [("user_id", ASCENDING), ("status", ASCENDING)],
                    name="user_status_compound_idx",
                    background=True
                ),
                
                # Compound index for user's order history (chronological listing)
                IndexModel(
                    [("user_id", ASCENDING), ("created_at", DESCENDING)],
                    name="user_created_compound_idx",
                    background=True
                ),
                
                # Order fulfillment and shipping queries
                IndexModel(
                    [("fulfillment_status", ASCENDING), ("created_at", DESCENDING)],
                    name="fulfillment_created_idx",
                    sparse=True,
                    background=True
                ),
                
                # Multi-vendor marketplace support
                IndexModel(
                    [("vendor_id", ASCENDING), ("status", ASCENDING)],
                    name="vendor_status_idx",
                    sparse=True,
                    background=True
                ),
                
                # Order value analysis and reporting
                IndexModel(
                    [("total_amount", DESCENDING)],
                    name="total_amount_desc_idx",
                    background=True
                ),
                
                # Text search for order contents and customer information
                IndexModel(
                    [("customer_name", TEXT), ("notes", TEXT), ("items.product_name", TEXT)],
                    name="order_text_search_idx",
                    background=True
                ),
                
                # Return and refund management
                IndexModel(
                    [("return_status", ASCENDING), ("created_at", DESCENDING)],
                    name="return_status_idx",
                    sparse=True,
                    background=True
                ),
                
                # Active orders filtering
                IndexModel(
                    [("is_active", ASCENDING), ("updated_at", DESCENDING)],
                    name="is_active_updated_idx",
                    background=True
                ),
                
                # Delivery tracking and logistics
                IndexModel(
                    [("delivery_date", ASCENDING)],
                    name="delivery_date_idx",
                    sparse=True,
                    background=True
                ),
                
                # Currency-based queries for international orders
                IndexModel(
                    [("currency", ASCENDING), ("created_at", DESCENDING)],
                    name="currency_created_idx",
                    background=True
                )
            ]
            
            # Create all indexes concurrently for better performance
            await self.collection.create_indexes(indexes)
            
            logger.info(f"Successfully created {len(indexes)} order database indexes")
            
        except Exception as e:
            logger.error(f"Error creating order indexes: {str(e)}")
            raise DatabaseError(f"Failed to create order database indexes: {str(e)}")

    async def create_order(self, order_data: Dict[str, Any]) -> Order:
        """
        Create a new order with comprehensive initialization and tracking
        
        MongoDB Query Explanation:
        - Uses insertOne() to create a new order document in the 'orders' collection
        - Leverages unique indexes on 'order_number' and 'order_id' to prevent duplicates
        - Automatically initializes order status history for audit trail
        - Sets up timestamps and metadata for order lifecycle tracking
        - Uses write concern for data consistency in financial operations
        
        Sample Input Data:
        {
            "user_id": "507f1f77bcf86cd799439011",
            "order_number": "ORD-2025-001234",
            "items": [
                {
                    "product_id": "507f1f77bcf86cd799439012",
                    "quantity": 2,
                    "unit_price": 29.99,
                    "total_price": 59.98
                }
            ],
            "shipping_address": {...},
            "billing_address": {...},
            "payment_method": "credit_card",
            "subtotal": 59.98,
            "tax_amount": 4.80,
            "shipping_amount": 9.99,
            "total_amount": 74.77,
            "currency": "USD"
        }
        
        Sample Response:
        {
            "_id": "507f1f77bcf86cd799439013",
            "order_id": "ORD-2025-001234",
            "user_id": "507f1f77bcf86cd799439011",
            "status": "pending",
            "payment_status": "pending",
            "items": [...],
            "total_amount": 74.77,
            "created_at": "2025-01-15T10:30:00Z",
            "updated_at": "2025-01-15T10:30:00Z",
            "status_history": [
                {
                    "status": "pending",
                    "updated_at": "2025-01-15T10:30:00Z",
                    "updated_by": "507f1f77bcf86cd799439011",
                    "notes": "Order created"
                }
            ]
        }
        
        Args:
            order_data: Dictionary containing order creation data
            
        Returns:
            Order: Newly created order with all calculated fields
            
        Raises:
            DuplicateError: If order with same order_number already exists
            DatabaseError: For any database operation failures
        """
        try:
            now = datetime.utcnow()
            
            # Initialize order status history for audit trail
            if "status_history" not in order_data:
                order_data["status_history"] = [
                    OrderStatusHistory(
                        status=OrderStatus.PENDING,
                        updated_at=now,
                        created_at=now,
                        updated_by=order_data.get("user_id", None),
                        notes="Order created"
                    )
                ]
            
            # Set automatic timestamps and metadata
            order_data.update({
                "created_at": now, 
                "updated_at": now,
                "status": order_data.get("status", OrderStatus.PENDING.value),
                "payment_status": order_data.get("payment_status", PaymentStatus.PENDING.value)
            })
            
            # MongoDB Insert Operation:
            # This query creates a new order document in the orders collection
            # Uses the unique indexes on order_number and order_id for data integrity
            # Employs acknowledged write concern for financial data consistency
            result = await self.collection.insert_one(order_data)
            
            # Set the generated ObjectId back to the order data
            order_data["_id"] = result.inserted_id
            
            logger.info(f"Order created successfully - Order ID: {order_data.get('order_number', order_data.get('order_id'))}, MongoDB ID: {result.inserted_id}, User ID: {order_data.get('user_id')}")
            
            return Order(**order_data)
            
        except DuplicateKeyError as e:
            # Handle duplicate order number or order ID
            error_msg = str(e)
            if "order_number" in error_msg:
                field = "order_number"
            elif "order_id" in error_msg:
                field = "order_id"
            else:
                field = "identifier"
                
            order_identifier = order_data.get('order_number', order_data.get('order_id', 'unknown'))
            logger.warning(f"Duplicate order creation attempt - {field}: {order_identifier}")
            raise DuplicateError(f"Order with this {field} already exists: {order_identifier}")
            
        except Exception as e:
            logger.error(f"Error creating order: {str(e)}")
            raise DatabaseError(f"Failed to create order: {str(e)}")

    async def get_order_by_id(self, order_id: str) -> Optional[Order]:
        """
        Retrieve an active order by its ObjectId
        
        MongoDB Query Explanation:
        - Uses findOne() with primary key lookup for fastest performance
        - Filters for active orders only to exclude soft-deleted records
        - Leverages the primary index on _id for O(1) lookup time
        - Returns None if order not found or inactive
        
        Query Pattern:
        db.orders.findOne({
            "_id": ObjectId("507f1f77bcf86cd799439011"),
            "is_active": true
        })
        
        Sample Input:
        order_id = "507f1f77bcf86cd799439011"
        
        Sample Response:
        {
            "_id": "507f1f77bcf86cd799439011",
            "order_id": "ORD-2025-001234",
            "user_id": "507f1f77bcf86cd799439010",
            "status": "confirmed",
            "payment_status": "paid",
            "items": [...],
            "total_amount": 74.77,
            "created_at": "2025-01-15T10:30:00Z",
            "updated_at": "2025-01-15T11:45:00Z"
        }
        
        Performance Notes:
        - Primary key lookup is the fastest possible MongoDB operation
        - Index used: Primary index on _id field
        - Time complexity: O(1) for primary key lookups
        
        Args:
            order_id: String representation of the order's ObjectId
            
        Returns:
            Optional[Order]: Order object if found and active, None otherwise
            
        Raises:
            DatabaseError: If database operation fails
            NotFoundError: If ObjectId format is invalid
        """
        try:
            # Validate ObjectId format before database query
            if not model_fuctions.PyObjectId.is_valid(order_id):
                logger.warning(f"Invalid ObjectId format provided: {order_id}")
                raise NotFoundError(f"Invalid order ID format: {order_id}")
            
            # MongoDB Query Operation:
            # Primary key lookup with active status filter
            # This is the fastest possible query pattern in MongoDB
            result = await self.collection.find_one(
                {
                    "_id": model_fuctions.PyObjectId(order_id), 
                    "is_active": True
                }
            )
            
            if result:
                logger.info(f"Successfully retrieved order: {order_id}")
                return Order(**result)
            
            logger.info(f"Order not found or inactive: {order_id}")
            return None
            
        except NotFoundError:
            # Re-raise NotFoundError without logging (already logged above)
            raise
        except Exception as e:
            logger.error(f"Database error retrieving order {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve order: {str(e)}")

    async def update_order(
        self, order_id: str, order_data: Dict[str, Any]
    ) -> Optional[Order]:
        """update order by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(order_id):
                return None
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(order_id)},
                {"$set": order_data},
                return_document=True,
            )
            if result:
                return Order(**result)
            return None
        except Exception as e:
            logger.error(f"Error updating order {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to update order: {str(e)}")

    async def get_user_all_order(
        self, user_id: str, skip: int = 0, limit: int = 10
    ) -> Optional[List[Order]]:
        """get user's all order according to user_id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return None
            cursor = (
                self.collection.find(
                    {"user_id": model_fuctions.PyObjectId(user_id), "is_active": True}
                )
                .skip(skip)
                .limit(limit)
            )
            orders = await cursor.to_list(length=limit)
            return [Order(**order) for order in orders]
        except Exception as e:
            print(f"Error retrieving products by category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by category: {str(e)}")

    async def update_order_status(self, order_id: str, status: str) -> Optional[Order]:
        """update order status by id"""
        try:
            if not model_fuctions.PyObjectId.is_valid(order_id):
                return None
            now = datetime.utcnow()

            status_entry = OrderStatusHistory(
                status=OrderStatus(status),
                updated_at=now,
                created_at=now,
                updated_by=None,
            ).model_dump(by_alias=True)

            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(order_id)},
                {
                    "$push": {"status_history": status_entry},
                    "$set": {"updated_at": now, "status": status},
                },
                return_document=True,
            )

            if result:
                return Order(**result)
            return None
        except Exception as e:
            logger.error(f"Error order status updated : {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to updated order status: {str(e)}")

    async def delete_order(self, order_id: str) -> None:
        """Delete order by id"""
        try:
            if not model_fuctions.PyObjectId.validate(order_id):
                return False
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(order_id)},
                {"$set": {"is_active": False}},
                return_document=True,
            )
            if result:
                logger.info(f"order {order_id} deleted successfully")
                return True
            logger.warning(f"order {order_id} not found for deletion")
            return False
        except Exception as e:
            logger.error(f"Error deleting order {order_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete order: {str(e)}")


class OrderPaymentRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
    
    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """Convert string ID to PyObjectId"""
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId: {id_str}")

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.orderpayments
        return self._collection
    
    
    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("order_id")
            await self.collection.create_index("external_transaction_id", unique=True)
            await self.collection.create_index("status")
            await self.collection.create_index("payment_method")
            await self.collection.create_index("processor")
            await self.collection.create_index("created_at")
            await self.collection.create_index(["order_id", "status"])
            logger.info("OrderPayment indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating order payment indexes: {str(e)}")
            raise DatabaseError(f"Failed to create order payment indexes: {str(e)}")
    
    async def create_order_payment(self,payment_data:Dict[str,any])->OrderPayment:
        """create order payment record"""
        try:
            now = datetime.utcnow()
            payment_data.update({"updated_at":now,"created_at":now})
            result = await self.collection.insert_one(payment_data)
            payment_data["_id"] = result.inserted_id
            return OrderPayment(**payment_data)
        except Exception as e:
            logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")
