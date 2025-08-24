import logging
from fastapi import HTTPException, APIRouter, Depends, Query, status, Path, Request
from typing import List, Optional
from fastapi.responses import JSONResponse
from src.helper.pagination import PaginationParams, SearchParams
from src.payments.services import (
    PaymentService, PaymentRefundService, PaymentWebhookService, SavedPaymentMethodService
)
from src.users.dependencies import get_current_user
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
from src.payments.schemas import (
    PaymentCreate, PaymentResponse, PaymentUpdate, PaymentIntentCreate, PaymentIntentResponse,
    PaymentConfirmRequest, PaymentRefundCreate, PaymentRefundResponse, PaymentWebhookCreate,
    PaymentWebhookResponse, SavedPaymentMethodCreate, SavedPaymentMethodResponse,
    PaymentSearchRequest, PaymentListResponse, PaymentStatsResponse, PaymentGatewayResponse,
    PaymentVerificationRequest, PaymentVerificationResponse, PaymentAnalyticsResponse,
    BulkPaymentStatusUpdate, BulkRefundRequest, BulkOperationResponse
)

logger = logging.getLogger(__name__)
payment_router = APIRouter()


def get_payment_service() -> PaymentService:
    return PaymentService()


def get_payment_refund_service() -> PaymentRefundService:
    return PaymentRefundService()


def get_payment_webhook_service() -> PaymentWebhookService:
    return PaymentWebhookService()


def get_saved_payment_method_service() -> SavedPaymentMethodService:
    return SavedPaymentMethodService()


# Payment CRUD Operations
@payment_router.post(
    "/",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new payment",
    description="Create a new payment record"
)
async def create_payment(
    payment_request: PaymentCreate,
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Create a new payment"""
    try:
        # Ensure the payment belongs to the current user
        payment_request.user_id = current_user["user_id"]
        return await payment_service.create_payment(payment_request)
    except DuplicateError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment"
        )


@payment_router.post(
    "/intents",
    response_model=PaymentIntentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create payment intent",
    description="Create a payment intent with the payment provider"
)
async def create_payment_intent(
    intent_request: PaymentIntentCreate,
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Create payment intent"""
    try:
        return await payment_service.create_payment_intent(intent_request)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating payment intent: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment intent"
        )


