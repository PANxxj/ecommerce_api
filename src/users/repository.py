"""
Production-grade User Repository Module

This module provides comprehensive data access layer for user management
with advanced MongoDB operations, caching, and performance optimizations.

Author: System
Created: 2025
"""

from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime, timedelta
from decimal import Decimal
import logging
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo.errors import DuplicateKeyError
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT

from src.db.main import db
from src.exceptions.custom_exceptions import (
    DatabaseError, NotFoundError, DuplicateError, ValidationError
)
from src.helper import model_fuctions
from src.helper.pagination import PaginationParams, paginate_collection, build_date_range_filter
from .models import (
    User, UserRole, AccountStatus, Address, AddressType, 
    UserActivity, UserNotification, LoginHistory, VendorProfile
)

logger = logging.getLogger(__name__)


class UserRepository:
    """
    Production-grade User Repository
    
    This repository handles all user-related database operations with comprehensive
    MongoDB queries, indexing strategies, and performance optimizations.
    """
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
        self._activity_collection: Optional[AsyncIOMotorCollection] = None
        self._notification_collection: Optional[AsyncIOMotorCollection] = None
        self._login_history_collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        """Get the main users collection with lazy initialization"""
        if self._collection is None:
            self._collection = db.database.users
        return self._collection

    @property
    def activity_collection(self) -> AsyncIOMotorCollection:
        """Get the user activities collection with lazy initialization"""
        if self._activity_collection is None:
            self._activity_collection = db.database.user_activities
        return self._activity_collection

    @property
    def notification_collection(self) -> AsyncIOMotorCollection:
        """Get the user notifications collection with lazy initialization"""
        if self._notification_collection is None:
            self._notification_collection = db.database.user_notifications
        return self._notification_collection

    @property
    def login_history_collection(self) -> AsyncIOMotorCollection:
        """Get the login history collection with lazy initialization"""
        if self._login_history_collection is None:
            self._login_history_collection = db.database.login_history
        return self._login_history_collection

    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """
        Convert string ID to PyObjectId with validation
        
        This utility method ensures proper ObjectId validation and conversion
        for all database operations.
        
        Args:
            id_str: String representation of ObjectId
            
        Returns:
            PyObjectId: Validated ObjectId instance
            
        Raises:
            ValueError: If the provided string is not a valid ObjectId
        """
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId format: {id_str}")

    async def create_indexes(self) -> None:
        """
        Create comprehensive database indexes for optimal performance
        
        This method creates all necessary indexes for user-related collections
        to ensure fast queries and proper constraints.
        """
        try:
            # Main users collection indexes
            user_indexes = [
                # Unique constraint on email for authentication
                IndexModel([("email", ASCENDING)], unique=True, name="email_unique"),
                
                # Username uniqueness (sparse index allows null values)
                IndexModel([("username", ASCENDING)], unique=True, sparse=True, name="username_unique"),
                
                # User ID for custom identification
                IndexModel([("user_id", ASCENDING)], sparse=True, name="user_id_index"),
                
                # Phone number index for authentication and lookup
                IndexModel([("phone", ASCENDING)], sparse=True, name="phone_index"),
                
                # Role-based queries for admin operations
                IndexModel([("role", ASCENDING)], name="role_index"),
                
                # Account status for filtering active users
                IndexModel([("account_status", ASCENDING)], name="account_status_index"),
                
                # Email verification status for onboarding flows
                IndexModel([("email_verified", ASCENDING)], name="email_verified_index"),
                
                # Vendor-specific queries
                IndexModel([("role", ASCENDING), ("vendor_profile.verification_status", ASCENDING)], 
                          name="vendor_verification_index"),
                
                # Activity tracking
                IndexModel([("last_login", DESCENDING)], name="last_login_index"),
                IndexModel([("created_at", DESCENDING)], name="creation_date_index"),
                
                # Referral system
                IndexModel([("referral_code", ASCENDING)], sparse=True, name="referral_code_index"),
                IndexModel([("referred_by", ASCENDING)], sparse=True, name="referred_by_index"),
                
                # Text search on user details
                IndexModel([("first_name", TEXT), ("last_name", TEXT), ("email", TEXT), 
                           ("username", TEXT)], name="user_search_text"),
                
                # Compound indexes for complex queries
                IndexModel([("role", ASCENDING), ("account_status", ASCENDING), ("created_at", DESCENDING)], 
                          name="role_status_date_compound"),
                
                # Vendor performance tracking
                IndexModel([("vendor_profile.rating", DESCENDING), ("vendor_profile.total_orders", DESCENDING)], 
                          name="vendor_performance_index"),
            ]
            
            await self.collection.create_indexes(user_indexes)
            logger.info(f"Created {len(user_indexes)} indexes for users collection")

            # User activities collection indexes
            activity_indexes = [
                # User activity lookup
                IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_activity_lookup"),
                
                # Activity type analysis
                IndexModel([("activity_type", ASCENDING), ("created_at", DESCENDING)], name="activity_type_index"),
                
                # Session-based tracking
                IndexModel([("session_id", ASCENDING)], name="session_activity_index"),
                
                # TTL index for activity data retention (90 days)
                IndexModel([("created_at", ASCENDING)], expireAfterSeconds=7776000, name="activity_ttl"),
            ]
            
            await self.activity_collection.create_indexes(activity_indexes)
            logger.info(f"Created {len(activity_indexes)} indexes for user activities collection")

            # User notifications collection indexes
            notification_indexes = [
                # User notifications lookup
                IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_notifications_lookup"),
                
                # Unread notifications
                IndexModel([("user_id", ASCENDING), ("is_read", ASCENDING)], name="unread_notifications_index"),
                
                # Notification type analysis
                IndexModel([("notification_type", ASCENDING)], name="notification_type_index"),
                
                # Delivery status tracking
                IndexModel([("delivery_status", ASCENDING)], name="delivery_status_index"),
                
                # TTL index for notification cleanup (1 year)
                IndexModel([("created_at", ASCENDING)], expireAfterSeconds=31536000, name="notification_ttl"),
            ]
            
            await self.notification_collection.create_indexes(notification_indexes)
            logger.info(f"Created {len(notification_indexes)} indexes for notifications collection")

            # Login history collection indexes
            login_indexes = [
                # User login history
                IndexModel([("user_id", ASCENDING), ("login_timestamp", DESCENDING)], 
                          name="user_login_history"),
                
                # Active sessions tracking
                IndexModel([("user_id", ASCENDING), ("is_active", ASCENDING)], 
                          name="active_sessions_index"),
                
                # Security analysis
                IndexModel([("ip_address", ASCENDING), ("login_timestamp", DESCENDING)], 
                          name="ip_security_index"),
                
                # Suspicious activity detection
                IndexModel([("is_suspicious", ASCENDING), ("login_timestamp", DESCENDING)], 
                          name="suspicious_activity_index"),
                
                # TTL index for login history cleanup (2 years)
                IndexModel([("login_timestamp", ASCENDING)], expireAfterSeconds=63072000, 
                          name="login_history_ttl"),
            ]
            
            await self.login_history_collection.create_indexes(login_indexes)
            logger.info(f"Created {len(login_indexes)} indexes for login history collection")

        except Exception as e:
            logger.error(f"Error creating user indexes: {str(e)}")
            raise DatabaseError(f"Failed to create user database indexes: {str(e)}")

    async def create_user(self, user_data: Dict[str, Any]) -> User:
        """
        Create a new user account with comprehensive validation
        
        This method creates a new user account with proper data validation,
        duplicate checking, and automatic field population.
        
        MongoDB Query Explanation:
        - Uses insert_one() to create a new user document
        - Relies on unique indexes to prevent duplicate emails/usernames
        - Automatically generates user_id and other system fields
        
        Args:
            user_data: Dictionary containing user information
            
        Returns:
            User: Created user object
            
        Raises:
            DuplicateError: If email or username already exists
            DatabaseError: For other database-related errors
        """
        try:
            now = datetime.utcnow()
            
            # Generate custom user ID if not provided
            if "user_id" not in user_data or not user_data["user_id"]:
                from src.helper.id_generator import generate_user_id
                user_data["user_id"] = await generate_user_id()
            
            # Set default metadata (timestamps handled by CreationBaseModel)
            user_data.update({
                "registration_source": user_data.get("registration_source", "web"),
                "account_status": user_data.get("account_status", AccountStatus.PENDING_VERIFICATION.value),
            })
            
            # Generate referral code if user doesn't have one
            if not user_data.get("referral_code"):
                import secrets
                import string
                alphabet = string.ascii_uppercase + string.digits
                user_data["referral_code"] = ''.join(secrets.choice(alphabet) for _ in range(8))
            
            # MongoDB Insert Operation:
            # This query inserts a new user document into the users collection
            # The unique indexes on email and username will automatically prevent duplicates
            # and raise DuplicateKeyError if violated
            result = await self.collection.insert_one(user_data)
            
            # Set the generated ObjectId back to the user data
            user_data["_id"] = result.inserted_id
            
            logger.info(f"Created new user account with ID: {result.inserted_id}, email: {user_data.get('email')}")
            
            return User(**user_data)
            
        except DuplicateKeyError as e:
            # Extract field name from error message for better user feedback
            error_msg = str(e)
            if "email" in error_msg:
                field = "email"
            elif "username" in error_msg:
                field = "username"
            else:
                field = "account"
                
            logger.warning(f"Duplicate user creation attempt - {field}: {user_data.get(field)}")
            raise DuplicateError(f"User with this {field} already exists")
            
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise DatabaseError(f"Failed to create user account: {str(e)}")

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Retrieve user by ObjectId
        
        MongoDB Query Explanation:
        - Uses find_one() with ObjectId lookup for primary key search
        - Includes is_active filter to exclude soft-deleted users
        - Leverages primary key index for O(1) lookup performance
        
        Args:
            user_id: MongoDB ObjectId as string
            
        Returns:
            User object if found, None otherwise
        """
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return None
            
            # MongoDB Query: Find user by ObjectId
            # This query uses the primary key (_id) for fastest possible lookup
            # The is_active filter ensures we don't return soft-deleted users
            query = {
                "_id": self._to_object_id(user_id),
                "is_active": True
            }
            
            result = await self.collection.find_one(query)
            
            if result:
                logger.debug(f"Retrieved user by ID: {user_id}")
                return User(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving user by ID {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user: {str(e)}")

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Retrieve user by email address
        
        MongoDB Query Explanation:
        - Uses find_one() with email field lookup
        - Leverages unique email index for fast O(log n) performance
        - Case-insensitive search using regex for better user experience
        - Includes is_active filter for soft-delete support
        
        Args:
            email: User's email address
            
        Returns:
            User object if found, None otherwise
        """
        try:
            # MongoDB Query: Find user by email with case-insensitive search
            # Uses regex for case-insensitive matching and email index for performance
            # The ^$ anchors ensure exact match to prevent partial matches
            query = {
                "email": {"$regex": f"^{email}$", "$options": "i"},
                "is_active": True
            }
            
            result = await self.collection.find_one(query)
            
            if result:
                logger.debug(f"Retrieved user by email: {email}")
                return User(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving user by email {email}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user by email: {str(e)}")

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Retrieve user by username
        
        MongoDB Query Explanation:
        - Uses find_one() with case-insensitive username search
        - Leverages username index for performance
        - Handles null username values with sparse index
        
        Args:
            username: User's username
            
        Returns:
            User object if found, None otherwise
        """
        try:
            # MongoDB Query: Find user by username (case-insensitive)
            # Uses regex with case-insensitive option and username index
            query = {
                "username": {"$regex": f"^{username}$", "$options": "i"},
                "is_active": True
            }
            
            result = await self.collection.find_one(query)
            
            if result:
                logger.debug(f"Retrieved user by username: {username}")
                return User(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving user by username {username}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user by username: {str(e)}")

    async def get_user_by_phone(self, phone: str) -> Optional[User]:
        """
        Retrieve user by phone number
        
        MongoDB Query Explanation:
        - Uses find_one() with phone number lookup
        - Phone numbers are stored in E164 format for consistency
        - Leverages phone index for performance
        
        Args:
            phone: User's phone number in E164 format
            
        Returns:
            User object if found, None otherwise
        """
        try:
            # MongoDB Query: Find user by phone number
            # Phone numbers are normalized to E164 format during creation
            query = {
                "phone": phone,
                "is_active": True
            }
            
            result = await self.collection.find_one(query)
            
            if result:
                logger.debug(f"Retrieved user by phone: {phone}")
                return User(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving user by phone {phone}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user by phone: {str(e)}")

    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> Optional[User]:
        """
        Update user information
        
        MongoDB Query Explanation:
        - Uses find_one_and_update() for atomic update and return
        - $set operator updates only specified fields
        - return_document=True returns the updated document
        - Updated timestamp is automatically set
        
        Args:
            user_id: User's ObjectId
            update_data: Dictionary of fields to update
            
        Returns:
            Updated User object if successful, None if user not found
        """
        try:
            if not model_fuctions.PyObjectId.is_valid(user_id):
                return None
                
            # Add updated timestamp (manual update needed since this bypasses the model)
            update_data["updated_at"] = datetime.utcnow()
            
            # MongoDB Query: Atomic update with return
            # Uses $set to update only the specified fields
            # return_document=True returns the updated document
            # The _id and is_active filters ensure we update the correct active user
            query = {
                "_id": self._to_object_id(user_id),
                "is_active": True
            }
            
            update_operation = {"$set": update_data}
            
            result = await self.collection.find_one_and_update(
                query,
                update_operation,
                return_document=True
            )
            
            if result:
                logger.info(f"Updated user: {user_id}")
                return User(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to update user: {str(e)}")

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
    ) -> Tuple[List[User], int]:
        """
        Advanced user search with multiple filters
        
        MongoDB Query Explanation:
        - Uses aggregation pipeline for complex filtering and searching
        - $match stage filters by status, role, and verification
        - $text stage performs full-text search on indexed fields
        - $sort stage orders results by relevance or date
        - $skip and $limit provide pagination
        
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
            Tuple of (users_list, total_count)
        """
        try:
            # Build the base filter
            base_filter = {"is_active": True}
            
            # Add role filter
            if role_filter:
                base_filter["role"] = role_filter.value
            
            # Add status filter
            if status_filter:
                base_filter["account_status"] = status_filter.value
            
            # Add verification filters
            if verified_only:
                base_filter["email_verified"] = True
                
            if vendor_verified_only:
                base_filter["role"] = UserRole.VENDOR.value
                base_filter["vendor_profile.verification_status"] = "verified"
            
            # Add date range filter
            date_filter = build_date_range_filter(date_from, date_to)
            if date_filter:
                base_filter.update(date_filter)
            
            # Build search pipeline
            pipeline = []
            
            # Add text search if query provided
            if search_query:
                # MongoDB Aggregation: Text search stage
                # $match with $text performs full-text search on indexed fields
                # Uses text index on first_name, last_name, email, username
                pipeline.extend([
                    {
                        "$match": {
                            **base_filter,
                            "$text": {"$search": search_query}
                        }
                    },
                    # Add relevance score for sorting
                    {"$addFields": {"search_score": {"$meta": "textScore"}}},
                    {"$sort": {"search_score": {"$meta": "textScore"}, "created_at": -1}}
                ])
            else:
                # No text search - just filter and sort by date
                pipeline.extend([
                    {"$match": base_filter},
                    {"$sort": {"created_at": -1}}
                ])
            
            # Use the pagination helper for consistent results
            users_data, total_count = await paginate_collection(
                self.collection,
                base_filter,
                pagination,
                [("created_at", -1)],
                pipeline if search_query else None
            )
            
            # Convert to User objects
            users = [User(**user_data) for user_data in users_data]
            
            logger.info(f"User search completed - found {total_count} users, returned {len(users)}")
            
            return users, total_count
            
        except Exception as e:
            logger.error(f"Error searching users: {str(e)}")
            raise DatabaseError(f"Failed to search users: {str(e)}")

    async def get_user_analytics(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Get comprehensive user analytics
        
        MongoDB Query Explanation:
        - Complex aggregation pipeline for analytics
        - Groups users by various dimensions
        - Calculates multiple metrics in single query
        - Uses indexes for optimal performance
        
        Args:
            date_from: Start date for analytics
            date_to: End date for analytics
            
        Returns:
            Dictionary containing analytics data
        """
        try:
            # Build date filter
            date_filter = {}
            if date_from:
                date_filter["$gte"] = date_from
            if date_to:
                date_filter["$lte"] = date_to
                
            match_stage = {"is_active": True}
            if date_filter:
                match_stage["created_at"] = date_filter
            
            # MongoDB Aggregation Pipeline: Comprehensive user analytics
            # This complex pipeline calculates multiple metrics in a single query:
            # 1. User registration trends over time
            # 2. User role distribution
            # 3. Account status breakdown
            # 4. Verification status metrics
            # 5. Geographic distribution (if available)
            # 6. Vendor performance metrics
            # 7. Activity and engagement metrics
            
            pipeline = [
                # Stage 1: Filter active users within date range
                {"$match": match_stage},
                
                # Stage 2: Create analytical facets
                {"$facet": {
                    # User registration trends by month
                    "registration_trends": [
                        {
                            "$group": {
                                "_id": {
                                    "year": {"$year": "$created_at"},
                                    "month": {"$month": "$created_at"}
                                },
                                "count": {"$sum": 1},
                                "total_spent": {"$sum": "$total_spent"}
                            }
                        },
                        {"$sort": {"_id.year": 1, "_id.month": 1}}
                    ],
                    
                    # User role distribution
                    "role_distribution": [
                        {
                            "$group": {
                                "_id": "$role",
                                "count": {"$sum": 1},
                                "avg_orders": {"$avg": "$total_orders"},
                                "total_spent": {"$sum": "$total_spent"}
                            }
                        }
                    ],
                    
                    # Account status breakdown
                    "status_breakdown": [
                        {
                            "$group": {
                                "_id": "$account_status",
                                "count": {"$sum": 1}
                            }
                        }
                    ],
                    
                    # Verification metrics
                    "verification_stats": [
                        {
                            "$group": {
                                "_id": None,
                                "total_users": {"$sum": 1},
                                "email_verified": {"$sum": {"$cond": ["$email_verified", 1, 0]}},
                                "phone_verified": {"$sum": {"$cond": ["$phone_verified", 1, 0]}},
                                "both_verified": {"$sum": {
                                    "$cond": [
                                        {"$and": ["$email_verified", "$phone_verified"]}, 
                                        1, 0
                                    ]
                                }}
                            }
                        }
                    ],
                    
                    # Vendor performance metrics
                    "vendor_metrics": [
                        {"$match": {"role": "vendor", "vendor_profile": {"$exists": True}}},
                        {
                            "$group": {
                                "_id": "$vendor_profile.verification_status",
                                "count": {"$sum": 1},
                                "avg_rating": {"$avg": "$vendor_profile.rating"},
                                "total_sales": {"$sum": "$vendor_profile.total_sales"},
                                "total_orders": {"$sum": "$vendor_profile.total_orders"}
                            }
                        }
                    ],
                    
                    # Activity metrics
                    "activity_metrics": [
                        {
                            "$group": {
                                "_id": None,
                                "total_users": {"$sum": 1},
                                "active_last_30_days": {"$sum": {
                                    "$cond": [
                                        {"$gte": ["$last_activity", {"$subtract": ["$$NOW", 30 * 24 * 60 * 60 * 1000]}]},
                                        1, 0
                                    ]
                                }},
                                "total_loyalty_points": {"$sum": "$loyalty_points"},
                                "avg_login_count": {"$avg": "$login_count"}
                            }
                        }
                    ]
                }}
            ]
            
            result = await self.collection.aggregate(pipeline).to_list(1)
            
            if result:
                analytics_data = result[0]
                logger.info("Generated comprehensive user analytics")
                return analytics_data
            
            return {}
            
        except Exception as e:
            logger.error(f"Error generating user analytics: {str(e)}")
            raise DatabaseError(f"Failed to generate user analytics: {str(e)}")