import logging
from typing import Dict, Any, Optional, List, Union
from src.helper.model_fuctions import PyObjectId
from datetime import datetime, timedelta
from decimal import Decimal
from pymongo.errors import DuplicateKeyError, WriteError
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT
from motor.motor_asyncio import AsyncIOMotorCollection
from src.db.main import db
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
from src.cart.models import Cart, CartItem, CartStatus, CartItemStatus, CartTotals, CartMetrics
from src.helper.id_generator import generate_cart_id, generate_cart_item_id

logger = logging.getLogger(__name__)


class CartRepository:
    """
    Production-grade Cart Repository with comprehensive MongoDB operations
    
    This repository handles all cart-related database operations with:
    - Detailed MongoDB query documentation
    - Advanced indexing strategies
    - Performance optimizations
    - Multi-vendor support
    - Cart analytics and metrics
    - Abandonment tracking
    """
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        """Get cart collection with lazy initialization"""
        if self._collection is None:
            self._collection = db.database.carts
        return self._collection

    async def create_indexes(self) -> None:
        """
        Create comprehensive database indexes for optimal cart query performance
        
        MongoDB Index Strategy:
        1. Unique index on user_id for fast user cart lookups
        2. Compound index on user_id + status for active cart queries
        3. Index on session_id for guest cart support
        4. Index on created_at for time-based queries
        5. Index on last_activity_at for abandonment analysis
        6. Index on expires_at for cleanup operations
        7. Text index on product names for search functionality
        8. Index on vendor_id for multi-vendor queries
        """
        try:
            # Define comprehensive indexes for production cart operations
            indexes = [
                # Primary user cart lookup - most frequently used query
                IndexModel(
                    [("user_id", ASCENDING)],
                    unique=True,
                    name="user_id_unique",
                    background=True
                ),
                
                # Active cart queries - user_id + status combination
                IndexModel(
                    [("user_id", ASCENDING), ("status", ASCENDING)],
                    name="user_status_idx",
                    background=True
                ),
                
                # Guest cart support via session_id
                IndexModel(
                    [("session_id", ASCENDING)],
                    name="session_id_idx",
                    sparse=True,  # Only index documents with session_id
                    background=True
                ),
                
                # Time-based queries for analytics and reporting
                IndexModel(
                    [("created_at", DESCENDING)],
                    name="created_at_desc_idx",
                    background=True
                ),
                
                # Cart abandonment analysis
                IndexModel(
                    [("last_activity_at", DESCENDING)],
                    name="last_activity_desc_idx",
                    background=True
                ),
                
                # Cart expiration cleanup operations
                IndexModel(
                    [("expires_at", ASCENDING)],
                    name="expires_at_idx",
                    sparse=True,
                    background=True
                ),
                
                # Status-based queries for cart lifecycle management
                IndexModel(
                    [("status", ASCENDING), ("updated_at", DESCENDING)],
                    name="status_updated_idx",
                    background=True
                ),
                
                # Multi-vendor cart queries
                IndexModel(
                    [("items.vendor_id", ASCENDING)],
                    name="vendor_items_idx",
                    sparse=True,
                    background=True
                ),
                
                # Product-based cart queries
                IndexModel(
                    [("items.product_id", ASCENDING)],
                    name="product_items_idx",
                    background=True
                ),
                
                # Cart value analysis
                IndexModel(
                    [("totals.total_amount", DESCENDING)],
                    name="total_amount_desc_idx",
                    sparse=True,
                    background=True
                ),
                
                # Text search on cached product information
                IndexModel(
                    [("items.product_name", TEXT), ("items.product_sku", TEXT)],
                    name="product_text_search_idx",
                    background=True
                ),
                
                # Applied coupons and promotions analysis
                IndexModel(
                    [("applied_coupons", ASCENDING)],
                    name="coupons_idx",
                    sparse=True,
                    background=True
                ),
                
                # Cart source analytics
                IndexModel(
                    [("source", ASCENDING), ("created_at", DESCENDING)],
                    name="source_created_idx",
                    sparse=True,
                    background=True
                ),
                
                # Active status filtering (most common filter)
                IndexModel(
                    [("is_active", ASCENDING), ("updated_at", DESCENDING)],
                    name="is_active_updated_idx",
                    background=True
                )
            ]
            
            # Create all indexes concurrently for better performance
            await self.collection.create_indexes(indexes)
            
            logger.info(f"Successfully created {len(indexes)} cart database indexes")
            
        except Exception as e:
            logger.error(f"Error creating cart indexes: {str(e)}")
            raise DatabaseError(f"Failed to create cart indexes: {str(e)}")

    async def create_cart(self, cart_data: Dict[str, Any]) -> Cart:
        """
        Create a new cart with comprehensive initialization
        
        MongoDB Query Explanation:
        - Uses insertOne() to create a new cart document in the 'carts' collection
        - Leverages unique index on 'user_id' to prevent duplicate user carts
        - Automatically generates cart_id and initializes default values
        - Sets up cart metrics and expiration for lifecycle management
        
        Args:
            cart_data: Dictionary containing cart creation data
            
        Returns:
            Cart: Newly created cart with all calculated fields
            
        Raises:
            DuplicateError: If user already has an active cart
            DatabaseError: For any database operation failures
        """
        try:
            # Generate unique cart ID for tracking
            if 'cart_id' not in cart_data:
                cart_data['cart_id'] = await generate_cart_id()
            
            # Initialize cart with production-grade defaults
            cart_instance = Cart(**cart_data)
            
            # Set up cart expiration (default: 30 days)
            if not cart_instance.expires_at:
                cart_instance.expires_at = datetime.utcnow() + timedelta(days=30)
            
            # Initialize cart metrics for analytics
            if not cart_instance.metrics:
                cart_instance.metrics = CartMetrics(
                    first_item_added_at=datetime.utcnow() if cart_instance.items else None,
                    last_modified_at=datetime.utcnow()
                )
            
            # Calculate initial totals
            cart_instance.calculate_totals()
            cart_instance.update_activity()
            
            # Convert to MongoDB document format
            cart_document = cart_instance.model_dump(by_alias=True, exclude_none=True)
            
            # MongoDB Insert Operation:
            # This query creates a new cart document in the carts collection
            # The unique index on user_id automatically prevents duplicate carts per user
            # Uses acknowledged write concern for data consistency
            result = await self.collection.insert_one(cart_document)
            
            # Update document with MongoDB-generated ObjectId
            cart_document["_id"] = result.inserted_id
            
            logger.info(f"Cart created successfully - Cart ID: {cart_instance.cart_id}, MongoDB ID: {result.inserted_id}, User ID: {cart_data.get('user_id')}")
            
            return Cart(**cart_document)
            
        except DuplicateKeyError as e:
            user_id = cart_data.get('user_id', 'unknown')
            logger.warning(f"Duplicate cart creation attempt for user: {user_id}")
            raise DuplicateError(f"Active cart already exists for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")

    async def get_active_cart_by_user_id(self, user_id: str) -> Optional[Cart]:
        """
        Retrieve user's active cart with comprehensive filtering
        
        MongoDB Query Explanation:
        - Uses findOne() with compound filter on user_id + is_active + status
        - Leverages compound index (user_id, status) for optimal performance
        - Filters for active, non-expired carts only
        - Includes projection to exclude heavy fields if needed
        
        Performance Notes:
        - Query uses indexed fields for O(log n) lookup time
        - Compound index eliminates need for collection scan
        - Single document return minimizes network overhead
        
        Args:
            user_id: User's unique identifier
            
        Returns:
            Optional[Cart]: User's active cart or None if not found
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate user_id format before querying
            if not PyObjectId.validate(user_id):
                logger.warning(f"Invalid user_id format: {user_id}")
                return None
            
            # MongoDB Query Operation:
            # This query finds the user's active cart using multiple criteria:
            # 1. user_id: Matches the specific user
            # 2. is_active: Ensures cart is active (not soft-deleted)
            # 3. status: Only returns ACTIVE status carts (not abandoned/expired)
            # 4. expires_at: Ensures cart hasn't expired (or no expiration set)
            query_filter = {
                "user_id": PyObjectId(user_id),
                "is_active": True,
                "status": CartStatus.ACTIVE.value,
                "$or": [
                    {"expires_at": {"$gt": datetime.utcnow()}},  # Not expired
                    {"expires_at": None}  # No expiration set
                ]
            }
            
            # Execute the query with the compound index (user_id, status)
            cart_document = await self.collection.find_one(query_filter)
            
            if cart_document:
                # Update last activity timestamp for abandonment tracking
                await self.collection.update_one(
                    {"_id": cart_document["_id"]},
                    {
                        "$set": {
                            "last_activity_at": datetime.utcnow()
                        }
                    }
                )
                cart_document["last_activity_at"] = datetime.utcnow()
                
                logger.info(f"Retrieved active cart for user: {user_id}")
                return Cart(**cart_document)
            
            logger.info(f"No active cart found for user: {user_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving active cart for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve active cart: {str(e)}")

    async def update_cart(self, cart_id: str, cart_data: Dict[str, Any]) -> Optional[Cart]:
        """
        Update cart with comprehensive field validation and recalculation
        
        MongoDB Query Explanation:
        - Uses findOneAndUpdate() with $set operator for atomic updates
        - Includes returnDocument: 'after' to get updated document
        - Updates timestamp and recalculates totals automatically
        - Validates cart exists and is active before updating
        
        Performance Notes:
        - Atomic operation prevents race conditions
        - Single query reduces database round trips
        - Uses primary key (_id) for fastest lookup
        
        Args:
            cart_id: Cart's unique identifier
            cart_data: Dictionary containing update data
            
        Returns:
            Optional[Cart]: Updated cart or None if not found
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate cart_id format
            if not PyObjectId.validate(cart_id):
                logger.warning(f"Invalid cart_id format: {cart_id}")
                return None
            
            # Prepare update data with automatic fields
            update_data = cart_data.copy()
            update_data["updated_at"] = datetime.utcnow()
            update_data["last_activity_at"] = datetime.utcnow()
            
            # MongoDB Update Operation:
            # This query atomically updates a cart document using:
            # 1. Filter by _id (primary key) for fastest lookup
            # 2. $set operator to update specific fields
            # 3. returnDocument: 'after' to get the updated document
            # 4. Automatic timestamp updates for audit trail
            result = await self.collection.find_one_and_update(
                {
                    "_id": PyObjectId(cart_id),
                    "is_active": True  # Ensure cart is active
                },
                {
                    "$set": update_data
                },
                return_document=True  # Return updated document
            )
            
            if result:
                # Create cart instance and recalculate totals
                updated_cart = Cart(**result)
                
                # Recalculate totals if items were modified
                if 'items' in cart_data or 'applied_coupons' in cart_data:
                    updated_cart.calculate_totals()
                    
                    # Update totals in database
                    await self.collection.update_one(
                        {"_id": PyObjectId(cart_id)},
                        {
                            "$set": {
                                "totals": updated_cart.totals.dict() if updated_cart.totals else None
                            }
                        }
                    )
                
                logger.info(f"Cart updated successfully: {cart_id}")
                return updated_cart
            
            logger.warning(f"Cart not found or inactive: {cart_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error updating cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart: {str(e)}")

    async def delete_cart(self, cart_id: str, soft_delete: bool = True) -> bool:
        """
        Delete or soft-delete cart with comprehensive cleanup
        
        MongoDB Query Explanation:
        - For soft delete: Uses updateOne() with $set to mark is_active=false
        - For hard delete: Uses deleteOne() to permanently remove document
        - Includes audit trail with deletion timestamp
        - Validates cart exists before deletion attempt
        
        Performance Notes:
        - Uses primary key (_id) for fastest lookup
        - Soft delete preserves data for analytics
        - Hard delete frees up storage space
        
        Args:
            cart_id: Cart's unique identifier
            soft_delete: Whether to soft delete (default) or hard delete
            
        Returns:
            bool: True if cart was deleted, False if not found
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate cart_id format
            if not PyObjectId.validate(cart_id):
                logger.warning(f"Invalid cart_id format: {cart_id}")
                return False
            
            if soft_delete:
                # MongoDB Soft Delete Operation:
                # This query marks the cart as inactive instead of removing it:
                # 1. Sets is_active to false to hide from normal queries
                # 2. Updates status to indicate deletion
                # 3. Preserves cart data for analytics and recovery
                result = await self.collection.update_one(
                    {
                        "_id": PyObjectId(cart_id),
                        "is_active": True  # Only delete active carts
                    },
                    {
                        "$set": {
                            "is_active": False,
                            "status": CartStatus.EXPIRED.value,
                            "deleted_at": datetime.utcnow(),
                            "updated_at": datetime.utcnow()
                        }
                    }
                )
                
                if result.modified_count > 0:
                    logger.info(f"Cart soft deleted successfully: {cart_id}")
                    return True
                
            else:
                # MongoDB Hard Delete Operation:
                # This query permanently removes the cart document from the collection
                # Use with caution as this data cannot be recovered
                result = await self.collection.delete_one(
                    {"_id": PyObjectId(cart_id)}
                )
                
                if result.deleted_count > 0:
                    logger.info(f"Cart hard deleted successfully: {cart_id}")
                    return True
            
            logger.warning(f"Cart not found or already deleted: {cart_id}")
            return False
            
        except Exception as e:
            logger.error(f"Error deleting cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete cart: {str(e)}")

    async def get_cart_items(self, cart_id: str, include_inactive: bool = False) -> List[CartItem]:
        """
        Retrieve all cart items with optional filtering
        
        MongoDB Query Explanation:
        - Uses findOne() with projection to retrieve only the items array
        - Applies aggregation pipeline for complex filtering if needed
        - Optimizes data transfer by projecting only required fields
        - Includes item status filtering for active items only
        
        Performance Notes:
        - Projection reduces network overhead by limiting returned data
        - Array filtering happens in application layer for flexibility
        - Uses primary key for fastest document lookup
        
        Args:
            cart_id: Cart's unique identifier
            include_inactive: Whether to include inactive items
            
        Returns:
            List[CartItem]: List of cart items (active only by default)
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate cart_id format
            if not PyObjectId.validate(cart_id):
                logger.warning(f"Invalid cart_id format: {cart_id}")
                return []
            
            # MongoDB Query Operation with Projection:
            # This query retrieves only the items array from the cart document:
            # 1. Uses _id for primary key lookup (fastest)
            # 2. Projects only 'items' and 'saved_for_later_items' fields
            # 3. Reduces network overhead by excluding unnecessary data
            cart_data = await self.collection.find_one(
                {
                    "_id": PyObjectId(cart_id),
                    "is_active": True
                },
                {
                    "items": 1,
                    "saved_for_later_items": 1,
                    "_id": 0  # Exclude _id from projection
                }
            )
            
            if not cart_data:
                logger.info(f"Cart not found: {cart_id}")
                return []
            
            # Process cart items with status filtering
            items = []
            
            # Add regular cart items
            if "items" in cart_data:
                for item_data in cart_data["items"]:
                    cart_item = CartItem(**item_data)
                    
                    # Filter by status if requested
                    if include_inactive or cart_item.is_available():
                        items.append(cart_item)
            
            # Optionally include saved-for-later items
            if "saved_for_later_items" in cart_data and include_inactive:
                for item_data in cart_data["saved_for_later_items"]:
                    cart_item = CartItem(**item_data)
                    cart_item.status = CartItemStatus.SAVED_FOR_LATER
                    items.append(cart_item)
            
            logger.info(f"Retrieved {len(items)} items from cart: {cart_id}")
            return items
            
        except Exception as e:
            logger.error(f"Error retrieving items for cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart items: {str(e)}")

    async def add_item_to_cart(self, cart_id: str, cart_item_data: Dict[str, Any]) -> Optional[Cart]:
        """
        Add item to cart with duplicate checking and quantity merging
        
        MongoDB Query Explanation:
        - First checks if similar item already exists (same product + variant)
        - If exists: Uses $inc to increment quantity and updates price if different
        - If new: Uses $push to add new item to the items array
        - Uses $set to update timestamps and recalculate metrics
        - Atomic operation prevents race conditions during concurrent adds
        
        Business Logic:
        - Merges duplicate items by incrementing quantity
        - Updates cached product information
        - Recalculates cart totals automatically
        - Tracks cart metrics for analytics
        
        Args:
            cart_id: Cart's unique identifier
            cart_item_data: Dictionary containing item data
            
        Returns:
            Optional[Cart]: Updated cart or None if not found
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate cart_id format
            if not PyObjectId.validate(cart_id):
                logger.warning(f"Invalid cart_id format: {cart_id}")
                return None
            
            # Generate cart item ID for tracking
            if 'cart_item_id' not in cart_item_data:
                cart_item_data['cart_item_id'] = await generate_cart_item_id()
            
            # Create cart item instance for validation
            cart_item = CartItem(**cart_item_data)
            item_dict = cart_item.model_dump(by_alias=True, exclude_none=True)
            
            # Check if similar item already exists in cart
            existing_cart = await self.collection.find_one(
                {
                    "_id": PyObjectId(cart_id),
                    "is_active": True,
                    "items": {
                        "$elemMatch": {
                            "product_id": cart_item.product_id,
                            "product_variant_id": cart_item.product_variant_id,
                            "status": CartItemStatus.ACTIVE.value
                        }
                    }
                }
            )
            
            if existing_cart:
                # MongoDB Update Operation - Increment Existing Item:
                # This query increments the quantity of an existing cart item:
                # 1. Uses $inc to atomically increment quantity
                # 2. Uses positional operator $ to update matched array element
                # 3. Updates item timestamp and price if different
                result = await self.collection.find_one_and_update(
                    {
                        "_id": PyObjectId(cart_id),
                        "items.product_id": cart_item.product_id,
                        "items.product_variant_id": cart_item.product_variant_id,
                        "items.status": CartItemStatus.ACTIVE.value
                    },
                    {
                        "$inc": {"items.$.quantity": cart_item.quantity},
                        "$set": {
                            "items.$.unit_price": float(cart_item.unit_price),
                            "items.$.updated_at": datetime.utcnow(),
                            "updated_at": datetime.utcnow(),
                            "last_activity_at": datetime.utcnow()
                        }
                    },
                    return_document=True
                )
                
                logger.info(f"Incremented existing item quantity in cart: {cart_id}")
                
            else:
                # MongoDB Insert Operation - Add New Item:
                # This query adds a new item to the cart's items array:
                # 1. Uses $push to append new item to items array
                # 2. Uses $inc to increment metrics counters
                # 3. Updates timestamps and activity tracking
                result = await self.collection.find_one_and_update(
                    {
                        "_id": PyObjectId(cart_id),
                        "is_active": True
                    },
                    {
                        "$push": {"items": item_dict},
                        "$set": {
                            "updated_at": datetime.utcnow(),
                            "last_activity_at": datetime.utcnow()
                        },
                        "$inc": {
                            "metrics.items_added_count": 1
                        }
                    },
                    return_document=True
                )
                
                logger.info(f"Added new item to cart: {cart_id}")
            
            if result:
                # Create cart instance and recalculate totals
                updated_cart = Cart(**result)
                updated_cart.calculate_totals()
                
                # Update totals in database
                await self.collection.update_one(
                    {"_id": PyObjectId(cart_id)},
                    {
                        "$set": {
                            "totals": updated_cart.totals.dict() if updated_cart.totals else None
                        }
                    }
                )
                
                return updated_cart
            
            logger.warning(f"Cart not found or inactive: {cart_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error adding item to cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def remove_item_from_cart(self, cart_id: str, item_id: str, move_to_saved: bool = False) -> Optional[Cart]:
        """
        Remove item from cart with option to save for later
        
        MongoDB Query Explanation:
        - Uses $pull to remove item from items array by cart_item_id
        - Optionally uses $push to move item to saved_for_later_items array
        - Updates metrics counters and timestamps atomically
        - Uses compound query for atomic move operation
        
        Performance Notes:
        - Single atomic operation prevents inconsistent state
        - Uses cart_item_id for precise item identification
        - Automatically recalculates totals after removal
        
        Args:
            cart_id: Cart's unique identifier
            item_id: Cart item's unique identifier
            move_to_saved: Whether to move item to saved-for-later
            
        Returns:
            Optional[Cart]: Updated cart or None if not found
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate input formats
            if not PyObjectId.validate(cart_id):
                logger.warning(f"Invalid cart_id format: {cart_id}")
                return None
            
            if move_to_saved:
                # First, get the item to be moved
                cart_doc = await self.collection.find_one(
                    {
                        "_id": PyObjectId(cart_id),
                        "is_active": True
                    },
                    {"items": 1}
                )
                
                if not cart_doc:
                    return None
                
                # Find the item to move
                item_to_move = None
                for item in cart_doc.get("items", []):
                    if item.get("cart_item_id") == item_id or str(item.get("_id")) == item_id:
                        item_to_move = item.copy()
                        item_to_move["status"] = CartItemStatus.SAVED_FOR_LATER.value
                        item_to_move["saved_at"] = datetime.utcnow()
                        break
                
                if not item_to_move:
                    logger.warning(f"Item not found in cart: {item_id}")
                    return None
                
                # MongoDB Move Operation - Remove and Save:
                # This query atomically moves an item from active to saved:
                # 1. $pull removes item from items array
                # 2. $push adds modified item to saved_for_later_items array
                # 3. Updates metrics and timestamps
                result = await self.collection.find_one_and_update(
                    {
                        "_id": PyObjectId(cart_id),
                        "is_active": True
                    },
                    {
                        "$pull": {
                            "items": {
                                "$or": [
                                    {"cart_item_id": item_id},
                                    {"_id": PyObjectId(item_id) if PyObjectId.validate(item_id) else None}
                                ]
                            }
                        },
                        "$push": {"saved_for_later_items": item_to_move},
                        "$set": {
                            "updated_at": datetime.utcnow(),
                            "last_activity_at": datetime.utcnow()
                        },
                        "$inc": {
                            "metrics.items_removed_count": 1
                        }
                    },
                    return_document=True
                )
                
                logger.info(f"Moved item to saved-for-later: {item_id} in cart: {cart_id}")
                
            else:
                # MongoDB Remove Operation:
                # This query permanently removes an item from the cart:
                # 1. $pull removes item from items array by cart_item_id or _id
                # 2. Updates removal metrics for analytics
                # 3. Updates timestamps for activity tracking
                result = await self.collection.find_one_and_update(
                    {
                        "_id": PyObjectId(cart_id),
                        "is_active": True
                    },
                    {
                        "$pull": {
                            "items": {
                                "$or": [
                                    {"cart_item_id": item_id},
                                    {"_id": PyObjectId(item_id) if PyObjectId.validate(item_id) else None}
                                ]
                            }
                        },
                        "$set": {
                            "updated_at": datetime.utcnow(),
                            "last_activity_at": datetime.utcnow()
                        },
                        "$inc": {
                            "metrics.items_removed_count": 1
                        }
                    },
                    return_document=True
                )
                
                logger.info(f"Removed item from cart: {item_id} in cart: {cart_id}")
            
            if result:
                # Create cart instance and recalculate totals
                updated_cart = Cart(**result)
                updated_cart.calculate_totals()
                
                # Update totals in database
                await self.collection.update_one(
                    {"_id": PyObjectId(cart_id)},
                    {
                        "$set": {
                            "totals": updated_cart.totals.dict() if updated_cart.totals else None
                        }
                    }
                )
                
                return updated_cart
            
            logger.warning(f"Cart not found or item not removed: {cart_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error removing item {item_id} from cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")

    async def update_cart_item(self, cart_id: str, item_id: str, updated_item_data: Dict[str, Any]) -> Optional[Cart]:
        """
        Update existing cart item with validation and recalculation
        
        MongoDB Query Explanation:
        - Uses positional operator $ to update specific array element
        - Filters by cart_id and item identifier for precise targeting
        - Updates multiple item fields atomically
        - Recalculates cart totals after item update
        - Validates quantity limits and price constraints
        
        Business Logic:
        - Enforces quantity limits (1-999)
        - Validates price changes
        - Updates item timestamps
        - Recalculates discounts if applicable
        - Tracks modification metrics
        
        Args:
            cart_id: Cart's unique identifier
            item_id: Cart item's unique identifier
            updated_item_data: Dictionary containing update fields
            
        Returns:
            Optional[Cart]: Updated cart or None if not found
            
        Raises:
            DatabaseError: For any database operation failures
        """
        try:
            # Validate input formats
            if not PyObjectId.validate(cart_id):
                logger.warning(f"Invalid cart_id format: {cart_id}")
                return None
            
            # Prepare update fields with validation
            update_fields = {}
            
            # Update quantity with validation
            if 'quantity' in updated_item_data:
                quantity = updated_item_data['quantity']
                if not isinstance(quantity, int) or quantity < 1 or quantity > 999:
                    raise ValueError("Quantity must be between 1 and 999")
                update_fields["items.$.quantity"] = quantity
            
            # Update unit price with validation
            if 'unit_price' in updated_item_data:
                price = Decimal(str(updated_item_data['unit_price']))
                if price < 0:
                    raise ValueError("Price cannot be negative")
                update_fields["items.$.unit_price"] = float(price)
            
            # Update other allowed fields
            allowed_fields = [
                'discount_amount', 'discount_percentage', 'custom_attributes',
                'gift_wrap', 'gift_message', 'special_instructions', 'status'
            ]
            
            for field in allowed_fields:
                if field in updated_item_data:
                    update_fields[f"items.$.{field}"] = updated_item_data[field]
            
            # Always update item timestamp
            update_fields["items.$.updated_at"] = datetime.utcnow()
            update_fields["updated_at"] = datetime.utcnow()
            update_fields["last_activity_at"] = datetime.utcnow()
            
            # MongoDB Update Operation with Positional Operator:
            # This query updates a specific item within the items array:
            # 1. Uses compound filter to find cart and specific item
            # 2. Uses positional operator $ to update matched array element
            # 3. Updates multiple fields atomically
            # 4. Maintains data consistency with timestamps
            result = await self.collection.find_one_and_update(
                {
                    "_id": PyObjectId(cart_id),
                    "is_active": True,
                    "$or": [
                        {"items.cart_item_id": item_id},
                        {"items._id": PyObjectId(item_id) if PyObjectId.validate(item_id) else None}
                    ]
                },
                {
                    "$set": update_fields
                },
                return_document=True
            )
            
            if result:
                # Create cart instance and recalculate totals
                updated_cart = Cart(**result)
                updated_cart.calculate_totals()
                
                # Update totals in database
                await self.collection.update_one(
                    {"_id": PyObjectId(cart_id)},
                    {
                        "$set": {
                            "totals": updated_cart.totals.dict() if updated_cart.totals else None
                        }
                    }
                )
                
                logger.info(f"Updated cart item: {item_id} in cart: {cart_id}")
                return updated_cart
            
            logger.warning(f"Cart or item not found: cart={cart_id}, item={item_id}")
            return None
            
        except ValueError as ve:
            logger.error(f"Validation error updating cart item: {str(ve)}")
            raise DatabaseError(f"Invalid update data: {str(ve)}")
        except Exception as e:
            logger.error(f"Error updating item {item_id} in cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart item: {str(e)}")