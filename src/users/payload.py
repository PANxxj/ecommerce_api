"""
User Module Payload Examples
============================

This file contains comprehensive payload examples for all user-related endpoints
including authentication, profile management, address management, vendor operations,
and administrative functions.

Each payload example includes:
- Request payload structure
- Response payload structure  
- Validation rules and constraints
- Real-world example data
- Error response examples

Author: System
Created: 2025
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal


# =============================================================================
# AUTHENTICATION PAYLOADS
# =============================================================================

class AuthenticationPayloads:
    """Payloads for user authentication endpoints"""
    
    # POST /api/v1/users/register
    REGISTER_REQUEST = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "phone": "+1234567890",
        "password": "SecurePassword123!",
        "confirm_password": "SecurePassword123!",
        "date_of_birth": "1990-05-15T00:00:00Z",
        "gender": "male",
        "marketing_consent": False,
        "terms_accepted_version": "1.0",
        "privacy_policy_accepted_version": "1.0",
        "registration_source": "web",
        "referral_code": "REF123456"
    }
    
    REGISTER_RESPONSE_SUCCESS = {
        "success": True,
        "message": "User registered successfully. Please verify your email.",
        "data": {
            "user_id": "60f7b3b3b3b3b3b3b3b3b3b3",
            "email": "john.doe@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "account_status": "pending_verification",
            "email_verified": False,
            "phone_verified": False,
            "role": "customer",
            "created_at": "2025-01-15T10:30:00Z"
        },
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer",
        "expires_in": 3600
    }
    
    # POST /api/v1/users/login
    LOGIN_REQUEST = {
        "email": "john.doe@example.com",
        "password": "SecurePassword123!",
        "remember_me": True,
        "device_info": {
            "device_type": "desktop",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "ip_address": "192.168.1.100"
        }
    }
    
    LOGIN_RESPONSE_SUCCESS = {
        "success": True,
        "message": "Login successful",
        "data": {
            "user_id": "60f7b3b3b3b3b3b3b3b3b3b3",
            "email": "john.doe@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "display_name": "John Doe",
            "role": "customer",
            "account_status": "active",
            "email_verified": True,
            "phone_verified": True,
            "profile_image": "https://example.com/profiles/john.jpg",
            "last_login": "2025-01-15T10:30:00Z",
            "preferences": {
                "preferred_language": "en",
                "preferred_currency": "USD",
                "email_notifications": True,
                "push_notifications": True
            }
        },
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "bearer",
        "expires_in": 3600
    }
    
    # POST /api/v1/users/logout
    LOGOUT_REQUEST = {
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "logout_all_devices": False
    }
    
    LOGOUT_RESPONSE = {
        "success": True,
        "message": "Logout successful"
    }
    
    # POST /api/v1/users/refresh-token
    REFRESH_TOKEN_REQUEST = {
        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    }
    
    REFRESH_TOKEN_RESPONSE = {
        "success": True,
        "message": "Token refreshed successfully",
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "expires_in": 3600
    }


# =============================================================================
# PROFILE MANAGEMENT PAYLOADS
# =============================================================================

class ProfilePayloads:
    """Payloads for user profile management endpoints"""
    
    # GET /api/v1/users/profile
    GET_PROFILE_RESPONSE = {
        "success": True,
        "data": {
            "id": "60f7b3b3b3b3b3b3b3b3b3b3",
            "user_id": "USR_001234567890",
            "username": "johndoe90",
            "first_name": "John",
            "last_name": "Doe",
            "display_name": "John Doe",
            "email": "john.doe@example.com",
            "phone": "+1234567890",
            "alternative_email": "john.personal@gmail.com",
            "date_of_birth": "1990-05-15T00:00:00Z",
            "gender": "male",
            "profile_image": "https://example.com/profiles/john.jpg",
            "bio": "Technology enthusiast and avid reader",
            "role": "customer",
            "account_status": "active",
            "email_verified": True,
            "phone_verified": True,
            "last_login": "2025-01-15T10:30:00Z",
            "last_activity": "2025-01-15T11:45:00Z",
            "login_count": 245,
            "total_orders": 15,
            "total_spent": "1250.75",
            "loyalty_points": 1875,
            "marketing_consent": False,
            "data_processing_consent": True,
            "terms_accepted_version": "1.0",
            "privacy_policy_accepted_version": "1.0",
            "registration_source": "web",
            "created_at": "2024-06-15T08:20:00Z",
            "updated_at": "2025-01-15T11:45:00Z"
        }
    }
    
    # PUT /api/v1/users/profile
    UPDATE_PROFILE_REQUEST = {
        "first_name": "John",
        "last_name": "Smith",
        "display_name": "Johnny Smith",
        "phone": "+1987654321",
        "alternative_email": "john.work@company.com",
        "date_of_birth": "1990-05-15T00:00:00Z",
        "gender": "male",
        "bio": "Senior software engineer with passion for e-commerce solutions",
        "marketing_consent": True
    }
    
    UPDATE_PROFILE_RESPONSE = {
        "success": True,
        "message": "Profile updated successfully",
        "data": {
            "id": "60f7b3b3b3b3b3b3b3b3b3b3",
            "first_name": "John",
            "last_name": "Smith",
            "display_name": "Johnny Smith",
            "updated_at": "2025-01-15T12:00:00Z"
        }
    }
    
    # POST /api/v1/users/upload-avatar
    UPLOAD_AVATAR_REQUEST = {
        "avatar_file": "base64_encoded_image_data_here...",
        "file_name": "profile_pic.jpg",
        "file_size": 512000,
        "content_type": "image/jpeg"
    }
    
    UPLOAD_AVATAR_RESPONSE = {
        "success": True,
        "message": "Profile image uploaded successfully",
        "data": {
            "profile_image_url": "https://example.com/profiles/60f7b3b3b3b3b3b3b3b3b3b3.jpg",
            "image_id": "IMG_789012345",
            "uploaded_at": "2025-01-15T12:15:00Z"
        }
    }
    
    # DELETE /api/v1/users/profile
    DELETE_PROFILE_REQUEST = {
        "password": "SecurePassword123!",
        "confirmation_text": "DELETE MY ACCOUNT",
        "reason": "No longer need the service",
        "feedback": "Great service, but switching to competitor"
    }
    
    DELETE_PROFILE_RESPONSE = {
        "success": True,
        "message": "Account deletion scheduled. You have 30 days to recover your account.",
        "data": {
            "deletion_scheduled_at": "2025-01-15T12:30:00Z",
            "recovery_deadline": "2025-02-14T12:30:00Z",
            "recovery_token": "REC_TOKEN_123456789"
        }
    }


# =============================================================================
# ADDRESS MANAGEMENT PAYLOADS
# =============================================================================

class AddressPayloads:
    """Payloads for user address management endpoints"""
    
    # GET /api/v1/users/addresses
    GET_ADDRESSES_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7b3b3b3b3b3b3b3b3b3b1",
                "address_id": "ADDR_001",
                "type": "home",
                "label": "Home Address",
                "first_name": "John",
                "last_name": "Doe",
                "company": None,
                "address_line_1": "123 Main Street",
                "address_line_2": "Apartment 4B",
                "landmark": "Near Central Park",
                "city": "New York",
                "state": "New York",
                "postal_code": "10001",
                "country": "United States",
                "phone": "+1234567890",
                "alternative_phone": None,
                "is_default": True,
                "is_verified": True,
                "latitude": 40.7128,
                "longitude": -74.0060,
                "delivery_instructions": "Leave at front door",
                "access_code": "1234",
                "created_at": "2024-06-15T08:20:00Z",
                "updated_at": "2024-12-01T10:30:00Z"
            },
            {
                "id": "60f7b3b3b3b3b3b3b3b3b3b2",
                "address_id": "ADDR_002",
                "type": "work",
                "label": "Office",
                "first_name": "John",
                "last_name": "Doe",
                "company": "Tech Solutions Inc.",
                "address_line_1": "456 Business Ave",
                "address_line_2": "Floor 12, Suite 1200",
                "landmark": "Next to Metro Station",
                "city": "New York",
                "state": "New York",
                "postal_code": "10005",
                "country": "United States",
                "phone": "+1234567891",
                "alternative_phone": "+1234567892",
                "is_default": False,
                "is_verified": False,
                "latitude": None,
                "longitude": None,
                "delivery_instructions": "Call before delivery",
                "access_code": None,
                "created_at": "2024-08-20T14:15:00Z",
                "updated_at": "2024-08-20T14:15:00Z"
            }
        ],
        "pagination": {
            "page": 1,
            "per_page": 10,
            "total": 2,
            "pages": 1
        }
    }
    
    # POST /api/v1/users/addresses
    CREATE_ADDRESS_REQUEST = {
        "type": "home",
        "label": "Primary Home",
        "first_name": "John",
        "last_name": "Doe",
        "company": None,
        "address_line_1": "789 Residential Street",
        "address_line_2": "Unit 15C",
        "landmark": "Opposite Shopping Mall",
        "city": "Los Angeles",
        "state": "California",
        "postal_code": "90210",
        "country": "United States",
        "phone": "+1555123456",
        "alternative_phone": None,
        "is_default": True,
        "delivery_instructions": "Ring doorbell twice",
        "access_code": "GATE789"
    }
    
    CREATE_ADDRESS_RESPONSE = {
        "success": True,
        "message": "Address created successfully",
        "data": {
            "id": "60f7b3b3b3b3b3b3b3b3b3b3",
            "address_id": "ADDR_003",
            "type": "home",
            "label": "Primary Home",
            "first_name": "John",
            "last_name": "Doe",
            "address_line_1": "789 Residential Street",
            "address_line_2": "Unit 15C",
            "city": "Los Angeles",
            "state": "California",
            "postal_code": "90210",
            "country": "United States",
            "is_default": True,
            "is_verified": False,
            "created_at": "2025-01-15T12:45:00Z"
        }
    }
    
    # PUT /api/v1/users/addresses/{address_id}
    UPDATE_ADDRESS_REQUEST = {
        "label": "Updated Home Address",
        "address_line_2": "Unit 20D",
        "landmark": "Near New Shopping Center",
        "phone": "+1555987654",
        "delivery_instructions": "Leave with security guard",
        "is_default": False
    }
    
    UPDATE_ADDRESS_RESPONSE = {
        "success": True,
        "message": "Address updated successfully",
        "data": {
            "id": "60f7b3b3b3b3b3b3b3b3b3b3",
            "address_id": "ADDR_003",
            "label": "Updated Home Address",
            "address_line_2": "Unit 20D",
            "updated_at": "2025-01-15T13:00:00Z"
        }
    }
    
    # DELETE /api/v1/users/addresses/{address_id}
    DELETE_ADDRESS_RESPONSE = {
        "success": True,
        "message": "Address deleted successfully"
    }
    
    # POST /api/v1/users/addresses/{address_id}/set-default
    SET_DEFAULT_ADDRESS_REQUEST = {
        "address_type": "shipping"  # or "billing"
    }
    
    SET_DEFAULT_ADDRESS_RESPONSE = {
        "success": True,
        "message": "Default address updated successfully",
        "data": {
            "address_id": "ADDR_003",
            "is_default": True,
            "type": "home"
        }
    }


# =============================================================================
# USER PREFERENCES PAYLOADS
# =============================================================================

class PreferencesPayloads:
    """Payloads for user preferences management endpoints"""
    
    # GET /api/v1/users/preferences
    GET_PREFERENCES_RESPONSE = {
        "success": True,
        "data": {
            "preferred_categories": ["electronics", "fashion", "books"],
            "preferred_brands": ["Apple", "Nike", "Samsung"],
            "price_range_min": "50.00",
            "price_range_max": "500.00",
            "email_notifications": True,
            "sms_notifications": False,
            "push_notifications": True,
            "order_updates": True,
            "promotional_emails": False,
            "price_alerts": True,
            "stock_alerts": True,
            "profile_visibility": "private",
            "data_sharing": False,
            "preferred_language": "en",
            "preferred_currency": "USD"
        }
    }
    
    # PUT /api/v1/users/preferences
    UPDATE_PREFERENCES_REQUEST = {
        "preferred_categories": ["electronics", "sports", "automotive"],
        "preferred_brands": ["Apple", "Tesla", "Adidas"],
        "price_range_min": "100.00",
        "price_range_max": "1000.00",
        "email_notifications": False,
        "sms_notifications": True,
        "promotional_emails": True,
        "price_alerts": False,
        "preferred_language": "es",
        "preferred_currency": "EUR"
    }
    
    UPDATE_PREFERENCES_RESPONSE = {
        "success": True,
        "message": "Preferences updated successfully",
        "data": {
            "preferred_categories": ["electronics", "sports", "automotive"],
            "preferred_language": "es",
            "preferred_currency": "EUR",
            "updated_at": "2025-01-15T13:15:00Z"
        }
    }
    
    # POST /api/v1/users/preferences/notification-settings
    UPDATE_NOTIFICATION_SETTINGS_REQUEST = {
        "email_notifications": True,
        "sms_notifications": False,
        "push_notifications": True,
        "order_updates": True,
        "promotional_emails": False,
        "price_alerts": True,
        "stock_alerts": True,
        "newsletter_subscription": False
    }
    
    UPDATE_NOTIFICATION_SETTINGS_RESPONSE = {
        "success": True,
        "message": "Notification settings updated successfully",
        "data": {
            "email_notifications": True,
            "push_notifications": True,
            "updated_at": "2025-01-15T13:20:00Z"
        }
    }


# =============================================================================
# SECURITY PAYLOADS
# =============================================================================

class SecurityPayloads:
    """Payloads for security-related endpoints"""
    
    # POST /api/v1/users/change-password
    CHANGE_PASSWORD_REQUEST = {
        "current_password": "OldPassword123!",
        "new_password": "NewSecurePassword456!",
        "confirm_new_password": "NewSecurePassword456!"
    }
    
    CHANGE_PASSWORD_RESPONSE = {
        "success": True,
        "message": "Password changed successfully",
        "data": {
            "password_changed_at": "2025-01-15T13:30:00Z",
            "logout_other_sessions": True
        }
    }
    
    # POST /api/v1/users/forgot-password
    FORGOT_PASSWORD_REQUEST = {
        "email": "john.doe@example.com"
    }
    
    FORGOT_PASSWORD_RESPONSE = {
        "success": True,
        "message": "Password reset instructions sent to your email",
        "data": {
            "reset_token_expires_at": "2025-01-15T14:30:00Z"
        }
    }
    
    # POST /api/v1/users/reset-password
    RESET_PASSWORD_REQUEST = {
        "reset_token": "RST_TOKEN_123456789",
        "new_password": "NewSecurePassword789!",
        "confirm_new_password": "NewSecurePassword789!"
    }
    
    RESET_PASSWORD_RESPONSE = {
        "success": True,
        "message": "Password reset successfully",
        "data": {
            "password_reset_at": "2025-01-15T14:00:00Z"
        }
    }
    
    # POST /api/v1/users/enable-2fa
    ENABLE_2FA_REQUEST = {
        "password": "SecurePassword123!",
        "method": "app"  # or "sms"
    }
    
    ENABLE_2FA_RESPONSE = {
        "success": True,
        "message": "Two-factor authentication setup initiated",
        "data": {
            "qr_code_url": "https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=otpauth://...",
            "secret_key": "JBSWY3DPEHPK3PXP",
            "backup_codes": [
                "ABC12345",
                "DEF67890",
                "GHI24680",
                "JKL13579",
                "MNO97531"
            ]
        }
    }
    
    # POST /api/v1/users/verify-2fa
    VERIFY_2FA_REQUEST = {
        "verification_code": "123456"
    }
    
    VERIFY_2FA_RESPONSE = {
        "success": True,
        "message": "Two-factor authentication enabled successfully",
        "data": {
            "two_factor_enabled": True,
            "enabled_at": "2025-01-15T14:15:00Z"
        }
    }
    
    # GET /api/v1/users/security-settings
    GET_SECURITY_SETTINGS_RESPONSE = {
        "success": True,
        "data": {
            "two_factor_enabled": True,
            "two_factor_method": "app",
            "password_last_changed": "2025-01-15T13:30:00Z",
            "failed_login_attempts": 0,
            "account_locked_until": None,
            "active_sessions": 2,
            "last_password_reset": None,
            "suspicious_activity_detected": False,
            "security_questions_set": True
        }
    }
    
    # GET /api/v1/users/login-history
    GET_LOGIN_HISTORY_RESPONSE = {
        "success": True,
        "data": [
            {
                "session_id": "SES_789012345",
                "login_timestamp": "2025-01-15T10:30:00Z",
                "logout_timestamp": None,
                "ip_address": "192.168.1.100",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "device_type": "desktop",
                "location": "New York, NY, United States",
                "is_active": True,
                "login_method": "password",
                "is_suspicious": False,
                "risk_score": 5.2
            },
            {
                "session_id": "SES_789012344",
                "login_timestamp": "2025-01-14T18:45:00Z",
                "logout_timestamp": "2025-01-14T22:30:00Z",
                "ip_address": "10.0.0.50",
                "user_agent": "iPhone Safari Mobile",
                "device_type": "mobile",
                "location": "New York, NY, United States",
                "is_active": False,
                "login_method": "password",
                "is_suspicious": False,
                "risk_score": 2.1
            }
        ],
        "pagination": {
            "page": 1,
            "per_page": 10,
            "total": 25,
            "pages": 3
        }
    }


# =============================================================================
# VENDOR MANAGEMENT PAYLOADS
# =============================================================================

class VendorPayloads:
    """Payloads for vendor-related endpoints"""
    
    # POST /api/v1/users/become-vendor
    BECOME_VENDOR_REQUEST = {
        "business_name": "Tech Gadgets Store",
        "business_type": "company",
        "business_registration_number": "REG123456789",
        "tax_identification_number": "TAX987654321",
        "business_email": "business@techgadgets.com",
        "business_phone": "+1555999888",
        "business_address": {
            "first_name": "John",
            "last_name": "Doe",
            "company": "Tech Gadgets Store",
            "address_line_1": "123 Business Boulevard",
            "address_line_2": "Suite 500",
            "city": "San Francisco",
            "state": "California",
            "postal_code": "94105",
            "country": "United States",
            "phone": "+1555999888"
        },
        "store_name": "TechGadgets Pro",
        "store_description": "Premium electronics and gadgets for tech enthusiasts",
        "processing_time": 3,
        "shipping_policies": "Free shipping on orders over $100. Express shipping available.",
        "return_policy": "30-day return policy. Items must be in original condition.",
        "bank_account_details": {
            "account_holder_name": "Tech Gadgets Store LLC",
            "bank_name": "First National Bank",
            "account_number": "****1234",
            "routing_number": "****5678"
        }
    }
    
    BECOME_VENDOR_RESPONSE = {
        "success": True,
        "message": "Vendor application submitted successfully. Verification pending.",
        "data": {
            "vendor_id": "VEN_123456789",
            "business_name": "Tech Gadgets Store",
            "store_name": "TechGadgets Pro",
            "verification_status": "pending",
            "application_submitted_at": "2025-01-15T14:30:00Z",
            "estimated_review_time": "3-5 business days"
        }
    }
    
    # GET /api/v1/users/vendor-profile
    GET_VENDOR_PROFILE_RESPONSE = {
        "success": True,
        "data": {
            "business_name": "Tech Gadgets Store",
            "business_type": "company",
            "business_registration_number": "REG123456789",
            "tax_identification_number": "TAX987654321",
            "business_email": "business@techgadgets.com",
            "business_phone": "+1555999888",
            "verification_status": "verified",
            "verified_at": "2025-01-10T16:20:00Z",
            "verified_by": "admin_user_001",
            "rating": 4.7,
            "total_sales": "15750.25",
            "total_orders": 142,
            "return_rate": 3.2,
            "commission_rate": 5.0,
            "store_name": "TechGadgets Pro",
            "store_description": "Premium electronics and gadgets for tech enthusiasts",
            "store_logo": "https://example.com/logos/techgadgets.jpg",
            "store_banner": "https://example.com/banners/techgadgets_banner.jpg",
            "processing_time": 3,
            "shipping_policies": "Free shipping on orders over $100. Express shipping available.",
            "return_policy": "30-day return policy. Items must be in original condition."
        }
    }
    
    # PUT /api/v1/users/vendor-profile
    UPDATE_VENDOR_PROFILE_REQUEST = {
        "store_description": "Premium electronics, gadgets, and accessories for tech enthusiasts and professionals",
        "processing_time": 2,
        "shipping_policies": "Free shipping on orders over $75. Same-day delivery available in select areas.",
        "return_policy": "45-day return policy. Items must be in original condition with all accessories.",
        "business_phone": "+1555999999"
    }
    
    UPDATE_VENDOR_PROFILE_RESPONSE = {
        "success": True,
        "message": "Vendor profile updated successfully",
        "data": {
            "store_description": "Premium electronics, gadgets, and accessories for tech enthusiasts and professionals",
            "processing_time": 2,
            "updated_at": "2025-01-15T15:00:00Z"
        }
    }
    
    # GET /api/v1/users/vendor-analytics
    GET_VENDOR_ANALYTICS_RESPONSE = {
        "success": True,
        "data": {
            "sales_summary": {
                "total_sales": "15750.25",
                "monthly_sales": "3250.50",
                "weekly_sales": "875.75",
                "daily_sales": "125.25"
            },
            "order_summary": {
                "total_orders": 142,
                "monthly_orders": 28,
                "weekly_orders": 7,
                "pending_orders": 3,
                "completed_orders": 139
            },
            "performance_metrics": {
                "rating": 4.7,
                "total_reviews": 89,
                "return_rate": 3.2,
                "fulfillment_rate": 98.5,
                "response_time_hours": 2.3
            },
            "top_products": [
                {
                    "product_id": "PROD_001",
                    "product_name": "Wireless Bluetooth Headphones",
                    "sales_count": 25,
                    "revenue": "2475.00"
                },
                {
                    "product_id": "PROD_002", 
                    "product_name": "Smartphone Case Premium",
                    "sales_count": 18,
                    "revenue": "899.10"
                }
            ]
        }
    }


# =============================================================================
# WISHLIST PAYLOADS
# =============================================================================

class WishlistPayloads:
    """Payloads for user wishlist endpoints"""
    
    # GET /api/v1/users/wishlist
    GET_WISHLIST_RESPONSE = {
        "success": True,
        "data": [
            {
                "product_id": "PROD_001",
                "product_name": "Premium Wireless Headphones",
                "product_image": "https://example.com/products/headphones.jpg",
                "current_price": "199.99",
                "original_price": "249.99",
                "discount_percentage": 20.0,
                "vendor_name": "TechStore Pro",
                "availability": "in_stock",
                "added_to_wishlist_at": "2025-01-10T14:30:00Z"
            },
            {
                "product_id": "PROD_002",
                "product_name": "Smart Fitness Watch",
                "product_image": "https://example.com/products/smartwatch.jpg",
                "current_price": "299.99",
                "original_price": "299.99",
                "discount_percentage": 0.0,
                "vendor_name": "Fitness Gear Hub",
                "availability": "out_of_stock",
                "added_to_wishlist_at": "2025-01-08T16:45:00Z"
            }
        ],
        "pagination": {
            "page": 1,
            "per_page": 10,
            "total": 2,
            "pages": 1
        }
    }
    
    # POST /api/v1/users/wishlist
    ADD_TO_WISHLIST_REQUEST = {
        "product_id": "PROD_003"
    }
    
    ADD_TO_WISHLIST_RESPONSE = {
        "success": True,
        "message": "Product added to wishlist successfully",
        "data": {
            "product_id": "PROD_003",
            "added_at": "2025-01-15T15:15:00Z"
        }
    }
    
    # DELETE /api/v1/users/wishlist/{product_id}
    REMOVE_FROM_WISHLIST_RESPONSE = {
        "success": True,
        "message": "Product removed from wishlist successfully"
    }


# =============================================================================
# ADMIN USER MANAGEMENT PAYLOADS
# =============================================================================

class AdminUserPayloads:
    """Payloads for admin user management endpoints"""
    
    # GET /api/v1/admin/users
    GET_USERS_LIST_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7b3b3b3b3b3b3b3b3b3b1",
                "user_id": "USR_001234567890",
                "username": "johndoe90",
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@example.com",
                "phone": "+1234567890",
                "role": "customer",
                "account_status": "active",
                "email_verified": True,
                "phone_verified": True,
                "total_orders": 15,
                "total_spent": "1250.75",
                "last_login": "2025-01-15T10:30:00Z",
                "created_at": "2024-06-15T08:20:00Z"
            }
        ],
        "pagination": {
            "page": 1,
            "per_page": 20,
            "total": 1250,
            "pages": 63
        },
        "filters_applied": {
            "role": "customer",
            "account_status": "active",
            "date_range": "last_30_days"
        }
    }
    
    # PUT /api/v1/admin/users/{user_id}/status
    UPDATE_USER_STATUS_REQUEST = {
        "account_status": "suspended",
        "reason": "Violation of terms of service",
        "admin_notes": "Multiple complaints regarding fraudulent activities",
        "notify_user": True
    }
    
    UPDATE_USER_STATUS_RESPONSE = {
        "success": True,
        "message": "User status updated successfully",
        "data": {
            "user_id": "USR_001234567890",
            "old_status": "active",
            "new_status": "suspended",
            "updated_by": "admin_001",
            "updated_at": "2025-01-15T15:30:00Z"
        }
    }
    
    # POST /api/v1/admin/users/{user_id}/verify-vendor
    VERIFY_VENDOR_REQUEST = {
        "verification_status": "verified",
        "admin_notes": "All documents verified. Business registration confirmed.",
        "commission_rate": 5.0
    }
    
    VERIFY_VENDOR_RESPONSE = {
        "success": True,
        "message": "Vendor verification completed successfully",
        "data": {
            "vendor_id": "VEN_123456789",
            "verification_status": "verified",
            "verified_at": "2025-01-15T15:45:00Z",
            "verified_by": "admin_001",
            "commission_rate": 5.0
        }
    }


# =============================================================================
# ERROR RESPONSE PAYLOADS
# =============================================================================

class ErrorPayloads:
    """Common error response payloads for user endpoints"""
    
    VALIDATION_ERROR = {
        "success": False,
        "error": "validation_error",
        "message": "Validation failed",
        "details": [
            {
                "field": "email",
                "message": "Invalid email format"
            },
            {
                "field": "password",
                "message": "Password must be at least 8 characters long"
            }
        ]
    }
    
    AUTHENTICATION_ERROR = {
        "success": False,
        "error": "authentication_failed",
        "message": "Invalid credentials",
        "code": "AUTH_001"
    }
    
    AUTHORIZATION_ERROR = {
        "success": False,
        "error": "access_denied",
        "message": "Insufficient permissions to access this resource",
        "code": "AUTH_002"
    }
    
    USER_NOT_FOUND = {
        "success": False,
        "error": "user_not_found",
        "message": "User not found",
        "code": "USER_001"
    }
    
    EMAIL_ALREADY_EXISTS = {
        "success": False,
        "error": "email_exists",
        "message": "Email address is already registered",
        "code": "USER_002"
    }
    
    ACCOUNT_SUSPENDED = {
        "success": False,
        "error": "account_suspended",
        "message": "Your account has been suspended. Please contact support.",
        "code": "USER_003"
    }
    
    RATE_LIMIT_EXCEEDED = {
        "success": False,
        "error": "rate_limit_exceeded",
        "message": "Too many requests. Please try again later.",
        "retry_after": 300
    }
    
    SERVER_ERROR = {
        "success": False,
        "error": "internal_server_error",
        "message": "An unexpected error occurred. Please try again later.",
        "code": "SRV_001"
    }


# =============================================================================
# COMPLETE ENDPOINT PAYLOAD MAPPING
# =============================================================================

USER_ENDPOINT_PAYLOADS = {
    # Authentication endpoints
    "POST /api/v1/users/register": {
        "request": AuthenticationPayloads.REGISTER_REQUEST,
        "response_success": AuthenticationPayloads.REGISTER_RESPONSE_SUCCESS,
        "response_error": ErrorPayloads.EMAIL_ALREADY_EXISTS
    },
    
    "POST /api/v1/users/login": {
        "request": AuthenticationPayloads.LOGIN_REQUEST,
        "response_success": AuthenticationPayloads.LOGIN_RESPONSE_SUCCESS,
        "response_error": ErrorPayloads.AUTHENTICATION_ERROR
    },
    
    "POST /api/v1/users/logout": {
        "request": AuthenticationPayloads.LOGOUT_REQUEST,
        "response_success": AuthenticationPayloads.LOGOUT_RESPONSE
    },
    
    "POST /api/v1/users/refresh-token": {
        "request": AuthenticationPayloads.REFRESH_TOKEN_REQUEST,
        "response_success": AuthenticationPayloads.REFRESH_TOKEN_RESPONSE
    },
    
    # Profile management endpoints
    "GET /api/v1/users/profile": {
        "response_success": ProfilePayloads.GET_PROFILE_RESPONSE,
        "response_error": ErrorPayloads.USER_NOT_FOUND
    },
    
    "PUT /api/v1/users/profile": {
        "request": ProfilePayloads.UPDATE_PROFILE_REQUEST,
        "response_success": ProfilePayloads.UPDATE_PROFILE_RESPONSE,
        "response_error": ErrorPayloads.VALIDATION_ERROR
    },
    
    "POST /api/v1/users/upload-avatar": {
        "request": ProfilePayloads.UPLOAD_AVATAR_REQUEST,
        "response_success": ProfilePayloads.UPLOAD_AVATAR_RESPONSE
    },
    
    "DELETE /api/v1/users/profile": {
        "request": ProfilePayloads.DELETE_PROFILE_REQUEST,
        "response_success": ProfilePayloads.DELETE_PROFILE_RESPONSE
    },
    
    # Address management endpoints
    "GET /api/v1/users/addresses": {
        "response_success": AddressPayloads.GET_ADDRESSES_RESPONSE
    },
    
    "POST /api/v1/users/addresses": {
        "request": AddressPayloads.CREATE_ADDRESS_REQUEST,
        "response_success": AddressPayloads.CREATE_ADDRESS_RESPONSE,
        "response_error": ErrorPayloads.VALIDATION_ERROR
    },
    
    "PUT /api/v1/users/addresses/{address_id}": {
        "request": AddressPayloads.UPDATE_ADDRESS_REQUEST,
        "response_success": AddressPayloads.UPDATE_ADDRESS_RESPONSE
    },
    
    "DELETE /api/v1/users/addresses/{address_id}": {
        "response_success": AddressPayloads.DELETE_ADDRESS_RESPONSE
    },
    
    # Preferences endpoints
    "GET /api/v1/users/preferences": {
        "response_success": PreferencesPayloads.GET_PREFERENCES_RESPONSE
    },
    
    "PUT /api/v1/users/preferences": {
        "request": PreferencesPayloads.UPDATE_PREFERENCES_REQUEST,
        "response_success": PreferencesPayloads.UPDATE_PREFERENCES_RESPONSE
    },
    
    # Security endpoints
    "POST /api/v1/users/change-password": {
        "request": SecurityPayloads.CHANGE_PASSWORD_REQUEST,
        "response_success": SecurityPayloads.CHANGE_PASSWORD_RESPONSE
    },
    
    "GET /api/v1/users/security-settings": {
        "response_success": SecurityPayloads.GET_SECURITY_SETTINGS_RESPONSE
    },
    
    "GET /api/v1/users/login-history": {
        "response_success": SecurityPayloads.GET_LOGIN_HISTORY_RESPONSE
    },
    
    # Vendor endpoints
    "POST /api/v1/users/become-vendor": {
        "request": VendorPayloads.BECOME_VENDOR_REQUEST,
        "response_success": VendorPayloads.BECOME_VENDOR_RESPONSE
    },
    
    "GET /api/v1/users/vendor-profile": {
        "response_success": VendorPayloads.GET_VENDOR_PROFILE_RESPONSE,
        "response_error": ErrorPayloads.AUTHORIZATION_ERROR
    },
    
    "GET /api/v1/users/vendor-analytics": {
        "response_success": VendorPayloads.GET_VENDOR_ANALYTICS_RESPONSE
    },
    
    # Wishlist endpoints
    "GET /api/v1/users/wishlist": {
        "response_success": WishlistPayloads.GET_WISHLIST_RESPONSE
    },
    
    "POST /api/v1/users/wishlist": {
        "request": WishlistPayloads.ADD_TO_WISHLIST_REQUEST,
        "response_success": WishlistPayloads.ADD_TO_WISHLIST_RESPONSE
    },
    
    # Admin endpoints
    "GET /api/v1/admin/users": {
        "response_success": AdminUserPayloads.GET_USERS_LIST_RESPONSE,
        "response_error": ErrorPayloads.AUTHORIZATION_ERROR
    },
    
    "PUT /api/v1/admin/users/{user_id}/status": {
        "request": AdminUserPayloads.UPDATE_USER_STATUS_REQUEST,
        "response_success": AdminUserPayloads.UPDATE_USER_STATUS_RESPONSE
    }
}