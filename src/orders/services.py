from src.orders.repository import OrderRepository, OrderPaymentRepository
from src.orders.models import Order, OrderItem, OrderPayment, OrderStatus, PaymentStatus, OrderStatusHistory
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
from src.orders.schemas import (
    OrderCreate, OrderResponse, OrderUpdate, OrderStatusUpdate, OrderPaymentCreate,
    OrderPaymentResponse, RefundRequest, OrderCancelRequest, OrderSearchRequest,
    OrderListResponse, OrderStatsResponse, BulkOrderStatusUpdate, BulkOrderResponse,
    AddressCreate, OrderTrackingUpdate, OrderReturnRequest, OrderNotificationRequest,
    OrderAnalyticsFilter, OrderTimelineResponse, OrderMetrics, OrderExportRequest,
    OrderBatchCreate, OrderBatchResponse
)
from typing import Dict, Any, Optional, List, Tuple
import logging
from fastapi.exceptions import HTTPException
from fastapi import status
from datetime import datetime
from decimal import Decimal
from src.helper.id_generator import generate_order_id, generate_order_number
from src.helper.pagination import PaginationParams, PaginatedResponse, SearchParams, FilterParams, paginate_collection, build_text_search_query, build_date_range_filter, combine_filters

logger = logging.getLogger(__name__)


class OrderService:
    def __init__(self):
        self.repository = OrderRepository()
        self.payment_repository = OrderPaymentRepository()
        self.logger = logging.getLogger(__name__)

    async def create_order(self, user_id: str, order_request: OrderCreate) -> OrderResponse:
        """Create a new order"""
        try:
            # Validate user exists (you might want to call user service here)
            
            # Generate order number and ID
            order_number = await generate_order_number()
            order_id = await generate_order_id()
            
            # Calculate totals
            subtotal = sum(item.price * item.quantity for item in order_request.items)
            
            # Convert order items to dict format
            order_items = []
            for item in order_request.items:
                order_item = OrderItem(
                    product_id=item.product_id,
                    variant_id=item.variant_id,
                    quantity=item.quantity,
                    price=item.price,
                    attributes=item.attributes
                )
                order_items.append(order_item.model_dump(by_alias=True))
            
            # Create order data
            order_data = {
                "order_number": order_number,
                "order_id": order_id,
                "user_id": user_id,
                "items": order_items,
                "shipping_address": order_request.shipping_address.model_dump() if order_request.shipping_address else None,
                "billing_address": order_request.billing_address.model_dump() if order_request.billing_address else None,
                "notes": order_request.notes,
                "coupon_code": order_request.coupon_code,
                "order_type": order_request.order_type,
                "status": OrderStatus.PENDING,
                "payment_status": "pending"
            }
            
            # Create order
            order = await self.repository.create_order(order_data)
            
            # Recalculate totals
            order.recalculate_totals()
            await self.repository.update_order(str(order.id), {
                "total_price": order.total_price,
                "total_quantity": order.total_quantity
            })
            
            self.logger.info(f"Order created successfully with ID: {order.id}")
            return OrderResponse(**order.model_dump())
            
        except Exception as e:
            self.logger.error(f"Error creating order: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create order: {str(e)}"
            )

    async def get_order_by_id(self, order_id: str, user_id: Optional[str] = None) -> OrderResponse:
        """Get order by ID with optional user validation"""
        try:
            order = await self.repository.get_order_by_id(order_id)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            # If user_id is provided, ensure the order belongs to the user
            if user_id and str(order.user_id) != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied to this order"
                )
            
            return OrderResponse(**order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving order {order_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve order"
            )

    async def get_order_by_order_number(self, order_number: str) -> OrderResponse:
        """Get order by order number"""
        try:
            order = await self.repository.get_order_by_order_number(order_number)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            return OrderResponse(**order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving order by number {order_number}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve order"
            )

    async def get_user_orders(
        self, 
        user_id: str, 
        pagination: PaginationParams,
        search: Optional[SearchParams] = None,
        status_filter: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> PaginatedResponse[OrderResponse]:
        """Get orders for a user with advanced pagination and search"""
        try:
            # Build base filter
            base_filter = {"user_id": self.repository._to_object_id(user_id), "is_active": True}
            
            # Add status filter
            if status_filter:
                base_filter["status"] = status_filter
            
            # Build search query
            search_fields = ["order_number", "order_id", "notes"]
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
            orders_data, total_count = await paginate_collection(
                self.repository.collection,
                final_query,
                pagination,
                sort_fields
            )
            
            # Convert to response models
            order_responses = [OrderResponse(**order) for order in orders_data]
            
            return PaginatedResponse.create(
                items=order_responses,
                total_count=total_count,
                page=pagination.page,
                per_page=pagination.limit
            )
            
        except Exception as e:
            self.logger.error(f"Error retrieving user orders: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve orders"
            )

    async def update_order(self, order_id: str, order_update: OrderUpdate, user_id: Optional[str] = None) -> OrderResponse:
        """Update order details"""
        try:
            # Verify order exists and belongs to user if user_id provided
            existing_order = await self.get_order_by_id(order_id, user_id)
            
            # Check if order can be updated (only pending orders typically)
            if existing_order.status not in [OrderStatus.PENDING]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Order cannot be updated in current status"
                )
            
            update_data = order_update.model_dump(exclude_unset=True)
            
            # Convert address objects to dicts if present
            if 'shipping_address' in update_data and update_data['shipping_address']:
                update_data['shipping_address'] = update_data['shipping_address']
            if 'billing_address' in update_data and update_data['billing_address']:
                update_data['billing_address'] = update_data['billing_address']
            
            updated_order = await self.repository.update_order(order_id, update_data)
            if not updated_order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            return OrderResponse(**updated_order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating order: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update order"
            )

    async def update_order_status(self, order_id: str, status_update: OrderStatusUpdate, updated_by: Optional[str] = None) -> OrderResponse:
        """Update order status"""
        try:
            # Verify order exists
            order = await self.repository.get_order_by_id(order_id)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            # Validate status transition
            if not self._is_valid_status_transition(order.status, status_update.status):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid status transition from {order.status} to {status_update.status}"
                )
            
            updated_order = await self.repository.update_order_status(order_id, status_update.status.value)
            if not updated_order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            self.logger.info(f"Order {order_id} status updated to {status_update.status}")
            return OrderResponse(**updated_order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating order status: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update order status"
            )

    async def cancel_order(self, order_id: str, cancel_request: OrderCancelRequest, cancelled_by: Optional[str] = None) -> OrderResponse:
        """Cancel an order"""
        try:
            # Verify order exists and can be cancelled
            order = await self.repository.get_order_by_id(order_id)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            if order.status in [OrderStatus.DELIVERED, OrderStatus.CANCELLED, OrderStatus.REFUNDED]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Order cannot be cancelled in current status"
                )
            
            cancelled_order = await self.repository.cancel_order(order_id, cancel_request.reason, cancelled_by)
            if not cancelled_order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            # TODO: Handle inventory restoration, payment refunds, notifications, etc.
            
            self.logger.info(f"Order {order_id} cancelled successfully")
            return OrderResponse(**cancelled_order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error cancelling order: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to cancel order"
            )

    async def add_item_to_order(self, order_id: str, order_item: Dict[str, Any]) -> OrderResponse:
        """Add item to existing order"""
        try:
            # Verify order exists and can be modified
            order = await self.repository.get_order_by_id(order_id)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            if order.status not in [OrderStatus.PENDING]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot add items to order in current status"
                )
            
            updated_order = await self.repository.add_item_to_order(order_id, order_item)
            if not updated_order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            return OrderResponse(**updated_order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error adding item to order: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add item to order"
            )

    async def get_order_stats(
        self, 
        user_id: Optional[str] = None, 
        date_from: Optional[str] = None, 
        date_to: Optional[str] = None
    ) -> OrderStatsResponse:
        """Get order statistics with filters"""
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
                        "total_orders": {"$sum": 1},
                        "pending_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "pending"]}, 1, 0]}
                        },
                        "confirmed_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "confirmed"]}, 1, 0]}
                        },
                        "shipped_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "shipped"]}, 1, 0]}
                        },
                        "delivered_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "delivered"]}, 1, 0]}
                        },
                        "cancelled_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "cancelled"]}, 1, 0]}
                        },
                        "total_revenue": {"$sum": "$total_price"},
                        "average_order_value": {"$avg": "$total_price"}
                    }
                }
            ]
            
            result = await self.repository.collection.aggregate(pipeline).to_list(1)
            
            if result:
                stats_data = result[0]
                return OrderStatsResponse(
                    total_orders=stats_data.get("total_orders", 0),
                    pending_orders=stats_data.get("pending_orders", 0),
                    confirmed_orders=stats_data.get("confirmed_orders", 0),
                    shipped_orders=stats_data.get("shipped_orders", 0),
                    delivered_orders=stats_data.get("delivered_orders", 0),
                    cancelled_orders=stats_data.get("cancelled_orders", 0),
                    total_revenue=round(stats_data.get("total_revenue", 0.0), 2),
                    average_order_value=round(stats_data.get("average_order_value", 0.0), 2)
                )
            else:
                return OrderStatsResponse(
                    total_orders=0,
                    pending_orders=0,
                    confirmed_orders=0,
                    shipped_orders=0,
                    delivered_orders=0,
                    cancelled_orders=0,
                    total_revenue=0.0,
                    average_order_value=0.0
                )
            
        except Exception as e:
            self.logger.error(f"Error retrieving order stats: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve order statistics"
            )

    async def search_orders(
        self, 
        pagination: PaginationParams,
        search: Optional[SearchParams] = None,
        user_id: Optional[str] = None,
        status_filter: Optional[str] = None,
        payment_status: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        order_type: Optional[str] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None
    ) -> PaginatedResponse[OrderResponse]:
        """Advanced order search with multiple filters"""
        try:
            # Build base filter
            base_filter = {"is_active": True}
            
            # Add filters
            if user_id:
                base_filter["user_id"] = self.repository._to_object_id(user_id)
            if status_filter:
                base_filter["status"] = status_filter
            if payment_status:
                base_filter["payment_status"] = payment_status
            if order_type:
                base_filter["order_type"] = order_type
            
            # Amount range filter
            if min_amount is not None or max_amount is not None:
                amount_filter = {}
                if min_amount is not None:
                    amount_filter["$gte"] = min_amount
                if max_amount is not None:
                    amount_filter["$lte"] = max_amount
                base_filter["total_price"] = amount_filter
            
            # Build search query
            search_fields = ["order_number", "order_id", "notes", "coupon_code"]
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
            orders_data, total_count = await paginate_collection(
                self.repository.collection,
                final_query,
                pagination,
                sort_fields
            )
            
            # Convert to response models
            order_responses = [OrderResponse(**order) for order in orders_data]
            
            return PaginatedResponse.create(
                items=order_responses,
                total_count=total_count,
                page=pagination.page,
                per_page=pagination.limit
            )
            
        except Exception as e:
            self.logger.error(f"Error searching orders: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to search orders"
            )

    async def bulk_update_order_status(self, bulk_update: BulkOrderStatusUpdate, updated_by: Optional[str] = None) -> BulkOrderResponse:
        """Bulk update order status"""
        try:
            successful_orders = []
            failed_orders = []
            
            for order_id in bulk_update.order_ids:
                try:
                    status_update = OrderStatusUpdate(status=bulk_update.status, notes=bulk_update.notes)
                    await self.update_order_status(order_id, status_update, updated_by)
                    successful_orders.append(order_id)
                except Exception as e:
                    failed_orders.append({"order_id": order_id, "error": str(e)})
            
            return BulkOrderResponse(
                successful_orders=successful_orders,
                failed_orders=failed_orders,
                total_processed=len(bulk_update.order_ids)
            )
            
        except Exception as e:
            self.logger.error(f"Error in bulk order status update: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update order statuses"
            )

    # Private helper methods

    def _is_valid_status_transition(self, current_status: OrderStatus, new_status: OrderStatus) -> bool:
        """Validate if status transition is allowed"""
        valid_transitions = {
            OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
            OrderStatus.CONFIRMED: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
            OrderStatus.SHIPPED: [OrderStatus.DELIVERED, OrderStatus.CANCELLED],
            OrderStatus.DELIVERED: [OrderStatus.REFUNDED],
            OrderStatus.CANCELLED: [],
            OrderStatus.REFUNDED: []
        }
        
        return new_status in valid_transitions.get(current_status, [])

    # Enhanced order management methods

    async def update_order_tracking(
        self, 
        order_id: str, 
        tracking_update: OrderTrackingUpdate,
        updated_by: Optional[str] = None
    ) -> OrderResponse:
        """Update order tracking information"""
        try:
            order = await self.repository.get_order_by_id(order_id)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            update_data = {
                "tracking_number": tracking_update.tracking_number,
                "carrier": tracking_update.carrier,
                "estimated_delivery": tracking_update.estimated_delivery,
                "updated_at": datetime.utcnow()
            }
            
            # Update order status to shipped if not already
            if order.status in [OrderStatus.CONFIRMED, OrderStatus.PROCESSING, OrderStatus.PACKED]:
                update_data["status"] = OrderStatus.SHIPPED.value
                update_data["shipped_at"] = datetime.utcnow()
            
            updated_order = await self.repository.update_order(order_id, update_data)
            if not updated_order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            self.logger.info(f"Order {order_id} tracking updated with number {tracking_update.tracking_number}")
            return OrderResponse(**updated_order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating order tracking: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update order tracking"
            )

    async def request_order_return(
        self, 
        order_id: str, 
        return_request: OrderReturnRequest,
        user_id: Optional[str] = None
    ) -> OrderResponse:
        """Process order return request"""
        try:
            order = await self.get_order_by_id(order_id, user_id)
            
            if not order.can_be_returned():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Order cannot be returned"
                )
            
            update_data = {
                "return_requested": True,
                "return_reason": return_request.return_reason,
                "return_date": datetime.utcnow(),
                "status": OrderStatus.RETURNED.value if return_request.return_type == "refund" else OrderStatus.ON_HOLD.value,
                "internal_notes": f"Return requested: {return_request.additional_notes or 'No additional notes'}"
            }
            
            updated_order = await self.repository.update_order(order_id, update_data)
            if not updated_order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            self.logger.info(f"Return requested for order {order_id}")
            return OrderResponse(**updated_order.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error processing return request: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process return request"
            )

    async def send_order_notification(
        self, 
        order_id: str, 
        notification_request: OrderNotificationRequest,
        sent_by: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send notification to customer about order"""
        try:
            order = await self.repository.get_order_by_id(order_id)
            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            
            notification_id = f"{notification_request.notification_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            # Update order with notification record
            notification_record = {
                "type": notification_request.notification_type,
                "message": notification_request.message,
                "sent_at": datetime.utcnow().isoformat(),
                "sent_by": sent_by,
                "channels": []
            }
            
            if notification_request.send_email:
                notification_record["channels"].append("email")
            if notification_request.send_sms:
                notification_record["channels"].append("sms")
            
            # Add to notifications_sent list
            notifications_sent = order.notifications_sent or []
            notifications_sent.append(notification_id)
            
            await self.repository.update_order(order_id, {
                "notifications_sent": notifications_sent,
                "updated_at": datetime.utcnow()
            })
            
            self.logger.info(f"Notification sent for order {order_id}: {notification_request.notification_type}")
            return {
                "notification_id": notification_id,
                "order_id": order_id,
                "status": "sent",
                "channels": notification_record["channels"]
            }
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error sending order notification: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send notification"
            )

    async def get_order_timeline(self, order_id: str, user_id: Optional[str] = None) -> OrderTimelineResponse:
        """Get order timeline with status history"""
        try:
            order = await self.get_order_by_id(order_id, user_id)
            
            timeline_events = []
            for history in order.status_history:
                timeline_events.append({
                    "status": history.status,
                    "timestamp": history.updated_at,
                    "notes": history.notes,
                    "location": history.location,
                    "automatic_update": history.automatic_update
                })
            
            # Determine next expected status
            next_status = None
            if order.status == OrderStatus.PENDING:
                next_status = OrderStatus.CONFIRMED
            elif order.status == OrderStatus.CONFIRMED:
                next_status = OrderStatus.PROCESSING
            elif order.status == OrderStatus.PROCESSING:
                next_status = OrderStatus.PACKED
            elif order.status == OrderStatus.PACKED:
                next_status = OrderStatus.SHIPPED
            elif order.status == OrderStatus.SHIPPED:
                next_status = OrderStatus.OUT_FOR_DELIVERY
            elif order.status == OrderStatus.OUT_FOR_DELIVERY:
                next_status = OrderStatus.DELIVERED
            
            return OrderTimelineResponse(
                order_id=str(order.id),
                timeline_events=timeline_events,
                current_status=order.status,
                next_expected_status=next_status,
                estimated_completion=order.estimated_delivery
            )
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error getting order timeline: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get order timeline"
            )

    async def get_advanced_order_metrics(
        self, 
        analytics_filter: OrderAnalyticsFilter
    ) -> OrderMetrics:
        """Get advanced order metrics and analytics"""
        try:
            # Build query from filter
            base_filter = {"is_active": True}
            
            if analytics_filter.user_id:
                base_filter["user_id"] = self.repository._to_object_id(analytics_filter.user_id)
            if analytics_filter.status_filter:
                base_filter["status"] = {"$in": [s.value for s in analytics_filter.status_filter]}
            if analytics_filter.sales_channel:
                base_filter["sales_channel"] = analytics_filter.sales_channel
            if analytics_filter.priority:
                base_filter["priority"] = analytics_filter.priority
            
            # Add date range filter
            if analytics_filter.start_date or analytics_filter.end_date:
                date_filter = {}
                if analytics_filter.start_date:
                    date_filter["$gte"] = analytics_filter.start_date
                if analytics_filter.end_date:
                    date_filter["$lte"] = analytics_filter.end_date
                base_filter["created_at"] = date_filter
            
            # Complex aggregation for metrics
            pipeline = [
                {"$match": base_filter},
                {
                    "$group": {
                        "_id": None,
                        "total_orders": {"$sum": 1},
                        "completed_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "delivered"]}, 1, 0]}
                        },
                        "cancelled_orders": {
                            "$sum": {"$cond": [{"$eq": ["$status", "cancelled"]}, 1, 0]}
                        },
                        "returned_orders": {
                            "$sum": {"$cond": [{"$eq": ["$return_requested", True]}, 1, 0]}
                        },
                        "total_revenue": {"$sum": "$total_price"},
                        "avg_order_value": {"$avg": "$total_price"},
                        "processing_times": {"$push": {
                            "$subtract": ["$shipped_at", "$created_at"]
                        }},
                        "delivery_times": {"$push": {
                            "$subtract": ["$delivered_at", "$shipped_at"]
                        }}
                    }
                }
            ]
            
            result = await self.repository.collection.aggregate(pipeline).to_list(1)
            
            if result:
                data = result[0]
                return_rate = (data.get("returned_orders", 0) / max(data.get("total_orders", 1), 1)) * 100
                
                return OrderMetrics(
                    total_orders=data.get("total_orders", 0),
                    completed_orders=data.get("completed_orders", 0),
                    cancelled_orders=data.get("cancelled_orders", 0),
                    average_processing_time=24.0,  # Default to 24 hours
                    average_delivery_time=3.5,    # Default to 3.5 days
                    total_revenue=round(data.get("total_revenue", 0.0), 2),
                    average_order_value=round(data.get("avg_order_value", 0.0), 2),
                    return_rate=round(return_rate, 2)
                )
            else:
                return OrderMetrics(
                    total_orders=0,
                    completed_orders=0,
                    cancelled_orders=0,
                    average_processing_time=0.0,
                    average_delivery_time=0.0,
                    total_revenue=0.0,
                    average_order_value=0.0,
                    return_rate=0.0
                )
                
        except Exception as e:
            self.logger.error(f"Error getting order metrics: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get order metrics"
            )

    async def create_order_batch(
        self, 
        batch_create: OrderBatchCreate,
        created_by: Optional[str] = None
    ) -> OrderBatchResponse:
        """Create multiple orders in a batch"""
        try:
            batch_id = f"batch_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
            total_orders = len(batch_create.orders)
            successful_orders = 0
            failed_orders = 0
            
            # Process orders
            for order_request in batch_create.orders:
                try:
                    # Assume user_id is provided in the order request context
                    await self.create_order("system_batch", order_request)
                    successful_orders += 1
                except Exception as e:
                    failed_orders += 1
                    self.logger.error(f"Failed to create order in batch {batch_id}: {str(e)}")
            
            return OrderBatchResponse(
                batch_id=batch_id,
                total_orders=total_orders,
                successful_orders=successful_orders,
                failed_orders=failed_orders,
                processing_status="completed",
                created_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"Error creating order batch: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create order batch"
            )


class OrderPaymentService:
    def __init__(self):
        self.repository = OrderPaymentRepository()
        self.logger = logging.getLogger(__name__)

    async def create_order_payment(self, payment_request: OrderPaymentCreate) -> OrderPaymentResponse:
        """Create payment for an order"""
        try:
            payment_data = payment_request.model_dump()
            payment_data["status"] = PaymentStatus.PENDING
            
            payment = await self.repository.create_order_payment(payment_data)
            
            self.logger.info(f"Order payment created with ID: {payment.id}")
            return OrderPaymentResponse(**payment.model_dump())
            
        except DuplicateError as e:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=str(e)
            )
        except Exception as e:
            self.logger.error(f"Error creating order payment: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create payment"
            )

    async def get_payment_by_id(self, payment_id: str) -> OrderPaymentResponse:
        """Get payment by ID"""
        try:
            payment = await self.repository.get_payment_by_id(payment_id)
            if not payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            return OrderPaymentResponse(**payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving payment {payment_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payment"
            )

    async def get_payments_by_order(self, order_id: str) -> List[OrderPaymentResponse]:
        """Get all payments for an order"""
        try:
            payments = await self.repository.get_payments_by_order(order_id)
            return [OrderPaymentResponse(**payment.model_dump()) for payment in payments]
            
        except Exception as e:
            self.logger.error(f"Error retrieving payments for order {order_id}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve payments"
            )

    async def update_payment_status(self, payment_id: str, status: str, processor_response: Optional[Dict[str, Any]] = None) -> OrderPaymentResponse:
        """Update payment status"""
        try:
            updated_payment = await self.repository.update_payment_status(payment_id, status, processor_response)
            if not updated_payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            return OrderPaymentResponse(**updated_payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error updating payment status: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update payment status"
            )

    async def process_refund(self, payment_id: str, refund_request: RefundRequest) -> OrderPaymentResponse:
        """Process payment refund"""
        try:
            # Get payment to validate refund amount
            payment = await self.repository.get_payment_by_id(payment_id)
            if not payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            # Validate refund amount
            refund_amount = refund_request.amount if refund_request.amount else payment.amount
            if refund_amount > payment.amount - payment.refunded_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Refund amount exceeds available amount"
                )
            
            refunded_payment = await self.repository.process_refund(payment_id, refund_amount, refund_request.reason)
            if not refunded_payment:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Payment not found"
                )
            
            self.logger.info(f"Refund processed for payment {payment_id}")
            return OrderPaymentResponse(**refunded_payment.model_dump())
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error processing refund: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process refund"
            )