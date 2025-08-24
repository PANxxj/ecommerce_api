from src.payments.repository import (
    PaymentRepository, PaymentRefundRepository, PaymentWebhookRepository, SavedPaymentMethodRepository
)
from src.payments.models import Payment, PaymentRefund, PaymentWebhook, PaymentStatus, RefundStatus, PaymentProvider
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
    PaymentSearchRequest, PaymentListResponse, PaymentStatsResponse, BulkPaymentStatusUpdate,
    BulkRefundRequest, BulkOperationResponse, PaymentGatewayResponse, PaymentVerificationRequest,
    PaymentVerificationResponse
)
from typing import Dict, Any, Optional, List
import logging
from fastapi.exceptions import HTTPException
from fastapi import status
from datetime import datetime
from decimal import Decimal
from src.helper.id_generator import generate_payment_id, generate_refund_id
from src.helper.pagination import PaginationParams, PaginatedResponse, SearchParams, FilterParams, paginate_collection, build_text_search_query, build_date_range_filter, combine_filters

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(self):
        self.repository = PaymentRepository()
        self.logger = logging.getLogger(__name__)

    async def create_payment(self, payment_request: PaymentCreate) -> PaymentResponse:
        """Create a new payment"""
        try:
            # Validate order exists (you might want to call order service here)
            
            payment_data = payment_request.model_dump()
            payment_data["payment_id"] = await generate_payment_id()
            payment_data["status"] = PaymentStatus.PENDING
            
            payment = await self.repository.create_payment(payment_data)
            
            self.logger.info(f"Payment created with ID: {payment.id}")
            return PaymentResponse(**payment.model_dump())
            
        except DuplicateError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        except Exception as e:
            self.logger.error(f"Error creating payment: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create payment"
            )

    async def create_payment_intent(self, intent_request: PaymentIntentCreate) -> PaymentIntentResponse:
        """Create payment intent with payment provider"""
        try:
            # This is where you would integrate with actual payment providers
            # For now, we'll return a mock response
            
            payment_intent_id = f"pi_{await generate_payment_id()}"
            client_secret = f"{payment_intent_id}_secret_{await generate_payment_id()}"
            
            # In a real implementation, you would:
            # 1. Create intent with Stripe/PayPal/etc
            # 2. Store the intent in database
            # 3. Return the client secret
            
            return PaymentIntentResponse(
                payment_intent_id=payment_intent_id,
                client_secret=client_secret,
                status="requires_payment_method",
                amount=intent_request.amount,
                currency=intent_request.currency,
                payment_method_types=["card"],
                metadata=intent_request.metadata
            )
            
        except Exception as e:
            self.logger.error(f"Error creating payment intent: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create payment intent"
            )

    async def confirm_payment(self, confirm_request: PaymentConfirmRequest) -> PaymentGatewayResponse:
        """Confirm payment with provider"""
        try:
            # This is where you would confirm the payment with the actual provider
            # For now, we'll return a mock response
            
            return PaymentGatewayResponse(
                success=True,
                message="Payment confirmed successfully",
                data={
                    "payment_intent_id": confirm_request.payment_intent_id,
                    "status": "succeeded"
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error confirming payment: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to confirm payment"
            )

    async def get_payment_by_id(self, payment_id: str, user_id: Optional[str] = None) -> PaymentResponse:
        """Get payment by ID with optional user validation"""
        try:
            payment = await self.repository.get_payment_by_id(payment_id)
            if not payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            # If user_id is provided, ensure the payment belongs to the user
            if user_id and str(payment.user_id) != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied to this payment"
                )
            
            return PaymentResponse(**payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving payment {payment_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payment"
            )

    async def get_payments_by_order(self, order_id: str, user_id: Optional[str] = None) -> List[PaymentResponse]:
        """Get all payments for an order"""
        try:
            payments = await self.repository.get_payments_by_order(order_id)
            
            # Filter by user if user_id provided
            if user_id:
                payments = [p for p in payments if str(p.user_id) == user_id]
            
            return [PaymentResponse(**payment.model_dump()) for payment in payments]
            
        except Exception as e:
            self.logger.error(f"Error retrieving payments for order {order_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payments"
            )

    async def get_user_payments(
        self, 
        user_id: str, 
        pagination: PaginationParams,
        search: Optional[SearchParams] = None,
        status_filter: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> PaginatedResponse[PaymentResponse]:
        """Get payments for a user with advanced pagination and search"""
        try:
            # Build base filter
            base_filter = {"user_id": self.repository._to_object_id(user_id), "is_active": True}
            
            # Add status filter
            if status_filter:
                base_filter["status"] = status_filter
            
            # Build search query
            search_fields = ["payment_id", "transaction_id", "external_transaction_id", "notes"]
            search_query = build_text_search_query(
                search.q if search else None,
                search_fields,
                base_filter
            )
            
            # Add date range filter
            date_filter = build_date_range_filter(date_from, date_to)
            
            # Combine all filters
            final_query = combine_filters(search_query, date_filter)
            
            # Sort fields
            sort_field = search.sort_by if search and search.sort_by else "created_at"
            sort_direction = search.get_sort_direction() if search else -1
            sort_fields = [(sort_field, sort_direction)]
            
            # Get paginated results
            payments_data, total_count = await paginate_collection(
                self.repository.collection,
                final_query,
                pagination,
                sort_fields
            )
            
            # Convert to response models
            payment_responses = [PaymentResponse(**payment) for payment in payments_data]
            
            return PaginatedResponse.create(
                items=payment_responses,
                total_count=total_count,
                page=pagination.page,
                per_page=pagination.limit
            )
            
        except Exception as e:
            self.logger.error(f"Error retrieving user payments: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payments"
            )

    async def update_payment(self, payment_id: str, payment_update: PaymentUpdate) -> PaymentResponse:
        """Update payment details"""
        try:
            update_data = payment_update.model_dump(exclude_unset=True)
            updated_payment = await self.repository.update_payment(payment_id, update_data)
            
            if not updated_payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            return PaymentResponse(**updated_payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating payment: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update payment"
            )

    async def update_payment_status(self, payment_id: str, status: PaymentStatus, transaction_id: str = None, processor_response: Dict = None) -> PaymentResponse:
        """Update payment status"""
        try:
            updated_payment = await self.repository.update_payment_status(payment_id, status, transaction_id, processor_response)
            
            if not updated_payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            self.logger.info(f"Payment {payment_id} status updated to {status}")
            return PaymentResponse(**updated_payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating payment status: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update payment status"
            )

    async def mark_payment_failed(self, payment_id: str, failure_reason: str, failure_code: str = None) -> PaymentResponse:
        """Mark payment as failed"""
        try:
            failed_payment = await self.repository.mark_payment_failed(payment_id, failure_reason, failure_code)
            
            if not failed_payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            self.logger.info(f"Payment {payment_id} marked as failed: {failure_reason}")
            return PaymentResponse(**failed_payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error marking payment as failed: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to mark payment as failed"
            )

    async def verify_payment(self, verification_request: PaymentVerificationRequest) -> PaymentVerificationResponse:
        """Verify payment with external provider"""
        try:
            # Get payment from database
            payment = await self.repository.get_payment_by_id(verification_request.payment_id)
            if not payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            # In a real implementation, you would verify with the actual provider
            # For now, we'll return a mock verification
            
            is_verified = True  # Mock verification result
            amount_matches = True
            status_matches = True
            
            return PaymentVerificationResponse(
                payment_id=verification_request.payment_id,
                is_verified=is_verified,
                verification_status="verified",
                amount_matches=amount_matches,
                status_matches=status_matches,
                details={
                    "external_transaction_id": verification_request.external_transaction_id,
                    "verified_at": datetime.utcnow().isoformat(),
                    "provider_response": verification_request.provider_response
                }
            )
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error verifying payment: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to verify payment"
            )

    async def search_payments(
        self, 
        pagination: PaginationParams,
        search: Optional[SearchParams] = None,
        user_id: Optional[str] = None,
        order_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        method_filter: Optional[str] = None,
        provider_filter: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None
    ) -> PaginatedResponse[PaymentResponse]:
        """Advanced payment search with multiple filters"""
        try:
            # Build base filter
            base_filter = {"is_active": True}
            
            # Add filters
            if user_id:
                base_filter["user_id"] = self.repository._to_object_id(user_id)
            if order_id:
                base_filter["order_id"] = self.repository._to_object_id(order_id)
            if status_filter:
                base_filter["status"] = status_filter
            if method_filter:
                base_filter["payment_method"] = method_filter
            if provider_filter:
                base_filter["payment_provider"] = provider_filter
            
            # Amount range filter
            if min_amount is not None or max_amount is not None:
                amount_filter = {}
                if min_amount is not None:
                    amount_filter["$gte"] = min_amount
                if max_amount is not None:
                    amount_filter["$lte"] = max_amount
                base_filter["amount"] = amount_filter
            
            # Build search query
            search_fields = ["payment_id", "transaction_id", "external_transaction_id", "notes", "failure_reason"]
            search_query = build_text_search_query(
                search.q if search else None,
                search_fields,
                base_filter
            )
            
            # Add date range filter
            date_filter = build_date_range_filter(date_from, date_to)
            
            # Combine all filters
            final_query = combine_filters(search_query, date_filter)
            
            # Sort fields
            sort_field = search.sort_by if search and search.sort_by else "created_at"
            sort_direction = search.get_sort_direction() if search else -1
            sort_fields = [(sort_field, sort_direction)]
            
            # Get paginated results
            payments_data, total_count = await paginate_collection(
                self.repository.collection,
                final_query,
                pagination,
                sort_fields
            )
            
            # Convert to response models
            payment_responses = [PaymentResponse(**payment) for payment in payments_data]
            
            return PaginatedResponse.create(
                items=payment_responses,
                total_count=total_count,
                page=pagination.page,
                per_page=pagination.limit
            )
            
        except Exception as e:
            self.logger.error(f"Error searching payments: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to search payments"
            )

    async def get_payment_stats(
        self, 
        user_id: Optional[str] = None, 
        date_from: Optional[str] = None, 
        date_to: Optional[str] = None
    ) -> PaymentStatsResponse:
        """Get payment statistics with filters"""
        try:
            # Build base filter
            base_filter = {"is_active": True}
            if user_id:
                base_filter["user_id"] = self.repository._to_object_id(user_id)
            
            # Add date range filter
            date_filter = build_date_range_filter(date_from, date_to)
            final_query = combine_filters(base_filter, date_filter)
            
            # Aggregation pipeline for statistics
            pipeline = [
                {"$match": final_query},
                {
                    "$group": {
                        "_id": None,
                        "total_payments": {"$sum": 1},
                        "pending_payments": {
                            "$sum": {"$cond": [{"$eq": ["$status", "pending"]}, 1, 0]}
                        },
                        "successful_payments": {
                            "$sum": {"$cond": [{"$eq": ["$status", "completed"]}, 1, 0]}
                        },
                        "failed_payments": {
                            "$sum": {"$cond": [{"$eq": ["$status", "failed"]}, 1, 0]}
                        },
                        "refunded_payments": {
                            "$sum": {"$cond": [{"$eq": ["$status", "refunded"]}, 1, 0]}
                        },
                        "total_amount": {"$sum": "$amount"},
                        "total_refunded": {"$sum": "$refunded_amount"},
                        "average_payment_amount": {"$avg": "$amount"}
                    }
                }
            ]
            
            result = await self.repository.collection.aggregate(pipeline).to_list(1)
            
            if result:
                stats_data = result[0]
                
                # Get payment method breakdown
                method_pipeline = [
                    {"$match": final_query},
                    {
                        "$group": {
                            "_id": "$payment_method",
                            "count": {"$sum": 1},
                            "total_amount": {"$sum": "$amount"}
                        }
                    }
                ]
                
                method_result = await self.repository.collection.aggregate(method_pipeline).to_list(None)
                method_breakdown = {item["_id"]: {"count": item["count"], "total_amount": round(item["total_amount"], 2)} for item in method_result}
                
                # Get provider breakdown
                provider_pipeline = [
                    {"$match": final_query},
                    {
                        "$group": {
                            "_id": "$payment_provider",
                            "count": {"$sum": 1},
                            "total_amount": {"$sum": "$amount"}
                        }
                    }
                ]
                
                provider_result = await self.repository.collection.aggregate(provider_pipeline).to_list(None)
                provider_breakdown = {item["_id"]: {"count": item["count"], "total_amount": round(item["total_amount"], 2)} for item in provider_result}
                
                return PaymentStatsResponse(
                    total_payments=stats_data.get("total_payments", 0),
                    successful_payments=stats_data.get("successful_payments", 0),
                    failed_payments=stats_data.get("failed_payments", 0),
                    pending_payments=stats_data.get("pending_payments", 0),
                    refunded_payments=stats_data.get("refunded_payments", 0),
                    total_amount=round(stats_data.get("total_amount", 0.0), 2),
                    total_refunded=round(stats_data.get("total_refunded", 0.0), 2),
                    average_payment_amount=round(stats_data.get("average_payment_amount", 0.0), 2),
                    payment_method_breakdown=method_breakdown,
                    provider_breakdown=provider_breakdown
                )
            else:
                return PaymentStatsResponse(
                    total_payments=0,
                    successful_payments=0,
                    failed_payments=0,
                    pending_payments=0,
                    refunded_payments=0,
                    total_amount=0.0,
                    total_refunded=0.0,
                    average_payment_amount=0.0,
                    payment_method_breakdown={},
                    provider_breakdown={}
                )
            
        except Exception as e:
            self.logger.error(f"Error retrieving payment stats: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payment statistics"
            )


class PaymentRefundService:
    def __init__(self):
        self.repository = PaymentRefundRepository()
        self.payment_repository = PaymentRepository()
        self.logger = logging.getLogger(__name__)

    async def create_refund(self, refund_request: PaymentRefundCreate) -> PaymentRefundResponse:
        """Create a new refund"""
        try:
            # Get payment to validate refund
            payment = await self.payment_repository.get_payment_by_id(refund_request.payment_id)
            if not payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            if not payment.is_refundable():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Payment is not refundable"
                )
            
            # Validate refund amount
            refund_amount = refund_request.amount if refund_request.amount else payment.amount
            if refund_amount > payment.get_refundable_amount():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Refund amount exceeds refundable amount"
                )
            
            refund_data = refund_request.model_dump()
            refund_data.update({
                "refund_id": await generate_refund_id(),
                "order_id": str(payment.order_id),
                "user_id": str(payment.user_id),
                "amount": refund_amount,
                "currency": payment.currency,
                "payment_provider": payment.payment_provider
            })
            
            refund = await self.repository.create_refund(refund_data)
            
            # Update payment with refund amount
            await self.payment_repository.process_refund(
                refund_request.payment_id, 
                Decimal(str(refund_amount)), 
                refund_request.reason,
                refund.refund_id
            )
            
            self.logger.info(f"Refund created with ID: {refund.id}")
            return PaymentRefundResponse(**refund.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error creating refund: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create refund"
            )

    async def get_refund_by_id(self, refund_id: str) -> PaymentRefundResponse:
        """Get refund by ID"""
        try:
            refund = await self.repository.get_refund_by_id(refund_id)
            if not refund:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Refund not found"
                )
            
            return PaymentRefundResponse(**refund.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving refund {refund_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve refund"
            )

    async def get_refunds_by_payment(self, payment_id: str) -> List[PaymentRefundResponse]:
        """Get refunds for a payment"""
        try:
            refunds = await self.repository.get_refunds_by_payment(payment_id)
            return [PaymentRefundResponse(**refund.model_dump()) for refund in refunds]
            
        except Exception as e:
            self.logger.error(f"Error retrieving refunds for payment {payment_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve refunds"
            )

    async def update_refund_status(self, refund_id: str, status: RefundStatus, external_refund_id: str = None) -> PaymentRefundResponse:
        """Update refund status"""
        try:
            updated_refund = await self.repository.update_refund_status(refund_id, status, external_refund_id)
            
            if not updated_refund:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Refund not found"
                )
            
            self.logger.info(f"Refund {refund_id} status updated to {status}")
            return PaymentRefundResponse(**updated_refund.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating refund status: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update refund status"
            )


