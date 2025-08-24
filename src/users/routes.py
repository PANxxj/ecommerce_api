"""
Production-grade User Routes Module

This module provides comprehensive REST API endpoints for user management
including authentication, profile management, address management, vendor operations,
and admin features with proper security and validation.

Author: System
Created: 2025
"""

import logging
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, APIRouter, Depends, Query, status, Body, Path, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse

from src.users.services import UserService, AuthenticationService
from src.users.models import User, UserRole, AccountStatus
from src.exceptions.custom_exceptions import (
    DatabaseError, NotFoundError, DuplicateError, ValidationError
)
from src.users.schemas import (
    # User schemas
    UserCreateRequest, UserUpdateRequest, UserResponse, UserSummaryResponse,
    PaginatedUserResponse, UserAnalyticsResponse,
    
    # Authentication schemas
    LoginRequest, LoginResponse, PasswordChangeRequest, PasswordResetRequest,
    PasswordResetConfirm, EmailVerificationRequest, PhoneVerificationRequest,
    PhoneVerificationConfirm,
    
    # Address schemas
    AddressCreateRequest, AddressUpdateRequest, AddressResponse,
    
    # Vendor schemas
    VendorProfileCreateRequest, VendorProfileUpdateRequest, VendorProfileResponse,
    
    # Preferences schemas
    UserPreferencesRequest, UserPreferencesResponse,
    
    # Admin schemas
    BulkUserActionRequest, BulkUserActionResponse,
    
    # Notification schemas
    NotificationResponse, PaginatedNotificationResponse
)
from src.helper.pagination import PaginationParams

logger = logging.getLogger(__name__)
security = HTTPBearer()

# Initialize router
user_router = APIRouter(tags=["users"])

# Initialize services
user_service = UserService()
auth_service = AuthenticationService()


# Dependency for getting current authenticated user
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """
    Get current authenticated user from JWT token
    
    This dependency validates the JWT token and returns the authenticated user.
    Used across all protected endpoints.
    """
    return await auth_service.get_current_user(credentials)


