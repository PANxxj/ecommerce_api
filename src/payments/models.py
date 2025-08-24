from src.helper import model_fuctions, base_models
from pydantic import Field, BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from decimal import Decimal


class PaymentStatus(str, Enum):
    """Payment status options."""
    
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class PaymentMethod(str, Enum):
    """Payment method options."""
    
    CASH = "cash"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    STRIPE = "stripe"
    BANK_TRANSFER = "bank_transfer"
    WALLET = "wallet"
    UPI = "upi"
    RAZORPAY = "razorpay"


class PaymentProvider(str, Enum):
    """Payment provider options."""
    
    STRIPE = "stripe"
    PAYPAL = "paypal"
    RAZORPAY = "razorpay"
    SQUARE = "square"
    BRAINTREE = "braintree"
    INTERNAL = "internal"


class RefundStatus(str, Enum):
    """Refund status options."""
    
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Payment(base_models.CreationBaseModel):
    """Payment model representing a payment transaction."""
    
    payment_id: str = Field(..., unique=True, index=True)
    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="USD")
    status: PaymentStatus = Field(default=PaymentStatus.PENDING)
    payment_method: PaymentMethod = Field(default=PaymentMethod.CREDIT_CARD)
    payment_provider: PaymentProvider = Field(default=PaymentProvider.STRIPE)
    
    # Transaction details
    transaction_id: Optional[str] = Field(None, index=True)
    external_transaction_id: Optional[str] = Field(None, index=True)
    payment_intent_id: Optional[str] = None
    gateway_payment_id: Optional[str] = None
    
    # Payment dates
    payment_date: Optional[datetime] = None
    processed_at: Optional[datetime] = None
    
    # Provider response and details
    processor_response: Optional[Dict[str, Any]] = None
    payment_method_details: Optional[Dict[str, Any]] = None
    
    # Fees and charges
    gateway_fee: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    processing_fee: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    
    # Refund information
    refunded_amount: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    refund_reason: Optional[str] = None
    refunded_at: Optional[datetime] = None
    refund_transaction_id: Optional[str] = None
    
    # Payment attempts and failures
    payment_attempts: int = Field(default=1, ge=1)
    failure_reason: Optional[str] = None
    failure_code: Optional[str] = None
    
    # Security and fraud
    payment_ip: Optional[str] = None
    payment_user_agent: Optional[str] = None
    risk_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    fraud_check_passed: bool = Field(default=True)
    
    # Billing details
    billing_address: Optional[Dict[str, Any]] = None
    
    # Metadata
    notes: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def is_successful(self) -> bool:
        """Check if payment is successful"""
        return self.status == PaymentStatus.COMPLETED
    
    def is_refundable(self) -> bool:
        """Check if payment can be refunded"""
        return self.status == PaymentStatus.COMPLETED and self.refunded_amount < self.amount
    
    def get_refundable_amount(self) -> Decimal:
        """Get amount available for refund"""
        return self.amount - self.refunded_amount


class PaymentRefund(base_models.CreationBaseModel):
    """Payment refund model."""
    
    refund_id: str = Field(..., unique=True, index=True)
    payment_id: model_fuctions.PyObjectId = Field(..., alias="payment_id")
    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="USD")
    status: RefundStatus = Field(default=RefundStatus.PENDING)
    
    # Refund details
    refund_reason: str = Field(..., min_length=3, max_length=500)
    refund_type: str = Field(default="full")  # full, partial
    
    # Provider details
    payment_provider: PaymentProvider = Field(..., alias="payment_provider")
    external_refund_id: Optional[str] = Field(None, index=True)
    provider_response: Optional[Dict[str, Any]] = None
    
    # Dates
    requested_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Processing details
    processed_by: Optional[model_fuctions.PyObjectId] = Field(None, alias="processed_by")
    failure_reason: Optional[str] = None
    
    # Metadata
    notes: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class PaymentWebhook(base_models.CreationBaseModel):
    """Payment webhook model to track webhook events."""
    
    webhook_id: str = Field(..., unique=True, index=True)
    payment_provider: PaymentProvider = Field(..., alias="payment_provider")
    event_type: str = Field(..., min_length=3, max_length=100)
    event_id: Optional[str] = Field(None, index=True)
    
    # Webhook data
    payload: Dict[str, Any] = Field(...)
    headers: Optional[Dict[str, str]] = None
    
    # Processing status
    processed: bool = Field(default=False)
    processed_at: Optional[datetime] = None
    processing_attempts: int = Field(default=0, ge=0)
    
    # Related entities
    payment_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="payment_id")
    order_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="order_id")
    
    # Error handling
    error_message: Optional[str] = None
    retry_count: int = Field(default=0, ge=0)
    max_retries: int = Field(default=3, ge=0)
    
    # Verification
    signature_verified: bool = Field(default=False)
    verification_error: Optional[str] = None