class PaymentWebhookService:
    def __init__(self):
        self.repository = PaymentWebhookRepository()
        self.logger = logging.getLogger(__name__)

    async def create_webhook(self, webhook_request: PaymentWebhookCreate) -> PaymentWebhookResponse:
        """Create a new webhook record"""
        try:
            webhook_data = webhook_request.model_dump()
            webhook_data["webhook_id"] = f"wh_{await generate_payment_id()}"
            
            webhook = await self.repository.create_webhook(webhook_data)
            
            self.logger.info(f"Webhook created with ID: {webhook.id}")
            return PaymentWebhookResponse(**webhook.model_dump())
            
        except DuplicateError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        except Exception as e:
            self.logger.error(f"Error creating webhook: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create webhook"
            )

    async def process_webhooks(self) -> List[str]:
        """Process unprocessed webhooks"""
        try:
            unprocessed_webhooks = await self.repository.get_unprocessed_webhooks()
            processed_webhook_ids = []
            
            for webhook in unprocessed_webhooks:
                try:
                    # Process the webhook based on event type
                    await self._process_webhook_event(webhook)
                    
                    # Mark as processed
                    await self.repository.mark_webhook_processed(str(webhook.id))
                    processed_webhook_ids.append(str(webhook.id))
                    
                except Exception as e:
                    self.logger.error(f"Error processing webhook {webhook.id}: {str(e)}")
            
            return processed_webhook_ids
            
        except Exception as e:
            self.logger.error(f"Error processing webhooks: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process webhooks"
            )

    async def _process_webhook_event(self, webhook: PaymentWebhook):
        """Process individual webhook event"""
        try:
            event_type = webhook.event_type
            payload = webhook.payload
            
            # Handle different event types
            if event_type in ["payment_intent.succeeded", "charge.succeeded"]:
                await self._handle_payment_success(payload)
            elif event_type in ["payment_intent.payment_failed", "charge.failed"]:
                await self._handle_payment_failure(payload)
            elif event_type in ["charge.dispute.created"]:
                await self._handle_dispute_created(payload)
            # Add more event handlers as needed
            
            self.logger.info(f"Processed webhook event: {event_type}")
            
        except Exception as e:
            self.logger.error(f"Error processing webhook event {webhook.event_type}: {str(e)}")
            raise

    async def _handle_payment_success(self, payload: Dict[str, Any]):
        """Handle successful payment webhook"""
        # Implementation would depend on your payment provider's webhook structure
        pass

    async def _handle_payment_failure(self, payload: Dict[str, Any]):
        """Handle failed payment webhook"""
        # Implementation would depend on your payment provider's webhook structure
        pass

    async def _handle_dispute_created(self, payload: Dict[str, Any]):
        """Handle payment dispute webhook"""
        # Implementation would depend on your payment provider's webhook structure
        pass


class SavedPaymentMethodService:
    def __init__(self):
        self.repository = SavedPaymentMethodRepository()
        self.logger = logging.getLogger(__name__)

    async def create_payment_method(self, user_id: str, method_request: SavedPaymentMethodCreate) -> SavedPaymentMethodResponse:
        """Create a new saved payment method"""
        try:
            method_data = method_request.model_dump()
            method_data["method_id"] = f"pm_{await generate_payment_id()}"
            method_data["user_id"] = user_id
            
            # If this is set as default, unset other defaults first
            if method_request.is_default:
                await self.repository.set_default_payment_method(user_id, "")  # Unset all defaults
            
            method = await self.repository.create_payment_method(method_data)
            
            self.logger.info(f"Payment method created with ID: {method.id}")
            return SavedPaymentMethodResponse(**method.model_dump())
            
        except DuplicateError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        except Exception as e:
            self.logger.error(f"Error creating payment method: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create payment method"
            )

    async def get_user_payment_methods(self, user_id: str) -> List[SavedPaymentMethodResponse]:
        """Get saved payment methods for a user"""
        try:
            methods = await self.repository.get_payment_methods_by_user(user_id)
            return [SavedPaymentMethodResponse(**method.model_dump()) for method in methods]
            
        except Exception as e:
            self.logger.error(f"Error retrieving payment methods for user {user_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payment methods"
            )

    async def set_default_payment_method(self, user_id: str, method_id: str) -> bool:
        """Set a payment method as default"""
        try:
            success = await self.repository.set_default_payment_method(user_id, method_id)
            
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment method not found"
                )
            
            return success
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error setting default payment method: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to set default payment method"
            )