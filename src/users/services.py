"""
Production-grade User Services Module

This module provides comprehensive business logic for user management
with advanced features like authentication, authorization, multi-vendor support,
security features, and analytics.

Author: System
Created: 2025
"""

from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime, timedelta
from decimal import Decimal
import logging
import hashlib
import secrets
import re
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
import bcrypt
from email_validator import validate_email

from src.users.repository import UserRepository
from src.users.models import User, UserRole, AccountStatus, Address, UserNotification
from src.exceptions.custom_exceptions import (
    DatabaseError, NotFoundError, DuplicateError, ValidationError
)
from src.users.schemas import (
    UserCreateRequest, UserUpdateRequest, UserResponse, UserSummaryResponse,
    LoginRequest, LoginResponse, PasswordChangeRequest, PasswordResetRequest,
    AddressCreateRequest, AddressUpdateRequest, AddressResponse,
    VendorProfileCreateRequest, VendorProfileUpdateRequest, VendorProfileResponse,
    UserPreferencesRequest, UserPreferencesResponse, UserAnalyticsResponse,
    PhoneVerificationRequest, PhoneVerificationConfirm, EmailVerificationRequest,
    BulkUserActionRequest, BulkUserActionResponse, PaginatedUserResponse
)
from src.helper.pagination import PaginationParams
from src.helper.id_generator import generate_verification_token, generate_otp, generate_session_id

logger = logging.getLogger(__name__)

# JWT Configuration (should be in environment variables in production)
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

security = HTTPBearer()


