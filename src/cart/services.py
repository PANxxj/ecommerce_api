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
)
import logging
from src.cart.models import Cart, CartItem


class CartService:
    def __init__(self):
        self.respository = CartRepository()
        self.logger = logging.getLogger(__name__)

    async def create_cart(self, cart_data: CartCreateSchema) -> CartResponseSchema:
        """Create a new cart"""
        try:
            cart = cart_data.model_dump()
            cart = await self.respository.create_cart(cart)
            return CartResponseSchema(**cart.model_dump())
        except DuplicateError as e:
            self.logger.warning(f"Duplicate cart creation attempt: {str(e)}")
            raise DuplicateError("Cart with this user already exists")

    async def get_cart_by_user_id(self, user_id: str) -> CartResponseSchema:
        """Get cart by user id"""
        try:
            cart = await self.respository.get_active_cart_by_user_id(user_id)
            if not cart:
                raise NotFoundError(f"Cart for user {user_id} not found")
            return CartResponseSchema(**cart.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Cart not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving cart: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart: {str(e)}")

    async def update_cart(
        self, cart_id: str, cart_update_data: CartUpdateSchema
    ) -> Optional[CartResponseSchema]:
        """update cart by id"""
        try:
            cart = cart_update_data.model_dump(exclude_unset=True)
            updated_cart = await self.respository.update_cart(cart_id, cart)
            if not updated_cart:
                raise NotFoundError(f"Cart with id {cart_id} not found")
            return CartResponseSchema(**updated_cart.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Cart not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating cart: {str(e)}")
            raise DatabaseError(f"Failed to update cart: {str(e)}")

    async def delete_cart(self, cart_id: str) -> bool:
        """Delete cart by id"""
        try:
            result = await self.respository.delete_cart(cart_id)
            if not result:
                raise NotFoundError(f"Cart with id {cart_id} not found")
            return True
        except NotFoundError as e:
            self.logger.error(f"Cart not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error deleting cart: {str(e)}")
            raise DatabaseError(f"Failed to delete cart: {str(e)}")

    async def get_cart_items(self, cart_id: str) -> List[CartItemResponseSchema]:
        """Get all items in a cart by cart id"""
        try:
            items = await self.respository.get_cart_items(cart_id)
            return [CartItemResponseSchema(**item.model_dump()) for item in items]
        except Exception as e:
            self.logger.error(f"Error retrieving cart items: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart items: {str(e)}")

    async def add_item_to_cart(
        self, cart_id: str, cart_item_data: CartItemCreateSchema
    ) -> Optional[CartResponseSchema]:
        """Add item to a cart"""
        try:
            cart_item = cart_item_data.model_dump()
            updated_cart = await self.respository.add_item_to_cart(cart_id, cart_item)
            if not updated_cart:
                raise NotFoundError(f"Cart with id {cart_id} not found")
            return CartResponseSchema(**updated_cart.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Cart not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error adding item to cart: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def remove_item_from_cart(
        self, cart_id: str, item_id: str
    ) -> Optional[CartResponseSchema]:
        """Remove item from a cart"""
        try:
            updated_cart = await self.respository.remove_item_from_cart(
                cart_id, item_id
            )
            if not updated_cart:
                raise NotFoundError(f"Cart with id {cart_id} not found")
            return CartResponseSchema(**updated_cart.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Cart not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error removing item from cart: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")

    async def update_cart_item(
        self, cart_item: str, item_id: str, cart_item_update_data: CartItemUpdateSchema
    ) -> Optional[CartItemResponseSchema]:
        """Update cart item by id"""
        try:
            cart_item_data = cart_item_update_data.model_dump(exclude_unset=True)
            updated_cart = await self.respository.update_cart_item(
                cart_item, item_id, cart_item_data
            )
            if not updated_cart:
                raise NotFoundError(
                    f"Cart item with id {item_id} not found in cart {cart_item}"
                )
            return CartItemResponseSchema(**updated_cart.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Cart item not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating cart item: {str(e)}")
            raise DatabaseError(f"Failed to update cart item: {str(e)}")
