# ==============================================================================
# REPOSITORY LAYER IMPROVEMENTS
# ==============================================================================

import logging
from typing import Dict, Any, Optional, List, Union
from src.helper.model_fuctions import PyObjectId
from datetime import datetime
from pymongo.errors import DuplicateKeyError, WriteError
from motor.motor_asyncio import AsyncIOMotorCollection, AsyncIOMotorDatabase
from src.db.main import db
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
from src.cart.models import Cart, CartItem
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class CartRepository:
    def __init__(self, database: Optional[AsyncIOMotorDatabase] = None):
        self._database = database or db.database
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = self._database.carts
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            # Compound indexes for better query performance
            await self.collection.create_index([("user_id", 1), ("is_active", 1)], unique=True)
            await self.collection.create_index("created_at")
            await self.collection.create_index("updated_at")
            await self.collection.create_index([("user_id", 1), ("updated_at", -1)])
            
            # Index for item queries
            await self.collection.create_index("items._id")
            logger.info("Database indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating indexes: {str(e)}")
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    @asynccontextmanager
    async def transaction(self):
        """Context manager for database transactions"""
        async with await self._database.client.start_session() as session:
            async with session.start_transaction():
                try:
                    yield session
                except Exception:
                    await session.abort_transaction()
                    raise
                else:
                    await session.commit_transaction()

    async def create_cart(self, cart_data: Dict[str, Any]) -> Cart:
        """Create a new cart with better error handling"""
        try:
            now = datetime.utcnow()
            cart_document = {
                **cart_data,
                "created_at": now,
                "updated_at": now,
                "is_active": True,
                "items": cart_data.get("items", []),
                "total_amount": 0.0,
                "total_items": 0,
                "version": 1  # For optimistic locking
            }
            
            result = await self.collection.insert_one(cart_document)
            cart_document["_id"] = result.inserted_id
            logger.info(f"Cart created with ID: {result.inserted_id}")
            return Cart(**cart_document)
            
        except DuplicateKeyError:
            logger.warning(f"Duplicate cart for user ID: {cart_data.get('user_id')}")
            raise DuplicateError("Cart with this user already exists")
        except Exception as e:
            logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")

    async def get_cart_by_user_id(
        self, 
        user_id: str, 
        include_inactive: bool = False
    ) -> Optional[Cart]:
        """Get cart by user id with flexible filtering"""
        try:
            filter_query = {"user_id": PyObjectId(user_id)}
            if not include_inactive:
                filter_query["is_active"] = True
                
            cart_data = await self.collection.find_one(filter_query)
            return Cart(**cart_data) if cart_data else None
            
        except Exception as e:
            logger.error(f"Error retrieving cart for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart: {str(e)}")

    async def update_cart_with_version(
        self, 
        cart_id: str, 
        cart_data: Dict[str, Any], 
        current_version: int
    ) -> Optional[Cart]:
        """Update cart with optimistic locking"""
        try:
            if not PyObjectId.validate(cart_id):
                return None
                
            update_data = {
                **cart_data,
                "updated_at": datetime.utcnow(),
                "version": current_version + 1
            }
            
            result = await self.collection.find_one_and_update(
                {
                    "_id": PyObjectId(cart_id),
                    "version": current_version  # Optimistic locking
                },
                {"$set": update_data},
                return_document=True
            )
            
            if not result:
                # Check if cart exists but version mismatch
                existing_cart = await self.collection.find_one({"_id": PyObjectId(cart_id)})
                if existing_cart:
                    raise DatabaseError("Cart was modified by another process. Please retry.")
                return None
                
            return Cart(**result)
            
        except Exception as e:
            logger.error(f"Error updating cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart: {str(e)}")

    async def add_item_to_cart_atomic(
        self, 
        cart_id: str, 
        cart_item_data: Dict[str, Any]
    ) -> Optional[Cart]:
        """Add item to cart with atomic operations and total recalculation"""
        try:
            if not PyObjectId.validate(cart_id):
                return None

            # Generate item ID if not provided
            if "_id" not in cart_item_data:
                cart_item_data["_id"] = PyObjectId()

            # Calculate item total
            item_total = cart_item_data.get("price", 0) * cart_item_data.get("quantity", 1)
            
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id)},
                {
                    "$push": {"items": cart_item_data},
                    "$inc": {
                        "total_amount": item_total,
                        "total_items": cart_item_data.get("quantity", 1)
                    },
                    "$set": {"updated_at": datetime.utcnow()}
                },
                return_document=True
            )
            
            return Cart(**result) if result else None
            
        except Exception as e:
            logger.error(f"Error adding item to cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def update_item_quantity_atomic(
        self,
        cart_id: str,
        item_id: str,
        new_quantity: int,
        item_price: float
    ) -> Optional[Cart]:
        """Update item quantity with atomic total recalculation"""
        try:
            if not PyObjectId.validate(cart_id):
                return None

            # First, get current item to calculate difference
            cart = await self.collection.find_one(
                {"_id": PyObjectId(cart_id)},
                {"items": {"$elemMatch": {"_id": PyObjectId(item_id)}}}
            )
            
            if not cart or not cart.get("items"):
                return None

            current_item = cart["items"][0]
            current_quantity = current_item.get("quantity", 0)
            quantity_diff = new_quantity - current_quantity
            amount_diff = quantity_diff * item_price

            result = await self.collection.find_one_and_update(
                {
                    "_id": PyObjectId(cart_id),
                    "items._id": PyObjectId(item_id)
                },
                {
                    "$set": {
                        "items.$.quantity": new_quantity,
                        "updated_at": datetime.utcnow()
                    },
                    "$inc": {
                        "total_amount": amount_diff,
                        "total_items": quantity_diff
                    }
                },
                return_document=True
            )
            
            return Cart(**result) if result else None
            
        except Exception as e:
            logger.error(f"Error updating item {item_id} in cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update item in cart: {str(e)}")

    async def remove_item_from_cart_atomic(
        self, 
        cart_id: str, 
        item_id: str
    ) -> Optional[Cart]:
        """Remove item from cart with atomic total recalculation"""
        try:
            if not PyObjectId.validate(cart_id):
                return None

            # First get the item to calculate totals
            cart = await self.collection.find_one(
                {"_id": PyObjectId(cart_id)},
                {"items": {"$elemMatch": {"_id": PyObjectId(item_id)}}}
            )
            
            if not cart or not cart.get("items"):
                return None

            item_to_remove = cart["items"][0]
            item_total = item_to_remove.get("price", 0) * item_to_remove.get("quantity", 1)
            
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id)},
                {
                    "$pull": {"items": {"_id": PyObjectId(item_id)}},
                    "$inc": {
                        "total_amount": -item_total,
                        "total_items": -item_to_remove.get("quantity", 1)
                    },
                    "$set": {"updated_at": datetime.utcnow()}
                },
                return_document=True
            )
            
            return Cart(**result) if result else None
            
        except Exception as e:
            logger.error(f"Error removing item {item_id} from cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")

    async def clear_cart(self, cart_id: str) -> Optional[Cart]:
        """Clear all items from cart"""
        try:
            if not PyObjectId.validate(cart_id):
                return None
                
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id)},
                {
                    "$set": {
                        "items": [],
                        "total_amount": 0.0,
                        "total_items": 0,
                        "updated_at": datetime.utcnow()
                    }
                },
                return_document=True
            )
            
            return Cart(**result) if result else None
            
        except Exception as e:
            logger.error(f"Error clearing cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to clear cart: {str(e)}")

    async def get_user_cart_history(
        self, 
        user_id: str, 
        limit: int = 10
    ) -> List[Cart]:
        """Get user's cart history"""
        try:
            cursor = self.collection.find(
                {"user_id": PyObjectId(user_id)},
                sort=[("updated_at", -1)],
                limit=limit
            )
            
            carts = []
            async for cart_data in cursor:
                carts.append(Cart(**cart_data))
            
            return carts
            
        except Exception as e:
            logger.error(f"Error retrieving cart history for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart history: {str(e)}")


