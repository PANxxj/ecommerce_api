"""
MongoDB Query Documentation for Users Module

This module provides comprehensive documentation for all MongoDB queries used
in the users repository with detailed explanations, sample data, and responses.

Author: System
Created: 2025
"""

from typing import Dict, List, Any


# Index Definitions for Users Collection
USER_INDEXES = {
    "unique_indexes": [
        {
            "name": "email_unique",
            "fields": [("email", 1)],
            "unique": True,
            "description": "Ensures unique email addresses across all users",
            "usage": "Prevents duplicate user registration with same email"
        },
        {
            "name": "username_unique",
            "fields": [("username", 1)], 
            "unique": True,
            "sparse": True,
            "description": "Ensures unique usernames when provided",
            "usage": "Optional username uniqueness constraint"
        },
        {
            "name": "user_id_unique",
            "fields": [("user_id", 1)],
            "unique": True,
            "description": "Custom user ID for external system integration",
            "usage": "API-friendly user identification"
        }
    ],
    "single_field_indexes": [
        {
            "name": "account_status_idx",
            "fields": [("account_status", 1)],
            "description": "Filter users by account status",
            "usage": "Admin user management and bulk operations",
            "sample_query": {"account_status": "active"}
        },
        {
            "name": "role_idx",
            "fields": [("role", 1)],
            "description": "User role-based queries",
            "usage": "Permission management and role filtering",
            "sample_query": {"role": "admin"}
        },
        {
            "name": "phone_idx",
            "fields": [("phone", 1)],
            "sparse": True,
            "description": "Phone number lookups for verification",
            "usage": "SMS verification and user identification"
        }
    ],
    "compound_indexes": [
        {
            "name": "status_role_idx",
            "fields": [("account_status", 1), ("role", 1)],
            "description": "Active users by role filtering",
            "usage": "Admin dashboards showing active users by role",
            "sample_query": {"account_status": "active", "role": "customer"}
        },
        {
            "name": "created_status_idx", 
            "fields": [("created_at", -1), ("account_status", 1)],
            "description": "Recent users by status for analytics",
            "usage": "New user registration trends and status analysis"
        }
    ]
}


