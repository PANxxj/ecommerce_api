from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import List, Optional, Dict, Any
from bson import ObjectId
from src.helper import model_fuctions
from .models import PaymentStatus, PaymentMethod, PaymentProvider, RefundStatus
from decimal import Decimal


class PaymentCreate(BaseModel):
    order_id: str = Field(..., min_length=24, max_length=24)
    user_id: str = Field(..., min_length=24, max_length=24)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    payment_method: PaymentMethod = Field(default=PaymentMethod.CREDIT_CARD)
    payment_provider: PaymentProvider = Field(default=PaymentProvider.STRIPE)
    payment_method_details: Optional[Dict[str, Any]] = None
    billing_address: Optional[Dict[str, Any]] = None
    payment_ip: Optional[str] = None
    payment_user_agent: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    @validator('order_id', 'user_id')
    def validate_object_ids(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    external_transaction_id: Optional[str] = None
    payment_intent_id: Optional[str] = None
    gateway_payment_id: Optional[str] = None
    processor_response: Optional[Dict[str, Any]] = None
    gateway_fee: Optional[float] = Field(None, ge=0)
    failure_reason: Optional[str] = None
    failure_code: Optional[str] = None
    risk_score: Optional[float] = Field(None, ge=0.0, le=100.0)
    fraud_check_passed: Optional[bool] = None


class PaymentResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    payment_id: str
    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    amount: Decimal
    currency: str
    status: PaymentStatus
    payment_method: PaymentMethod
    payment_provider: PaymentProvider
    transaction_id: Optional[str]
    external_transaction_id: Optional[str]
    payment_intent_id: Optional[str]
    gateway_payment_id: Optional[str]
    payment_date: Optional[datetime]
    processed_at: Optional[datetime]
    processor_response: Optional[Dict[str, Any]]
    gateway_fee: Decimal
    processing_fee: Decimal
    refunded_amount: Decimal
    refund_reason: Optional[str]
    refunded_at: Optional[datetime]
    refund_transaction_id: Optional[str]
    payment_attempts: int
    failure_reason: Optional[str]
    failure_code: Optional[str]
    payment_ip: Optional[str]
    risk_score: Optional[float]
    fraud_check_passed: bool
    billing_address: Optional[Dict[str, Any]]
    notes: Optional[str]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, Decimal: float}


class PaymentSummaryResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    payment_id: str
    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    amount: Decimal
    status: PaymentStatus
    payment_method: PaymentMethod
    payment_provider: PaymentProvider
    created_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, Decimal: float}


class PaymentIntentCreate(BaseModel):
    order_id: str = Field(..., min_length=24, max_length=24)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    payment_method: PaymentMethod = Field(default=PaymentMethod.CREDIT_CARD)
    payment_provider: PaymentProvider = Field(default=PaymentProvider.STRIPE)
    automatic_payment_methods: bool = Field(default=True)
    capture_method: str = Field(default="automatic")
    return_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    @validator('order_id')
    def validate_order_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentIntentResponse(BaseModel):
    payment_intent_id: str
    client_secret: str
    status: str
    amount: float
    currency: str
    payment_method_types: List[str]
    metadata: Optional[Dict[str, Any]]


class PaymentConfirmRequest(BaseModel):
    payment_intent_id: str = Field(..., min_length=1)
    payment_method_id: Optional[str] = None
    return_url: Optional[str] = None


class PaymentRefundCreate(BaseModel):
    payment_id: str = Field(..., min_length=24, max_length=24)
    amount: Optional[float] = Field(None, gt=0)
    reason: str = Field(..., min_length=3, max_length=500)
    refund_type: str = Field(default="partial")
    metadata: Optional[Dict[str, Any]] = None

    @validator('payment_id')
    def validate_payment_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentRefundResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    refund_id: str
    payment_id: model_fuctions.PyObjectId = Field(..., alias="payment_id")
    order_id: model_fuctions.PyObjectId = Field(..., alias="order_id")
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    amount: Decimal
    currency: str
    status: RefundStatus
    refund_reason: str
    refund_type: str
    payment_provider: PaymentProvider
    external_refund_id: Optional[str]
    provider_response: Optional[Dict[str, Any]]
    requested_at: datetime
    processed_at: Optional[datetime]
    completed_at: Optional[datetime]
    processed_by: Optional[model_fuctions.PyObjectId] = Field(None, alias="processed_by")
    failure_reason: Optional[str]
    notes: Optional[str]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, Decimal: float}


