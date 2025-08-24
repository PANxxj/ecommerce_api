from src.helper import model_fuctions, base_models
from pydantic import Field, BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from decimal import Decimal
import uuid


class OrderStatus(str, Enum):
    """Order status options with extended tracking capabilities."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    PACKED = "packed"
    SHIPPED = "shipped"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    RETURNED = "returned"
    REFUNDED = "refunded"
    FAILED = "failed"
    ON_HOLD = "on_hold"


class OrderItem(base_models.CreationBaseModel):
    """Order item model representing a product in an order."""

    product_id: model_fuctions.PyObjectId = Field(..., alias="product_id")
    variant_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="variant_id")
    quantity: int = Field(..., ge=1)
    price: float = Field(..., gt=0)
    is_cancelled: bool = Field(default_factory=False)
    attributes: Optional[Dict[str, Any]] = None

    def item_total_price(self) -> float:
        """Calculate total price for this item (price * quantity)."""
        return self.quantity * self.price


class OrderStatusHistory(base_models.CreationBaseModel):
    """Enhanced order status history model to track changes in order status."""

    status: OrderStatus
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    updated_by: model_fuctions.PyObjectId = Field(None, alias="updated_by")
    notes: Optional[str] = None
    location: Optional[str] = None
    tracking_event_type: Optional[str] = None
    automatic_update: bool = Field(default=False)


class Order(base_models.CreationBaseModel):
    """Order model representing a user's order in the system."""

    order_number: str = Field(..., unique=True, index=True)
    order_id: str = Field(..., unique=True, index=True)
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    items: List[OrderItem] = Field(default_factory=list)
    total_price: float = Field(default=0.0, ge=0.0)
    total_quantity: int = Field(default=0, ge=0)
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    status_history: List[OrderStatusHistory] = Field(default_factory=list)
    shipping_address: Optional[Dict[str, Any]] = None
    billing_address: Optional[Dict[str, Any]] = None
    payment_status: str = Field(default="pending")
    notes: Optional[str] = None
    coupon_code: Optional[str] = None
    discount_amount: float = Field(default=0.0, ge=0.0)
    tax_amount: float = Field(default=0.0, ge=0.0)
    shipping_cost: float = Field(default=0.0, ge=0.0)
    order_type: str = Field(default="online")
    fulfillment_date: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    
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
    priority: str = Field(default="normal")
    is_urgent: bool = Field(default=False)
    
    # Returns and exchanges
    return_requested: bool = Field(default=False)
    return_reason: Optional[str] = None
    return_date: Optional[datetime] = None
    
    # Multi-channel support
    sales_channel: str = Field(default="online")
    source_platform: Optional[str] = None

    def recalculate_totals(self):
        """Recalculate the total price and total quantity of the order."""
        subtotal = sum(
            item.item_total_price() for item in self.items if not item.is_cancelled
        )
        self.total_quantity = sum(
            item.quantity for item in self.items if not item.is_cancelled
        )
        self.total_price = subtotal - self.discount_amount + self.tax_amount + self.shipping_cost
    
    def get_subtotal(self) -> float:
        """Get order subtotal (before discounts, tax, shipping)"""
        return sum(
            item.item_total_price() for item in self.items if not item.is_cancelled
        )
    
    def add_status_history(self, status: OrderStatus, updated_by: Optional[str] = None, notes: Optional[str] = None):
        """Add status change to history with enhanced tracking"""
        status_entry = OrderStatusHistory(
            status=status,
            updated_at=datetime.utcnow(),
            updated_by=model_fuctions.PyObjectId(updated_by) if updated_by else None,
            notes=notes
        )
        self.status_history.append(status_entry)
        self.status = status
        self.updated_at = datetime.utcnow()
        
        # Auto-update tracking timestamps
        if status == OrderStatus.SHIPPED:
            self.shipped_at = datetime.utcnow()
        elif status == OrderStatus.DELIVERED:
            self.delivered_at = datetime.utcnow()
        elif status == OrderStatus.CANCELLED:
            self.cancelled_at = datetime.utcnow()
    
    def can_be_cancelled(self) -> bool:
        """Check if order can be cancelled"""
        return self.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PROCESSING]
    
    def can_be_returned(self) -> bool:
        """Check if order can be returned"""
        return self.status == OrderStatus.DELIVERED and not self.return_requested
    
    def get_estimated_delivery_days(self) -> int:
        """Get estimated delivery days based on shipping method"""
        if self.shipping_cost == 0:
            return 7  # Free shipping
        elif self.shipping_cost < 10:
            return 5  # Standard shipping
        else:
            return 2  # Express shipping


class PaymentStatus(str, Enum):
    """Payment status options."""

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentMethod(str, Enum):
    """Payment method options."""

    CASH = "cash"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    STRIPE = "stripe"
    BANK_TRANSFER = "bank_transfer"


class OrderPayment(base_models.CreationBaseModel):
    """Payment model representing a payment for an order."""

    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    amount: float = Field(..., gt=0)
    status: PaymentStatus = Field(default=PaymentStatus.PENDING)
    payment_method: PaymentMethod = Field(default=PaymentMethod.CASH)
    payment_intent_id: Optional[str] = Field(None, min_length=3, max_length=100)
    payment_date: Optional[datetime] = Field(default_factory=datetime.utcnow)
    processor: str = Field(...)
    external_transaction_id: Optional[str] = Field(None, index=True)
    processor_response: Optional[Dict[str, Any]] = None
    currency: str = Field(default="USD")
    
    # Payment method details (tokenized/encrypted)
    payment_method_details: Optional[Dict[str, Any]] = None
    
    # Gateway/Provider specific fields
    gateway_payment_id: Optional[str] = None
    gateway_fee: Optional[float] = Field(default=0.0, ge=0.0)
    
    # Refund information
    refunded_amount: Decimal = Field(default=Decimal("0.00"))
    refund_reason: Optional[str] = None
    refunded_at: Optional[datetime] = None
    refund_transaction_id: Optional[str] = None
    
    # Payment attempts and failures
    payment_attempts: int = Field(default=1, ge=1)
    failure_reason: Optional[str] = None
    
    # Metadata
    payment_ip: Optional[str] = None
    payment_user_agent: Optional[str] = None
    risk_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    
    # Fraud detection
    is_suspicious: bool = Field(default=False)
    fraud_check_status: str = Field(default="pending")
    verification_required: bool = Field(default=False)
    
    # Subscription and recurring payments
    is_recurring: bool = Field(default=False)
    subscription_id: Optional[str] = None
    billing_cycle: Optional[str] = None
    next_billing_date: Optional[datetime] = None
