from pydantic import Field, BaseModel, validator
from src.helper import model_fuctions
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal
from src.cart.models import CartStatus, CartItemStatus, PriceType


# Base response schema matching CreationBaseModel structure
class BaseCartResponseSchema(BaseModel):
    """Base response schema with common fields matching CreationBaseModel"""
    id: Optional[str] = Field(None, alias="_id", description="Unique identifier")
    is_active: Optional[bool] = Field(None, description="Active status")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None,
            Decimal: lambda v: float(v) if v else None
        }


# Cart Item Schemas
class CartItemCreateSchema(BaseModel):
    """Schema for creating a new cart item"""
    product_id: model_fuctions.PyObjectId = Field(..., description="Product reference ID")
    product_variant_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Product variant reference ID")
    quantity: int = Field(..., ge=1, le=999, description="Item quantity (1-999)")
    unit_price: Decimal = Field(..., ge=0, description="Unit price at time of adding")
    original_price: Optional[Decimal] = Field(None, ge=0, description="Original price before discounts")
    discount_amount: Optional[Decimal] = Field(Decimal('0'), ge=0, description="Discount amount")
    discount_percentage: Optional[float] = Field(None, ge=0, le=100, description="Discount percentage")
    price_type: Optional[PriceType] = Field(PriceType.REGULAR, description="Type of pricing")
    
    # Cached product information
    product_name: Optional[str] = Field(None, max_length=200, description="Product name")
    product_sku: Optional[str] = Field(None, max_length=50, description="Product SKU")
    product_image_url: Optional[str] = Field(None, description="Product image URL")
    variant_attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Variant attributes")
    
    # Customization options
    custom_attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom attributes")
    gift_wrap: Optional[bool] = Field(False, description="Gift wrap requested")
    gift_message: Optional[str] = Field(None, max_length=500, description="Gift message")
    special_instructions: Optional[str] = Field(None, max_length=1000, description="Special instructions")
    
    # Tracking
    added_from_source: Optional[str] = Field(None, description="Source where item was added")
    vendor_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Vendor ID")
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v < 1 or v > 999:
            raise ValueError('Quantity must be between 1 and 999')
        return v
    
    @validator('discount_percentage')
    def validate_discount_percentage(cls, v):
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class CartItemUpdateSchema(BaseModel):
    """Schema for updating cart item"""
    quantity: Optional[int] = Field(None, ge=1, le=999, description="Updated quantity")
    unit_price: Optional[Decimal] = Field(None, ge=0, description="Updated unit price")
    discount_amount: Optional[Decimal] = Field(None, ge=0, description="Updated discount amount")
    discount_percentage: Optional[float] = Field(None, ge=0, le=100, description="Updated discount percentage")
    custom_attributes: Optional[Dict[str, Any]] = Field(None, description="Updated custom attributes")
    gift_wrap: Optional[bool] = Field(None, description="Updated gift wrap status")
    gift_message: Optional[str] = Field(None, max_length=500, description="Updated gift message")
    special_instructions: Optional[str] = Field(None, max_length=1000, description="Updated special instructions")
    status: Optional[CartItemStatus] = Field(None, description="Updated item status")


class CartItemResponseSchema(BaseCartResponseSchema):
    """Schema for cart item response"""
    cart_item_id: Optional[str] = Field(None, description="Cart item ID")
    product_id: model_fuctions.PyObjectId = Field(..., description="Product ID")
    product_variant_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Product variant ID")
    quantity: int = Field(..., description="Item quantity")
    unit_price: Decimal = Field(..., description="Unit price")
    original_price: Optional[Decimal] = Field(None, description="Original price")
    discount_amount: Decimal = Field(default=Decimal('0'), description="Discount amount")
    discount_percentage: Optional[float] = Field(None, description="Discount percentage")
    price_type: PriceType = Field(default=PriceType.REGULAR, description="Price type")
    
    # Cached product information
    product_name: Optional[str] = Field(None, description="Product name")
    product_sku: Optional[str] = Field(None, description="Product SKU")
    product_image_url: Optional[str] = Field(None, description="Product image")
    variant_attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Variant attributes")
    
    # Item status and availability
    status: CartItemStatus = Field(default=CartItemStatus.ACTIVE, description="Item status")
    stock_quantity: Optional[int] = Field(None, description="Available stock")
    availability_checked_at: Optional[datetime] = Field(None, description="Last availability check")
    
    # Customization
    custom_attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom attributes")
    gift_wrap: bool = Field(default=False, description="Gift wrap requested")
    gift_message: Optional[str] = Field(None, description="Gift message")
    special_instructions: Optional[str] = Field(None, description="Special instructions")
    
    # Calculated fields
    item_total: Optional[Decimal] = Field(None, description="Total price for this item")
    savings: Optional[Decimal] = Field(None, description="Total savings on this item")
    
    # Vendor info
    vendor_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Vendor ID")