@payment_router.post(
    "/confirm",
    response_model=PaymentGatewayResponse,
    summary="Confirm payment",
    description="Confirm a payment with the payment provider"
)
async def confirm_payment(
    confirm_request: PaymentConfirmRequest,
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Confirm payment"""
    try:
        return await payment_service.confirm_payment(confirm_request)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error confirming payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to confirm payment"
        )


@payment_router.get(
    "/{payment_id}",
    response_model=PaymentResponse,
    summary="Get payment by ID",
    description="Retrieve a payment by its ID. Users can only access their own payments."
)
async def get_payment(
    payment_id: str = Path(..., description="Payment ID"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Get payment by ID"""
    try:
        user_id = current_user["user_id"] if not current_user.get("is_admin", False) else None
        return await payment_service.get_payment_by_id(payment_id, user_id)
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


@payment_router.get(
    "/",
    response_model=object,
    summary="Get user payments",
    description="Get payments for the authenticated user with advanced pagination and search"
)
async def get_user_payments(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    status_filter: Optional[str] = Query(None, description="Filter by payment status"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Get user payments with advanced pagination and search"""
    try:
        pagination = PaginationParams(page=page, limit=limit)
        search = SearchParams(q=q, sort_by=sort_by, sort_order=sort_order)
        user_id = current_user["user_id"]
        
        return await payment_service.get_user_payments(
            user_id=user_id,
            pagination=pagination,
            search=search,
            status_filter=status_filter,
            date_from=date_from,
            date_to=date_to
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving user payments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payments"
        )


@payment_router.get(
    "/order/{order_id}",
    response_model=List[PaymentResponse],
    summary="Get payments by order",
    description="Get all payments for a specific order"
)
async def get_payments_by_order(
    order_id: str = Path(..., description="Order ID"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Get payments by order ID"""
    try:
        user_id = current_user["user_id"] if not current_user.get("is_admin", False) else None
        return await payment_service.get_payments_by_order(order_id, user_id)
    except Exception as e:
        logger.error(f"Unexpected error retrieving payments for order {order_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payments"
        )


@payment_router.put(
    "/{payment_id}",
    response_model=PaymentResponse,
    summary="Update payment",
    description="Update payment details"
)
async def update_payment(
    payment_id: str = Path(..., description="Payment ID"),
    payment_update: PaymentUpdate = ...,
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Update payment"""
    try:
        return await payment_service.update_payment(payment_id, payment_update)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error updating payment {payment_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update payment"
        )


@payment_router.patch(
    "/{payment_id}/status",
    response_model=PaymentResponse,
    summary="Update payment status",
    description="Update the status of a payment"
)
async def update_payment_status(
    payment_id: str = Path(..., description="Payment ID"),
    status_value: str = Query(..., description="New payment status"),
    transaction_id: Optional[str] = Query(None, description="External transaction ID"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Update payment status"""
    try:
        from src.payments.models import PaymentStatus
        status_enum = PaymentStatus(status_value)
        return await payment_service.update_payment_status(payment_id, status_enum, transaction_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payment status"
        )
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


@payment_router.post(
    "/{payment_id}/fail",
    response_model=PaymentResponse,
    summary="Mark payment as failed",
    description="Mark a payment as failed with reason"
)
async def mark_payment_failed(
    payment_id: str = Path(..., description="Payment ID"),
    failure_reason: str = Query(..., description="Failure reason"),
    failure_code: Optional[str] = Query(None, description="Failure code"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Mark payment as failed"""
    try:
        return await payment_service.mark_payment_failed(payment_id, failure_reason, failure_code)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error marking payment as failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark payment as failed"
        )


@payment_router.post(
    "/{payment_id}/verify",
    response_model=PaymentVerificationResponse,
    summary="Verify payment",
    description="Verify payment with external provider"
)
async def verify_payment(
    payment_id: str = Path(..., description="Payment ID"),
    verification_request: PaymentVerificationRequest = ...,
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Verify payment"""
    try:
        verification_request.payment_id = payment_id
        return await payment_service.verify_payment(verification_request)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error verifying payment: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify payment"
        )


# Payment Search and Analytics
@payment_router.get(
    "/search",
    response_model=object,
    summary="Search payments",
    description="Search payments with advanced filters and pagination"
)
async def search_payments(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    user_id: Optional[str] = Query(None, description="Filter by user ID (admin only)"),
    order_id: Optional[str] = Query(None, description="Filter by order ID"),
    status_filter: Optional[str] = Query(None, description="Filter by payment status"),
    method_filter: Optional[str] = Query(None, description="Filter by payment method"),
    provider_filter: Optional[str] = Query(None, description="Filter by payment provider"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    min_amount: Optional[float] = Query(None, description="Minimum payment amount"),
    max_amount: Optional[float] = Query(None, description="Maximum payment amount"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Search payments with advanced filters"""
    try:
        pagination = PaginationParams(page=page, limit=limit)
        search = SearchParams(q=q, sort_by=sort_by, sort_order=sort_order)
        
        # Ensure user can only search their own payments (unless admin)
        if not current_user.get("is_admin", False):
            user_id = current_user["user_id"]
        
        return await payment_service.search_payments(
            pagination=pagination,
            search=search,
            user_id=user_id,
            order_id=order_id,
            status_filter=status_filter,
            method_filter=method_filter,
            provider_filter=provider_filter,
            date_from=date_from,
            date_to=date_to,
            min_amount=min_amount,
            max_amount=max_amount
        )
    except Exception as e:
        logger.error(f"Unexpected error searching payments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search payments"
        )


@payment_router.get(
    "/stats",
    response_model=PaymentStatsResponse,
    summary="Get payment statistics",
    description="Get payment statistics with optional date filters"
)
async def get_payment_stats(
    user_id: Optional[str] = Query(None, description="Filter by user ID (admin only)"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Get payment statistics"""
    try:
        # Ensure user can only see their own stats (unless admin)
        if not current_user.get("is_admin", False):
            user_id = current_user["user_id"]
        
        return await payment_service.get_payment_stats(
            user_id=user_id,
            date_from=date_from,
            date_to=date_to
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving payment stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payment statistics"
        )


# Payment Refund Routes
@payment_router.post(
    "/{payment_id}/refunds",
    response_model=PaymentRefundResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create payment refund",
    description="Create a refund for a payment"
)
async def create_refund(
    payment_id: str = Path(..., description="Payment ID"),
    refund_request: PaymentRefundCreate = ...,
    current_user: dict = Depends(get_current_user),
    refund_service: PaymentRefundService = Depends(get_payment_refund_service)
):
    """Create payment refund"""
    try:
        refund_request.payment_id = payment_id
        return await refund_service.create_refund(refund_request)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating refund: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create refund"
        )


@payment_router.get(
    "/{payment_id}/refunds",
    response_model=List[PaymentRefundResponse],
    summary="Get payment refunds",
    description="Get all refunds for a payment"
)
async def get_payment_refunds(
    payment_id: str = Path(..., description="Payment ID"),
    current_user: dict = Depends(get_current_user),
    refund_service: PaymentRefundService = Depends(get_payment_refund_service)
):
    """Get payment refunds"""
    try:
        return await refund_service.get_refunds_by_payment(payment_id)
    except Exception as e:
        logger.error(f"Unexpected error retrieving refunds: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve refunds"
        )


@payment_router.get(
    "/refunds/{refund_id}",
    response_model=PaymentRefundResponse,
    summary="Get refund by ID",
    description="Get a specific refund by ID"
)
async def get_refund(
    refund_id: str = Path(..., description="Refund ID"),
    current_user: dict = Depends(get_current_user),
    refund_service: PaymentRefundService = Depends(get_payment_refund_service)
):
    """Get refund by ID"""
    try:
        return await refund_service.get_refund_by_id(refund_id)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Refund not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving refund {refund_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve refund"
        )


@payment_router.patch(
    "/refunds/{refund_id}/status",
    response_model=PaymentRefundResponse,
    summary="Update refund status",
    description="Update the status of a refund"
)
async def update_refund_status(
    refund_id: str = Path(..., description="Refund ID"),
    status_value: str = Query(..., description="New refund status"),
    external_refund_id: Optional[str] = Query(None, description="External refund ID"),
    current_user: dict = Depends(get_current_user),
    refund_service: PaymentRefundService = Depends(get_payment_refund_service)
):
    """Update refund status"""
    try:
        from src.payments.models import RefundStatus
        status_enum = RefundStatus(status_value)
        return await refund_service.update_refund_status(refund_id, status_enum, external_refund_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid refund status"
        )
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Refund not found"
        )
    except Exception as e:
        logger.error(f"Unexpected error updating refund status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update refund status"
        )


# Webhook Routes
@payment_router.post(
    "/webhooks/{provider}",
    response_model=dict,
    summary="Handle payment webhooks",
    description="Handle webhooks from payment providers"
)
async def handle_webhook(
    provider: str = Path(..., description="Payment provider name"),
    request: Request = ...,
    webhook_service: PaymentWebhookService = Depends(get_payment_webhook_service)
):
    """Handle payment webhooks"""
    try:
        # Get webhook payload and headers
        payload = await request.json()
        headers = dict(request.headers)
        
        # Create webhook record
        webhook_data = PaymentWebhookCreate(
            payment_provider=provider,
            event_type=payload.get("type", "unknown"),
            event_id=payload.get("id"),
            payload=payload,
            headers=headers
        )
        
        webhook = await webhook_service.create_webhook(webhook_data)
        
        # Return success response
        return {"received": True, "webhook_id": webhook.webhook_id}
        
    except Exception as e:
        logger.error(f"Unexpected error handling webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process webhook"
        )


@payment_router.post(
    "/webhooks/process",
    response_model=dict,
    summary="Process pending webhooks",
    description="Process all pending webhooks (Admin only)"
)
async def process_webhooks(
    current_user: dict = Depends(get_current_user),
    webhook_service: PaymentWebhookService = Depends(get_payment_webhook_service)
):
    """Process pending webhooks"""
    try:
        # Check if user is admin
        if not current_user.get("is_admin", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        processed_ids = await webhook_service.process_webhooks()
        return {
            "processed": True,
            "webhook_ids": processed_ids,
            "count": len(processed_ids)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing webhooks: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process webhooks"
        )


# Saved Payment Methods Routes
@payment_router.post(
    "/methods",
    response_model=SavedPaymentMethodResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Save payment method",
    description="Save a payment method for future use"
)
async def create_saved_payment_method(
    method_request: SavedPaymentMethodCreate,
    current_user: dict = Depends(get_current_user),
    method_service: SavedPaymentMethodService = Depends(get_saved_payment_method_service)
):
    """Save payment method"""
    try:
        user_id = current_user["user_id"]
        return await method_service.create_payment_method(user_id, method_request)
    except DuplicateError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error saving payment method: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save payment method"
        )


@payment_router.get(
    "/methods",
    response_model=List[SavedPaymentMethodResponse],
    summary="Get saved payment methods",
    description="Get all saved payment methods for the authenticated user"
)
async def get_saved_payment_methods(
    current_user: dict = Depends(get_current_user),
    method_service: SavedPaymentMethodService = Depends(get_saved_payment_method_service)
):
    """Get saved payment methods"""
    try:
        user_id = current_user["user_id"]
        return await method_service.get_user_payment_methods(user_id)
    except Exception as e:
        logger.error(f"Unexpected error retrieving payment methods: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payment methods"
        )


@payment_router.patch(
    "/methods/{method_id}/default",
    response_model=dict,
    summary="Set default payment method",
    description="Set a payment method as the default"
)
async def set_default_payment_method(
    method_id: str = Path(..., description="Payment method ID"),
    current_user: dict = Depends(get_current_user),
    method_service: SavedPaymentMethodService = Depends(get_saved_payment_method_service)
):
    """Set default payment method"""
    try:
        user_id = current_user["user_id"]
        success = await method_service.set_default_payment_method(user_id, method_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment method not found"
            )
        
        return {"success": True, "message": "Default payment method updated"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error setting default payment method: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to set default payment method"
        )


# Admin-only routes
@payment_router.get(
    "/admin/all",
    response_model=object,
    summary="Get all payments (Admin)",
    description="Get all payments in the system with advanced pagination and search. Admin access required."
)
async def get_all_payments_admin(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    sort_by: Optional[str] = Query("created_at", description="Field to sort by"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    order_id: Optional[str] = Query(None, description="Filter by order ID"),
    status_filter: Optional[str] = Query(None, description="Filter by payment status"),
    method_filter: Optional[str] = Query(None, description="Filter by payment method"),
    provider_filter: Optional[str] = Query(None, description="Filter by payment provider"),
    date_from: Optional[str] = Query(None, description="Filter from date (ISO format)"),
    date_to: Optional[str] = Query(None, description="Filter to date (ISO format)"),
    min_amount: Optional[float] = Query(None, description="Minimum payment amount"),
    max_amount: Optional[float] = Query(None, description="Maximum payment amount"),
    current_user: dict = Depends(get_current_user),
    payment_service: PaymentService = Depends(get_payment_service)
):
    """Get all payments with advanced filters (Admin only)"""
    try:
        # Check if user is admin
        if not current_user.get("is_admin", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        pagination = PaginationParams(page=page, limit=limit)
        search = SearchParams(q=q, sort_by=sort_by, sort_order=sort_order)
        
        return await payment_service.search_payments(
            pagination=pagination,
            search=search,
            user_id=user_id,
            order_id=order_id,
            status_filter=status_filter,
            method_filter=method_filter,
            provider_filter=provider_filter,
            date_from=date_from,
            date_to=date_to,
            min_amount=min_amount,
            max_amount=max_amount
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error retrieving all payments: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve payments"
        )