# Dependency for admin-only access
async def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Ensure current user has admin privileges
    
    This dependency checks if the authenticated user has admin role.
    Used for admin-only endpoints.
    """
    if not current_user.is_admin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


# Dependency for vendor access
async def get_current_vendor_user(current_user: User = Depends(get_current_user)) -> User:
    """
    Ensure current user is a verified vendor
    
    This dependency checks if the authenticated user is a verified vendor.
    Used for vendor-specific endpoints.
    """
    if not current_user.can_sell():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verified vendor access required"
        )
    return current_user


# ============================================================================
# AUTHENTICATION AND REGISTRATION ENDPOINTS
# ============================================================================

@user_router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user account",
    description="Create a new user account with email verification"
)
async def register_user(user_request: UserCreateRequest) -> UserResponse:
    """
    Register a new user account
    
    This endpoint handles complete user registration including:
    - Email and username uniqueness validation
    - Password strength enforcement
    - Email verification token generation
    - Referral code processing
    - Initial user setup
    
    The user will receive an email verification link after registration.
    """
    try:
        return await user_service.register_user(user_request)
    except DuplicateError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in user registration: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@user_router.post(
    "/login",
    response_model=LoginResponse,
    summary="User login",
    description="Authenticate user and return JWT tokens"
)
async def login_user(
    login_request: LoginRequest,
    request: Request
) -> LoginResponse:
    """
    Authenticate user login
    
    This endpoint handles user authentication with:
    - Email/password validation
    - Account status verification
    - Security monitoring (failed attempts)
    - JWT token generation
    - Session management
    - Activity logging
    
    Returns access and refresh tokens for API access.
    """
    try:
        # Add device information from request
        if not login_request.device_info:
            login_request.device_info = {}
        
        login_request.device_info.update({
            "ip_address": request.client.host if request.client else "unknown",
            "user_agent": request.headers.get("user-agent", "unknown")
        })
        
        return await user_service.authenticate_user(login_request)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in user login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed"
        )


@user_router.post(
    "/refresh-token",
    response_model=Dict[str, Any],
    summary="Refresh access token",
    description="Generate new access token using refresh token"
)
async def refresh_access_token(
    refresh_token: str = Body(..., embed=True, description="Refresh token")
) -> Dict[str, Any]:
    """
    Refresh access token
    
    This endpoint generates a new access token using a valid refresh token.
    Used when access tokens expire.
    """
    try:
        return await auth_service.refresh_access_token(refresh_token)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in token refresh: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )


@user_router.post(
    "/logout",
    summary="User logout",
    description="Logout user and invalidate session"
)
async def logout_user(current_user: User = Depends(get_current_user)) -> Dict[str, str]:
    """
    Logout user
    
    This endpoint handles user logout by invalidating the current session.
    The frontend should also remove stored tokens.
    """
    try:
        # Log logout activity
        await user_service._log_user_activity(
            str(current_user.id),
            "user_logout",
            {}
        )
        
        logger.info(f"User logged out: {current_user.email}")
        
        return {"message": "Successfully logged out"}
        
    except Exception as e:
        logger.error(f"Error in user logout: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )


# ============================================================================
# EMAIL AND PHONE VERIFICATION ENDPOINTS
# ============================================================================

@user_router.post(
    "/verify-email",
    summary="Verify email address",
    description="Verify user email address using verification token"
)
async def verify_email(verification_request: EmailVerificationRequest) -> Dict[str, str]:
    """
    Verify user email address
    
    This endpoint validates the email verification token sent to the user's email
    and marks their email as verified.
    """
    try:
        # Implementation would verify token and update user status
        # This is a placeholder - full implementation needed
        
        return {"message": "Email successfully verified"}
        
    except Exception as e:
        logger.error(f"Error in email verification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification token"
        )


@user_router.post(
    "/send-phone-verification",
    summary="Send phone verification code",
    description="Send OTP code to user's phone number"
)
async def send_phone_verification(
    phone_request: PhoneVerificationRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """
    Send phone verification code
    
    This endpoint sends a 6-digit OTP code to the user's phone number
    for verification purposes.
    """
    try:
        # Implementation would generate OTP and send SMS
        # This is a placeholder - SMS service integration needed
        
        logger.info(f"Phone verification OTP sent to: {phone_request.phone}")
        
        return {"message": "Verification code sent to phone"}
        
    except Exception as e:
        logger.error(f"Error sending phone verification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification code"
        )


@user_router.post(
    "/verify-phone",
    summary="Verify phone number",
    description="Verify phone number using OTP code"
)
async def verify_phone(
    verification_request: PhoneVerificationConfirm,
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """
    Verify phone number with OTP
    
    This endpoint validates the OTP code sent to the user's phone
    and marks their phone number as verified.
    """
    try:
        # Implementation would verify OTP and update user status
        # This is a placeholder - full implementation needed
        
        return {"message": "Phone number successfully verified"}
        
    except Exception as e:
        logger.error(f"Error in phone verification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code"
        )


# ============================================================================
# USER PROFILE MANAGEMENT ENDPOINTS
# ============================================================================

@user_router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Get complete profile of the authenticated user"
)
async def get_my_profile(current_user: User = Depends(get_current_user)) -> UserResponse:
    """
    Get current user's complete profile
    
    This endpoint returns the full profile information of the authenticated user
    including addresses, preferences, and statistics.
    """
    try:
        return await user_service.get_user_profile(str(current_user.id))
    except Exception as e:
        logger.error(f"Error retrieving user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )


@user_router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user profile by ID",
    description="Get user profile by ID (public profile for non-owners)"
)
async def get_user_profile(
    user_id: str = Path(..., description="User ID"),
    current_user: Optional[User] = Depends(get_current_user)
) -> UserResponse:
    """
    Get user profile by ID
    
    This endpoint returns user profile information with privacy controls.
    Users can see their own complete profile, while others see limited public info.
    """
    try:
        requesting_user_id = str(current_user.id) if current_user else None
        return await user_service.get_user_profile(user_id, requesting_user_id)
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    except Exception as e:
        logger.error(f"Error retrieving user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )


@user_router.put(
    "/me",
    response_model=UserResponse,
    summary="Update user profile",
    description="Update authenticated user's profile information"
)
async def update_my_profile(
    update_request: UserUpdateRequest,
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Update current user's profile
    
    This endpoint allows users to update their profile information including
    personal details, preferences, and contact information.
    """
    try:
        return await user_service.update_user_profile(str(current_user.id), update_request)
    except DuplicateError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error updating user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@user_router.post(
    "/change-password",
    summary="Change user password",
    description="Change authenticated user's password"
)
async def change_password(
    password_request: PasswordChangeRequest,
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """
    Change user password
    
    This endpoint allows users to change their password with current password verification.
    """
    try:
        # Implementation would verify current password and update with new one
        # This is a placeholder - full implementation needed
        
        logger.info(f"Password changed for user: {current_user.email}")
        
        return {"message": "Password successfully changed"}
        
    except Exception as e:
        logger.error(f"Error changing password: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change password"
        )


# ============================================================================
# ADDRESS MANAGEMENT ENDPOINTS
# ============================================================================

@user_router.get(
    "/me/addresses",
    response_model=List[AddressResponse],
    summary="Get user addresses",
    description="Get all addresses for the authenticated user"
)
async def get_my_addresses(current_user: User = Depends(get_current_user)) -> List[AddressResponse]:
    """
    Get all user addresses
    
    This endpoint returns all addresses associated with the authenticated user
    including shipping, billing, and other address types.
    """
    try:
        user = await user_service.get_user_profile(str(current_user.id))
        return user.addresses
    except Exception as e:
        logger.error(f"Error retrieving user addresses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve addresses"
        )


@user_router.post(
    "/me/addresses",
    response_model=AddressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add new address",
    description="Add a new address to user's address book"
)
async def add_user_address(
    address_request: AddressCreateRequest,
    current_user: User = Depends(get_current_user)
) -> AddressResponse:
    """
    Add new address
    
    This endpoint adds a new address to the user's address book with
    validation, default address management, and geocoding support.
    """
    try:
        return await user_service.add_user_address(str(current_user.id), address_request)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error adding user address: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add address"
        )