class UserQueries:
    """
    Comprehensive MongoDB query documentation for the Users collection
    """
    
    @staticmethod
    def create_user() -> Dict[str, Any]:
        """
        Insert a new user document with comprehensive initialization
        
        MongoDB Operation: db.users.insertOne()
        Index Used: Validates against unique indexes on email, username, user_id
        Performance: O(1) insertion with unique constraint validation
        """
        return {
            "operation": "insertOne",
            "collection": "users",
            "description": "Creates new user account with profile initialization",
            "sample_input": {
                "email": "john.doe@example.com",
                "username": "johndoe123",
                "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LeVMeVjOHCbGaVP8m",
                "first_name": "John",
                "last_name": "Doe",
                "phone": "+1234567890",
                "date_of_birth": "1990-05-15",
                "role": "customer",
                "account_status": "pending_verification",
                "registration_source": "web",
                "marketing_consent": True,
                "profile": {
                    "avatar_url": None,
                    "bio": None,
                    "preferences": {
                        "language": "en",
                        "currency": "USD",
                        "timezone": "America/New_York"
                    },
                    "social_profiles": {},
                    "interests": []
                },
                "privacy_settings": {
                    "profile_visibility": "private",
                    "show_email": False,
                    "show_phone": False,
                    "allow_messages": True
                }
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439011",
                "user_id": "USR_2025_ABC123",
                "email": "john.doe@example.com",
                "username": "johndoe123", 
                "first_name": "John",
                "last_name": "Doe",
                "phone": "+1234567890",
                "role": "customer",
                "account_status": "pending_verification",
                "is_active": True,
                "email_verified": False,
                "phone_verified": False,
                "referral_code": "JOHN2025",
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-15T10:30:00.000Z",
                "last_login": None,
                "profile": {
                    "preferences": {
                        "language": "en",
                        "currency": "USD", 
                        "timezone": "America/New_York"
                    }
                }
            },
            "indexes_used": ["email_unique", "username_unique", "user_id_unique"],
            "write_concern": "acknowledged"
        }
    
    @staticmethod
    def get_user_by_email() -> Dict[str, Any]:
        """
        Retrieve user by email address (most common login method)
        
        MongoDB Operation: db.users.findOne()
        Index Used: email_unique index
        Performance: O(1) with unique index lookup
        """
        return {
            "operation": "findOne",
            "collection": "users",
            "description": "Fast user authentication and profile retrieval",
            "query": {
                "email": "john.doe@example.com",
                "is_active": True
            },
            "sample_input": {
                "email": "john.doe@example.com"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439011",
                "user_id": "USR_2025_ABC123",
                "email": "john.doe@example.com",
                "username": "johndoe123",
                "first_name": "John",
                "last_name": "Doe",
                "role": "customer",
                "account_status": "active",
                "email_verified": True,
                "last_login": "2025-01-15T09:45:00.000Z",
                "profile": {
                    "avatar_url": "https://example.com/avatars/user123.jpg",
                    "preferences": {
                        "language": "en",
                        "currency": "USD"
                    }
                }
            },
            "indexes_used": ["email_unique"],
            "performance": "O(1) - fastest lookup for authentication"
        }
    
    @staticmethod
    def update_user_profile() -> Dict[str, Any]:
        """
        Update user profile information atomically
        
        MongoDB Operation: db.users.findOneAndUpdate()
        Index Used: Primary index on _id
        Performance: O(1) for primary key updates
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "users",
            "description": "Atomic profile updates with audit trail",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439011')",
                "is_active": True
            },
            "update": {
                "$set": {
                    "first_name": "Jonathan",
                    "profile.bio": "Software developer passionate about technology",
                    "profile.avatar_url": "https://example.com/avatars/updated.jpg",
                    "profile.preferences.language": "es",
                    "updated_at": "2025-01-15T14:20:00.000Z"
                }
            },
            "options": {"returnDocument": "after"},
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011", 
                "updates": {
                    "first_name": "Jonathan",
                    "bio": "Software developer passionate about technology",
                    "avatar_url": "https://example.com/avatars/updated.jpg",
                    "language": "es"
                }
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439011",
                "first_name": "Jonathan",
                "last_name": "Doe",
                "profile": {
                    "bio": "Software developer passionate about technology",
                    "avatar_url": "https://example.com/avatars/updated.jpg",
                    "preferences": {
                        "language": "es",
                        "currency": "USD"
                    }
                },
                "updated_at": "2025-01-15T14:20:00.000Z"
            },
            "indexes_used": ["_id (primary)"],
            "atomicity": "Single atomic operation with nested field updates"
        }
    
    @staticmethod
    def get_users_by_role() -> Dict[str, Any]:
        """
        Get users filtered by role for admin management
        
        MongoDB Operation: db.users.find()
        Index Used: role_idx
        Performance: O(log n) with role index
        """
        return {
            "operation": "find",
            "collection": "users", 
            "description": "Admin user management and role-based operations",
            "query": {
                "role": "admin",
                "is_active": True,
                "account_status": "active"
            },
            "projection": {
                "password_hash": 0,
                "security_settings": 0
            },
            "sort": {"created_at": -1},
            "sample_input": {
                "role": "admin",
                "limit": 50
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439012",
                    "user_id": "USR_2025_ADMIN01",
                    "email": "admin1@example.com",
                    "first_name": "Alice",
                    "last_name": "Admin",
                    "role": "admin",
                    "account_status": "active",
                    "created_at": "2024-12-01T10:00:00.000Z",
                    "last_login": "2025-01-15T08:30:00.000Z"
                },
                {
                    "_id": "507f1f77bcf86cd799439013", 
                    "user_id": "USR_2025_ADMIN02",
                    "email": "admin2@example.com",
                    "first_name": "Bob",
                    "last_name": "Manager", 
                    "role": "admin",
                    "account_status": "active",
                    "created_at": "2024-11-15T14:20:00.000Z",
                    "last_login": "2025-01-14T16:45:00.000Z"
                }
            ],
            "indexes_used": ["status_role_idx"],
            "performance": "O(log n) with compound index optimization"
        }
    
    @staticmethod
    def update_last_login() -> Dict[str, Any]:
        """
        Update user's last login timestamp for activity tracking
        
        MongoDB Operation: db.users.updateOne() 
        Index Used: Primary index on _id
        Performance: O(1) for primary key updates
        """
        return {
            "operation": "updateOne",
            "collection": "users",
            "description": "Track user activity and session management",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439011')"
            },
            "update": {
                "$set": {
                    "last_login": "2025-01-15T10:30:00.000Z",
                    "updated_at": "2025-01-15T10:30:00.000Z"
                },
                "$inc": {
                    "login_count": 1
                }
            },
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "login_timestamp": "2025-01-15T10:30:00.000Z"
            },
            "sample_output": {
                "matchedCount": 1,
                "modifiedCount": 1,
                "acknowledged": True
            },
            "indexes_used": ["_id (primary)"],
            "performance": "O(1) - minimal overhead login tracking"
        }
    
    @staticmethod
    def search_users() -> Dict[str, Any]:
        """
        Text search across user profiles for admin functionality
        
        MongoDB Operation: db.users.find() with $text
        Index Used: user_text_search_idx
        Performance: O(log n) with text index
        """
        return {
            "operation": "find",
            "collection": "users",
            "description": "Admin user search and management",
            "query": {
                "$text": {"$search": "john software developer"},
                "is_active": True
            },
            "projection": {
                "password_hash": 0,
                "score": {"$meta": "textScore"}
            },
            "sort": {"score": {"$meta": "textScore"}},
            "sample_input": {
                "search_term": "john software developer",
                "limit": 20
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439011",
                    "user_id": "USR_2025_ABC123", 
                    "email": "john.doe@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "profile": {
                        "bio": "Software developer passionate about technology"
                    },
                    "score": 2.5
                }
            ],
            "indexes_used": ["user_text_search_idx"],
            "performance": "O(log n) with text search optimization"
        }
    
    @staticmethod
    def get_user_analytics() -> Dict[str, Any]:
        """
        User registration and activity analytics
        
        MongoDB Operation: db.users.aggregate()
        Index Used: created_status_idx for initial match
        Performance: Depends on aggregation complexity and date range
        """
        return {
            "operation": "aggregate",
            "collection": "users",
            "description": "User registration trends and status analytics",
            "pipeline": [
                {
                    "$match": {
                        "created_at": {
                            "$gte": "2025-01-01T00:00:00.000Z",
                            "$lt": "2025-02-01T00:00:00.000Z"
                        },
                        "is_active": True
                    }
                },
                {
                    "$group": {
                        "_id": {
                            "date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                            "role": "$role",
                            "status": "$account_status"
                        },
                        "user_count": {"$sum": 1},
                        "verified_users": {
                            "$sum": {"$cond": [{"$eq": ["$email_verified", True]}, 1, 0]}
                        },
                        "avg_age": {
                            "$avg": {
                                "$divide": [
                                    {"$subtract": ["$created_at", "$date_of_birth"]},
                                    {"$multiply": [365, 24, 60, 60, 1000]}
                                ]
                            }
                        }
                    }
                },
                {
                    "$sort": {"_id.date": 1}
                }
            ],
            "sample_input": {
                "start_date": "2025-01-01T00:00:00.000Z",
                "end_date": "2025-02-01T00:00:00.000Z"
            },
            "sample_output": [
                {
                    "_id": {
                        "date": "2025-01-15",
                        "role": "customer", 
                        "status": "active"
                    },
                    "user_count": 23,
                    "verified_users": 18,
                    "avg_age": 32.4
                },
                {
                    "_id": {
                        "date": "2025-01-15",
                        "role": "vendor",
                        "status": "pending_approval"
                    },
                    "user_count": 3,
                    "verified_users": 2,
                    "avg_age": 28.7
                }
            ],
            "indexes_used": ["created_status_idx"],
            "performance": "Optimized with proper date and status indexing"
        }
    
    @staticmethod
    def update_user_status() -> Dict[str, Any]:
        """
        Update user account status with audit logging
        
        MongoDB Operation: db.users.findOneAndUpdate()
        Index Used: Primary index on _id  
        Performance: O(1) for primary key updates
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "users",
            "description": "Admin user status management with audit trail",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439011')"
            },
            "update": {
                "$set": {
                    "account_status": "suspended",
                    "updated_at": "2025-01-15T15:30:00.000Z"
                },
                "$push": {
                    "status_history": {
                        "status": "suspended",
                        "updated_at": "2025-01-15T15:30:00.000Z",
                        "updated_by": "admin_user_id",
                        "reason": "Terms of service violation"
                    }
                }
            },
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "new_status": "suspended",
                "reason": "Terms of service violation",
                "updated_by": "admin_user_id"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439011",
                "account_status": "suspended",
                "updated_at": "2025-01-15T15:30:00.000Z",
                "status_history": [
                    {
                        "status": "active",
                        "updated_at": "2025-01-01T10:00:00.000Z",
                        "updated_by": "system",
                        "reason": "Email verified"
                    },
                    {
                        "status": "suspended", 
                        "updated_at": "2025-01-15T15:30:00.000Z",
                        "updated_by": "admin_user_id",
                        "reason": "Terms of service violation"
                    }
                ]
            },
            "indexes_used": ["_id (primary)"],
            "atomicity": "Single atomic operation with status history tracking"
        }


# User Activity and Login History Queries
class UserActivityQueries:
    """
    MongoDB queries for user activity and login history tracking
    """
    
    @staticmethod
    def record_login_attempt() -> Dict[str, Any]:
        """
        Record user login attempt for security monitoring
        
        MongoDB Operation: db.login_history.insertOne()
        Index Used: ip_security_index, user_security_index
        Performance: O(1) insertion with security indexing
        """
        return {
            "operation": "insertOne",
            "collection": "login_history",
            "description": "Security monitoring and fraud detection",
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "email": "john.doe@example.com",
                "ip_address": "192.168.1.100",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "login_method": "email_password",
                "success": True,
                "failure_reason": None,
                "location": {
                    "country": "USA",
                    "city": "New York",
                    "region": "NY"
                },
                "device_info": {
                    "type": "desktop",
                    "os": "Windows 10",
                    "browser": "Chrome 120"
                },
                "session_id": "sess_2025_abc123def456",
                "login_timestamp": "2025-01-15T10:30:00.000Z"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439020",
                "user_id": "507f1f77bcf86cd799439011",
                "success": True,
                "ip_address": "192.168.1.100",
                "location": {
                    "country": "USA",
                    "city": "New York"
                },
                "is_suspicious": False,
                "login_timestamp": "2025-01-15T10:30:00.000Z",
                "created_at": "2025-01-15T10:30:00.000Z"
            },
            "indexes_used": ["user_security_index", "ip_security_index"],
            "security_features": ["Suspicious activity detection", "Geolocation tracking", "Device fingerprinting"]
        }