# Cart Schemas
class CartCreateSchema(BaseModel):
    """Schema for creating a new cart"""
    user_id: Optional[model_fuctions.PyObjectId] = Field(None, description="User ID")
    session_id: Optional[str] = Field(None, description="Session ID for guest carts")
    items: Optional[List[CartItemCreateSchema]] = Field(default_factory=list, description="Initial cart items")
    
    # Shipping preferences
    shipping_address_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Shipping address ID")
    delivery_instructions: Optional[str] = Field(None, max_length=500, description="Delivery instructions")
    preferred_delivery_date: Optional[datetime] = Field(None, description="Preferred delivery date")
    
    # Source tracking
    source: Optional[str] = Field(None, description="Cart creation source")
    device_info: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Device info")
    utm_parameters: Optional[Dict[str, str]] = Field(default_factory=dict, description="UTM parameters")
    
    # Currency
    currency: Optional[str] = Field("USD", max_length=3, description="Currency code")
    
    @validator('currency')
    def validate_currency(cls, v):
        if v and (len(v) != 3 or not v.isalpha()):
            raise ValueError('Currency must be a 3-letter ISO code')
        return v.upper() if v else v


class CartUpdateSchema(BaseModel):
    """Schema for updating cart"""
    status: Optional[CartStatus] = Field(None, description="Cart status")
    shipping_address_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Shipping address")
    shipping_method_id: Optional[str] = Field(None, description="Shipping method")
    delivery_instructions: Optional[str] = Field(None, max_length=500, description="Delivery instructions")
    preferred_delivery_date: Optional[datetime] = Field(None, description="Preferred delivery date")
    
    # Promotions
    applied_coupons: Optional[List[str]] = Field(None, description="Applied coupons")
    loyalty_points_used: Optional[int] = Field(None, description="Loyalty points used")
    gift_card_codes: Optional[List[str]] = Field(None, description="Gift card codes")
    
    # Preferences
    marketing_opt_in: Optional[bool] = Field(None, description="Marketing opt-in")
    reminder_preferences: Optional[Dict[str, bool]] = Field(None, description="Reminder preferences")
    
    # Tax
    tax_exempt: Optional[bool] = Field(None, description="Tax exempt status")
    tax_exemption_certificate: Optional[str] = Field(None, description="Tax exemption certificate")


class CartTotalsSchema(BaseModel):
    """Schema for cart totals"""
    subtotal: Decimal = Field(..., description="Subtotal before discounts")
    total_discount: Decimal = Field(default=Decimal('0'), description="Total discount")
    total_savings: Decimal = Field(default=Decimal('0'), description="Total savings")
    tax_amount: Decimal = Field(default=Decimal('0'), description="Tax amount")
    shipping_amount: Decimal = Field(default=Decimal('0'), description="Shipping amount")
    total_amount: Decimal = Field(..., description="Final total")
    item_count: int = Field(..., description="Total item count")
    unique_item_count: int = Field(..., description="Unique item count")


class CartMetricsSchema(BaseModel):
    """Schema for cart analytics metrics"""
    first_item_added_at: Optional[datetime] = Field(None, description="First item added timestamp")
    last_modified_at: Optional[datetime] = Field(None, description="Last modification timestamp")
    items_added_count: int = Field(default=0, description="Total items added")
    items_removed_count: int = Field(default=0, description="Total items removed")
    abandonment_reminders_sent: int = Field(default=0, description="Abandonment reminders sent")
    conversion_score: Optional[float] = Field(None, description="Conversion likelihood")
    estimated_shipping_days: Optional[int] = Field(None, description="Estimated shipping time")


