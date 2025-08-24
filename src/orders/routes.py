import logging
from fastapi import HTTPException, APIRouter, Depends, Query, status, Path
from typing import List, Optional
from fastapi.responses import JSONResponse
from src.helper.pagination import PaginationParams, SearchParams
from src.orders.services import OrderService, OrderPaymentService
from src.users.dependencies import get_current_user
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
from src.orders.schemas import (
    OrderCreate, OrderResponse, OrderUpdate, OrderStatusUpdate, OrderPaymentStatusUpdate,
    OrderListResponse, OrderSummaryResponse, OrderStatsResponse, OrderSearchRequest,
    OrderPaymentCreate, OrderPaymentResponse, RefundRequest, OrderCancelRequest,
    BulkOrderStatusUpdate, BulkOrderResponse, OrderAnalyticsResponse
)

logger = logging.getLogger(__name__)
order_router = APIRouter()


def get_order_service() -> OrderService:
    return OrderService()


def get_order_payment_service() -> OrderPaymentService:
    return OrderPaymentService()


# Order CRUD Operations
@order_router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order",
    description="Create a new order for the authenticated user"
)
async def create_order(
    order_request: OrderCreate,
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Create a new order"""
    try:
        user_id = current_user["user_id"]
        return await order_service.create_order(user_id, order_request)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, 
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create order"
        )


@order_router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get order by ID",
    description="Retrieve an order by its ID. Users can only access their own orders."
)
async def get_order(
    order_id: str = Path(..., description="Order ID"),
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Get order by ID"""
    try:
        user_id = current_user["user_id"]
        return await order_service.get_order_by_id(order_id, user_id)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving order {order_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve order"
        )


@order_router.get(
    "/number/{order_number}",
    response_model=OrderResponse,
    summary="Get order by order number",
    description="Retrieve an order by its order number"
)
async def get_order_by_number(
    order_number: str = Path(..., description="Order number"),
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Get order by order number"""
    try:
        order = await order_service.get_order_by_order_number(order_number)
        # Check if user owns this order
        user_id = current_user["user_id"]
        if str(order.user_id) != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this order"
            )
        return order
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving order {order_number}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve order"
        )


@order_router.get(
    "/",
    response_model=object,
    summary="Get user orders",
    description="Get orders for the authenticated user with advanced pagination and search"
)
async def get_user_orders(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    status_filter: Optional[str] = Query(None, description="Filter by order status"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Get user orders with advanced pagination and search"""
    try:
        pagination = PaginationParams(page=page, limit=limit)
        search = SearchParams(q=q, sort_by=sort_by, sort_order=sort_order)
        user_id = current_user["user_id"]
        
        return await order_service.get_user_orders(
            user_id=user_id,
            pagination=pagination,
            search=search,
            status_filter=status_filter,
            date_from=date_from,
            date_to=date_to
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving user orders: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve orders"
        )


@order_router.put(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Update order",
    description="Update order details. Only pending orders can be updated."
)
async def update_order(
    order_id: str = Path(..., description="Order ID"),
    order_update: OrderUpdate = ...,
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Update order"""
    try:
        user_id = current_user["user_id"]
        return await order_service.update_order(order_id, order_update, user_id)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, 
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error updating order {order_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update order"
        )


@order_router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Update order status",
    description="Update the status of an order. Admin or order owner can update status."
)
async def update_order_status(
    order_id: str = Path(..., description="Order ID"),
    status_update: OrderStatusUpdate = ...,
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Update order status"""
    try:
        updated_by = current_user["user_id"]
        return await order_service.update_order_status(order_id, status_update, updated_by)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error updating order status {order_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update order status"
        )


@order_router.patch(
    "/{order_id}/payment-status",
    response_model=OrderResponse,
    summary="Update order payment status",
    description="Update the payment status of an order"
)
async def update_order_payment_status(
    order_id: str = Path(..., description="Order ID"),
    payment_status_update: OrderPaymentStatusUpdate = ...,
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Update order payment status"""
    try:
        # Get order service repository to update payment status
        from src.orders.repository import OrderRepository
        repo = OrderRepository()
        updated_order = await repo.update_payment_status(order_id, payment_status_update.payment_status)
        
        if not updated_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )
        
        return OrderResponse(**updated_order.model_dump())
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating payment status {order_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update payment status"
        )


@order_router.post(
    "/{order_id}/cancel",
    response_model=OrderResponse,
    summary="Cancel order",
    description="Cancel an order. Only pending or confirmed orders can be cancelled."
)
async def cancel_order(
    order_id: str = Path(..., description="Order ID"),
    cancel_request: OrderCancelRequest = ...,
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Cancel order"""
    try:
        cancelled_by = current_user["user_id"]
        return await order_service.cancel_order(order_id, cancel_request, cancelled_by)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Order not found"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error cancelling order {order_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel order"
        )


# Order Search and Analytics
@order_router.get(
    "/search",
    response_model=object,
    summary="Search orders",
    description="Search orders with advanced filters and pagination"
)
async def search_orders(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    user_id: Optional[str] = Query(None, description="Filter by user ID (admin only)"),
    status_filter: Optional[str] = Query(None, description="Filter by order status"),
    payment_status: Optional[str] = Query(None, description="Filter by payment status"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    order_type: Optional[str] = Query(None, description="Filter by order type"),
    min_amount: Optional[float] = Query(None, description="Minimum order amount"),
    max_amount: Optional[float] = Query(None, description="Maximum order amount"),
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Search orders with advanced filters"""
    try:
        pagination = PaginationParams(page=page, limit=limit)
        search = SearchParams(q=q, sort_by=sort_by, sort_order=sort_order)
        
        # Ensure user can only search their own orders (unless admin)
        if not current_user.get("is_admin", False):
            user_id = current_user["user_id"]
        
        return await order_service.search_orders(
            pagination=pagination,
            search=search,
            user_id=user_id,
            status_filter=status_filter,
            payment_status=payment_status,
            date_from=date_from,
            date_to=date_to,
            order_type=order_type,
            min_amount=min_amount,
            max_amount=max_amount
        )
    except Exception as e:
        logger.error(f"Unexpected error searching orders: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search orders"
        )


@order_router.get(
    "/stats",
    response_model=OrderStatsResponse,
    summary="Get order statistics",
    description="Get order statistics with optional date filters"
)
async def get_order_stats(
    user_id: Optional[str] = Query(None, description="Filter by user ID (admin only)"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Get order statistics"""
    try:
        # Ensure user can only see their own stats (unless admin)
        if not current_user.get("is_admin", False):
            user_id = current_user["user_id"]
        
        return await order_service.get_order_stats(
            user_id=user_id,
            date_from=date_from,
            date_to=date_to
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving order stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve order statistics"
        )


# Admin-only routes (you might want to add admin authentication)
@order_router.get(
    "/admin/all",
    response_model=object,
    summary="Get all orders (Admin)",
    description="Get all orders in the system with advanced pagination and search. Admin access required."
)
async def get_all_orders_admin(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    status_filter: Optional[str] = Query(None, description="Filter by order status"),
    payment_status: Optional[str] = Query(None, description="Filter by payment status"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    order_type: Optional[str] = Query(None, description="Filter by order type"),
    min_amount: Optional[float] = Query(None, description="Minimum order amount"),
    max_amount: Optional[float] = Query(None, description="Maximum order amount"),
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Get all orders with advanced filters (Admin only)"""
    try:
        # Check if user is admin
        if not current_user.get("is_admin", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        pagination = PaginationParams(page=page, limit=limit)
        search = SearchParams(q=q, sort_by=sort_by, sort_order=sort_order)
        
        return await order_service.search_orders(
            pagination=pagination,
            search=search,
            user_id=user_id,
            status_filter=status_filter,
            payment_status=payment_status,
            date_from=date_from,
            date_to=date_to,
            order_type=order_type,
            min_amount=min_amount,
            max_amount=max_amount
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error retrieving all orders: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve orders"
        )


@order_router.put(
    "/admin/bulk-status",
    response_model=BulkOrderResponse,
    summary="Bulk update order status (Admin)",
    description="Bulk update status for multiple orders. Admin access required."
)
async def bulk_update_order_status(
    bulk_update: BulkOrderStatusUpdate,
    current_user: dict = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service)
):
    """Bulk update order status (Admin only)"""
    try:
        # Check if user is admin
        if not current_user.get("is_admin", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        updated_by = current_user["user_id"]
        return await order_service.bulk_update_order_status(bulk_update, updated_by)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in bulk status update: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update order statuses"
        )


# Order Payment Routes
@order_router.post(
    "/{order_id}/payments",
    response_model=OrderPaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create order payment",
    description="Create a payment record for an order"
)
async def create_order_payment(
    order_id: str = Path(..., description="Order ID"),
    payment_request: OrderPaymentCreate = ...,
    current_user: dict = Depends(get_current_user),
    payment_service: OrderPaymentService = Depends(get_order_payment_service)
):
    """Create order payment"""
    try:
        # Ensure the order_id in the path matches the one in the request
        payment_request.order_id = order_id
        return await payment_service.create_order_payment(payment_request)
    except DuplicateError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment"
        )


@order_router.get(
    "/{order_id}/payments",
    response_model=List[OrderPaymentResponse],
    summary="Get order payments",
    description="Get all payments for an order"
)
async def get_order_payments(
    order_id: str = Path(..., description="Order ID"),
    current_user: dict = Depends(get_current_user),
    payment_service: OrderPaymentService = Depends(get_order_payment_service)
):
    """Get order payments"""
    try:
        return await payment_service.get_payments_by_order(order_id)
    except Exception as e:
        logger.error(f"Unexpected error retrieving payments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payments"
        )


@order_router.get(
    "/payments/{payment_id}",
    response_model=OrderPaymentResponse,
    summary="Get payment by ID",
    description="Get a specific payment by ID"
)
async def get_payment(
    payment_id: str = Path(..., description="Payment ID"),
    current_user: dict = Depends(get_current_user),
    payment_service: OrderPaymentService = Depends(get_order_payment_service)
):
    """Get payment by ID"""
    try:
        return await payment_service.get_payment_by_id(payment_id)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Payment not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving payment {payment_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payment"
        )


@order_router.patch(
    "/payments/{payment_id}/status",
    response_model=OrderPaymentResponse,
    summary="Update payment status",
    description="Update the status of a payment"
)
async def update_payment_status(
    payment_id: str = Path(..., description="Payment ID"),
    status_value: str = Query(..., description="New payment status"),
    current_user: dict = Depends(get_current_user),
    payment_service: OrderPaymentService = Depends(get_order_payment_service)
):
    """Update payment status"""
    try:
        return await payment_service.update_payment_status(payment_id, status_value)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Payment not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error updating payment status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update payment status"
        )


@order_router.post(
    "/payments/{payment_id}/refund",
    response_model=OrderPaymentResponse,
    summary="Process payment refund",
    description="Process a refund for a payment"
)
async def process_payment_refund(
    payment_id: str = Path(..., description="Payment ID"),
    refund_request: RefundRequest = ...,
    current_user: dict = Depends(get_current_user),
    payment_service: OrderPaymentService = Depends(get_order_payment_service)
):
    """Process payment refund"""
    try:
        return await payment_service.process_refund(payment_id, refund_request)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Payment not found"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error processing refund: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process refund"
        )