# Performance Guidelines and Best Practices
USER_PERFORMANCE_GUIDELINES = {
    "authentication_queries": {
        "primary_lookup": "Always use email_unique index for login",
        "avoid_case_sensitivity": "Store emails in lowercase for consistent lookups",
        "projection": "Exclude sensitive fields in profile queries",
        "caching": "Cache frequently accessed user profiles"
    },
    
    "user_management": {
        "soft_deletes": "Use is_active flag instead of hard deletes",
        "status_tracking": "Maintain status history for audit compliance",
        "batch_operations": "Use bulk operations for user imports/updates",
        "data_retention": "Implement TTL indexes for temporary data"
    },
    
    "security_considerations": {
        "login_tracking": "Always log login attempts for security monitoring",
        "rate_limiting": "Implement query rate limiting for auth endpoints",
        "data_privacy": "Use projection to exclude PII when not needed", 
        "audit_trail": "Maintain comprehensive audit logs for user changes"
    },
    
    "scalability": {
        "sharding_key": "Consider email or user_id for horizontal scaling",
        "read_preferences": "Use read preferences for analytics queries",
        "connection_pooling": "Optimize connection pools for user operations",
        "index_maintenance": "Monitor and maintain indexes for optimal performance"
    }
}


# Common Anti-patterns to Avoid
USER_ANTI_PATTERNS = {
    "avoid_these_patterns": [
        {
            "pattern": "Case-sensitive email lookups",
            "problem": "Leads to duplicate accounts and login failures",
            "solution": "Always lowercase emails before storage/lookup"
        },
        {
            "pattern": "Storing passwords in plain text",
            "problem": "Critical security vulnerability", 
            "solution": "Always hash passwords with strong algorithms (bcrypt, argon2)"
        },
        {
            "pattern": "Hard deleting user accounts",
            "problem": "Breaks referential integrity and audit trails",
            "solution": "Use soft deletes with is_active flag"
        },
        {
            "pattern": "Returning full user objects in lists",
            "problem": "Performance issues and data exposure",
            "solution": "Use projection to limit fields in list operations"
        },
        {
            "pattern": "No login attempt tracking",
            "problem": "Cannot detect brute force attacks",
            "solution": "Log all login attempts with IP and device info"
        }
    ]
}