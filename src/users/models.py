"""
Production-grade User Models Module

This module contains comprehensive user-related models for the e-commerce platform
including user profiles, addresses, preferences, security features, and multi-vendor support.

Author: System
Created: 2025
"""

from pydantic import Field, EmailStr, BaseModel, field_validator, ConfigDict
from bson import ObjectId
from typing import Optional, List, Dict, Any
from datetime import datetime
from src.helper import model_fuctions, base_models
from enum import Enum
from decimal import Decimal
import re
from phonenumbers import PhoneNumber
import phonenumbers


class UserRole(str, Enum):
    """
    Defines different user roles in the system
    CUSTOMER: Regular customer with purchasing capabilities
    VENDOR: Seller who can list and manage products
    ADMIN: System administrator with full access
    MODERATOR: Content moderator with limited admin access
    SUPPORT: Customer support representative
    """
    CUSTOMER = "customer"
    VENDOR = "vendor"
    ADMIN = "admin"
    MODERATOR = "moderator"
    SUPPORT = "support"


class AccountStatus(str, Enum):
    """
    Defines account status states
    ACTIVE: Normal active account
    INACTIVE: Temporarily deactivated
    SUSPENDED: Suspended due to violations
    PENDING_VERIFICATION: Email verification pending
    BANNED: Permanently banned account
    """
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"
    BANNED = "banned"


class Gender(str, Enum):
    """User gender options"""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class AddressType(str, Enum):
    """
    Defines different types of addresses
    HOME: Home/personal address
    WORK: Work/office address
    BILLING: Billing address for payments
    SHIPPING: Default shipping address
    OTHER: Custom address type
    """
    HOME = "home"
    WORK = "work"
    BILLING = "billing"
    SHIPPING = "shipping"
    OTHER = "other"


class PreferenceCategory(str, Enum):
    """User preference categories for personalization"""
    ELECTRONICS = "electronics"
    FASHION = "fashion"
    BOOKS = "books"
    SPORTS = "sports"
    HOME_GARDEN = "home_garden"
    BEAUTY = "beauty"
    AUTOMOTIVE = "automotive"
    TOYS_GAMES = "toys_games"


class NotificationChannel(str, Enum):
    """Available notification channels"""
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"


class Address(base_models.CreationBaseModel):
    """
    Enhanced Address model with comprehensive validation and features
    
    This model handles all types of addresses with proper validation,
    geocoding support, and delivery preferences.
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    address_id: Optional[str] = Field(None, description="Unique identifier for address")
    type: AddressType = Field(default=AddressType.HOME, description="Type of address")
    label: Optional[str] = Field(None, max_length=50, description="Custom label for address")
    
    # Address components
    first_name: str = Field(..., min_length=1, max_length=50, description="First name for delivery")
    last_name: str = Field(..., min_length=1, max_length=50, description="Last name for delivery")
    company: Optional[str] = Field(None, max_length=100, description="Company name")
    
    address_line_1: str = Field(..., min_length=3, max_length=200, description="Primary address line")
    address_line_2: Optional[str] = Field(None, max_length=200, description="Secondary address line")
    landmark: Optional[str] = Field(None, max_length=100, description="Nearby landmark")
    
    city: str = Field(..., min_length=2, max_length=100, description="City name")
    state: str = Field(..., min_length=2, max_length=100, description="State/Province")
    postal_code: str = Field(..., min_length=3, max_length=20, description="ZIP/Postal code")
    country: str = Field(default="India", min_length=2, max_length=100, description="Country")
    
    # Contact information
    phone: Optional[str] = Field(None, description="Contact phone number")
    alternative_phone: Optional[str] = Field(None, description="Alternative phone number")
    
    # Address metadata
    is_default: bool = Field(default=False, description="Default address for this type")
    is_verified: bool = Field(default=False, description="Address verification status")
    
    # Geocoding data (for delivery optimization)
    latitude: Optional[float] = Field(None, ge=-90, le=90, description="Latitude coordinate")
    longitude: Optional[float] = Field(None, ge=-180, le=180, description="Longitude coordinate")
    
    # Delivery preferences
    delivery_instructions: Optional[str] = Field(None, max_length=500, description="Special delivery instructions")
    access_code: Optional[str] = Field(None, max_length=20, description="Building/gate access code")
    
    @field_validator('phone', 'alternative_phone')
    def validate_phone(cls, v):
        """Validate phone numbers using international format"""
        if v:
            try:
                parsed = phonenumbers.parse(v, "IN")  # Default to India
                if not phonenumbers.is_valid_number(parsed):
                    raise ValueError('Invalid phone number')
                return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
            except phonenumbers.NumberParseException:
                raise ValueError('Invalid phone number format')
        return v

    @field_validator('postal_code')
    def validate_postal_code(cls, v):
        """Validate postal code format"""
        if not re.match(r'^[0-9A-Za-z\s\-]{3,20}$', v):
            raise ValueError('Invalid postal code format')
        return v.strip().upper()


class UserPreferences(BaseModel):
    """
    User preferences for personalization and notifications
    
    This model stores user preferences for content personalization,
    communication preferences, and privacy settings.
    """
    # Content preferences
    preferred_categories: List[PreferenceCategory] = Field(
        default_factory=list, 
        description="Preferred product categories"
    )
    preferred_brands: List[str] = Field(
        default_factory=list, 
        description="Preferred brands"
    )
    price_range_min: Optional[Decimal] = Field(
        None, 
        ge=0, 
        description="Minimum preferred price range"
    )
    price_range_max: Optional[Decimal] = Field(
        None, 
        ge=0, 
        description="Maximum preferred price range"
    )
    
    # Communication preferences
    email_notifications: bool = Field(default=True, description="Enable email notifications")
    sms_notifications: bool = Field(default=False, description="Enable SMS notifications")
    push_notifications: bool = Field(default=True, description="Enable push notifications")
    
    # Notification types
    order_updates: bool = Field(default=True, description="Order status notifications")
    promotional_emails: bool = Field(default=False, description="Marketing emails")
    price_alerts: bool = Field(default=False, description="Price drop alerts")
    stock_alerts: bool = Field(default=False, description="Back in stock alerts")
    
    # Privacy preferences
    profile_visibility: str = Field(default="private", description="Profile visibility setting")
    data_sharing: bool = Field(default=False, description="Allow data sharing for analytics")
    
    # Shopping preferences
    preferred_language: str = Field(default="en", description="Preferred language code")
    preferred_currency: str = Field(default="INR", description="Preferred currency")
    
    model_config = ConfigDict(
        json_encoders={Decimal: str}
    )


class SecuritySettings(BaseModel):
    """
    Security-related settings and tracking
    
    This model tracks security events, settings, and authentication methods.
    """
    # Two-factor authentication
    two_factor_enabled: bool = Field(default=False, description="2FA status")
    two_factor_method: Optional[str] = Field(None, description="2FA method (sms/app)")
    backup_codes: Optional[List[str]] = Field(None, description="2FA backup codes")
    
    # Password security
    password_last_changed: Optional[datetime] = Field(None, description="Last password change")
    failed_login_attempts: int = Field(default=0, description="Failed login attempts count")
    account_locked_until: Optional[datetime] = Field(None, description="Account lock expiry")
    
    # Session management
    active_sessions: int = Field(default=0, description="Number of active sessions")
    last_password_reset: Optional[datetime] = Field(None, description="Last password reset")
    
    # Security alerts
    suspicious_activity_detected: bool = Field(default=False, description="Suspicious activity flag")
    security_questions_set: bool = Field(default=False, description="Security questions configured")


class VendorProfile(BaseModel):
    """
    Vendor-specific profile information
    
    This model contains additional information for users who are vendors,
    including business details, verification status, and performance metrics.
    """
    # Business information
    business_name: str = Field(..., min_length=2, max_length=200, description="Legal business name")
    business_type: str = Field(..., description="Type of business (individual/company/partnership)")
    business_registration_number: Optional[str] = Field(None, description="Official registration number")
    tax_identification_number: str = Field(..., description="Tax ID/GST number")
    
    # Contact and address
    business_email: EmailStr = Field(..., description="Business contact email")
    business_phone: str = Field(..., description="Business phone number")
    business_address: Address = Field(..., description="Business address")
    
    # Verification and compliance
    verification_status: str = Field(default="pending", description="Vendor verification status")
    verification_documents: List[str] = Field(default_factory=list, description="Uploaded document URLs")
    verified_at: Optional[datetime] = Field(None, description="Verification completion date")
    verified_by: Optional[str] = Field(None, description="Admin who verified the vendor")
    
    # Performance metrics
    rating: float = Field(default=0.0, ge=0, le=5, description="Vendor rating")
    total_sales: Decimal = Field(default=Decimal("0.00"), ge=0, description="Total sales amount")
    total_orders: int = Field(default=0, ge=0, description="Total orders fulfilled")
    return_rate: float = Field(default=0.0, ge=0, le=100, description="Return rate percentage")
    
    # Financial information
    commission_rate: float = Field(default=5.0, ge=0, le=100, description="Platform commission rate")
    payout_method: Optional[str] = Field(None, description="Preferred payout method")
    bank_account_details: Optional[Dict[str, Any]] = Field(None, description="Encrypted bank details")
    
    # Store information
    store_name: str = Field(..., min_length=2, max_length=100, description="Public store name")
    store_description: Optional[str] = Field(None, max_length=1000, description="Store description")
    store_logo: Optional[str] = Field(None, description="Store logo URL")
    store_banner: Optional[str] = Field(None, description="Store banner URL")
    
    # Operational settings
    processing_time: int = Field(default=2, ge=1, le=30, description="Order processing time in days")
    shipping_policies: Optional[str] = Field(None, max_length=2000, description="Shipping policies")
    return_policy: Optional[str] = Field(None, max_length=2000, description="Return/refund policy")
    
    model_config = ConfigDict(
        json_encoders={Decimal: str}
    )


class LoginHistory(BaseModel):
    """
    User login history tracking
    
    This model tracks user login sessions for security and analytics purposes.
    """
    session_id: str = Field(..., description="Unique session identifier")
    login_timestamp: datetime = Field(default_factory=datetime.utcnow, description="Login time")
    logout_timestamp: Optional[datetime] = Field(None, description="Logout time")
    
    # Device and location information
    ip_address: str = Field(..., description="Login IP address")
    user_agent: str = Field(..., description="Browser/device user agent")
    device_type: Optional[str] = Field(None, description="Device type (mobile/desktop/tablet)")
    location: Optional[str] = Field(None, description="Approximate location")
    
    # Session details
    is_active: bool = Field(default=True, description="Session active status")
    login_method: str = Field(default="password", description="Login method used")
    
    # Security flags
    is_suspicious: bool = Field(default=False, description="Suspicious activity flag")
    risk_score: float = Field(default=0.0, ge=0, le=100, description="Login risk score")


class User(base_models.CreationBaseModel):
    """
    Enhanced User model with comprehensive features
    
    This is the main user model that includes all user-related information
    for a production-grade e-commerce platform with multi-vendor support.
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    # Basic profile information
    user_id: Optional[str] = Field(None, description="Custom user ID (auto-generated)")
    username: Optional[str] = Field(
        None, 
        min_length=3, 
        max_length=30, 
        description="Unique username"
    )
    
    # Personal information
    first_name: str = Field(..., min_length=1, max_length=50, description="First name")
    last_name: str = Field(..., min_length=1, max_length=50, description="Last name")
    display_name: Optional[str] = Field(None, max_length=100, description="Public display name")
    
    # Contact information
    email: EmailStr = Field(..., index=True, description="Primary email address")
    phone: Optional[str] = Field(None, description="Primary phone number")
    alternative_email: Optional[EmailStr] = Field(None, description="Alternative email")
    
    # Authentication
    password_hash: str = Field(..., description="Hashed password")
    
    # Profile details
    date_of_birth: Optional[datetime] = Field(None, description="Date of birth")
    gender: Optional[Gender] = Field(None, description="Gender")
    profile_image: Optional[str] = Field(None, description="Profile image URL")
    bio: Optional[str] = Field(None, max_length=500, description="User bio/description")
    
    # Account status and roles
    role: UserRole = Field(default=UserRole.CUSTOMER, description="User role in system")
    account_status: AccountStatus = Field(
        default=AccountStatus.PENDING_VERIFICATION, 
        description="Current account status"
    )
    
    # Verification and security
    email_verified: bool = Field(default=False, description="Email verification status")
    phone_verified: bool = Field(default=False, description="Phone verification status")
    email_verification_token: Optional[str] = Field(None, description="Email verification token")
    phone_verification_code: Optional[str] = Field(None, description="Phone verification code")
    
    # Relationships and addresses
    addresses: List[Address] = Field(default_factory=list, description="User addresses")
    default_shipping_address_id: Optional[str] = Field(None, description="Default shipping address ID")
    default_billing_address_id: Optional[str] = Field(None, description="Default billing address ID")
    
    # Preferences and settings
    preferences: UserPreferences = Field(
        default_factory=UserPreferences, 
        description="User preferences and settings"
    )
    security_settings: SecuritySettings = Field(
        default_factory=SecuritySettings, 
        description="Security settings and tracking"
    )
    
    # Vendor information (only for vendor users)
    vendor_profile: Optional[VendorProfile] = Field(None, description="Vendor-specific information")
    
    # Activity tracking
    last_login: Optional[datetime] = Field(None, description="Last successful login")
    last_activity: Optional[datetime] = Field(None, description="Last platform activity")
    login_count: int = Field(default=0, description="Total login count")
    
    # Platform statistics
    total_orders: int = Field(default=0, ge=0, description="Total orders placed")
    total_spent: Decimal = Field(default=Decimal("0.00"), ge=0, description="Total amount spent")
    loyalty_points: int = Field(default=0, ge=0, description="Loyalty program points")
    
    # Social features
    wishlist_items: List[str] = Field(default_factory=list, description="Wishlist product IDs")
    followed_vendors: List[str] = Field(default_factory=list, description="Followed vendor IDs")
    blocked_users: List[str] = Field(default_factory=list, description="Blocked user IDs")
    
    # Privacy and compliance
    marketing_consent: bool = Field(default=False, description="Marketing communication consent")
    data_processing_consent: bool = Field(default=True, description="Data processing consent")
    terms_accepted_version: Optional[str] = Field(None, description="Accepted terms version")
    privacy_policy_accepted_version: Optional[str] = Field(None, description="Accepted privacy policy version")
    
    # System metadata
    registration_source: Optional[str] = Field(None, description="Registration source (web/mobile/api)")
    referral_code: Optional[str] = Field(None, description="User's referral code")
    referred_by: Optional[str] = Field(None, description="Referrer user ID")
    
    class Config:
        populate_by_name = True
        json_encoders = {
            model_fuctions.PyObjectId: str,
            Decimal: str,
            datetime: lambda v: v.isoformat()
        }
        # Enable field validation
        validate_assignment = True

    @field_validator('username')
    def validate_username(cls, v):
        """Validate username format - alphanumeric and underscores only"""
        if v and not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Username must contain only letters, numbers, and underscores')
        return v

    @field_validator('phone')
    def validate_phone_number(cls, v):
        """Validate phone number format"""
        if v:
            try:
                parsed = phonenumbers.parse(v, "IN")
                if not phonenumbers.is_valid_number(parsed):
                    raise ValueError('Invalid phone number')
                return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
            except phonenumbers.NumberParseException:
                raise ValueError('Invalid phone number format')
        return v

    @field_validator('date_of_birth')
    def validate_age(cls, v):
        """Validate minimum age requirement (13 years)"""
        if v:
            today = datetime.now()
            age = today.year - v.year - ((today.month, today.day) < (v.month, v.day))
            if age < 13:
                raise ValueError('User must be at least 13 years old')
        return v

    def get_full_name(self) -> str:
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}".strip()

    def get_display_name(self) -> str:
        """Get user's display name or fallback to full name"""
        return self.display_name or self.get_full_name()

    def is_vendor(self) -> bool:
        """Check if user is a vendor"""
        return self.role == UserRole.VENDOR and self.vendor_profile is not None

    def is_admin(self) -> bool:
        """Check if user has admin privileges"""
        return self.role in [UserRole.ADMIN, UserRole.MODERATOR]

    def can_sell(self) -> bool:
        """Check if user can sell products"""
        return (self.role == UserRole.VENDOR and 
                self.vendor_profile and 
                self.vendor_profile.verification_status == "verified")

    def get_default_address(self, address_type: AddressType = AddressType.SHIPPING) -> Optional[Address]:
        """Get default address of specified type"""
        for address in self.addresses:
            if address.type == address_type and address.is_default:
                return address
        return None

    def add_loyalty_points(self, points: int) -> None:
        """Add loyalty points to user account"""
        self.loyalty_points += points

    def can_redeem_points(self, points_required: int) -> bool:
        """Check if user has enough loyalty points"""
        return self.loyalty_points >= points_required

    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={
            model_fuctions.PyObjectId: str,
            Decimal: str,
            datetime: lambda v: v.isoformat() if v else None
        },
        validate_assignment=True
    )


# Additional utility models for user operations

class UserActivity(base_models.CreationBaseModel):
    """
    User activity tracking model
    
    This model tracks various user activities for analytics and personalization.
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    user_id: str = Field(..., description="User ID")
    activity_type: str = Field(..., description="Type of activity")
    activity_data: Dict[str, Any] = Field(default_factory=dict, description="Activity metadata")
    session_id: Optional[str] = Field(None, description="Session identifier")
    ip_address: Optional[str] = Field(None, description="User IP address")
    user_agent: Optional[str] = Field(None, description="User agent string")
    
    model_config = ConfigDict(
        json_encoders={model_fuctions.PyObjectId: str}
    )


class UserNotification(base_models.CreationBaseModel):
    """
    User notification model
    
    This model manages user notifications across different channels.
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    user_id: str = Field(..., description="Target user ID")
    title: str = Field(..., max_length=200, description="Notification title")
    message: str = Field(..., max_length=1000, description="Notification message")
    
    # Notification metadata
    notification_type: str = Field(..., description="Type of notification")
    channel: NotificationChannel = Field(..., description="Delivery channel")
    priority: str = Field(default="normal", description="Notification priority")
    
    # Delivery tracking
    sent_at: Optional[datetime] = Field(None, description="Sent timestamp")
    delivered_at: Optional[datetime] = Field(None, description="Delivered timestamp")
    read_at: Optional[datetime] = Field(None, description="Read timestamp")
    
    # Status and metadata
    is_read: bool = Field(default=False, description="Read status")
    delivery_status: str = Field(default="pending", description="Delivery status")
    
    # Action and context
    action_url: Optional[str] = Field(None, description="Action URL for notification")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    model_config = ConfigDict(
        json_encoders={model_fuctions.PyObjectId: str}
    )