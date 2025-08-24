from pydantic import BaseModel, Field, validator
from src.helper import model_fuctions, base_models
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
from decimal import Decimal


class CartStatus(str, Enum):
    """Cart status enumeration"""
    ACTIVE = "active"
    ABANDONED = "abandoned"
    CONVERTED = "converted"
    EXPIRED = "expired"
    SAVED_FOR_LATER = "saved_for_later"


class CartItemStatus(str, Enum):
    """Cart item status enumeration"""
    ACTIVE = "active"
    OUT_OF_STOCK = "out_of_stock"
    PRICE_CHANGED = "price_changed"
    DISCONTINUED = "discontinued"
    SAVED_FOR_LATER = "saved_for_later"


class PriceType(str, Enum):
    """Price type enumeration"""
    REGULAR = "regular"
    SALE = "sale"
    MEMBER_DISCOUNT = "member_discount"
    BULK_DISCOUNT = "bulk_discount"
    PROMOTION = "promotion"


class CartItem(base_models.CreationBaseModel):
    """
    Enhanced CartItem model with production-grade features
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    cart_item_id: Optional[str] = Field(None, description="Custom cart item ID")
    product_id: model_fuctions.PyObjectId = Field(..., description="Product reference ID")
    product_variant_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Product variant reference ID")
    quantity: int = Field(..., ge=1, le=999, description="Item quantity (1-999)")
    unit_price: Decimal = Field(..., ge=0, description="Unit price at time of adding to cart")
    original_price: Optional[Decimal] = Field(None, ge=0, description="Original price before discounts")
    discount_amount: Decimal = Field(default=Decimal('0'), ge=0, description="Discount amount applied")
    discount_percentage: Optional[float] = Field(None, ge=0, le=100, description="Discount percentage applied")
    price_type: PriceType = Field(default=PriceType.REGULAR, description="Type of pricing applied")
    
    # Product information cached for performance
    product_name: Optional[str] = Field(None, max_length=200, description="Cached product name")
    product_sku: Optional[str] = Field(None, max_length=50, description="Cached product SKU")
    product_image_url: Optional[str] = Field(None, description="Cached product image URL")
    variant_attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Variant attributes (size, color, etc.)")
    
    # Availability and inventory
    status: CartItemStatus = Field(default=CartItemStatus.ACTIVE, description="Item status")
    availability_checked_at: Optional[datetime] = Field(None, description="Last availability check timestamp")
    stock_quantity: Optional[int] = Field(None, ge=0, description="Available stock quantity")
    
    # Personalization and preferences
    custom_attributes: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom attributes for item")
    gift_wrap: bool = Field(default=False, description="Gift wrap requested")
    gift_message: Optional[str] = Field(None, max_length=500, description="Gift message")
    special_instructions: Optional[str] = Field(None, max_length=1000, description="Special handling instructions")
    
    # Tracking and analytics
    added_from_source: Optional[str] = Field(None, description="Source where item was added (web, mobile, api)")
    promotion_codes: List[str] = Field(default_factory=list, description="Applied promotion codes")
    vendor_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Vendor ID for multi-vendor support")
    
    def calculate_item_total(self) -> Decimal:
        """
        Calculate total price for this cart item
        
        Returns:
            Decimal: Total price (unit_price * quantity) - discount_amount
        """
        subtotal = self.unit_price * self.quantity
        return max(subtotal - self.discount_amount, Decimal('0'))
    
    def calculate_savings(self) -> Decimal:
        """
        Calculate total savings on this item
        
        Returns:
            Decimal: Total savings amount
        """
        if self.original_price:
            original_total = self.original_price * self.quantity
            current_total = self.calculate_item_total()
            return max(original_total - current_total, Decimal('0'))
        return self.discount_amount
    
    def is_available(self) -> bool:
        """
        Check if item is available for purchase
        
        Returns:
            bool: True if item is available
        """
        return self.status == CartItemStatus.ACTIVE and self.is_active
    
    def get_display_price(self) -> Decimal:
        """
        Get the display price (unit price after discount)
        
        Returns:
            Decimal: Display price per unit
        """
        if self.discount_amount and self.quantity > 0:
            unit_discount = self.discount_amount / self.quantity
            return max(self.unit_price - unit_discount, Decimal('0'))
        return self.unit_price
    
    @validator('quantity')
    def validate_quantity(cls, v):
        """Validate quantity is within acceptable range"""
        if v < 1:
            raise ValueError('Quantity must be at least 1')
        if v > 999:
            raise ValueError('Quantity cannot exceed 999')
        return v
    
    @validator('discount_percentage')
    def validate_discount_percentage(cls, v):
        """Validate discount percentage is within acceptable range"""
        if v is not None and (v < 0 or v > 100):
            raise ValueError('Discount percentage must be between 0 and 100')
        return v


class CartTotals(BaseModel):
    """
    Cart totals calculation model
    """
    subtotal: Decimal = Field(..., description="Subtotal before taxes and shipping")
    total_discount: Decimal = Field(default=Decimal('0'), description="Total discount amount")
    total_savings: Decimal = Field(default=Decimal('0'), description="Total savings amount")
    tax_amount: Decimal = Field(default=Decimal('0'), description="Tax amount")
    shipping_amount: Decimal = Field(default=Decimal('0'), description="Shipping amount")
    total_amount: Decimal = Field(..., description="Final total amount")
    item_count: int = Field(..., description="Total number of items")
    unique_item_count: int = Field(..., description="Number of unique items")


class CartMetrics(BaseModel):
    """
    Cart analytics and metrics
    """
    first_item_added_at: Optional[datetime] = Field(None, description="When first item was added")
    last_modified_at: Optional[datetime] = Field(None, description="Last modification timestamp")
    items_added_count: int = Field(default=0, description="Total items ever added to cart")
    items_removed_count: int = Field(default=0, description="Total items removed from cart")
    abandonment_reminders_sent: int = Field(default=0, description="Number of abandonment emails sent")
    conversion_score: Optional[float] = Field(None, description="Likelihood to convert (0-1)")
    estimated_shipping_days: Optional[int] = Field(None, description="Estimated shipping time")


class Cart(base_models.CreationBaseModel):
    """
    Enhanced Cart model with comprehensive production-grade features
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    cart_id: Optional[str] = Field(None, description="Custom cart ID (auto-generated)")
    user_id: model_fuctions.PyObjectId = Field(..., description="User reference ID")
    session_id: Optional[str] = Field(None, description="Session ID for guest carts")
    
    # Cart items and organization
    items: List[CartItem] = Field(default_factory=list, description="Items in the cart")
    saved_for_later_items: List[CartItem] = Field(default_factory=list, description="Items saved for later")
    
    # Cart status and lifecycle
    status: CartStatus = Field(default=CartStatus.ACTIVE, description="Cart status")
    expires_at: Optional[datetime] = Field(None, description="Cart expiration timestamp")
    last_activity_at: Optional[datetime] = Field(None, description="Last user activity timestamp")
    
    # Pricing and totals
    totals: Optional[CartTotals] = Field(None, description="Cart totals calculation")
    currency: str = Field(default="USD", max_length=3, description="Currency code (ISO 4217)")
    
    # Shipping and delivery
    shipping_address_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Selected shipping address")
    shipping_method_id: Optional[str] = Field(None, description="Selected shipping method")
    delivery_instructions: Optional[str] = Field(None, max_length=500, description="Delivery instructions")
    preferred_delivery_date: Optional[datetime] = Field(None, description="Preferred delivery date")
    
    # Promotions and discounts
    applied_coupons: List[str] = Field(default_factory=list, description="Applied coupon codes")
    applied_promotions: List[Dict[str, Any]] = Field(default_factory=list, description="Applied promotions")
    loyalty_points_used: int = Field(default=0, description="Loyalty points used")
    gift_card_codes: List[str] = Field(default_factory=list, description="Applied gift card codes")
    
    # Multi-vendor support
    vendor_carts: Optional[Dict[str, List[str]]] = Field(default_factory=dict, description="Items grouped by vendor")
    split_shipping: bool = Field(default=False, description="Allow split shipping from multiple vendors")
    
    # Analytics and tracking
    metrics: Optional[CartMetrics] = Field(None, description="Cart analytics metrics")
    source: Optional[str] = Field(None, description="Cart creation source (web, mobile, api)")
    device_info: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Device information")
    utm_parameters: Optional[Dict[str, str]] = Field(default_factory=dict, description="UTM tracking parameters")
    
    # Customer preferences
    marketing_opt_in: bool = Field(default=False, description="Marketing communications opt-in")
    reminder_preferences: Optional[Dict[str, bool]] = Field(default_factory=dict, description="Reminder preferences")
    
    # Tax and compliance
    tax_exempt: bool = Field(default=False, description="Tax exemption status")
    tax_exemption_certificate: Optional[str] = Field(None, description="Tax exemption certificate number")
    
    def calculate_totals(self) -> CartTotals:
        """
        Calculate comprehensive cart totals
        
        This method performs detailed calculation of cart totals including:
        - Subtotal from all active items
        - Total discounts and savings
        - Tax calculations (if applicable)
        - Final total amount
        - Item counts (total and unique)
        
        Returns:
            CartTotals: Comprehensive totals calculation
        """
        active_items = [item for item in self.items if item.is_available()]
        
        subtotal = sum(item.calculate_item_total() for item in active_items)
        total_discount = sum(item.discount_amount for item in active_items)
        total_savings = sum(item.calculate_savings() for item in active_items)
        item_count = sum(item.quantity for item in active_items)
        unique_item_count = len(active_items)
        
        # Tax calculation would be implemented based on business rules
        tax_amount = Decimal('0')  # Placeholder for tax calculation
        shipping_amount = Decimal('0')  # Placeholder for shipping calculation
        
        total_amount = subtotal + tax_amount + shipping_amount
        
        totals = CartTotals(
            subtotal=subtotal,
            total_discount=total_discount,
            total_savings=total_savings,
            tax_amount=tax_amount,
            shipping_amount=shipping_amount,
            total_amount=total_amount,
            item_count=item_count,
            unique_item_count=unique_item_count
        )
        
        self.totals = totals
        return totals
    
    def get_items_by_vendor(self) -> Dict[str, List[CartItem]]:
        """
        Group cart items by vendor for multi-vendor support
        
        Returns:
            Dict[str, List[CartItem]]: Items grouped by vendor_id
        """
        vendor_items = {}
        for item in self.items:
            if item.is_available():
                vendor_id = str(item.vendor_id) if item.vendor_id else "default"
                if vendor_id not in vendor_items:
                    vendor_items[vendor_id] = []
                vendor_items[vendor_id].append(item)
        return vendor_items
    
    def find_item_by_product(self, product_id: str, product_variant_id: Optional[str] = None) -> Optional[CartItem]:
        """
        Find cart item by product ID and optional variant ID
        
        Args:
            product_id: Product ID to search for
            product_variant_id: Optional variant ID to match
            
        Returns:
            Optional[CartItem]: Found cart item or None
        """
        for item in self.items:
            if str(item.product_id) == product_id:
                if product_variant_id is None or str(item.product_variant_id) == product_variant_id:
                    return item
        return None
    
    def get_total_weight(self) -> float:
        """
        Calculate total weight of cart items (placeholder)
        
        Returns:
            float: Total weight in pounds/kg (would need product weight data)
        """
        # Placeholder - would need product weight information
        return sum(item.quantity for item in self.items if item.is_available())
    
    def is_expired(self) -> bool:
        """
        Check if cart has expired
        
        Returns:
            bool: True if cart is expired
        """
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    def extend_expiration(self, days: int = 30) -> None:
        """
        Extend cart expiration date
        
        Args:
            days: Number of days to extend (default: 30)
        """
        self.expires_at = datetime.utcnow() + timedelta(days=days)
    
    def clear_cart(self) -> None:
        """
        Clear all items from cart while preserving cart metadata
        """
        self.items = []
        self.saved_for_later_items = []
        self.applied_coupons = []
        self.applied_promotions = []
        self.gift_card_codes = []
        self.calculate_totals()
    
    def get_abandonment_score(self) -> float:
        """
        Calculate cart abandonment likelihood score (0-1)
        
        Returns:
            float: Abandonment score (higher = more likely to abandon)
        """
        if not self.last_activity_at:
            return 0.5
        
        hours_inactive = (datetime.utcnow() - self.last_activity_at).total_seconds() / 3600
        
        # Simple abandonment scoring logic
        if hours_inactive < 1:
            return 0.1
        elif hours_inactive < 24:
            return 0.3
        elif hours_inactive < 72:
            return 0.6
        else:
            return 0.9
    
    @validator('currency')
    def validate_currency(cls, v):
        """Validate currency code format"""
        if len(v) != 3 or not v.isalpha():
            raise ValueError('Currency must be a 3-letter ISO 4217 code')
        return v.upper()
    
    def update_activity(self) -> None:
        """
        Update last activity timestamp
        """
        self.last_activity_at = datetime.utcnow()
    
    class Config:
        """Pydantic model configuration"""
        use_enum_values = True
        json_encoders = {
            Decimal: lambda v: float(v),
            datetime: lambda v: v.isoformat()
        }
