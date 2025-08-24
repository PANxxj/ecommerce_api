from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId
from src.helper import model_fuctions
from .models import OrderStatus, PaymentStatus, PaymentMethod
from decimal import Decimal


class OrderItemCreate(BaseModel):
    product_id: str = Field(..., min_length=24, max_length=24)
    variant_id: Optional[str] = Field(None, min_length=24, max_length=24)
    quantity: int = Field(..., ge=1, le=1000)
    price: float = Field(..., gt=0)
    attributes: Optional[Dict[str, Any]] = None

    @validator('product_id', 'variant_id')
    def validate_object_ids(cls, v):
        if v and not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class OrderItemUpdate(BaseModel):
    quantity: Optional[int] = Field(None, ge=1, le=1000)
    price: Optional[float] = Field(None, gt=0)
    is_cancelled: Optional[bool] = None
    attributes: Optional[Dict[str, Any]] = None


class OrderItemResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    product_id: model_fuctions.PyObjectId = Field(..., alias="product_id")
    variant_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="variant_id")
    quantity: int
    price: float
    is_cancelled: bool
    attributes: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class AddressCreate(BaseModel):
    street_address: str = Field(..., min_length=5, max_length=200)
    city: str = Field(..., min_length=2, max_length=100)
    state: str = Field(..., min_length=2, max_length=100)
    postal_code: str = Field(..., min_length=3, max_length=20)
    country: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = Field(None, min_length=10, max_length=20)
    landmark: Optional[str] = Field(None, max_length=200)


class OrderCreate(BaseModel):
    items: List[OrderItemCreate] = Field(..., min_items=1, max_items=50)
    shipping_address: AddressCreate
    billing_address: Optional[AddressCreate] = None
    notes: Optional[str] = Field(None, max_length=500)
    coupon_code: Optional[str] = Field(None, max_length=50)
    order_type: str = Field(default="online")
    priority: str = Field(default="normal")
    is_urgent: bool = Field(default=False)
    sales_channel: str = Field(default="online")
    source_platform: Optional[str] = None
    estimated_delivery_days: Optional[int] = Field(None, ge=1, le=30)

    @validator('billing_address')
    def validate_billing_address(cls, v, values):
        if v is None and 'shipping_address' in values:
            return values['shipping_address']
        return v


class OrderUpdate(BaseModel):
    shipping_address: Optional[AddressCreate] = None
    billing_address: Optional[AddressCreate] = None
    notes: Optional[str] = Field(None, max_length=500)
    coupon_code: Optional[str] = Field(None, max_length=50)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    notes: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, max_length=200)
    tracking_number: Optional[str] = Field(None, max_length=100)
    carrier: Optional[str] = Field(None, max_length=100)
    estimated_delivery: Optional[datetime] = None
    automatic_update: bool = Field(default=False)


class OrderPaymentStatusUpdate(BaseModel):
    payment_status: str = Field(..., min_length=3, max_length=50)


class OrderResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    order_number: str
    order_id: str
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    items: List[OrderItemResponse]
    total_price: float
    total_quantity: int
    status: OrderStatus
    payment_status: str
    shipping_address: Optional[Dict[str, Any]]
    billing_address: Optional[Dict[str, Any]]
    notes: Optional[str]
    coupon_code: Optional[str]
    discount_amount: float
    tax_amount: float
    shipping_cost: float
    order_type: str
    fulfillment_date: Optional[datetime]
    cancelled_at: Optional[datetime]
    cancellation_reason: Optional[str]
    
    # Enhanced tracking fields
    tracking_number: Optional[str] = None
    carrier: Optional[str] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    estimated_delivery: Optional[datetime] = None
    
    # Customer communication
    notifications_sent: List[str] = Field(default_factory=list)
    customer_notes: Optional[str] = None
    internal_notes: Optional[str] = None
    
    # Priority and urgency
    priority: str = "normal"
    is_urgent: bool = False
    
    # Returns and exchanges
    return_requested: bool = False
    return_reason: Optional[str] = None
    return_date: Optional[datetime] = None
    
    # Multi-channel support
    sales_channel: str = "online"
    source_platform: Optional[str] = None
    
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class OrderSummaryResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    order_number: str
    order_id: str
    status: OrderStatus
    payment_status: str
    total_price: float
    total_quantity: int
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class OrderStatusHistoryResponse(BaseModel):
    status: OrderStatus
    updated_at: datetime
    updated_by: Optional[model_fuctions.PyObjectId] = Field(None, alias="updated_by")
    notes: Optional[str] = None
    location: Optional[str] = None
    tracking_event_type: Optional[str] = None
    automatic_update: bool = False
    created_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class OrderPaymentCreate(BaseModel):
    order_id: str = Field(..., min_length=24, max_length=24)
    amount: float = Field(..., gt=0)
    payment_method: PaymentMethod = Field(default=PaymentMethod.CREDIT_CARD)
    processor: str = Field(..., min_length=3, max_length=50)
    currency: str = Field(default="USD")
    payment_method_details: Optional[Dict[str, Any]] = None
    payment_ip: Optional[str] = None
    payment_user_agent: Optional[str] = None

    @validator('order_id')
    def validate_order_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format for order_id')
        return v


class OrderPaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    external_transaction_id: Optional[str] = None
    processor_response: Optional[Dict[str, Any]] = None
    failure_reason: Optional[str] = None
    risk_score: Optional[float] = Field(None, ge=0.0, le=100.0)


class OrderPaymentResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    amount: float
    status: PaymentStatus
    payment_method: PaymentMethod
    processor: str
    currency: str
    payment_intent_id: Optional[str]
    payment_date: Optional[datetime]
    external_transaction_id: Optional[str]
    processor_response: Optional[Dict[str, Any]]
    gateway_payment_id: Optional[str]
    gateway_fee: Optional[float]
    refunded_amount: Decimal
    refund_reason: Optional[str]
    refunded_at: Optional[datetime]
    refund_transaction_id: Optional[str]
    payment_attempts: int
    failure_reason: Optional[str]
    payment_ip: Optional[str]
    payment_user_agent: Optional[str]
    risk_score: Optional[float]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class RefundRequest(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    reason: str = Field(..., min_length=10, max_length=500)
    refund_type: str = Field(default="partial")


class RefundResponse(BaseModel):
    payment_id: str
    refunded_amount: float
    refund_reason: str
    refunded_at: datetime
    refund_transaction_id: Optional[str]
    status: str


class OrderCancelRequest(BaseModel):
    reason: str = Field(..., min_length=10, max_length=500)


class OrderSearchRequest(BaseModel):
    user_id: Optional[str] = Field(None, min_length=24, max_length=24)
    status: Optional[OrderStatus] = None
    payment_status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    order_number: Optional[str] = None
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)

    @validator('user_id')
    def validate_user_id(cls, v):
        if v and not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format for user_id')
        return v


class OrderStatsResponse(BaseModel):
    total_orders: int
    pending_orders: int
    confirmed_orders: int
    shipped_orders: int
    delivered_orders: int
    cancelled_orders: int
    total_revenue: float
    average_order_value: float


class OrderListResponse(BaseModel):
    orders: List[OrderSummaryResponse]
    total_count: int
    page: int
    limit: int
    has_more: bool


class OrderAnalyticsResponse(BaseModel):
    period: str
    total_orders: int
    total_revenue: float
    average_order_value: float
    top_products: List[Dict[str, Any]]
    order_status_breakdown: Dict[str, int]
    payment_method_breakdown: Dict[str, int]


# Bulk operations schemas
class BulkOrderStatusUpdate(BaseModel):
    order_ids: List[str] = Field(..., min_items=1, max_items=100)
    status: OrderStatus
    notes: Optional[str] = Field(None, max_length=500)

    @validator('order_ids')
    def validate_order_ids(cls, v):
        for order_id in v:
            if not ObjectId.is_valid(order_id):
                raise ValueError(f'Invalid ObjectId format: {order_id}')
        return v


class BulkOrderResponse(BaseModel):
    successful_orders: List[str]
    failed_orders: List[Dict[str, str]]
    total_processed: int


# New advanced schemas for enhanced features

class OrderTrackingUpdate(BaseModel):
    tracking_number: str = Field(..., min_length=3, max_length=100)
    carrier: str = Field(..., min_length=2, max_length=100)
    tracking_events: List[Dict[str, Any]] = Field(default_factory=list)
    estimated_delivery: Optional[datetime] = None
    current_location: Optional[str] = Field(None, max_length=200)


class OrderReturnRequest(BaseModel):
    return_reason: str = Field(..., min_length=10, max_length=500)
    items_to_return: List[str] = Field(..., min_items=1)
    return_type: str = Field(default="refund")  # refund, exchange, credit
    additional_notes: Optional[str] = Field(None, max_length=500)


class OrderNotificationRequest(BaseModel):
    notification_type: str = Field(..., min_length=3, max_length=50)
    message: str = Field(..., min_length=10, max_length=1000)
    send_email: bool = Field(default=True)
    send_sms: bool = Field(default=False)


class OrderAnalyticsFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status_filter: Optional[List[OrderStatus]] = None
    user_id: Optional[str] = Field(None, min_length=24, max_length=24)
    sales_channel: Optional[str] = None
    priority: Optional[str] = None
    

class OrderTimelineResponse(BaseModel):
    order_id: str
    timeline_events: List[Dict[str, Any]]
    current_status: OrderStatus
    next_expected_status: Optional[OrderStatus] = None
    estimated_completion: Optional[datetime] = None


class OrderMetrics(BaseModel):
    total_orders: int
    completed_orders: int
    cancelled_orders: int
    average_processing_time: float  # in hours
    average_delivery_time: float  # in days
    total_revenue: float
    average_order_value: float
    return_rate: float  # percentage
    customer_satisfaction_score: Optional[float] = None


class OrderExportRequest(BaseModel):
    format: str = Field(default="csv")  # csv, excel, pdf
    date_range: Optional[Dict[str, str]] = None
    status_filter: Optional[List[OrderStatus]] = None
    include_items: bool = Field(default=True)
    include_payments: bool = Field(default=True)
    
    
class OrderBatchCreate(BaseModel):
    orders: List[OrderCreate] = Field(..., min_items=1, max_items=100)
    process_async: bool = Field(default=True)
    notify_on_completion: bool = Field(default=True)


class OrderBatchResponse(BaseModel):
    batch_id: str
    total_orders: int
    successful_orders: int
    failed_orders: int
    processing_status: str
    created_at: datetime
    estimated_completion: Optional[datetime] = None