import logging
from typing import Optional, Dict, Any, List
from decimal import Decimal
from datetime import datetime, timedelta

from src.helper import model_fuctions
from src.cart.repository import CartRepository
from src.cart.schemas import (
    CartCreateSchema,
    CartUpdateSchema,
    CartResponseSchema,
    CartItemCreateSchema,
    CartItemResponseSchema,
    CartItemUpdateSchema,
    CartSummarySchema,
    CartTotalsSchema,
    CartMetricsSchema,
    CouponApplicationSchema,
    CartMergeRequestSchema,
    CartAnalyticsRequestSchema,
    AbandonedCartRequestSchema
)
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError
)
from src.cart.models import Cart, CartItem, CartStatus, CartItemStatus, CartTotals, CartMetrics

logger = logging.getLogger(__name__)


class CartService:
    """
    Production-grade Cart Service with comprehensive business logic
    
    This service handles all cart-related business operations including:
    - Cart lifecycle management (create, update, delete)
    - Item management (add, remove, update, move to saved)
    - Cart calculations and totals
    - Promotions and coupons
    - Cart analytics and abandonment tracking
    - Multi-vendor cart support
    - Guest cart management and merging
    """
    
    def __init__(self):
        self.repository = CartRepository()
        self.logger = logging.getLogger(__name__)

    async def create_cart(self, cart_data: CartCreateSchema) -> CartResponseSchema:
        """
        Create a new cart with comprehensive initialization
        
        Business Logic:
        - Validates user or session ID presence
        - Initializes cart with default settings
        - Sets up expiration and metrics tracking
        - Calculates initial totals if items provided
        - Handles both user and guest carts
        
        Args:
            cart_data: Cart creation request data
            
        Returns:
            CartResponseSchema: Newly created cart with full details
            
        Raises:
            DuplicateError: If user already has an active cart
            ValidationError: For invalid cart data
            DatabaseError: For database operation failures
        """
        try:
            # Validate that either user_id or session_id is provided
            if not cart_data.user_id and not cart_data.session_id:
                raise ValidationError("Either user_id or session_id must be provided for cart creation")
            
            # Convert schema to dict for repository
            cart_dict = cart_data.model_dump(exclude_none=True)
            
            # Initialize cart metrics if items are provided
            if cart_data.items and len(cart_data.items) > 0:
                cart_dict['metrics'] = {
                    'first_item_added_at': datetime.utcnow(),
                    'last_modified_at': datetime.utcnow(),
                    'items_added_count': len(cart_data.items)
                }
            
            # Create cart in database
            created_cart = await self.repository.create_cart(cart_dict)
            
            # Convert to response schema
            response_data = self._cart_to_response_dict(created_cart)
            
            self.logger.info(f"Cart created successfully - ID: {created_cart.cart_id}, User: {cart_data.user_id}")
            
            return CartResponseSchema(**response_data)
            
        except DuplicateError:
            self.logger.warning(f"Duplicate cart creation attempt for user: {cart_data.user_id}")
            raise DuplicateError("User already has an active cart")
            
        except ValidationError as e:
            self.logger.error(f"Validation error creating cart: {str(e)}")
            raise
            
        except Exception as e:
            self.logger.error(f"Error creating cart: {str(e)}")
            raise DatabaseError(f"Failed to create cart: {str(e)}")

    async def get_cart_by_user_id(self, user_id: str) -> CartResponseSchema:
        """
        Retrieve user's active cart with complete details
        
        Business Logic:
        - Finds user's active, non-expired cart
        - Updates last activity timestamp
        - Calculates current totals
        - Enriches response with computed fields
        
        Args:
            user_id: User's unique identifier
            
        Returns:
            CartResponseSchema: Complete cart details
            
        Raises:
            NotFoundError: If no active cart found
            DatabaseError: For database operation failures
        """
        try:
            cart = await self.repository.get_active_cart_by_user_id(user_id)
            
            if not cart:
                self.logger.info(f"No active cart found for user: {user_id}")
                raise NotFoundError(f"No active cart found for user {user_id}")
            
            # Convert to response with enriched data
            response_data = self._cart_to_response_dict(cart)
            
            self.logger.info(f"Retrieved cart for user: {user_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving cart for user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart: {str(e)}")

    async def get_cart_by_session_id(self, session_id: str) -> Optional[CartResponseSchema]:
        """
        Retrieve guest cart by session ID
        
        Args:
            session_id: Session identifier for guest cart
            
        Returns:
            Optional[CartResponseSchema]: Guest cart or None if not found
        """
        try:
            cart = await self.repository.get_cart_by_session(session_id)
            
            if not cart:
                return None
            
            response_data = self._cart_to_response_dict(cart)
            return CartResponseSchema(**response_data)
            
        except Exception as e:
            self.logger.error(f"Error retrieving cart by session {session_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve guest cart: {str(e)}")

    async def update_cart(self, cart_id: str, cart_update_data: CartUpdateSchema) -> CartResponseSchema:
        """
        Update cart with comprehensive validation
        
        Business Logic:
        - Validates cart exists and is active
        - Updates only provided fields
        - Recalculates totals if needed
        - Updates activity timestamp
        - Handles status transitions
        
        Args:
            cart_id: Cart's unique identifier
            cart_update_data: Cart update request data
            
        Returns:
            CartResponseSchema: Updated cart details
            
        Raises:
            NotFoundError: If cart not found
            ValidationError: For invalid update data
            DatabaseError: For database operation failures
        """
        try:
            # Convert schema to dict, excluding None values
            update_dict = cart_update_data.model_dump(exclude_none=True)
            
            # Update cart in database
            updated_cart = await self.repository.update_cart(cart_id, update_dict)
            
            if not updated_cart:
                raise NotFoundError(f"Cart not found: {cart_id}")
            
            # Convert to response
            response_data = self._cart_to_response_dict(updated_cart)
            
            self.logger.info(f"Cart updated successfully: {cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error updating cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart: {str(e)}")

    async def delete_cart(self, cart_id: str, soft_delete: bool = True) -> bool:
        """
        Delete cart with optional soft delete
        
        Args:
            cart_id: Cart's unique identifier
            soft_delete: Whether to soft delete (preserve data) or hard delete
            
        Returns:
            bool: True if cart was deleted successfully
            
        Raises:
            NotFoundError: If cart not found
            DatabaseError: For database operation failures
        """
        try:
            result = await self.repository.delete_cart(cart_id, soft_delete)
            
            if not result:
                raise NotFoundError(f"Cart not found: {cart_id}")
            
            delete_type = "soft deleted" if soft_delete else "permanently deleted"
            self.logger.info(f"Cart {delete_type} successfully: {cart_id}")
            return True
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error deleting cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete cart: {str(e)}")

    async def get_cart_items(self, cart_id: str, include_inactive: bool = False) -> List[CartItemResponseSchema]:
        """
        Retrieve all cart items with optional filtering
        
        Args:
            cart_id: Cart's unique identifier
            include_inactive: Whether to include inactive/saved items
            
        Returns:
            List[CartItemResponseSchema]: List of cart items
        """
        try:
            items = await self.repository.get_cart_items(cart_id, include_inactive)
            
            # Convert to response schemas with enriched data
            response_items = []
            for item in items:
                item_dict = item.model_dump()
                
                # Calculate computed fields
                item_dict['item_total'] = item.calculate_item_total()
                item_dict['savings'] = item.calculate_savings()
                
                response_items.append(CartItemResponseSchema(**item_dict))
            
            return response_items
            
        except Exception as e:
            self.logger.error(f"Error retrieving items for cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve cart items: {str(e)}")

    async def add_item_to_cart(self, cart_id: str, cart_item_data: CartItemCreateSchema) -> CartResponseSchema:
        """
        Add item to cart with duplicate handling and validation
        
        Business Logic:
        - Validates item data and cart existence
        - Checks for duplicate items (same product + variant)
        - Merges duplicates by incrementing quantity
        - Validates stock availability (if implemented)
        - Recalculates cart totals
        - Updates cart metrics
        
        Args:
            cart_id: Cart's unique identifier
            cart_item_data: Item data to add
            
        Returns:
            CartResponseSchema: Updated cart with new item
            
        Raises:
            NotFoundError: If cart not found
            ValidationError: For invalid item data
            DatabaseError: For database operation failures
        """
        try:
            # Convert schema to dict
            item_dict = cart_item_data.model_dump(exclude_none=True)
            
            # Add item to cart
            updated_cart = await self.repository.add_item_to_cart(cart_id, item_dict)
            
            if not updated_cart:
                raise NotFoundError(f"Cart not found: {cart_id}")
            
            # Convert to response
            response_data = self._cart_to_response_dict(updated_cart)
            
            self.logger.info(f"Item added to cart: {cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error adding item to cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to add item to cart: {str(e)}")

    async def remove_item_from_cart(self, cart_id: str, item_id: str, move_to_saved: bool = False) -> CartResponseSchema:
        """
        Remove item from cart with option to save for later
        
        Args:
            cart_id: Cart's unique identifier
            item_id: Cart item's unique identifier
            move_to_saved: Whether to move item to saved-for-later
            
        Returns:
            CartResponseSchema: Updated cart after item removal
        """
        try:
            updated_cart = await self.repository.remove_item_from_cart(cart_id, item_id, move_to_saved)
            
            if not updated_cart:
                raise NotFoundError(f"Cart or item not found: cart={cart_id}, item={item_id}")
            
            # Convert to response
            response_data = self._cart_to_response_dict(updated_cart)
            
            action = "moved to saved-for-later" if move_to_saved else "removed"
            self.logger.info(f"Item {action} from cart: {cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error removing item {item_id} from cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to remove item from cart: {str(e)}")

    async def update_cart_item(self, cart_id: str, item_id: str, cart_item_update_data: CartItemUpdateSchema) -> CartResponseSchema:
        """
        Update cart item with validation and recalculation
        
        Args:
            cart_id: Cart's unique identifier
            item_id: Cart item's unique identifier
            cart_item_update_data: Item update data
            
        Returns:
            CartResponseSchema: Updated cart after item modification
        """
        try:
            # Convert schema to dict
            update_dict = cart_item_update_data.model_dump(exclude_none=True)
            
            # Update item in cart
            updated_cart = await self.repository.update_cart_item(cart_id, item_id, update_dict)
            
            if not updated_cart:
                raise NotFoundError(f"Cart or item not found: cart={cart_id}, item={item_id}")
            
            # Convert to response
            response_data = self._cart_to_response_dict(updated_cart)
            
            self.logger.info(f"Cart item updated: {item_id} in cart: {cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error updating item {item_id} in cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to update cart item: {str(e)}")

    async def get_cart_summary(self, cart_id: str) -> CartSummarySchema:
        """
        Get lightweight cart summary for quick responses
        
        Args:
            cart_id: Cart's unique identifier
            
        Returns:
            CartSummarySchema: Cart summary data
        """
        try:
            # This would ideally use a specialized repository method for performance
            cart = await self.repository.get_active_cart_by_user_id(cart_id)
            
            if not cart:
                raise NotFoundError(f"Cart not found: {cart_id}")
            
            # Create summary
            summary_data = {
                'cart_id': cart.cart_id,
                'user_id': cart.user_id,
                'status': cart.status,
                'item_count': sum(item.quantity for item in cart.items if item.is_available()),
                'total_amount': cart.totals.total_amount if cart.totals else None,
                'currency': cart.currency,
                'last_activity_at': cart.last_activity_at,
                'expires_at': cart.expires_at
            }
            
            return CartSummarySchema(**summary_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error getting cart summary {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to get cart summary: {str(e)}")

    async def apply_coupon(self, cart_id: str, coupon_request: CouponApplicationSchema) -> CartResponseSchema:
        """
        Apply coupon code to cart with discount calculation
        
        Args:
            cart_id: Cart's unique identifier
            coupon_request: Coupon application request
            
        Returns:
            CartResponseSchema: Updated cart with applied coupon
        """
        try:
            coupon_code = coupon_request.coupon_code
            
            # TODO: Implement coupon validation logic here
            # This would typically involve:
            # 1. Validate coupon exists and is active
            # 2. Check coupon usage limits
            # 3. Validate cart meets coupon requirements
            # 4. Calculate discount amount
            
            # Placeholder discount calculation
            discount_data = {
                'coupon_code': coupon_code,
                'discount_type': 'percentage',
                'discount_value': 10.0,
                'applied_at': datetime.utcnow().isoformat()
            }
            
            # Apply coupon via repository
            updated_cart = await self.repository.apply_coupon_to_cart(cart_id, coupon_code, discount_data)
            
            if not updated_cart:
                raise NotFoundError(f"Cart not found: {cart_id}")
            
            # Convert to response
            response_data = self._cart_to_response_dict(updated_cart)
            
            self.logger.info(f"Coupon {coupon_code} applied to cart: {cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error applying coupon to cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to apply coupon: {str(e)}")

    async def remove_coupon(self, cart_id: str, coupon_code: str) -> CartResponseSchema:
        """
        Remove coupon from cart and recalculate totals
        
        Args:
            cart_id: Cart's unique identifier
            coupon_code: Coupon code to remove
            
        Returns:
            CartResponseSchema: Updated cart without coupon
        """
        try:
            updated_cart = await self.repository.remove_coupon_from_cart(cart_id, coupon_code)
            
            if not updated_cart:
                raise NotFoundError(f"Cart not found: {cart_id}")
            
            # Convert to response
            response_data = self._cart_to_response_dict(updated_cart)
            
            self.logger.info(f"Coupon {coupon_code} removed from cart: {cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error removing coupon from cart {cart_id}: {str(e)}")
            raise DatabaseError(f"Failed to remove coupon: {str(e)}")

    async def merge_carts(self, merge_request: CartMergeRequestSchema) -> CartResponseSchema:
        """
        Merge two carts (e.g., guest cart with user cart after login)
        
        Args:
            merge_request: Cart merge request data
            
        Returns:
            CartResponseSchema: Merged target cart
        """
        try:
            merged_cart = await self.repository.merge_carts(
                merge_request.target_cart_id, 
                merge_request.source_cart_id
            )
            
            if not merged_cart:
                raise NotFoundError("One or both carts not found for merge operation")
            
            # Convert to response
            response_data = self._cart_to_response_dict(merged_cart)
            
            self.logger.info(f"Carts merged successfully: {merge_request.source_cart_id} -> {merge_request.target_cart_id}")
            return CartResponseSchema(**response_data)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error merging carts: {str(e)}")
            raise DatabaseError(f"Failed to merge carts: {str(e)}")

    async def get_abandoned_carts(self, request: AbandonedCartRequestSchema) -> List[CartSummarySchema]:
        """
        Retrieve abandoned carts for marketing campaigns
        
        Args:
            request: Abandoned cart request parameters
            
        Returns:
            List[CartSummarySchema]: List of abandoned cart summaries
        """
        try:
            abandoned_carts = await self.repository.get_abandoned_carts(
                hours_inactive=request.hours_inactive,
                limit=request.limit
            )
            
            # Convert to summary schemas
            summaries = []
            for cart in abandoned_carts:
                if request.min_value is None or (cart.totals and cart.totals.total_amount >= request.min_value):
                    summary_data = {
                        'cart_id': cart.cart_id,
                        'user_id': cart.user_id,
                        'status': cart.status,
                        'item_count': sum(item.quantity for item in cart.items if item.is_available()),
                        'total_amount': cart.totals.total_amount if cart.totals else None,
                        'currency': cart.currency,
                        'last_activity_at': cart.last_activity_at,
                        'expires_at': cart.expires_at
                    }
                    summaries.append(CartSummarySchema(**summary_data))
            
            self.logger.info(f"Retrieved {len(summaries)} abandoned carts")
            return summaries
            
        except Exception as e:
            self.logger.error(f"Error retrieving abandoned carts: {str(e)}")
            raise DatabaseError(f"Failed to retrieve abandoned carts: {str(e)}")

    async def get_cart_analytics(self, request: CartAnalyticsRequestSchema) -> Dict[str, Any]:
        """
        Generate cart analytics for the specified period
        
        Args:
            request: Analytics request parameters
            
        Returns:
            Dict[str, Any]: Comprehensive analytics data
        """
        try:
            analytics = await self.repository.get_cart_analytics(
                start_date=request.start_date,
                end_date=request.end_date
            )
            
            self.logger.info(f"Generated cart analytics for period: {request.start_date} to {request.end_date}")
            return analytics
            
        except Exception as e:
            self.logger.error(f"Error generating cart analytics: {str(e)}")
            raise DatabaseError(f"Failed to generate analytics: {str(e)}")

    async def cleanup_expired_carts(self) -> int:
        """
        Clean up expired carts (usually run as a background task)
        
        Returns:
            int: Number of carts cleaned up
        """
        try:
            cleanup_count = await self.repository.cleanup_expired_carts()
            
            self.logger.info(f"Cleaned up {cleanup_count} expired carts")
            return cleanup_count
            
        except Exception as e:
            self.logger.error(f"Error cleaning up expired carts: {str(e)}")
            raise DatabaseError(f"Failed to cleanup expired carts: {str(e)}")

    def _cart_to_response_dict(self, cart: Cart) -> Dict[str, Any]:
        """
        Convert Cart model to response dictionary with enriched data
        
        Args:
            cart: Cart model instance
            
        Returns:
            Dict[str, Any]: Response-ready dictionary
        """
        response_data = cart.model_dump(by_alias=True)
        
        # Add computed fields for cart items
        if 'items' in response_data:
            for i, item_data in enumerate(response_data['items']):
                if i < len(cart.items):
                    cart_item = cart.items[i]
                    item_data['item_total'] = cart_item.calculate_item_total()
                    item_data['savings'] = cart_item.calculate_savings()
        
        # Add computed fields for saved items
        if 'saved_for_later_items' in response_data:
            for i, item_data in enumerate(response_data['saved_for_later_items']):
                if i < len(cart.saved_for_later_items):
                    cart_item = cart.saved_for_later_items[i]
                    item_data['item_total'] = cart_item.calculate_item_total()
                    item_data['savings'] = cart_item.calculate_savings()
        
        # Ensure totals are included
        if cart.totals:
            response_data['totals'] = cart.totals.model_dump()
        
        # Ensure metrics are included
        if cart.metrics:
            response_data['metrics'] = cart.metrics.model_dump()
        
        return response_data