class CartResponseSchema(BaseCartResponseSchema):
    """Comprehensive cart response schema"""
    cart_id: Optional[str] = Field(None, description="Cart ID")
    user_id: model_fuctions.PyObjectId = Field(..., description="User ID")
    session_id: Optional[str] = Field(None, description="Session ID")
    
    # Cart items
    items: List[CartItemResponseSchema] = Field(default_factory=list, description="Cart items")
    saved_for_later_items: Optional[List[CartItemResponseSchema]] = Field(default_factory=list, description="Saved items")
    
    # Cart status
    status: CartStatus = Field(default=CartStatus.ACTIVE, description="Cart status")
    expires_at: Optional[datetime] = Field(None, description="Cart expiration")
    last_activity_at: Optional[datetime] = Field(None, description="Last activity")
    
    # Totals and metrics
    totals: Optional[CartTotalsSchema] = Field(None, description="Cart totals")
    metrics: Optional[CartMetricsSchema] = Field(None, description="Cart metrics")
    
    # Currency and location
    currency: str = Field(default="USD", description="Currency code")
    
    # Shipping
    shipping_address_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Shipping address")
    shipping_method_id: Optional[str] = Field(None, description="Shipping method")
    delivery_instructions: Optional[str] = Field(None, description="Delivery instructions")
    preferred_delivery_date: Optional[datetime] = Field(None, description="Preferred delivery date")
    
    # Promotions
    applied_coupons: List[str] = Field(default_factory=list, description="Applied coupons")
    applied_promotions: List[Dict[str, Any]] = Field(default_factory=list, description="Applied promotions")
    loyalty_points_used: int = Field(default=0, description="Loyalty points used")
    gift_card_codes: List[str] = Field(default_factory=list, description="Gift card codes")
    
    # Multi-vendor
    vendor_carts: Optional[Dict[str, List[str]]] = Field(default_factory=dict, description="Vendor grouping")
    split_shipping: bool = Field(default=False, description="Split shipping allowed")
    
    # Tracking
    source: Optional[str] = Field(None, description="Cart source")
    device_info: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Device info")
    utm_parameters: Optional[Dict[str, str]] = Field(default_factory=dict, description="UTM parameters")
    
    # Customer preferences
    marketing_opt_in: bool = Field(default=False, description="Marketing opt-in")
    reminder_preferences: Optional[Dict[str, bool]] = Field(default_factory=dict, description="Reminder preferences")
    
    # Tax
    tax_exempt: bool = Field(default=False, description="Tax exempt")
    tax_exemption_certificate: Optional[str] = Field(None, description="Tax exemption certificate")


# Specialized request/response schemas
class CartSummarySchema(BaseModel):
    """Lightweight cart summary for quick responses"""
    cart_id: Optional[str] = Field(None, description="Cart ID")
    user_id: model_fuctions.PyObjectId = Field(..., description="User ID")
    status: CartStatus = Field(default=CartStatus.ACTIVE, description="Cart status")
    item_count: int = Field(default=0, description="Total items")
    total_amount: Optional[Decimal] = Field(None, description="Cart total")
    currency: str = Field(default="USD", description="Currency")
    last_activity_at: Optional[datetime] = Field(None, description="Last activity")
    expires_at: Optional[datetime] = Field(None, description="Expiration")


class CouponApplicationSchema(BaseModel):
    """Schema for applying coupons to cart"""
    coupon_code: str = Field(..., min_length=1, max_length=50, description="Coupon code")
    
    @validator('coupon_code')
    def validate_coupon_code(cls, v):
        return v.upper().strip()


class CartMergeRequestSchema(BaseModel):
    """Schema for merging carts (e.g., guest to user cart)"""
    source_cart_id: str = Field(..., description="Source cart to merge from")
    target_cart_id: str = Field(..., description="Target cart to merge into")
    merge_strategy: Optional[str] = Field("merge_quantities", description="How to handle duplicate items")


class CartAnalyticsRequestSchema(BaseModel):
    """Schema for cart analytics requests"""
    start_date: datetime = Field(..., description="Analytics start date")
    end_date: datetime = Field(..., description="Analytics end date")
    metrics: Optional[List[str]] = Field(None, description="Specific metrics to include")
    group_by: Optional[str] = Field(None, description="Group results by (date, status, source)")
    
    @validator('end_date')
    def validate_date_range(cls, v, values):
        if 'start_date' in values and v <= values['start_date']:
            raise ValueError('End date must be after start date')
        return v


class AbandonedCartRequestSchema(BaseModel):
    """Schema for abandoned cart requests"""
    hours_inactive: Optional[int] = Field(24, ge=1, le=168, description="Hours of inactivity (1-168)")
    min_value: Optional[Decimal] = Field(None, ge=0, description="Minimum cart value")
    limit: Optional[int] = Field(100, ge=1, le=1000, description="Maximum results (1-1000)")
    

# Error response schemas
class CartErrorSchema(BaseModel):
    """Schema for cart-related errors"""
    error_code: str = Field(..., description="Error code")
    error_message: str = Field(..., description="Human-readable error message")
    error_details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }