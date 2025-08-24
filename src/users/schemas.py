"""
Production-grade User Schemas Module

This module contains comprehensive request/response schemas for user operations
with advanced validation, documentation, and security features.

Author: System
Created: 2025
"""

from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from decimal import Decimal
from src.helper import model_fuctions
from src.helper.pagination import PaginatedResponse
from .models import (
    UserRole, AccountStatus, Gender, AddressType, PreferenceCategory,
    NotificationChannel, Address, UserPreferences, SecuritySettings, VendorProfile
)


# Base schemas for common patterns
class BaseResponseSchema(BaseModel):
    """Base response schema with common fields matching CreationBaseModel"""
    id: Optional[str] = Field(None, alias="_id", description="Unique identifier")
    is_active: Optional[bool] = Field(None, description="Active status")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")

    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={
            model_fuctions.PyObjectId: str,
            datetime: lambda v: v.isoformat() if v else None,
            Decimal: str
        }
    )


# Address schemas
class AddressCreateRequest(BaseModel):
    """Request schema for creating a new address"""
    type: AddressType = Field(..., description="Type of address")
    label: Optional[str] = Field(None, max_length=50, description="Custom label")
    
    first_name: str = Field(..., min_length=1, max_length=50, description="First name")
    last_name: str = Field(..., min_length=1, max_length=50, description="Last name")
    company: Optional[str] = Field(None, max_length=100, description="Company name")
    
    address_line_1: str = Field(..., min_length=3, max_length=200, description="Primary address")
    address_line_2: Optional[str] = Field(None, max_length=200, description="Secondary address")
    landmark: Optional[str] = Field(None, max_length=100, description="Landmark")
    
    city: str = Field(..., min_length=2, max_length=100, description="City")
    state: str = Field(..., min_length=2, max_length=100, description="State")
    postal_code: str = Field(..., min_length=3, max_length=20, description="Postal code")
    country: str = Field(default="India", min_length=2, max_length=100, description="Country")
    
    phone: Optional[str] = Field(None, description="Contact phone")
    alternative_phone: Optional[str] = Field(None, description="Alternative phone")
    
    is_default: bool = Field(default=False, description="Default address for type")
    delivery_instructions: Optional[str] = Field(None, max_length=500, description="Delivery notes")
    access_code: Optional[str] = Field(None, max_length=20, description="Access code")


class AddressUpdateRequest(BaseModel):
    """Request schema for updating address information"""
    label: Optional[str] = Field(None, max_length=50)
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    company: Optional[str] = Field(None, max_length=100)
    address_line_1: Optional[str] = Field(None, min_length=3, max_length=200)
    address_line_2: Optional[str] = Field(None, max_length=200)
    landmark: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, min_length=2, max_length=100)
    state: Optional[str] = Field(None, min_length=2, max_length=100)
    postal_code: Optional[str] = Field(None, min_length=3, max_length=20)
    country: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = Field(None)
    alternative_phone: Optional[str] = Field(None)
    is_default: Optional[bool] = Field(None)
    delivery_instructions: Optional[str] = Field(None, max_length=500)
    access_code: Optional[str] = Field(None, max_length=20)


class AddressResponse(BaseResponseSchema):
    """Response schema for address information"""
    address_id: Optional[str] = Field(None, description="Address identifier")
    type: AddressType = Field(..., description="Address type")
    label: Optional[str] = Field(None, description="Custom label")
    
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    company: Optional[str] = Field(None, description="Company")
    
    address_line_1: str = Field(..., description="Primary address")
    address_line_2: Optional[str] = Field(None, description="Secondary address")
    landmark: Optional[str] = Field(None, description="Landmark")
    
    city: str = Field(..., description="City")
    state: str = Field(..., description="State")
    postal_code: str = Field(..., description="Postal code")
    country: str = Field(..., description="Country")
    
    phone: Optional[str] = Field(None, description="Phone")
    alternative_phone: Optional[str] = Field(None, description="Alternative phone")
    
    is_default: bool = Field(..., description="Default status")
    is_verified: bool = Field(default=False, description="Verification status")
    
    latitude: Optional[float] = Field(None, description="Latitude")
    longitude: Optional[float] = Field(None, description="Longitude")
    
    delivery_instructions: Optional[str] = Field(None, description="Delivery instructions")
    access_code: Optional[str] = Field(None, description="Access code")


# User preferences schemas
class UserPreferencesRequest(BaseModel):
    """Request schema for updating user preferences"""
    preferred_categories: Optional[List[PreferenceCategory]] = Field(None, description="Preferred categories")
    preferred_brands: Optional[List[str]] = Field(None, description="Preferred brands")
    price_range_min: Optional[Decimal] = Field(None, ge=0, description="Min price range")
    price_range_max: Optional[Decimal] = Field(None, ge=0, description="Max price range")
    
    email_notifications: Optional[bool] = Field(None, description="Email notifications")
    sms_notifications: Optional[bool] = Field(None, description="SMS notifications")
    push_notifications: Optional[bool] = Field(None, description="Push notifications")
    
    order_updates: Optional[bool] = Field(None, description="Order updates")
    promotional_emails: Optional[bool] = Field(None, description="Promotional emails")
    price_alerts: Optional[bool] = Field(None, description="Price alerts")
    stock_alerts: Optional[bool] = Field(None, description="Stock alerts")
    
    profile_visibility: Optional[str] = Field(None, description="Profile visibility")
    data_sharing: Optional[bool] = Field(None, description="Data sharing consent")
    
    preferred_language: Optional[str] = Field(None, description="Language preference")
    preferred_currency: Optional[str] = Field(None, description="Currency preference")


class UserPreferencesResponse(BaseModel):
    """Response schema for user preferences"""
    preferred_categories: List[PreferenceCategory] = Field(default_factory=list)
    preferred_brands: List[str] = Field(default_factory=list)
    price_range_min: Optional[Decimal] = Field(None)
    price_range_max: Optional[Decimal] = Field(None)
    
    email_notifications: bool = Field(default=True)
    sms_notifications: bool = Field(default=False)
    push_notifications: bool = Field(default=True)
    
    order_updates: bool = Field(default=True)
    promotional_emails: bool = Field(default=False)
    price_alerts: bool = Field(default=False)
    stock_alerts: bool = Field(default=False)
    
    profile_visibility: str = Field(default="private")
    data_sharing: bool = Field(default=False)
    
    preferred_language: str = Field(default="en")
    preferred_currency: str = Field(default="INR")

    model_config = ConfigDict(json_encoders={Decimal: str})


# Vendor profile schemas
class VendorProfileCreateRequest(BaseModel):
    """Request schema for creating vendor profile"""
    business_name: str = Field(..., min_length=2, max_length=200, description="Business name")
    business_type: str = Field(..., description="Business type")
    business_registration_number: Optional[str] = Field(None, description="Registration number")
    tax_identification_number: str = Field(..., description="Tax ID")
    
    business_email: EmailStr = Field(..., description="Business email")
    business_phone: str = Field(..., description="Business phone")
    business_address: AddressCreateRequest = Field(..., description="Business address")
    
    store_name: str = Field(..., min_length=2, max_length=100, description="Store name")
    store_description: Optional[str] = Field(None, max_length=1000, description="Store description")
    
    processing_time: int = Field(default=2, ge=1, le=30, description="Processing time in days")
    shipping_policies: Optional[str] = Field(None, max_length=2000, description="Shipping policies")
    return_policy: Optional[str] = Field(None, max_length=2000, description="Return policy")


class VendorProfileUpdateRequest(BaseModel):
    """Request schema for updating vendor profile"""
    business_name: Optional[str] = Field(None, min_length=2, max_length=200)
    business_type: Optional[str] = Field(None)
    business_registration_number: Optional[str] = Field(None)
    tax_identification_number: Optional[str] = Field(None)
    
    business_email: Optional[EmailStr] = Field(None)
    business_phone: Optional[str] = Field(None)
    
    store_name: Optional[str] = Field(None, min_length=2, max_length=100)
    store_description: Optional[str] = Field(None, max_length=1000)
    store_logo: Optional[str] = Field(None, description="Store logo URL")
    store_banner: Optional[str] = Field(None, description="Store banner URL")
    
    processing_time: Optional[int] = Field(None, ge=1, le=30)
    shipping_policies: Optional[str] = Field(None, max_length=2000)
    return_policy: Optional[str] = Field(None, max_length=2000)


class VendorProfileResponse(BaseResponseSchema):
    """Response schema for vendor profile"""
    business_name: str = Field(..., description="Business name")
    business_type: str = Field(..., description="Business type")
    business_registration_number: Optional[str] = Field(None, description="Registration number")
    tax_identification_number: str = Field(..., description="Tax ID")
    
    business_email: EmailStr = Field(..., description="Business email")
    business_phone: str = Field(..., description="Business phone")
    business_address: AddressResponse = Field(..., description="Business address")
    
    verification_status: str = Field(..., description="Verification status")
    verified_at: Optional[datetime] = Field(None, description="Verification date")
    verified_by: Optional[str] = Field(None, description="Verified by admin")
    
    rating: float = Field(..., description="Vendor rating")
    total_sales: Decimal = Field(..., description="Total sales")
    total_orders: int = Field(..., description="Total orders")
    return_rate: float = Field(..., description="Return rate")
    
    commission_rate: float = Field(..., description="Commission rate")
    
    store_name: str = Field(..., description="Store name")
    store_description: Optional[str] = Field(None, description="Store description")
    store_logo: Optional[str] = Field(None, description="Store logo")
    store_banner: Optional[str] = Field(None, description="Store banner")
    
    processing_time: int = Field(..., description="Processing time")
    shipping_policies: Optional[str] = Field(None, description="Shipping policies")
    return_policy: Optional[str] = Field(None, description="Return policy")

    model_config = ConfigDict(json_encoders={Decimal: str})


# Main user schemas
class UserCreateRequest(BaseModel):
    """Request schema for user registration"""
    first_name: str = Field(..., min_length=1, max_length=50, description="First name")
    last_name: str = Field(..., min_length=1, max_length=50, description="Last name")
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., min_length=8, max_length=128, description="Password")
    
    username: Optional[str] = Field(None, min_length=3, max_length=30, description="Username")
    phone: Optional[str] = Field(None, description="Phone number")
    
    date_of_birth: Optional[datetime] = Field(None, description="Date of birth")
    gender: Optional[Gender] = Field(None, description="Gender")
    
    registration_source: Optional[str] = Field("web", description="Registration source")
    referral_code: Optional[str] = Field(None, description="Referral code used")
    
    marketing_consent: bool = Field(default=False, description="Marketing consent")
    terms_accepted_version: str = Field(..., description="Terms version accepted")
    privacy_policy_accepted_version: str = Field(..., description="Privacy policy version")

    @field_validator('password')
    def validate_password(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserUpdateRequest(BaseModel):
    """Request schema for updating user information"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    display_name: Optional[str] = Field(None, max_length=100)
    username: Optional[str] = Field(None, min_length=3, max_length=30)
    phone: Optional[str] = Field(None)
    alternative_email: Optional[EmailStr] = Field(None)
    date_of_birth: Optional[datetime] = Field(None)
    gender: Optional[Gender] = Field(None)
    bio: Optional[str] = Field(None, max_length=500)
    profile_image: Optional[str] = Field(None, description="Profile image URL")
    marketing_consent: Optional[bool] = Field(None)


class UserResponse(BaseResponseSchema):
    """Complete user response schema"""
    user_id: str = Field(..., description="User ID")
    username: Optional[str] = Field(None, description="Username")
    
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    display_name: Optional[str] = Field(None, description="Display name")
    
    email: EmailStr = Field(..., description="Email")
    phone: Optional[str] = Field(None, description="Phone")
    alternative_email: Optional[EmailStr] = Field(None, description="Alternative email")
    
    date_of_birth: Optional[datetime] = Field(None, description="Date of birth")
    gender: Optional[Gender] = Field(None, description="Gender")
    profile_image: Optional[str] = Field(None, description="Profile image")
    bio: Optional[str] = Field(None, description="Bio")
    
    role: UserRole = Field(..., description="User role")
    account_status: AccountStatus = Field(..., description="Account status")
    
    email_verified: bool = Field(..., description="Email verification status")
    phone_verified: bool = Field(..., description="Phone verification status")
    
    addresses: List[AddressResponse] = Field(default_factory=list, description="User addresses")
    default_shipping_address_id: Optional[str] = Field(None, description="Default shipping address")
    default_billing_address_id: Optional[str] = Field(None, description="Default billing address")
    
    preferences: UserPreferencesResponse = Field(..., description="User preferences")
    
    last_login: Optional[datetime] = Field(None, description="Last login")
    last_activity: Optional[datetime] = Field(None, description="Last activity")
    login_count: int = Field(..., description="Login count")
    
    total_orders: int = Field(..., description="Total orders")
    total_spent: Decimal = Field(..., description="Total spent")
    loyalty_points: int = Field(..., description="Loyalty points")
    
    wishlist_items: List[str] = Field(default_factory=list, description="Wishlist items")
    followed_vendors: List[str] = Field(default_factory=list, description="Followed vendors")
    
    marketing_consent: bool = Field(..., description="Marketing consent")
    referral_code: str = Field(..., description="Referral code")
    
    # Vendor profile if user is a vendor
    vendor_profile: Optional[VendorProfileResponse] = Field(None, description="Vendor profile")

    model_config = ConfigDict(json_encoders={Decimal: str})


class UserSummaryResponse(BaseModel):
    """Lightweight user response for lists"""
    id: str = Field(..., alias="_id", description="User ID")
    user_id: str = Field(..., description="Custom user ID")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    display_name: Optional[str] = Field(None, description="Display name")
    email: EmailStr = Field(..., description="Email")
    role: UserRole = Field(..., description="Role")
    account_status: AccountStatus = Field(..., description="Status")
    email_verified: bool = Field(..., description="Email verified")
    profile_image: Optional[str] = Field(None, description="Profile image")
    created_at: datetime = Field(..., description="Registration date")
    last_login: Optional[datetime] = Field(None, description="Last login")
    
    # Vendor summary if applicable
    vendor_rating: Optional[float] = Field(None, description="Vendor rating")
    vendor_verification_status: Optional[str] = Field(None, description="Vendor verification")

    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={model_fuctions.PyObjectId: str, datetime: lambda v: v.isoformat() if v else None}
    )


# Authentication schemas
class LoginRequest(BaseModel):
    """User login request"""
    email: EmailStr = Field(..., description="Email address")
    password: str = Field(..., description="Password")
    remember_me: bool = Field(default=False, description="Remember login")
    device_info: Optional[Dict[str, Any]] = Field(None, description="Device information")


class LoginResponse(BaseModel):
    """User login response"""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiry in seconds")
    user: UserSummaryResponse = Field(..., description="User information")


class PasswordChangeRequest(BaseModel):
    """Password change request"""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")
    confirm_password: str = Field(..., description="Confirm new password")

    @field_validator('confirm_password')
    def passwords_match(cls, v, info):
        if 'new_password' in info.data and v != info.data['new_password']:
            raise ValueError('Passwords do not match')
        return v


class PasswordResetRequest(BaseModel):
    """Password reset request"""
    email: EmailStr = Field(..., description="Email address")


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation"""
    token: str = Field(..., description="Reset token")
    new_password: str = Field(..., min_length=8, description="New password")
    confirm_password: str = Field(..., description="Confirm password")

    @field_validator('confirm_password')
    def passwords_match(cls, v, info):
        if 'new_password' in info.data and v != info.data['new_password']:
            raise ValueError('Passwords do not match')
        return v


# Verification schemas
class EmailVerificationRequest(BaseModel):
    """Email verification request"""
    token: str = Field(..., description="Verification token")


class PhoneVerificationRequest(BaseModel):
    """Phone verification request"""
    phone: str = Field(..., description="Phone number")


class PhoneVerificationConfirm(BaseModel):
    """Phone verification confirmation"""
    phone: str = Field(..., description="Phone number")
    code: str = Field(..., min_length=6, max_length=6, description="Verification code")


# Admin and analytics schemas
class UserAnalyticsResponse(BaseModel):
    """User analytics response"""
    registration_trends: List[Dict[str, Any]] = Field(default_factory=list)
    role_distribution: List[Dict[str, Any]] = Field(default_factory=list)
    status_breakdown: List[Dict[str, Any]] = Field(default_factory=list)
    verification_stats: Dict[str, int] = Field(default_factory=dict)
    vendor_metrics: List[Dict[str, Any]] = Field(default_factory=list)
    activity_metrics: Dict[str, Any] = Field(default_factory=dict)


class BulkUserActionRequest(BaseModel):
    """Bulk user action request"""
    user_ids: List[str] = Field(..., description="List of user IDs")
    action: str = Field(..., description="Action to perform")
    reason: Optional[str] = Field(None, description="Reason for action")


class BulkUserActionResponse(BaseModel):
    """Bulk user action response"""
    successful_users: List[str] = Field(..., description="Successfully processed users")
    failed_users: List[Dict[str, str]] = Field(..., description="Failed users with errors")
    total_processed: int = Field(..., description="Total users processed")


# Notification schemas
class NotificationResponse(BaseModel):
    """User notification response"""
    id: str = Field(..., alias="_id", description="Notification ID")
    title: str = Field(..., description="Title")
    message: str = Field(..., description="Message")
    notification_type: str = Field(..., description="Type")
    channel: NotificationChannel = Field(..., description="Channel")
    priority: str = Field(..., description="Priority")
    is_read: bool = Field(..., description="Read status")
    created_at: datetime = Field(..., description="Created at")
    action_url: Optional[str] = Field(None, description="Action URL")

    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={model_fuctions.PyObjectId: str, datetime: lambda v: v.isoformat()}
    )


# List responses
class UserListResponse(BaseModel):
    """Paginated user list response"""
    users: List[UserSummaryResponse] = Field(..., description="User list")
    total_count: int = Field(..., description="Total count")
    page: int = Field(..., description="Current page")
    per_page: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total pages")
    has_next: bool = Field(..., description="Has next page")
    has_prev: bool = Field(..., description="Has previous page")


# Type aliases for paginated responses
PaginatedUserResponse = PaginatedResponse[UserSummaryResponse]
PaginatedNotificationResponse = PaginatedResponse[NotificationResponse]