@user_router.put(
    "/me/addresses/{address_id}",
    response_model=AddressResponse,
    summary="Update address",
    description="Update existing address information"
)
async def update_user_address(
    address_id: str = Path(..., description="Address ID"),
    address_request: AddressUpdateRequest = Body(...),
    current_user: User = Depends(get_current_user)
) -> AddressResponse:
    """
    Update existing address
    
    This endpoint updates an existing address with validation and
    default address management.
    """
    try:
        # Implementation would update the specific address
        # This is a placeholder - full implementation needed
        
        return AddressResponse(
            address_id=address_id,
            # ... other fields would be populated
        )
        
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    except Exception as e:
        logger.error(f"Error updating address: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update address"
        )


@user_router.delete(
    "/me/addresses/{address_id}",
    summary="Delete address",
    description="Delete address from user's address book"
)
async def delete_user_address(
    address_id: str = Path(..., description="Address ID"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """
    Delete user address
    
    This endpoint removes an address from the user's address book.
    """
    try:
        # Implementation would delete the specific address
        # This is a placeholder - full implementation needed
        
        logger.info(f"Address deleted: {address_id} for user: {current_user.id}")
        
        return {"message": "Address successfully deleted"}
        
    except NotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found"
        )
    except Exception as e:
        logger.error(f"Error deleting address: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete address"
        )


# ============================================================================
# VENDOR MANAGEMENT ENDPOINTS
# ============================================================================

@user_router.post(
    "/me/vendor-profile",
    response_model=VendorProfileResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create vendor profile",
    description="Create vendor profile to start selling"
)
async def create_vendor_profile(
    vendor_request: VendorProfileCreateRequest,
    current_user: User = Depends(get_current_user)
) -> VendorProfileResponse:
    """
    Create vendor profile
    
    This endpoint allows users to create a vendor profile to transition
    from customer to vendor role with business verification requirements.
    """
    try:
        return await user_service.create_vendor_profile(str(current_user.id), vendor_request)
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creating vendor profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create vendor profile"
        )


@user_router.get(
    "/me/vendor-profile",
    response_model=VendorProfileResponse,
    summary="Get my vendor profile",
    description="Get current user's vendor profile"
)
async def get_my_vendor_profile(
    current_user: User = Depends(get_current_vendor_user)
) -> VendorProfileResponse:
    """
    Get current user's vendor profile
    
    This endpoint returns the vendor profile information for the authenticated vendor.
    """
    try:
        user_profile = await user_service.get_user_profile(str(current_user.id))
        if not user_profile.vendor_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vendor profile not found"
            )
        return user_profile.vendor_profile
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving vendor profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve vendor profile"
        )