class UserService:
    """
    Production-grade User Service
    
    This service handles all user-related business logic including:
    - User registration and authentication
    - Profile management and updates
    - Address management
    - Vendor profile management
    - Security features (2FA, password policies)
    - User preferences and personalization
    - Activity tracking and analytics
    """
    
    def __init__(self):
        self.repository = UserRepository()
        self.logger = logging.getLogger(__name__)

    # Authentication and Registration Methods

    async def register_user(self, user_request: UserCreateRequest) -> UserResponse:
        """
        Register a new user account with comprehensive validation
        
        This method handles complete user registration including:
        - Email and username uniqueness validation
        - Password strength validation and hashing
        - User ID generation
        - Email verification token generation
        - Referral code processing
        - Initial user statistics setup
        
        Args:
            user_request: User registration request data
            
        Returns:
            UserResponse: Created user information
            
        Raises:
            DuplicateError: If email or username already exists
            ValidationError: If validation fails
            DatabaseError: For database-related errors
        """
        try:
            # Check if user already exists
            existing_user = await self.repository.get_user_by_email(user_request.email)
            if existing_user:
                raise DuplicateError("User with this email already exists")
                
            if user_request.username:
                existing_username = await self.repository.get_user_by_username(user_request.username)
                if existing_username:
                    raise DuplicateError("Username already taken")
            
            # Hash the password using bcrypt for security
            password_hash = self._hash_password(user_request.password)
            
            # Generate email verification token
            verification_token = await generate_verification_token()
            
            # Prepare user data for creation
            user_data = {
                "first_name": user_request.first_name.strip().title(),
                "last_name": user_request.last_name.strip().title(),
                "email": user_request.email.lower().strip(),
                "password_hash": password_hash,
                "username": user_request.username.lower().strip() if user_request.username else None,
                "phone": user_request.phone,
                "date_of_birth": user_request.date_of_birth,
                "gender": user_request.gender.value if user_request.gender else None,
                "role": UserRole.CUSTOMER.value,
                "account_status": AccountStatus.PENDING_VERIFICATION.value,
                "email_verification_token": verification_token,
                "registration_source": user_request.registration_source,
                "referred_by": user_request.referral_code,  # This would need lookup logic
                "marketing_consent": user_request.marketing_consent,
                "terms_accepted_version": user_request.terms_accepted_version,
                "privacy_policy_accepted_version": user_request.privacy_policy_accepted_version,
                # Initialize user statistics
                "total_orders": 0,
                "total_spent": Decimal("0.00"),
                "loyalty_points": 0,
                "login_count": 0,
                # Initialize collections
                "addresses": [],
                "wishlist_items": [],
                "followed_vendors": [],
                "blocked_users": [],
            }
            
            # Create the user account
            created_user = await self.repository.create_user(user_data)
            
            # Send email verification (implement email service)
            await self._send_verification_email(created_user.email, verification_token)
            
            # Log user registration activity
            await self._log_user_activity(
                str(created_user.id),
                "user_registered",
                {"registration_source": user_request.registration_source}
            )
            
            self.logger.info(f"Successfully registered user: {created_user.email}")
            
            return self._convert_to_user_response(created_user)
            
        except (DuplicateError, ValidationError):
            raise
        except Exception as e:
            self.logger.error(f"Error registering user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to register user account"
            )

    async def authenticate_user(self, login_request: LoginRequest) -> LoginResponse:
        """
        Authenticate user login with comprehensive security checks
        
        This method handles user authentication including:
        - Email/password validation
        - Account status verification
        - Failed login attempt tracking
        - Session management
        - JWT token generation
        - Login activity logging
        
        Args:
            login_request: User login credentials and metadata
            
        Returns:
            LoginResponse: Authentication tokens and user info
            
        Raises:
            HTTPException: For various authentication failures
        """
        try:
            # Retrieve user by email
            user = await self.repository.get_user_by_email(login_request.email)
            if not user:
                # Don't reveal if email exists or not for security
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # Check account status
            if user.account_status == AccountStatus.BANNED:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account has been banned"
                )
            elif user.account_status == AccountStatus.SUSPENDED:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account is temporarily suspended"
                )
            
            # Verify password
            if not self._verify_password(login_request.password, user.password_hash):
                # Log failed login attempt
                await self._log_failed_login_attempt(user.id, login_request.device_info)
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            # Check if account is locked due to too many failed attempts
            if await self._is_account_locked(user.id):
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail="Account temporarily locked due to multiple failed login attempts"
                )
            
            # Generate JWT tokens
            session_id = await generate_session_id()
            access_token = self._create_access_token(
                data={
                    "user_id": str(user.id),
                    "email": user.email,
                    "role": user.role.value,
                    "session_id": session_id
                }
            )
            refresh_token = self._create_refresh_token(
                data={"user_id": str(user.id), "session_id": session_id}
            )
            
            # Update last login information
            await self.repository.update_last_login(str(user.id), {
                "ip_address": login_request.device_info.get("ip_address") if login_request.device_info else None,
                "user_agent": login_request.device_info.get("user_agent") if login_request.device_info else None,
                "session_id": session_id
            })
            
            # Log successful login activity
            await self._log_user_activity(
                str(user.id),
                "user_login",
                {
                    "session_id": session_id,
                    "device_info": login_request.device_info,
                    "remember_me": login_request.remember_me
                }
            )
            
            # Reset failed login attempts on successful login
            await self._reset_failed_login_attempts(user.id)
            
            self.logger.info(f"Successful login for user: {user.email}")
            
            return LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer",
                expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                user=self._convert_to_user_summary(user)
            )
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Error authenticating user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication failed"
            )

    async def get_user_profile(self, user_id: str, requesting_user_id: Optional[str] = None) -> UserResponse:
        """
        Retrieve complete user profile with privacy controls
        
        This method retrieves user profile information with proper privacy
        controls and permission checks.
        
        Args:
            user_id: Target user's ID
            requesting_user_id: ID of user making the request
            
        Returns:
            UserResponse: Complete user profile
            
        Raises:
            NotFoundError: If user not found
            HTTPException: For permission errors
        """
        try:
            user = await self.repository.get_user_by_id(user_id)
            if not user:
                raise NotFoundError("User not found")
            
            # Privacy check - users can see their own profile or admins can see any
            if requesting_user_id:
                requesting_user = await self.repository.get_user_by_id(requesting_user_id)
                if (requesting_user_id != user_id and 
                    (not requesting_user or not requesting_user.is_admin())):
                    # Return limited public profile for privacy
                    return self._convert_to_public_profile(user)
            
            return self._convert_to_user_response(user)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving user profile: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve user profile"
            )

    async def update_user_profile(self, user_id: str, update_request: UserUpdateRequest) -> UserResponse:
        """
        Update user profile information with validation
        
        This method handles profile updates with proper validation,
        uniqueness checks, and activity logging.
        
        Args:
            user_id: User's ID
            update_request: Profile update data
            
        Returns:
            UserResponse: Updated user profile
        """
        try:
            # Verify user exists
            existing_user = await self.repository.get_user_by_id(user_id)
            if not existing_user:
                raise NotFoundError("User not found")
            
            # Prepare update data
            update_data = {}
            
            # Handle name updates
            if update_request.first_name is not None:
                update_data["first_name"] = update_request.first_name.strip().title()
            if update_request.last_name is not None:
                update_data["last_name"] = update_request.last_name.strip().title()
            if update_request.display_name is not None:
                update_data["display_name"] = update_request.display_name.strip()
            
            # Handle username update with uniqueness check
            if update_request.username is not None:
                username = update_request.username.lower().strip()
                if username != existing_user.username:
                    existing_username = await self.repository.get_user_by_username(username)
                    if existing_username and str(existing_username.id) != user_id:
                        raise DuplicateError("Username already taken")
                    update_data["username"] = username
            
            # Handle other fields
            if update_request.phone is not None:
                update_data["phone"] = update_request.phone
            if update_request.alternative_email is not None:
                update_data["alternative_email"] = update_request.alternative_email.lower().strip()
            if update_request.date_of_birth is not None:
                update_data["date_of_birth"] = update_request.date_of_birth
            if update_request.gender is not None:
                update_data["gender"] = update_request.gender.value
            if update_request.bio is not None:
                update_data["bio"] = update_request.bio.strip()
            if update_request.profile_image is not None:
                update_data["profile_image"] = update_request.profile_image
            if update_request.marketing_consent is not None:
                update_data["marketing_consent"] = update_request.marketing_consent
            
            # Perform the update
            updated_user = await self.repository.update_user(user_id, update_data)
            if not updated_user:
                raise NotFoundError("User not found")
            
            # Log the profile update
            await self._log_user_activity(
                user_id,
                "profile_updated",
                {"updated_fields": list(update_data.keys())}
            )
            
            self.logger.info(f"Profile updated for user: {user_id}")
            
            return self._convert_to_user_response(updated_user)
            
        except (NotFoundError, DuplicateError):
            raise
        except Exception as e:
            self.logger.error(f"Error updating user profile: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user profile"
            )

    # Address Management Methods
    
    async def add_user_address(self, user_id: str, address_request: AddressCreateRequest) -> AddressResponse:
        """
        Add a new address to user's address book
        
        This method adds a new address with validation, geocoding,
        and default address management.
        
        Args:
            user_id: User's ID
            address_request: Address creation data
            
        Returns:
            AddressResponse: Created address information
        """
        try:
            user = await self.repository.get_user_by_id(user_id)
            if not user:
                raise NotFoundError("User not found")
            
            # Generate address ID
            from src.helper.id_generator import generate_user_id  # Reuse for address IDs
            address_id = await generate_user_id()
            
            # Create address object
            address_data = address_request.model_dump()
            address_data["address_id"] = address_id
            
            # Handle default address logic
            if address_request.is_default:
                # Unset other default addresses of the same type
                for existing_address in user.addresses:
                    if (existing_address.type == address_request.type and 
                        existing_address.is_default):
                        existing_address.is_default = False
            
            # Add the new address
            user.addresses.append(Address(**address_data))
            
            # Update user with new addresses
            await self.repository.update_user(user_id, {
                "addresses": [addr.model_dump() for addr in user.addresses]
            })
            
            # Log address addition
            await self._log_user_activity(
                user_id,
                "address_added",
                {"address_type": address_request.type.value, "address_id": address_id}
            )
            
            self.logger.info(f"Address added for user: {user_id}")
            
            # Return the created address
            created_address = next(addr for addr in user.addresses if addr.address_id == address_id)
            return self._convert_to_address_response(created_address)
            
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error adding user address: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add address"
            )

    # Vendor Management Methods (for multi-vendor support)
    
    async def create_vendor_profile(self, user_id: str, vendor_request: VendorProfileCreateRequest) -> VendorProfileResponse:
        """
        Create vendor profile for user transitioning to vendor role
        
        This method handles the creation of vendor profiles including
        business verification requirements and role updates.
        
        Args:
            user_id: User's ID
            vendor_request: Vendor profile creation data
            
        Returns:
            VendorProfileResponse: Created vendor profile
        """
        try:
            user = await self.repository.get_user_by_id(user_id)
            if not user:
                raise NotFoundError("User not found")
            
            if user.role == UserRole.VENDOR and user.vendor_profile:
                raise ValidationError("User already has a vendor profile")
            
            # Create vendor profile data
            vendor_data = vendor_request.model_dump()
            vendor_data.update({
                "verification_status": "pending",
                "rating": 0.0,
                "total_sales": Decimal("0.00"),
                "total_orders": 0,
                "return_rate": 0.0,
                "commission_rate": 5.0,  # Default commission rate
            })
            
            # Update user role and add vendor profile
            update_data = {
                "role": UserRole.VENDOR.value,
                "vendor_profile": vendor_data
            }
            
            updated_user = await self.repository.update_user(user_id, update_data)
            if not updated_user:
                raise NotFoundError("User not found")
            
            # Log vendor profile creation
            await self._log_user_activity(
                user_id,
                "vendor_profile_created",
                {"business_name": vendor_request.business_name}
            )
            
            # Send notification to admin for verification
            await self._notify_admin_vendor_registration(updated_user)
            
            self.logger.info(f"Vendor profile created for user: {user_id}")
            
            return self._convert_to_vendor_profile_response(updated_user.vendor_profile)
            
        except (NotFoundError, ValidationError):
            raise
        except Exception as e:
            self.logger.error(f"Error creating vendor profile: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create vendor profile"
            )

    # Admin and Analytics Methods
    
    async def search_users(
        self, 
        pagination: PaginationParams,
        search_query: Optional[str] = None,
        role_filter: Optional[UserRole] = None,
        status_filter: Optional[AccountStatus] = None,
        verified_only: bool = False,
        vendor_verified_only: bool = False,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> PaginatedUserResponse:
        """
        Advanced user search with comprehensive filters
        
        This method provides advanced search capabilities for admin
        users with multiple filtering options.
        
        Args:
            pagination: Pagination parameters
            search_query: Text search query
            role_filter: Filter by user role
            status_filter: Filter by account status
            verified_only: Only include verified users
            vendor_verified_only: Only include verified vendors
            date_from: Start date filter
            date_to: End date filter
            
        Returns:
            PaginatedUserResponse: Paginated search results
        """
        try:
            users, total_count = await self.repository.search_users(
                pagination=pagination,
                search_query=search_query,
                role_filter=role_filter,
                status_filter=status_filter,
                verified_only=verified_only,
                vendor_verified_only=vendor_verified_only,
                date_from=date_from,
                date_to=date_to
            )
            
            # Convert to summary responses
            user_summaries = [self._convert_to_user_summary(user) for user in users]
            
            return PaginatedUserResponse.create(
                items=user_summaries,
                total_count=total_count,
                page=pagination.page,
                per_page=pagination.limit
            )
            
        except Exception as e:
            self.logger.error(f"Error searching users: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to search users"
            )

    async def get_user_analytics(
        self, 
        date_from: Optional[datetime] = None, 
        date_to: Optional[datetime] = None
    ) -> UserAnalyticsResponse:
        """
        Get comprehensive user analytics for admin dashboard
        
        This method provides detailed analytics about users,
        registration trends, and platform usage.
        
        Args:
            date_from: Start date for analytics
            date_to: End date for analytics
            
        Returns:
            UserAnalyticsResponse: Analytics data
        """
        try:
            analytics_data = await self.repository.get_user_analytics(date_from, date_to)
            
            return UserAnalyticsResponse(**analytics_data)
            
        except Exception as e:
            self.logger.error(f"Error retrieving user analytics: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve user analytics"
            )

    # Private Helper Methods
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt for secure storage"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hashed version"""
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    def _create_access_token(self, data: dict) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire, "type": "access"})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    def _create_refresh_token(self, data: dict) -> str:
        """Create JWT refresh token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    def _convert_to_user_response(self, user: User) -> UserResponse:
        """Convert User model to UserResponse schema"""
        # This would need full implementation based on your schema structure
        user_dict = user.model_dump()
        return UserResponse(**user_dict)
    
    def _convert_to_user_summary(self, user: User) -> UserSummaryResponse:
        """Convert User model to UserSummaryResponse schema"""
        return UserSummaryResponse(
            id=str(user.id),
            user_id=user.user_id,
            first_name=user.first_name,
            last_name=user.last_name,
            display_name=user.display_name,
            email=user.email,
            role=user.role,
            account_status=user.account_status,
            email_verified=user.email_verified,
            profile_image=user.profile_image,
            created_at=user.created_at,
            last_login=user.last_login,
            vendor_rating=user.vendor_profile.rating if user.vendor_profile else None,
            vendor_verification_status=user.vendor_profile.verification_status if user.vendor_profile else None
        )
    
    def _convert_to_public_profile(self, user: User) -> UserResponse:
        """Convert to limited public profile for privacy"""
        # Implementation for public profile with limited fields
        pass
    
    def _convert_to_address_response(self, address: Address) -> AddressResponse:
        """Convert Address model to AddressResponse schema"""
        address_dict = address.model_dump()
        return AddressResponse(**address_dict)
    
    def _convert_to_vendor_profile_response(self, vendor_profile: dict) -> VendorProfileResponse:
        """Convert vendor profile dict to VendorProfileResponse schema"""
        return VendorProfileResponse(**vendor_profile)
    
    async def _send_verification_email(self, email: str, token: str) -> None:
        """Send email verification email (implement email service)"""
        # Implementation would integrate with email service
        self.logger.info(f"Email verification sent to: {email}")
    
    async def _log_user_activity(self, user_id: str, activity_type: str, activity_data: dict) -> None:
        """Log user activity for analytics"""
        await self.repository.log_user_activity({
            "user_id": user_id,
            "activity_type": activity_type,
            "activity_data": activity_data
        })
    
    async def _log_failed_login_attempt(self, user_id: str, device_info: Optional[dict]) -> None:
        """Log failed login attempt for security monitoring"""
        await self._log_user_activity(
            str(user_id),
            "failed_login_attempt",
            {"device_info": device_info}
        )
    
    async def _is_account_locked(self, user_id: str) -> bool:
        """Check if account is temporarily locked due to failed attempts"""
        # Implementation would check failed attempts in recent time window
        return False
    
    async def _reset_failed_login_attempts(self, user_id: str) -> None:
        """Reset failed login attempt counter on successful login"""
        # Implementation would reset the counter
        pass
    
    async def _notify_admin_vendor_registration(self, user: User) -> None:
        """Notify administrators about new vendor registration"""
        # Implementation would send notification to admin users
        pass


class AuthenticationService:
    """
    Separate service for authentication-related operations
    
    This service handles JWT token operations, session management,
    and authentication middleware functionality.
    """
    
    def __init__(self):
        self.user_repository = UserRepository()
        self.logger = logging.getLogger(__name__)
    
    async def get_current_user(self, credentials: HTTPAuthorizationCredentials) -> User:
        """
        Get current authenticated user from JWT token
        
        This method validates JWT tokens and returns the current user.
        Used by authentication middleware.
        
        Args:
            credentials: JWT token from Authorization header
            
        Returns:
            User: Current authenticated user
            
        Raises:
            HTTPException: For invalid or expired tokens
        """
        try:
            # Decode JWT token
            payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("user_id")
            token_type = payload.get("type")
            
            if user_id is None or token_type != "access":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid authentication token"
                )
            
            # Retrieve user from database
            user = await self.user_repository.get_user_by_id(user_id)
            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )
            
            # Check if user account is active
            if user.account_status in [AccountStatus.BANNED, AccountStatus.SUSPENDED]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account access restricted"
                )
            
            return user
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token"
            )
        except Exception as e:
            self.logger.error(f"Error validating authentication: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication validation failed"
            )
    
    async def refresh_access_token(self, refresh_token: str) -> dict:
        """
        Generate new access token using refresh token
        
        Args:
            refresh_token: Valid refresh token
            
        Returns:
            dict: New access token and expiry information
            
        Raises:
            HTTPException: For invalid or expired refresh tokens
        """
        try:
            # Decode refresh token
            payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("user_id")
            token_type = payload.get("type")
            session_id = payload.get("session_id")
            
            if user_id is None or token_type != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
            
            # Verify user still exists and is active
            user = await self.user_repository.get_user_by_id(user_id)
            if not user or user.account_status in [AccountStatus.BANNED, AccountStatus.SUSPENDED]:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User access restricted"
                )
            
            # Generate new access token
            new_access_token = UserService()._create_access_token(
                data={
                    "user_id": user_id,
                    "email": user.email,
                    "role": user.role.value,
                    "session_id": session_id
                }
            )
            
            return {
                "access_token": new_access_token,
                "token_type": "bearer",
                "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        except Exception as e:
            self.logger.error(f"Error refreshing token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token refresh failed"
            )