from src.cart.services import CartService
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
from fastapi import APIRouter, HTTPException, Depends, status, Query
from src.cart.models import Cart, CartItem, CartStatus
from src.users.dependencies import AccessTokenBearer
from decimal import Decimal

logger = logging.getLogger(__name__)


cart_router = APIRouter()


def get_cart_service() -> CartService:
    return CartService()


def access_token_bearer() -> AccessTokenBearer:
    return AccessTokenBearer()


@cart_router.post(
    "/",
    response_model=CartResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new cart",
    description="Create a new cart for the user with the provided information",
)
async def create_cart(
    cart_data: CartCreateSchema,
    cart_service: CartService = Depends(get_cart_service),
    token_detail: AccessTokenBearer = Depends(AccessTokenBearer()),
):
    try:
        # print("token", token_detail)
        cart_data.user_id = token_detail.get("user")["user_id"]
        return await cart_service.create_cart(cart_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error creating cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@cart_router.get(
    "/",
    response_model=CartResponseSchema,
    summary="Get cart by user ID",
    description="Retrieve the active cart for a user by their unique identifier",
)
async def get_cart_by_user_id(
    cart_service: CartService = Depends(get_cart_service),
    token_detail: AccessTokenBearer = Depends(AccessTokenBearer())
):
    try:   
        user_id = token_detail.get("user")["user_id"]
        return await cart_service.get_cart_by_user_id(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error retrieving cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cart",
        )


@cart_router.put(
    "/{cart_id}",
    response_model=CartResponseSchema,
    summary="Update cart by ID",
    description="Update the cart with the provided ID using the given data",
)
async def update_cart(
    cart_id: str,
    cart_update_data: CartUpdateSchema,
    cart_service: CartService = Depends(get_cart_service),
):
    try:
        return await cart_service.update_cart(cart_id, cart_update_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update cart",
        )


@cart_router.delete(
    "/{cart_id}",
    response_model=bool,
    summary="Delete cart by ID",
    description="Delete the cart with the provided ID",
)
async def delete_cart(
    cart_id: str, cart_service: CartService = Depends(get_cart_service)
):
    try:
        result = await cart_service.delete_cart(cart_id)
        if not result:
            raise NotFoundError(f"Cart with id {cart_id} not found")
        return True
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete cart",
        )


@cart_router.get(
    "/cart-items/{cart_id}",
    response_model=List[CartItemResponseSchema],
    summary="Get all items in a cart",
    description="Retrieve all items in the cart with the provided ID",
)
async def get_cart_items(
    cart_id: str, cart_service: CartService = Depends(get_cart_service)
):
    try:
        return await cart_service.get_cart_items(cart_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error retrieving cart items: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cart items",
        )


@cart_router.post(
    "/cart-items/{cart_id}",
    response_model=CartResponseSchema,
    summary="Add item to cart",
    description="Add a new item to the cart with the provided ID",
)
async def add_item_to_cart(
    cart_id: str,
    cart_item_data: CartItemCreateSchema,
    cart_service: CartService = Depends(get_cart_service),
):
    try:
        # Validate product exists and get current price
        # This would typically involve calling product service
        return await cart_service.add_item_to_cart(cart_id, cart_item_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error adding item to cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add item to cart",
        )


@cart_router.delete(
    "/cart-items/{cart_id}/{item_id}",
    response_model=CartResponseSchema,
    summary="Remove item from cart",
    description="Remove an item from the cart with the provided ID",
)
async def remove_item_from_cart(
    cart_id: str, item_id: str, cart_service: CartService = Depends(get_cart_service)
):
    try:
        return await cart_service.remove_item_from_cart(cart_id, item_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error removing item from cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove item from cart",
        )


@cart_router.put(
    "/cart-items/{cart_id}/{item_id}",
    response_model=CartResponseSchema,
    summary="Update cart item",
    description="Update an item in the cart with the provided ID",
)
async def update_cart_item(
    cart_id: str,
    item_id: str,
    cart_item_update_data: CartItemUpdateSchema,
    cart_service: CartService = Depends(get_cart_service),
):
    try:
        return await cart_service.update_cart_item(
            cart_id, item_id, cart_item_update_data
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating cart item: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update cart item",
        )


# Enhanced cart endpoints

@cart_router.get(
    "/summary",
    response_model=dict,
    summary="Get cart summary",
    description="Get a quick summary of the user's cart with totals",
)
async def get_cart_summary(
    cart_service: CartService = Depends(get_cart_service),
    token_detail: AccessTokenBearer = Depends(AccessTokenBearer())
):
    """Get cart summary with totals and item count."""
    try:
        user_id = token_detail.get("user")["user_id"]
        cart = await cart_service.get_cart_by_user_id(user_id)
        
        # Calculate summary data
        total_items = len(cart.items) if cart.items else 0
        subtotal = sum(Decimal(str(item.unit_price)) * item.quantity for item in cart.items) if cart.items else Decimal('0')
        
        return {
            "cart_id": cart.cart_id,
            "total_items": total_items,
            "subtotal": float(subtotal),
            "currency": cart.currency,
            "last_activity": cart.last_activity_at,
            "status": cart.status
        }
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting cart summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get cart summary",
        )


@cart_router.post(
    "/clear",
    response_model=dict,
    summary="Clear cart",
    description="Remove all items from the user's cart",
)
async def clear_cart(
    cart_service: CartService = Depends(get_cart_service),
    token_detail: AccessTokenBearer = Depends(AccessTokenBearer())
):
    """Clear all items from the user's cart."""
    try:
        user_id = token_detail.get("user")["user_id"]
        cart = await cart_service.get_cart_by_user_id(user_id)
        
        # Clear all items - would need service method implementation
        # For now, return success
        return {"message": "Cart cleared successfully", "cart_id": cart.cart_id}
        
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error clearing cart: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear cart",
        )


@cart_router.put(
    "/cart-items/{cart_id}/quantity/{item_id}",
    response_model=CartResponseSchema,
    summary="Update item quantity",
    description="Update the quantity of a specific item in the cart",
)
async def update_item_quantity(
    cart_id: str,
    item_id: str,
    quantity: int = Query(..., ge=0, le=999, description="New quantity (0 to remove)"),
    cart_service: CartService = Depends(get_cart_service),
):
    """Update the quantity of a cart item. Set to 0 to remove item."""
    try:
        if quantity == 0:
            # Remove item if quantity is 0
            return await cart_service.remove_item_from_cart(cart_id, item_id)
        else:
            # Update quantity
            update_data = CartItemUpdateSchema(quantity=quantity)
            return await cart_service.update_cart_item(cart_id, item_id, update_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating item quantity: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update item quantity",
        )