class PaymentMethod(base_models.CreationBaseModel):
    """Saved payment method model."""
    
    method_id: str = Field(..., unique=True, index=True)
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    
    # Method details
    method_type: str = Field(..., min_length=3, max_length=50)
    provider: PaymentProvider = Field(..., alias="provider")
    
    # Tokenized information
    provider_method_id: str = Field(..., min_length=3, max_length=200)
    last_four: Optional[str] = Field(None, min_length=4, max_length=4)
    brand: Optional[str] = None
    exp_month: Optional[int] = Field(None, ge=1, le=12)
    exp_year: Optional[int] = Field(None, ge=2023, le=2050)
    
    # Status
    is_default: bool = Field(default=False)
    is_verified: bool = Field(default=False)
    
    # Billing info
    billing_address: Optional[Dict[str, Any]] = None
    cardholder_name: Optional[str] = None
    
    # Metadata
    fingerprint: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class PaymentPlan(base_models.CreationBaseModel):
    """Subscription payment plan model."""
    
    plan_id: str = Field(..., unique=True, index=True)
    name: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=500)
    
    # Plan details
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="USD")
    interval: str = Field(...)  # monthly, yearly, weekly
    interval_count: int = Field(default=1, ge=1)
    
    # Trial period
    trial_period_days: Optional[int] = Field(None, ge=0)
    
    # Plan status
    is_active: bool = Field(default=True)
    
    # Metadata
    metadata: Optional[Dict[str, Any]] = None


class PaymentSubscription(base_models.CreationBaseModel):
    """Payment subscription model."""
    
    subscription_id: str = Field(..., unique=True, index=True)
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    plan_id: model_fuctions.PyObjectId = Field(..., alias="plan_id")
    
    # Subscription details
    status: str = Field(default="active")  # active, cancelled, past_due, unpaid
    current_period_start: datetime = Field(default_factory=datetime.utcnow)
    current_period_end: datetime
    
    # Trial information
    trial_start: Optional[datetime] = None
    trial_end: Optional[datetime] = None
    
    # Payment details
    payment_method_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="payment_method_id")
    latest_invoice_id: Optional[str] = None
    
    # Cancellation
    cancel_at_period_end: bool = Field(default=False)
    cancelled_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    
    # Metadata
    metadata: Optional[Dict[str, Any]] = None


class PaymentInvoice(base_models.CreationBaseModel):
    """Payment invoice model."""
    
    invoice_id: str = Field(..., unique=True, index=True)
    subscription_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="subscription_id")
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    
    # Invoice details
    amount_due: Decimal = Field(..., decimal_places=2)
    amount_paid: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    currency: str = Field(default="USD")
    status: str = Field(default="draft")  # draft, open, paid, void, uncollectible
    
    # Dates
    invoice_date: datetime = Field(default_factory=datetime.utcnow)
    due_date: datetime
    period_start: datetime
    period_end: datetime
    
    # Payment details
    payment_intent_id: Optional[str] = None
    payment_attempt_count: int = Field(default=0)
    next_payment_attempt: Optional[datetime] = None
    
    # Line items
    line_items: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Metadata
    metadata: Optional[Dict[str, Any]] = None


class PaymentDispute(base_models.CreationBaseModel):
    """Payment dispute model."""
    
    dispute_id: str = Field(..., unique=True, index=True)
    payment_id: model_fuctions.PyObjectId = Field(..., alias="payment_id")
    
    # Dispute details
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="USD")
    status: str = Field(default="warning_needs_response")
    reason: str = Field(...)
    
    # Evidence
    evidence: Optional[Dict[str, Any]] = None
    evidence_details: Optional[Dict[str, Any]] = None
    
    # Dates
    created: datetime = Field(default_factory=datetime.utcnow)
    evidence_due_by: Optional[datetime] = None
    
    # Provider details
    external_dispute_id: Optional[str] = None
    network_reason_code: Optional[str] = None
    
    # Metadata
    metadata: Optional[Dict[str, Any]] = None


class PaymentAnalytics(base_models.CreationBaseModel):
    """Payment analytics model for storing computed metrics."""
    
    date: datetime = Field(default_factory=datetime.utcnow)
    period_type: str = Field(...)  # daily, weekly, monthly, yearly
    
    # Volume metrics
    total_payments: int = Field(default=0)
    successful_payments: int = Field(default=0)
    failed_payments: int = Field(default=0)
    
    # Revenue metrics
    gross_revenue: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    net_revenue: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    refunded_amount: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    
    # Average metrics
    average_transaction_value: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    
    # Method breakdown
    payment_method_stats: Optional[Dict[str, Any]] = None
    provider_stats: Optional[Dict[str, Any]] = None
    
    # Geographic data
    country_stats: Optional[Dict[str, Any]] = None
    
    # Metadata
    metadata: Optional[Dict[str, Any]] = None


class PaymentFraudCheck(base_models.CreationBaseModel):
    """Payment fraud check model."""
    
    check_id: str = Field(..., unique=True, index=True)
    payment_id: model_fuctions.PyObjectId = Field(..., alias="payment_id")
    
    # Risk assessment
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: str = Field(...)  # low, medium, high, critical
    
    # Check results
    checks_performed: List[str] = Field(default_factory=list)
    passed_checks: List[str] = Field(default_factory=list)
    failed_checks: List[str] = Field(default_factory=list)
    
    # Fraud indicators
    fraud_indicators: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Actions taken
    action_taken: str = Field(default="none")  # none, flag, block, review
    blocked_reason: Optional[str] = None
    
    # Provider details
    fraud_service_provider: Optional[str] = None
    external_check_id: Optional[str] = None
    
    # Metadata
    raw_response: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None