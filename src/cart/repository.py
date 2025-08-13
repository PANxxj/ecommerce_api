import logging
from typing import List, Optional, Dict, Any
from bson import ObjectId
from datetime import datetime
from pymongo.errors import DuplicateKeyError
from motor.motor_asyncio import AsyncIOMotorCollection
from src.db.main import db
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
from src.cart.models import Cart, CartItem  

logger = logging.getLogger(__name__)

class CartRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.carts
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("user_id", unique=True)
            await self.collection.create_index("created_at")
            logger.info("Database indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating indexes: {str(e)}")
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    async def create_cart(self, cart_data: Dict[str, Any]) -> Cart:
        """Create a new cart"""
        try:
            now = datetime.utcnow()
            cart_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(cart_data)
            cart_data["_id"] = result.inserted_id
            logger.info(f"Cart created with ID: {result.inserted_id}")
            return Cart(**cart_data)
        except DuplicateKeyError:
            logger.warning(f"Attempt to create duplicate cart with user ID: {cart_data.get('user_id')}")
            raise DuplicateError("Cart with this user already exists")
        except Exception as e:
            logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")

    async def get_by_id(self, cart_id: str) -> Optional[Cart]:
        """Get cart by id"""
        try:
            if not ObjectId.is_valid(cart_id):
                return None
            cart_data = await self.collection.find_one({"_id": ObjectId(cart_id)})
            return Cart(**cart_data) if cart_data else None
        except Exception as e:
            logger.error(f"Error retrieving cart by ID {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart: {str(e)}")

    async def get_by_user_id(self, user_id: str) -> Optional[Cart]:
        """Get cart by user ID"""
        try:
            cart_data = await self.collection.find_one({"user_id": ObjectId(user_id)})
            return Cart(**cart_data) if cart_data else None
        except Exception as e:
            logger.error(f"Error retrieving cart by user ID {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart: {str(e)}")

    async def update_cart(self, cart_id: str, cart_data: Dict[str, Any]) -> Optional[Cart]:
        """Update cart by id"""
        try:
            if not ObjectId.is_valid(cart_id):
                return None
            cart_data["updated_at"] = datetime.utcnow()
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(cart_id)}, {"$set": cart_data}, return_document=True
            )
            if not result:
                return None
            logger.info(f"Cart {cart_id} updated successfully")
            return Cart(**result)
        except Exception as e:
            logger.error(f"Error updating cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart: {str(e)}")

    async def delete_cart(self, cart_id: str) -> bool:
        """Delete cart by id"""
        try:
            if not ObjectId.is_valid(cart_id):
                return False
            result = await self.collection.delete_one({"_id": ObjectId(cart_id)})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete cart: {str(e)}")

    async def add_item_to_cart(self, cart_id: str, cart_item_data: Dict[str, Any]) -> Optional[Cart]:
        """Add item to a cart"""
        try:
            if not ObjectId.is_valid(cart_id):
                return None

            cart_item_data["_id"] = ObjectId()  # Ensure the item has an ID

            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(cart_id)},
                {"$push": {"items": cart_item_data}, "$set": {"updated_at": datetime.utcnow()}},
                return_document=True
            )
            return Cart(**result) if result else None
        except Exception as e:
            logger.error(f"Error adding item to cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def remove_item_from_cart(self, cart_id: str, item_id: str) -> Optional[Cart]:
        """Remove item from cart"""
        try:
            if not ObjectId.is_valid(cart_id) or not ObjectId.is_valid(item_id):
                return None

            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(cart_id)},
                {"$pull": {"items": {"_id": ObjectId(item_id)}}},
                return_document=True
            )
            return Cart(**result) if result else None
        except Exception as e:
            logger.error(f"Error removing item from cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")