# ==============================================================================
# SERVICE LAYER IMPROVEMENTS
# ==============================================================================

from typing import Optional, Dict, Any, List
from src.helper import model_fuctions
from src.cart.repository import CartRepository
from src.cart.schemas import (
    CartCreateSchema,
    CartUpdateSchema,
    CartResponseSchema,
    CartItemCreateSchema,
    CartItemResponseSchema,
    CartItemUpdateSchema,
)
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
import logging
from src.cart.models import Cart, CartItem
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class CartMetrics:
    """Cart metrics for analytics"""
    total_carts: int
    active_carts: int
    average_cart_value: float
    total_items: int


class CartService:
    def __init__(self, repository: Optional[CartRepository] = None):
        self.repository = repository or CartRepository()
        self.logger = logging.getLogger(__name__)

    async def create_cart(self, cart_data: CartCreateSchema) -> CartResponseSchema:
        """Create a new cart with validation"""
        try:
            # Check if user already has an active cart
            existing_cart = await self.repository.get_cart_by_user_id(
                str(cart_data.user_id), include_inactive=False
            )
            
            if existing_cart:
                raise DuplicateError("User already has an active cart")

            cart_dict = cart_data.model_dump()
            cart = await self.repository.create_cart(cart_dict)
            return CartResponseSchema(**cart.model_dump())
            
        except DuplicateError:
            self.logger.warning(f"Duplicate cart creation attempt for user: {cart_data.user_id}")
            raise
        except Exception as e:
            self.logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")

    async def get_or_create_cart(self, user_id: str) -> CartResponseSchema:
        """Get existing cart or create new one for user"""
        try:
            cart = await self.repository.get_cart_by_user_id(user_id)
            
            if not cart:
                # Create new cart for user
                cart_data = CartCreateSchema(user_id=user_id)
                return await self.create_cart(cart_data)
            
            return CartResponseSchema(**cart.model_dump())
            
        except Exception as e:
            self.logger.error(f"Error getting/creating cart for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to get or create cart: {str(e)}")

    async def add_item_to_cart(
        self, 
        cart_id: str, 
        cart_item_data: CartItemCreateSchema
    ) -> CartResponseSchema:
        """Add item to cart with duplicate handling"""
        try:
            # Check if item already exists in cart
            existing_items = await self.repository.get_cart_items(cart_id)
            
            for existing_item in existing_items:
                if existing_item.product_id == cart_item_data.product_id:
                    # Update quantity instead of adding duplicate
                    new_quantity = existing_item.quantity + cart_item_data.quantity
                    return await self.update_item_quantity(
                        cart_id, 
                        str(existing_item._id), 
                        new_quantity
                    )

            # Add new item
            cart_item_dict = cart_item_data.model_dump()
            updated_cart = await self.repository.add_item_to_cart_atomic(
                cart_id, cart_item_dict
            )
            
            if not updated_cart:
                raise NotFoundError(f"Cart with id {cart_id} not found")
                
            return CartResponseSchema(**updated_cart.model_dump())
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error adding item to cart: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def update_item_quantity(
        self,
        cart_id: str,
        item_id: str,
        new_quantity: int
    ) -> CartResponseSchema:
        """Update item quantity with validation"""
        try:
            if new_quantity <= 0:
                # Remove item if quantity is 0 or negative
                return await self.remove_item_from_cart(cart_id, item_id)

            # Get current item price for calculation
            items = await self.repository.get_cart_items(cart_id)
            target_item = next((item for item in items if str(item._id) == item_id), None)
            
            if not target_item:
                raise NotFoundError(f"Item {item_id} not found in cart")

            updated_cart = await self.repository.update_item_quantity_atomic(
                cart_id, item_id, new_quantity, target_item.price
            )
            
            if not updated_cart:
                raise NotFoundError(f"Cart with id {cart_id} not found")
                
            return CartResponseSchema(**updated_cart.model_dump())
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error updating item quantity: {str(e)}")
            raise DatabaseError(f"Failed to update item quantity: {str(e)}")

    async def remove_item_from_cart(
        self, 
        cart_id: str, 
        item_id: str
    ) -> CartResponseSchema:
        """Remove item from cart"""
        try:
            updated_cart = await self.repository.remove_item_from_cart_atomic(
                cart_id, item_id
            )
            
            if not updated_cart:
                raise NotFoundError(f"Cart or item not found")
                
            return CartResponseSchema(**updated_cart.model_dump())
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error removing item from cart: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")

    async def clear_cart(self, cart_id: str) -> CartResponseSchema:
        """Clear all items from cart"""
        try:
            updated_cart = await self.repository.clear_cart(cart_id)
            
            if not updated_cart:
                raise NotFoundError(f"Cart with id {cart_id} not found")
                
            return CartResponseSchema(**updated_cart.model_dump())
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error clearing cart: {str(e)}")
            raise DatabaseError(f"Failed to clear cart: {str(e)}")

    async def get_cart_metrics(self) -> CartMetrics:
        """Get cart analytics metrics"""
        try:
            # This would typically use aggregation pipeline
            # Simplified version here
            total_carts = await self.repository.collection.count_documents({})
            active_carts = await self.repository.collection.count_documents({"is_active": True})
            
            # Get average cart value using aggregation
            pipeline = [
                {"$match": {"is_active": True}},
                {"$group": {
                    "_id": None,
                    "avg_value": {"$avg": "$total_amount"},
                    "total_items": {"$sum": "$total_items"}
                }}
            ]
            
            result = await self.repository.collection.aggregate(pipeline).to_list(1)
            avg_value = result[0]["avg_value"] if result else 0.0
            total_items = result[0]["total_items"] if result else 0
            
            return CartMetrics(
                total_carts=total_carts,
                active_carts=active_carts,
                average_cart_value=avg_value,
                total_items=total_items
            )
            
        except Exception as e:
            self.logger.error(f"Error getting cart metrics: {str(e)}")
            raise DatabaseError(f"Failed to get cart metrics: {str(e)}")


# ==============================================================================
# CONTROLLER LAYER IMPROVEMENTS
# ==============================================================================

from src.cart.services import CartService, CartMetrics
from src.cart.schemas import (
    CartCreateSchema,
    CartUpdateSchema,
    CartResponseSchema,
    CartItemCreateSchema,
    CartItemResponseSchema,
    CartItemUpdateSchema,
)
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
import logging
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException, Depends, status, Query, BackgroundTasks
from fastapi.responses import JSONResponse
from src.cart.models import Cart, CartItem

logger = logging.getLogger(__name__)

# Dependency injection setup
def get_cart_service() -> CartService:
    return CartService()

# Router with tags and prefix
cart_router = APIRouter(
    prefix="/api/v1/carts",
    tags=["carts"],
    responses={
        500: {"description": "Internal server error"},
        404: {"description": "Not found"},
        409: {"description": "Conflict"}
    }
)

# Custom exception handlers
@cart_router.exception_handler(NotFoundError)
async def not_found_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "error_code": "CART_NOT_FOUND"}
    )

@cart_router.exception_handler(DuplicateError)
async def duplicate_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc), "error_code": "CART_DUPLICATE"}
    )

# Enhanced endpoints
@cart_router.post(
    "/",
    response_model=CartResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new cart",
    description="Create a new cart for the user. Returns error if user already has an active cart.",
)
async def create_cart(
    cart_data: CartCreateSchema, 
    cart_service: CartService = Depends(get_cart_service)
) -> CartResponseSchema:
    """Create a new cart with comprehensive error handling"""
    return await cart_service.create_cart(cart_data)

