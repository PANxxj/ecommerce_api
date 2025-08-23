import logging
from typing import Dict, Any, Optional, List
from src.helper.model_fuctions import PyObjectId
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
            # cart_data.update({"created_at": now, "updated_at": now})
            cart_data = Cart(**cart_data)
            cart_data.recalculate_totals()
            cart_data = cart_data.model_dump()
            result = await self.collection.insert_one(cart_data)
            cart_data["_id"] = result.inserted_id
            logger.info(f"Cart created with ID: {result.inserted_id}")
            return Cart(**cart_data)
        except DuplicateKeyError:
            logger.warning(
                f"Attempt to create duplicate cart with user ID: {cart_data.get('user_id')}"
            )
            raise DuplicateError("Cart with this user already exists")
        except Exception as e:
            logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")

    async def get_active_cart_by_user_id(self, user_id: str) -> Optional[Cart]:
        """Get active cart by user id"""
        try:
            if not PyObjectId.validate(user_id):
                return None
            cart_data = await self.collection.find_one(
                {"user_id": PyObjectId(user_id), "is_active": True}
            )
            if cart_data:
                return Cart(**cart_data)
            return None
        except Exception as e:
            logger.error(f"Error retrieving cart for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart: {str(e)}")

    async def update_cart(
        self, cart_id: str, cart_data: Dict[str, Any]
    ) -> Optional[Cart]:
        """Update cart by id"""
        try:
            if not PyObjectId.validate(cart_id):
                return None
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id)}, {"$set": cart_data}, return_document=True
            )
            if result:
                return Cart(**result)
            return None
        except Exception as e:
            logger.error(f"Error updating cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart: {str(e)}")

    async def delete_cart(self, cart_id: str) -> bool:
        """Delete cart by id"""
        try:
            if not PyObjectId.validate(cart_id):
                return False
            result = await self.collection.delete_one({"_id": PyObjectId(cart_id)})
            if result.deleted_count > 0:
                logger.info(f"Cart {cart_id} deleted successfully")
                return True
            logger.warning(f"Cart {cart_id} not found for deletion")
            return False
        except Exception as e:
            logger.error(f"Error deleting cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete cart: {str(e)}")

    async def get_cart_items(self, cart_id: str) -> List[CartItem]:
        """Get all items in a cart by cart id"""
        try:
            if not PyObjectId.validate(cart_id):
                return []
            cart_data = await self.collection.find_one({"_id": PyObjectId(cart_id)})
            if not cart_data or "items" not in cart_data:
                return []
            return [CartItem(**item) for item in cart_data["items"]]
        except Exception as e:
            logger.error(f"Error retrieving items for cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart items: {str(e)}")

    async def add_item_to_cart(
        self, cart_id: str, cart_item_data: Dict[str, Any]
    ) -> Optional[Cart]:
        """Add item to a cart"""
        try:
            if not PyObjectId.validate(cart_id):
                return None
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id)},
                {
                    "$push": {"items": cart_item_data},
                    "$set": {"updated_at": datetime.utcnow()},
                },
                return_document=True,
            )
            if result:
                cart = Cart(**result)
                cart.recalculate_totals()  # Recalculate totals
                return cart
            return None
        except Exception as e:
            logger.error(f"Error adding item to cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def remove_item_from_cart(self, cart_id: str, item_id: str) -> Optional[Cart]:
        """Remove item from a cart"""
        try:
            if not PyObjectId.validate(cart_id):
                return None
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id)},
                {"$pull": {"items": {"_id": PyObjectId(item_id)}}},
                return_document=True,
            )
            if result:
                cart = Cart(**result)
                cart.recalculate_totals()  # Recalculate totals
                return cart
            return None
        except Exception as e:
            logger.error(f"Error removing item {item_id} from cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")

    async def update_cart_item(
        self, cart_id: str, item_id: str, updated_item_data: Dict[str, Any]
    ) -> Optional[CartItem]:
        """Update an existing cart item (e.g., price or quantity) and recalculate totals."""
        try:
            if not PyObjectId.validate(cart_id):
                return None
            result = await self.collection.find_one_and_update(
                {"_id": PyObjectId(cart_id), "items._id": PyObjectId(item_id)},
                {
                    "$set": {
                        "items.$.quantity": updated_item_data.get("quantity"),
                        "items.$.price": updated_item_data.get("price"),
                        "updated_at": datetime.utcnow(),
                    }
                },
                return_document=True,
            )
            if result:
                cart = Cart(**result)
                cart.recalculate_totals()
                return cart
            return None
        except Exception as e:
            logger.error(f"Error updating item {item_id} in cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update item in cart: {str(e)}")