class PaymentWebhookCreate(BaseModel):
    payment_provider: PaymentProvider
    event_type: str = Field(..., min_length=1, max_length=100)
    event_id: Optional[str] = None
    payload: Dict[str, Any] = Field(...)
    headers: Optional[Dict[str, str]] = None
    signature: Optional[str] = None


class PaymentWebhookResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    webhook_id: str
    payment_provider: PaymentProvider
    event_type: str
    event_id: Optional[str]
    payload: Dict[str, Any]
    headers: Optional[Dict[str, str]]
    processed: bool
    processed_at: Optional[datetime]
    processing_attempts: int
    payment_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="payment_id")
    order_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="order_id")
    error_message: Optional[str]
    retry_count: int
    max_retries: int
    signature_verified: bool
    verification_error: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class SavedPaymentMethodCreate(BaseModel):
    method_type: str = Field(..., min_length=3, max_length=50)
    provider: PaymentProvider = Field(default=PaymentProvider.STRIPE)
    provider_method_id: str = Field(..., min_length=3, max_length=200)
    last_four: Optional[str] = Field(None, min_length=4, max_length=4)
    brand: Optional[str] = None
    exp_month: Optional[int] = Field(None, ge=1, le=12)
    exp_year: Optional[int] = Field(None, ge=2023, le=2050)
    billing_address: Optional[Dict[str, Any]] = None
    cardholder_name: Optional[str] = None
    is_default: bool = Field(default=False)
    metadata: Optional[Dict[str, Any]] = None


class SavedPaymentMethodResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    method_id: str
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    method_type: str
    provider: PaymentProvider
    provider_method_id: str
    last_four: Optional[str]
    brand: Optional[str]
    exp_month: Optional[int]
    exp_year: Optional[int]
    is_default: bool
    is_verified: bool
    billing_address: Optional[Dict[str, Any]]
    cardholder_name: Optional[str]
    fingerprint: Optional[str]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class PaymentSearchRequest(BaseModel):
    user_id: Optional[str] = Field(None, min_length=24, max_length=24)
    order_id: Optional[str] = Field(None, min_length=24, max_length=24)
    status: Optional[PaymentStatus] = None
    payment_method: Optional[PaymentMethod] = None
    payment_provider: Optional[PaymentProvider] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    min_amount: Optional[float] = Field(None, gt=0)
    max_amount: Optional[float] = Field(None, gt=0)
    external_transaction_id: Optional[str] = None
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)

    @validator('user_id', 'order_id')
    def validate_object_ids(cls, v):
        if v and not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentStatsResponse(BaseModel):
    total_payments: int
    successful_payments: int
    failed_payments: int
    pending_payments: int
    refunded_payments: int
    total_amount: float
    total_refunded: float
    average_payment_amount: float
    payment_method_breakdown: Dict[str, int]
    provider_breakdown: Dict[str, int]


class PaymentListResponse(BaseModel):
    payments: List[PaymentSummaryResponse]
    total_count: int
    page: int
    limit: int
    has_more: bool


class PaymentAnalyticsResponse(BaseModel):
    period: str
    total_payments: int
    successful_payments: int
    failed_payments: int
    total_revenue: float
    total_fees: float
    net_revenue: float
    average_payment_amount: float
    success_rate: float
    payment_method_stats: Dict[str, Dict[str, Any]]
    provider_stats: Dict[str, Dict[str, Any]]
    daily_stats: List[Dict[str, Any]]


class BulkPaymentStatusUpdate(BaseModel):
    payment_ids: List[str] = Field(..., min_items=1, max_items=100)
    status: PaymentStatus
    notes: Optional[str] = Field(None, max_length=500)

    @validator('payment_ids')
    def validate_payment_ids(cls, v):
        for payment_id in v:
            if not ObjectId.is_valid(payment_id):
                raise ValueError(f'Invalid ObjectId format: {payment_id}')
        return v


class BulkRefundRequest(BaseModel):
    payment_ids: List[str] = Field(..., min_items=1, max_items=50)
    reason: str = Field(..., min_length=10, max_length=500)
    refund_type: str = Field(default="full")

    @validator('payment_ids')
    def validate_payment_ids(cls, v):
        for payment_id in v:
            if not ObjectId.is_valid(payment_id):
                raise ValueError(f'Invalid ObjectId format: {payment_id}')
        return v


class BulkOperationResponse(BaseModel):
    successful_operations: List[str]
    failed_operations: List[Dict[str, str]]
    total_processed: int


class PaymentProviderConfig(BaseModel):
    provider: PaymentProvider
    is_enabled: bool
    api_key: Optional[str] = None
    secret_key: Optional[str] = None
    webhook_secret: Optional[str] = None
    test_mode: bool = Field(default=True)
    supported_currencies: List[str] = Field(default=["USD"])
    supported_payment_methods: List[PaymentMethod] = Field(default=[PaymentMethod.CREDIT_CARD])
    config: Optional[Dict[str, Any]] = None


class PaymentGatewayResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error_code: Optional[str] = None
    provider_response: Optional[Dict[str, Any]] = None


class PaymentVerificationRequest(BaseModel):
    payment_id: str = Field(..., min_length=24, max_length=24)
    external_transaction_id: str = Field(..., min_length=1)
    provider_response: Optional[Dict[str, Any]] = None

    @validator('payment_id')
    def validate_payment_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentVerificationResponse(BaseModel):
    payment_id: str
    is_verified: bool
    verification_status: str
    amount_matches: bool
    status_matches: bool
    details: Dict[str, Any]


# Professional payment features schemas

class PaymentPlanCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=500)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    interval: str = Field(...)  # monthly, yearly, weekly
    interval_count: int = Field(default=1, ge=1)
    trial_period_days: Optional[int] = Field(None, ge=0)
    metadata: Optional[Dict[str, Any]] = None


class PaymentPlanResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    plan_id: str
    name: str
    description: Optional[str]
    amount: Decimal
    currency: str
    interval: str
    interval_count: int
    trial_period_days: Optional[int]
    is_active: bool
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, Decimal: float}


class PaymentSubscriptionCreate(BaseModel):
    plan_id: str = Field(..., min_length=24, max_length=24)
    payment_method_id: str = Field(..., min_length=24, max_length=24)
    trial_end: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None

    @validator('plan_id', 'payment_method_id')
    def validate_object_ids(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentSubscriptionResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    subscription_id: str
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    plan_id: model_fuctions.PyObjectId = Field(..., alias="plan_id")
    status: str
    current_period_start: datetime
    current_period_end: datetime
    trial_start: Optional[datetime]
    trial_end: Optional[datetime]
    payment_method_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="payment_method_id")
    latest_invoice_id: Optional[str]
    cancel_at_period_end: bool
    cancelled_at: Optional[datetime]
    cancellation_reason: Optional[str]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class PaymentInvoiceCreate(BaseModel):
    subscription_id: Optional[str] = Field(None, min_length=24, max_length=24)
    user_id: str = Field(..., min_length=24, max_length=24)
    amount_due: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    due_date: datetime
    period_start: datetime
    period_end: datetime
    line_items: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Optional[Dict[str, Any]] = None

    @validator('subscription_id', 'user_id')
    def validate_object_ids(cls, v):
        if v and not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentInvoiceResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    invoice_id: str
    subscription_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="subscription_id")
    user_id: model_fuctions.PyObjectId = Field(..., alias="user_id")
    amount_due: Decimal
    amount_paid: Decimal
    currency: str
    status: str
    invoice_date: datetime
    due_date: datetime
    period_start: datetime
    period_end: datetime
    payment_intent_id: Optional[str]
    payment_attempt_count: int
    next_payment_attempt: Optional[datetime]
    line_items: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, Decimal: float}


class PaymentDisputeCreate(BaseModel):
    payment_id: str = Field(..., min_length=24, max_length=24)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    reason: str = Field(..., min_length=5, max_length=500)
    external_dispute_id: Optional[str] = None
    network_reason_code: Optional[str] = None
    evidence_due_by: Optional[datetime] = None
    metadata: Optional[Dict[str, Any]] = None

    @validator('payment_id')
    def validate_payment_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentDisputeResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    dispute_id: str
    payment_id: model_fuctions.PyObjectId = Field(..., alias="payment_id")
    amount: Decimal
    currency: str
    status: str
    reason: str
    evidence: Optional[Dict[str, Any]]
    evidence_details: Optional[Dict[str, Any]]
    created: datetime
    evidence_due_by: Optional[datetime]
    external_dispute_id: Optional[str]
    network_reason_code: Optional[str]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str, Decimal: float}


class PaymentFraudCheckCreate(BaseModel):
    payment_id: str = Field(..., min_length=24, max_length=24)
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: str = Field(...)  # low, medium, high, critical
    checks_performed: List[str] = Field(default_factory=list)
    passed_checks: List[str] = Field(default_factory=list)
    failed_checks: List[str] = Field(default_factory=list)
    fraud_indicators: List[Dict[str, Any]] = Field(default_factory=list)
    action_taken: str = Field(default="none")
    blocked_reason: Optional[str] = None
    fraud_service_provider: Optional[str] = None
    external_check_id: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None

    @validator('payment_id')
    def validate_payment_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentFraudCheckResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    check_id: str
    payment_id: model_fuctions.PyObjectId = Field(..., alias="payment_id")
    risk_score: float
    risk_level: str
    checks_performed: List[str]
    passed_checks: List[str]
    failed_checks: List[str]
    fraud_indicators: List[Dict[str, Any]]
    action_taken: str
    blocked_reason: Optional[str]
    fraud_service_provider: Optional[str]
    external_check_id: Optional[str]
    raw_response: Optional[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}


class PaymentRecurrenceCreate(BaseModel):
    """Create recurring payment schedule"""
    payment_method_id: str = Field(..., min_length=24, max_length=24)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    interval: str = Field(...)  # daily, weekly, monthly, yearly
    interval_count: int = Field(default=1, ge=1)
    start_date: datetime
    end_date: Optional[datetime] = None
    max_occurrences: Optional[int] = Field(None, ge=1)
    metadata: Optional[Dict[str, Any]] = None

    @validator('payment_method_id')
    def validate_payment_method_id(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class AdvancedPaymentAnalyticsRequest(BaseModel):
    """Request for advanced payment analytics"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    group_by: str = Field(default="day")  # day, week, month, year
    metrics: List[str] = Field(default=["revenue", "volume", "success_rate"])
    filters: Optional[Dict[str, Any]] = None
    compare_period: bool = Field(default=False)


class AdvancedPaymentAnalyticsResponse(BaseModel):
    """Advanced payment analytics response"""
    period: Dict[str, datetime]
    summary: Dict[str, Any]
    data_points: List[Dict[str, Any]]
    trends: Dict[str, float]
    comparison: Optional[Dict[str, Any]] = None
    insights: List[str] = Field(default_factory=list)


class PaymentRiskAssessmentRequest(BaseModel):
    """Request for payment risk assessment"""
    user_id: str = Field(..., min_length=24, max_length=24)
    amount: float = Field(..., gt=0)
    payment_method_id: str = Field(..., min_length=24, max_length=24)
    billing_address: Dict[str, str]
    device_fingerprint: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

    @validator('user_id', 'payment_method_id')
    def validate_object_ids(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError('Invalid ObjectId format')
        return v


class PaymentRiskAssessmentResponse(BaseModel):
    """Payment risk assessment response"""
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: str  # low, medium, high, critical
    decision: str  # approve, decline, review
    reasons: List[str]
    recommendations: List[str]
    additional_verification_required: bool
    fraud_indicators: List[Dict[str, Any]]


class BulkPaymentCreate(BaseModel):
    """Create multiple payments in bulk"""
    payments: List[PaymentCreate] = Field(..., min_items=1, max_items=100)
    process_async: bool = Field(default=True)
    notify_on_completion: bool = Field(default=True)


class BulkPaymentResponse(BaseModel):
    """Bulk payment creation response"""
    batch_id: str
    total_payments: int
    successful_payments: int
    failed_payments: int
    processing_status: str
    created_at: datetime
    estimated_completion: Optional[datetime] = None


class PaymentReportRequest(BaseModel):
    """Payment report generation request"""
    report_type: str = Field(...)  # transaction, reconciliation, tax, dispute
    start_date: datetime
    end_date: datetime
    format: str = Field(default="csv")  # csv, pdf, xlsx
    filters: Optional[Dict[str, Any]] = None
    include_details: bool = Field(default=True)
    group_by: Optional[str] = None


class PaymentReportResponse(BaseModel):
    """Payment report generation response"""
    report_id: str
    report_type: str
    status: str  # generating, completed, failed
    file_url: Optional[str] = None
    generated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    file_size: Optional[int] = None
    record_count: Optional[int] = None