@cart_router.get(
    "/user/{user_id}",
    response_model=CartResponseSchema,
    summary="Get or create user cart",
    description="Get the active cart for a user, or create one if it doesn't exist",
)
async def get_or_create_user_cart(
    user_id: str, 
    cart_service: CartService = Depends(get_cart_service)
) -> CartResponseSchema:
    """Get existing cart or create new one for user"""
    return await cart_service.get_or_create_cart(user_id)

@cart_router.post(
    "/{cart_id}/items",
    response_model=CartResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Add item to cart",
    description="Add an item to the cart. If item already exists, quantity will be incremented.",
)
async def add_item_to_cart(
    cart_id: str,
    cart_item_data: CartItemCreateSchema,
    cart_service: CartService = Depends(get_cart_service)
) -> CartResponseSchema:
    """Add item to cart with smart duplicate handling"""
    return await cart_service.add_item_to_cart(cart_id, cart_item_data)

@cart_router.patch(
    "/{cart_id}/items/{item_id}/quantity",
    response_model=CartResponseSchema,
    summary="Update item quantity",
    description="Update the quantity of a specific item in the cart",
)
async def update_item_quantity(
    cart_id: str,
    item_id: str,
    quantity: int = Query(..., ge=0, description="New quantity (0 to remove item)"),
    cart_service: CartService = Depends(get_cart_service)
) -> CartResponseSchema:
    """Update item quantity with validation"""
    return await cart_service.update_item_quantity(cart_id, item_id, quantity)

@cart_router.delete(
    "/{cart_id}/clear",
    response_model=CartResponseSchema,
    summary="Clear cart",
    description="Remove all items from the cart",
)
async def clear_cart(
    cart_id: str,
    cart_service: CartService = Depends(get_cart_service)
) -> CartResponseSchema:
    """Clear all items from cart"""
    return await cart_service.clear_cart(cart_id)

@cart_router.get(
    "/metrics",
    response_model=Dict[str, Any],
    summary="Get cart metrics",
    description="Get analytics metrics for all carts (admin endpoint)",
)
async def get_cart_metrics(
    cart_service: CartService = Depends(get_cart_service)
) -> Dict[str, Any]:
    """Get cart analytics metrics"""
    metrics = await cart_service.get_cart_metrics()
    return {
        "total_carts": metrics.total_carts,
        "active_carts": metrics.active_carts,
        "average_cart_value": round(metrics.average_cart_value, 2),
        "total_items": metrics.total_items
    }

# Background task example for cleanup
async def cleanup_abandoned_carts(cart_service: CartService):
    """Background task to cleanup old abandoned carts"""
    # Implementation for cleaning up old inactive carts
    pass

@cart_router.post(
    "/cleanup",
    summary="Trigger cart cleanup",
    description="Trigger cleanup of abandoned carts (admin endpoint)",
)
async def trigger_cart_cleanup(
    background_tasks: BackgroundTasks,
    cart_service: CartService = Depends(get_cart_service)
):
    """Trigger background cleanup task"""
    background_tasks.add_task(cleanup_abandoned_carts, cart_service)
    return {"message": "Cleanup task scheduled"}