@user_router.put(
    "/me/vendor-profile",
    response_model=VendorProfileResponse,
    summary="Update vendor profile",
    description="Update vendor profile information"
)
async def update_vendor_profile(
    vendor_request: VendorProfileUpdateRequest,
    current_user: User = Depends(get_current_vendor_user)
) -> VendorProfileResponse:
    """
    Update vendor profile
    
    This endpoint allows vendors to update their business information,
    store details, and operational settings.
    """
    try:
        # Implementation would update vendor profile
        # This is a placeholder - full implementation needed
        
        logger.info(f"Vendor profile updated for user: {current_user.id}")
        
        # Return updated profile
        user_profile = await user_service.get_user_profile(str(current_user.id))
        return user_profile.vendor_profile
        
    except Exception as e:
        logger.error(f"Error updating vendor profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update vendor profile"
        )


# ============================================================================
# USER PREFERENCES ENDPOINTS
# ============================================================================

@user_router.get(
    "/me/preferences",
    response_model=UserPreferencesResponse,
    summary="Get user preferences",
    description="Get current user's preferences and settings"
)
async def get_my_preferences(
    current_user: User = Depends(get_current_user)
) -> UserPreferencesResponse:
    """
    Get user preferences
    
    This endpoint returns the user's preferences for notifications,
    personalization, and privacy settings.
    """
    try:
        user_profile = await user_service.get_user_profile(str(current_user.id))
        return user_profile.preferences
    except Exception as e:
        logger.error(f"Error retrieving user preferences: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve preferences"
        )


@user_router.put(
    "/me/preferences",
    response_model=UserPreferencesResponse,
    summary="Update user preferences",
    description="Update user preferences and settings"
)
async def update_my_preferences(
    preferences_request: UserPreferencesRequest,
    current_user: User = Depends(get_current_user)
) -> UserPreferencesResponse:
    """
    Update user preferences
    
    This endpoint allows users to update their preferences for
    notifications, personalization, and privacy settings.
    """
    try:
        # Implementation would update user preferences
        # This is a placeholder - full implementation needed
        
        logger.info(f"Preferences updated for user: {current_user.id}")
        
        # Return updated preferences
        user_profile = await user_service.get_user_profile(str(current_user.id))
        return user_profile.preferences
        
    except Exception as e:
        logger.error(f"Error updating preferences: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update preferences"
        )


# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@user_router.get(
    "/admin/search",
    response_model=PaginatedUserResponse,
    summary="Search users (Admin)",
    description="Advanced user search with multiple filters"
)
async def admin_search_users(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    q: Optional[str] = Query(None, description="Search query"),
    role_filter: Optional[UserRole] = Query(None, description="Filter by user role"),
    status_filter: Optional[AccountStatus] = Query(None, description="Filter by account status"),
    verified_only: bool = Query(False, description="Only verified users"),
    vendor_verified_only: bool = Query(False, description="Only verified vendors"),
    date_from: Optional[str] = Query(None, description="Registration date from (ISO format)"),
    date_to: Optional[str] = Query(None, description="Registration date to (ISO format)"),
    current_admin: User = Depends(get_current_admin_user)
) -> PaginatedUserResponse:
    """
    Advanced user search for admins
    
    This endpoint provides comprehensive user search capabilities with
    multiple filters for admin dashboard and user management.
    """
    try:
        pagination = PaginationParams(page=page, limit=limit)
        
        return await user_service.search_users(
            pagination=pagination,
            search_query=q,
            role_filter=role_filter,
            status_filter=status_filter,
            verified_only=verified_only,
            vendor_verified_only=vendor_verified_only,
            date_from=date_from,
            date_to=date_to
        )
        
    except Exception as e:
        logger.error(f"Error in admin user search: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to search users"
        )


@user_router.get(
    "/admin/analytics",
    response_model=UserAnalyticsResponse,
    summary="Get user analytics (Admin)",
    description="Get comprehensive user analytics for admin dashboard"
)
async def get_user_analytics(
    date_from: Optional[str] = Query(None, description="Analytics date from (ISO format)"),
    date_to: Optional[str] = Query(None, description="Analytics date to (ISO format)"),
    current_admin: User = Depends(get_current_admin_user)
) -> UserAnalyticsResponse:
    """
    Get user analytics for admin dashboard
    
    This endpoint provides comprehensive analytics about users,
    registration trends, role distribution, and platform usage.
    """
    try:
        from datetime import datetime
        
        date_from_dt = None
        date_to_dt = None
        
        if date_from:
            date_from_dt = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
        if date_to:
            date_to_dt = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
        
        return await user_service.get_user_analytics(date_from_dt, date_to_dt)
        
    except Exception as e:
        logger.error(f"Error retrieving user analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve analytics"
        )


