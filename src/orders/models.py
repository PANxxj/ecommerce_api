from src.helper import model_fuctions, base_models
from pydantic import Field, BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from decimal import Decimal


class OrderStatus(str, Enum):
    """Order status options."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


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
    """Order status history model to track changes in order status."""

    status: OrderStatus
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    updated_by: model_fuctions.PyObjectId = Field(None,alias="updated_by")


class Order(base_models.CreationBaseModel):
    """Order model representing a user's order in the system."""

    order_id: str = Field(..., unique=True, index=True)
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    items: List[OrderItem] = Field(default_factory=list)
    total_price: float = Field(default=0.0, ge=0.0)
    total_quantity: int = Field(default=0, ge=0)
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    status_history: List[OrderStatusHistory] = Field(default_factory=list)
    shipping_address: Optional[str] = Field(None, min_length=3, max_length=500)
    billing_address: Optional[str] = Field(None, min_length=3, max_length=500)

    def recalculate_totals(self):
        """Recalculate the total price and total quantity of the order."""
        self.total_price = sum(
            item.item_total_price() for item in self.items if not item.is_cancelled
        )
        self.total_quantity = sum(
            item.quantity for item in self.items if not item.is_cancelled
        )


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
    transaction_id: Optional[str] = Field(None, min_length=3, max_length=100)
    payment_date: Optional[datetime] = Field(default_factory=datetime.utcnow)
    processor: str = Field(...)  # stripe, paypal, etc.
    transaction_id: Optional[str] = Field(None, index=True)
    processor_response: Optional[Dict[str, Any]] = None

    # Payment method details (tokenized/encrypted)
    payment_method_details: Optional[Dict[str, Any]] = None

    # Refund information
    refunded_amount: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    refund_reason: Optional[str] = None
    refunded_at: Optional[datetime] = None