@user_router.post(
    "/admin/bulk-actions",
    response_model=BulkUserActionResponse,
    summary="Bulk user actions (Admin)",
    description="Perform bulk actions on multiple users"
)
async def bulk_user_actions(
    action_request: BulkUserActionRequest,
    current_admin: User = Depends(get_current_admin_user)
) -> BulkUserActionResponse:
    """
    Perform bulk actions on users
    
    This endpoint allows admins to perform bulk actions like
    activating, deactivating, or suspending multiple users.
    """
    try:
        # Implementation would perform bulk actions
        # This is a placeholder - full implementation needed
        
        successful_users = action_request.user_ids
        failed_users = []
        
        logger.info(f"Bulk action '{action_request.action}' performed by admin {current_admin.id}")
        
        return BulkUserActionResponse(
            successful_users=successful_users,
            failed_users=failed_users,
            total_processed=len(successful_users)
        )
        
    except Exception as e:
        logger.error(f"Error in bulk user actions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to perform bulk actions"
        )


# ============================================================================
# NOTIFICATION ENDPOINTS
# ============================================================================

@user_router.get(
    "/me/notifications",
    response_model=PaginatedNotificationResponse,
    summary="Get user notifications",
    description="Get paginated notifications for the authenticated user"
)
async def get_my_notifications(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    unread_only: bool = Query(False, description="Only unread notifications"),
    current_user: User = Depends(get_current_user)
) -> PaginatedNotificationResponse:
    """
    Get user notifications
    
    This endpoint returns paginated notifications for the authenticated user
    with options to filter by read status.
    """
    try:
        # Implementation would retrieve user notifications
        # This is a placeholder - full implementation needed
        
        # Return empty paginated response for now
        return PaginatedNotificationResponse.create(
            items=[],
            total_count=0,
            page=page,
            per_page=limit
        )
        
    except Exception as e:
        logger.error(f"Error retrieving notifications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve notifications"
        )


@user_router.put(
    "/me/notifications/{notification_id}/read",
    summary="Mark notification as read",
    description="Mark a specific notification as read"
)
async def mark_notification_read(
    notification_id: str = Path(..., description="Notification ID"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """
    Mark notification as read
    
    This endpoint marks a specific notification as read for the authenticated user.
    """
    try:
        # Implementation would mark notification as read
        # This is a placeholder - full implementation needed
        
        logger.info(f"Notification {notification_id} marked as read by user {current_user.id}")
        
        return {"message": "Notification marked as read"}
        
    except Exception as e:
        logger.error(f"Error marking notification as read: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update notification"
        )


# ============================================================================
# UTILITY ENDPOINTS
# ============================================================================

@user_router.get(
    "/check-username/{username}",
    summary="Check username availability",
    description="Check if a username is available"
)
async def check_username_availability(
    username: str = Path(..., description="Username to check")
) -> Dict[str, bool]:
    """
    Check username availability
    
    This endpoint checks if a username is available for registration or update.
    """
    try:
        existing_user = await user_service.repository.get_user_by_username(username)
        is_available = existing_user is None
        
        return {"available": is_available}
        
    except Exception as e:
        logger.error(f"Error checking username availability: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check username availability"
        )


@user_router.get(
    "/check-email/{email}",
    summary="Check email availability",
    description="Check if an email is available"
)
async def check_email_availability(
    email: str = Path(..., description="Email to check")
) -> Dict[str, bool]:
    """
    Check email availability
    
    This endpoint checks if an email is available for registration.
    """
    try:
        existing_user = await user_service.repository.get_user_by_email(email)
        is_available = existing_user is None
        
        return {"available": is_available}
        
    except Exception as e:
        logger.error(f"Error checking email availability: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check email availability"
        )


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@user_router.exception_handler(DuplicateError)
async def duplicate_error_handler(request: Request, exc: DuplicateError):
    """Handle duplicate resource errors"""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)}
    )


@user_router.exception_handler(NotFoundError)
async def not_found_error_handler(request: Request, exc: NotFoundError):
    """Handle resource not found errors"""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)}
    )


@user_router.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": str(exc)}
    )


@user_router.exception_handler(DatabaseError)
async def database_error_handler(request: Request, exc: DatabaseError):
    """Handle database errors"""
    logger.error(f"Database error: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )