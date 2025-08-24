"""
MongoDB Query Documentation for Cart Module

This module provides comprehensive documentation for all MongoDB queries used
in the cart repository with detailed explanations, sample data, and responses.

Author: System
Created: 2025
"""

from typing import Dict, List, Any


# Index Definitions for Cart Collection
CART_INDEXES = {
    "unique_indexes": [
        {
            "name": "user_id_unique",
            "fields": [("user_id", 1)],
            "unique": True,
            "description": "One active cart per user constraint",
            "usage": "Prevents multiple active carts for same user"
        }
    ],
    "single_field_indexes": [
        {
            "name": "session_id_idx", 
            "fields": [("session_id", 1)],
            "sparse": True,
            "description": "Guest cart support via session tracking",
            "usage": "Anonymous shopping cart functionality"
        },
        {
            "name": "last_activity_desc_idx",
            "fields": [("last_activity_at", -1)],
            "description": "Cart abandonment analysis and cleanup",
            "usage": "Finding inactive carts for recovery campaigns"
        },
        {
            "name": "expires_at_idx",
            "fields": [("expires_at", 1)],
            "description": "Cart expiration cleanup operations",
            "usage": "Automated cleanup of expired guest carts"
        }
    ],
    "compound_indexes": [
        {
            "name": "user_status_idx",
            "fields": [("user_id", 1), ("status", 1)],
            "description": "User's cart by status filtering",
            "usage": "Finding active, saved, or abandoned carts per user"
        },
        {
            "name": "status_activity_idx",
            "fields": [("status", 1), ("last_activity_at", -1)],
            "description": "Cart lifecycle management by status",
            "usage": "Bulk operations on carts by status and activity"
        }
    ]
}


class CartQueries:
    """
    Comprehensive MongoDB query documentation for the Carts collection
    """
    
    @staticmethod
    def create_cart() -> Dict[str, Any]:
        """
        Create a new shopping cart for user or guest session
        
        MongoDB Operation: db.carts.insertOne()
        Index Used: user_id_unique for user carts, no index for guest carts
        Performance: O(1) insertion with unique constraint validation
        """
        return {
            "operation": "insertOne",
            "collection": "carts",
            "description": "Initialize new shopping cart with default settings",
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "cart_id": "CART_2025_ABC123",
                "session_id": None,  # Only for guest carts
                "status": "active",
                "currency": "USD", 
                "items": [],
                "totals": {
                    "subtotal": 0.00,
                    "tax_amount": 0.00,
                    "shipping_amount": 0.00,
                    "discount_amount": 0.00,
                    "total_amount": 0.00
                },
                "applied_coupons": [],
                "shipping_method": None,
                "notes": "",
                "source": "web",
                "expires_at": "2025-02-14T10:30:00.000Z"  # 30 days from creation
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439020",
                "cart_id": "CART_2025_ABC123",
                "user_id": "507f1f77bcf86cd799439011",
                "status": "active",
                "currency": "USD",
                "items": [],
                "totals": {
                    "subtotal": 0.00,
                    "tax_amount": 0.00,
                    "total_amount": 0.00,
                    "item_count": 0
                },
                "metrics": {
                    "first_item_added_at": None,
                    "last_modified_at": "2025-01-15T10:30:00.000Z",
                    "total_modifications": 0
                },
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-15T10:30:00.000Z",
                "last_activity_at": "2025-01-15T10:30:00.000Z",
                "expires_at": "2025-02-14T10:30:00.000Z"
            },
            "indexes_used": ["user_id_unique"],
            "write_concern": "acknowledged"
        }
    
    @staticmethod
    def get_active_cart_by_user() -> Dict[str, Any]:
        """
        Retrieve user's active shopping cart
        
        MongoDB Operation: db.carts.findOne()
        Index Used: user_status_idx compound index
        Performance: O(log n) with compound index optimization
        """
        return {
            "operation": "findOne",
            "collection": "carts",
            "description": "Fast user cart retrieval for shopping operations",
            "query": {
                "user_id": "507f1f77bcf86cd799439011",
                "status": "active",
                "is_active": True
            },
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439020",
                "cart_id": "CART_2025_ABC123",
                "user_id": "507f1f77bcf86cd799439011",
                "status": "active",
                "currency": "USD",
                "items": [
                    {
                        "item_id": "item_2025_001",
                        "product_id": "507f1f77bcf86cd799439012",
                        "product_name": "Premium Wireless Headphones",
                        "quantity": 2,
                        "unit_price": 149.99,
                        "total_price": 299.98,
                        "added_at": "2025-01-15T11:15:00.000Z"
                    }
                ],
                "totals": {
                    "subtotal": 299.98,
                    "tax_amount": 24.00,
                    "shipping_amount": 9.99,
                    "total_amount": 333.97,
                    "item_count": 2
                },
                "last_activity_at": "2025-01-15T11:15:00.000Z"
            },
            "indexes_used": ["user_status_idx"],
            "performance": "O(log n) - optimized for frequent access"
        }
    
    @staticmethod
    def add_item_to_cart() -> Dict[str, Any]:
        """
        Add or update item in shopping cart atomically
        
        MongoDB Operation: db.carts.findOneAndUpdate()
        Index Used: Primary index on _id
        Performance: O(1) for cart updates with embedded item arrays
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "carts",
            "description": "Atomic cart item addition with quantity handling",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439020')",
                "is_active": True
            },
            "update": {
                "$push": {
                    "items": {
                        "item_id": "item_2025_002",
                        "product_id": "507f1f77bcf86cd799439013",
                        "product_variant_id": "507f1f77bcf86cd799439014",
                        "product_name": "USB-C Cable 2m",
                        "product_sku": "USB-C-2M-BLK",
                        "quantity": 1,
                        "unit_price": 19.99,
                        "original_price": 24.99,
                        "discount_amount": 5.00,
                        "total_price": 19.99,
                        "price_type": "sale",
                        "added_at": "2025-01-15T12:30:00.000Z",
                        "status": "active"
                    }
                },
                "$set": {
                    "totals.subtotal": 319.97,
                    "totals.item_count": 3,
                    "totals.total_amount": 353.96,
                    "last_activity_at": "2025-01-15T12:30:00.000Z",
                    "updated_at": "2025-01-15T12:30:00.000Z"
                },
                "$inc": {
                    "metrics.total_modifications": 1
                }
            },
            "sample_input": {
                "cart_id": "507f1f77bcf86cd799439020",
                "product_id": "507f1f77bcf86cd799439013",
                "quantity": 1,
                "unit_price": 19.99
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439020",
                "items": [
                    {
                        "item_id": "item_2025_001",
                        "product_name": "Premium Wireless Headphones",
                        "quantity": 2,
                        "total_price": 299.98
                    },
                    {
                        "item_id": "item_2025_002", 
                        "product_name": "USB-C Cable 2m",
                        "quantity": 1,
                        "total_price": 19.99
                    }
                ],
                "totals": {
                    "subtotal": 319.97,
                    "item_count": 3,
                    "total_amount": 353.96
                },
                "last_activity_at": "2025-01-15T12:30:00.000Z"
            },
            "indexes_used": ["_id (primary)"],
            "atomicity": "Single atomic operation with totals recalculation"
        }
    
    @staticmethod
    def update_item_quantity() -> Dict[str, Any]:
        """
        Update specific item quantity in cart
        
        MongoDB Operation: db.carts.findOneAndUpdate() with array filters
        Index Used: Primary index on _id
        Performance: O(1) with array element targeting
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "carts", 
            "description": "Update specific cart item quantity with totals recalculation",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439020')",
                "is_active": True
            },
            "update": {
                "$set": {
                    "items.$[item].quantity": 3,
                    "items.$[item].total_price": 59.97,
                    "items.$[item].updated_at": "2025-01-15T13:45:00.000Z",
                    "totals.subtotal": 359.95,
                    "totals.item_count": 4,
                    "totals.total_amount": 393.94,
                    "last_activity_at": "2025-01-15T13:45:00.000Z",
                    "updated_at": "2025-01-15T13:45:00.000Z"
                },
                "$inc": {
                    "metrics.total_modifications": 1
                }
            },
            "arrayFilters": [
                {"item.item_id": "item_2025_002"}
            ],
            "sample_input": {
                "cart_id": "507f1f77bcf86cd799439020",
                "item_id": "item_2025_002",
                "new_quantity": 3
            },
            "sample_output": {
                "items": [
                    {
                        "item_id": "item_2025_002",
                        "product_name": "USB-C Cable 2m",
                        "quantity": 3,
                        "unit_price": 19.99,
                        "total_price": 59.97,
                        "updated_at": "2025-01-15T13:45:00.000Z"
                    }
                ],
                "totals": {
                    "subtotal": 359.95,
                    "item_count": 4,
                    "total_amount": 393.94
                }
            },
            "indexes_used": ["_id (primary)"],
            "array_operations": "Targeted array element update with arrayFilters"
        }
    
    @staticmethod
    def remove_item_from_cart() -> Dict[str, Any]:
        """
        Remove specific item from cart atomically
        
        MongoDB Operation: db.carts.findOneAndUpdate() with $pull
        Index Used: Primary index on _id
        Performance: O(1) with array element removal
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "carts",
            "description": "Remove cart item and recalculate totals atomically",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439020')",
                "is_active": True
            },
            "update": {
                "$pull": {
                    "items": {"item_id": "item_2025_002"}
                },
                "$set": {
                    "totals.subtotal": 299.98,
                    "totals.item_count": 2,
                    "totals.total_amount": 333.97,
                    "last_activity_at": "2025-01-15T14:15:00.000Z",
                    "updated_at": "2025-01-15T14:15:00.000Z"
                },
                "$inc": {
                    "metrics.total_modifications": 1
                }
            },
            "sample_input": {
                "cart_id": "507f1f77bcf86cd799439020",
                "item_id": "item_2025_002"
            },
            "sample_output": {
                "items": [
                    {
                        "item_id": "item_2025_001",
                        "product_name": "Premium Wireless Headphones",
                        "quantity": 2,
                        "total_price": 299.98
                    }
                ],
                "totals": {
                    "subtotal": 299.98,
                    "item_count": 2,
                    "total_amount": 333.97
                }
            },
            "indexes_used": ["_id (primary)"],
            "atomicity": "Single operation removing item and updating totals"
        }
    
    @staticmethod
    def apply_coupon_to_cart() -> Dict[str, Any]:
        """
        Apply discount coupon to cart with validation
        
        MongoDB Operation: db.carts.findOneAndUpdate()
        Index Used: Primary index on _id
        Performance: O(1) with coupon application logic
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "carts",
            "description": "Apply validated coupon discount to cart totals",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439020')",
                "is_active": True
            },
            "update": {
                "$push": {
                    "applied_coupons": {
                        "coupon_code": "SAVE10",
                        "coupon_id": "507f1f77bcf86cd799439030",
                        "discount_type": "percentage",
                        "discount_value": 10,
                        "discount_amount": 30.00,
                        "applied_at": "2025-01-15T14:30:00.000Z",
                        "valid_until": "2025-01-31T23:59:59.000Z"
                    }
                },
                "$set": {
                    "totals.discount_amount": 30.00,
                    "totals.total_amount": 303.97,
                    "last_activity_at": "2025-01-15T14:30:00.000Z",
                    "updated_at": "2025-01-15T14:30:00.000Z"
                }
            },
            "sample_input": {
                "cart_id": "507f1f77bcf86cd799439020",
                "coupon_code": "SAVE10"
            },
            "sample_output": {
                "applied_coupons": [
                    {
                        "coupon_code": "SAVE10",
                        "discount_type": "percentage", 
                        "discount_value": 10,
                        "discount_amount": 30.00,
                        "applied_at": "2025-01-15T14:30:00.000Z"
                    }
                ],
                "totals": {
                    "subtotal": 299.98,
                    "discount_amount": 30.00,
                    "total_amount": 303.97
                }
            },
            "indexes_used": ["_id (primary)"],
            "business_logic": "Coupon validation and discount calculation"
        }
    
    @staticmethod
    def get_abandoned_carts() -> Dict[str, Any]:
        """
        Find abandoned carts for recovery campaigns
        
        MongoDB Operation: db.carts.find()
        Index Used: status_activity_idx compound index
        Performance: O(log n) with optimized compound indexing
        """
        return {
            "operation": "find",
            "collection": "carts",
            "description": "Identify abandoned carts for email recovery campaigns",
            "query": {
                "status": "active",
                "is_active": True,
                "items": {"$exists": True, "$not": {"$size": 0}},
                "last_activity_at": {
                    "$gte": "2025-01-13T00:00:00.000Z",  # At least 2 days old
                    "$lt": "2025-01-15T00:00:00.000Z"    # But not too old
                },
                "user_id": {"$exists": True, "$ne": None}  # Exclude guest carts
            },
            "sort": {"last_activity_at": -1},
            "limit": 100,
            "sample_input": {
                "min_hours_abandoned": 48,
                "max_hours_abandoned": 168,  # 1 week
                "exclude_guest_carts": True
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439021",
                    "cart_id": "CART_2025_DEF456",
                    "user_id": "507f1f77bcf86cd799439012",
                    "items": [
                        {
                            "product_name": "Smartphone Case",
                            "quantity": 1,
                            "total_price": 29.99
                        }
                    ],
                    "totals": {
                        "total_amount": 34.98
                    },
                    "last_activity_at": "2025-01-13T15:30:00.000Z",
                    "created_at": "2025-01-13T14:00:00.000Z"
                }
            ],
            "indexes_used": ["status_activity_idx"],
            "use_case": "Marketing automation and cart recovery"
        }
    
    @staticmethod
    def merge_guest_cart() -> Dict[str, Any]:
        """
        Merge guest cart with user cart upon login
        
        MongoDB Operation: Multiple operations in transaction
        Index Used: session_id_idx, user_id_unique
        Performance: O(1) for each cart operation within transaction
        """
        return {
            "operation": "transaction",
            "collections": ["carts"],
            "description": "Merge guest cart items into user cart upon authentication",
            "operations": [
                {
                    "step": 1,
                    "operation": "findOne",
                    "query": {"session_id": "sess_guest_123456", "status": "active"},
                    "description": "Find guest cart by session ID"
                },
                {
                    "step": 2,
                    "operation": "findOneAndUpdate", 
                    "query": {"user_id": "507f1f77bcf86cd799439011", "status": "active"},
                    "update": {
                        "$push": {
                            "items": {"$each": [
                                {
                                    "item_id": "item_2025_003",
                                    "product_name": "Guest Added Item",
                                    "quantity": 1,
                                    "total_price": 49.99
                                }
                            ]}
                        },
                        "$set": {"last_activity_at": "2025-01-15T16:00:00.000Z"}
                    },
                    "description": "Add guest cart items to user cart"
                },
                {
                    "step": 3,
                    "operation": "updateOne",
                    "query": {"session_id": "sess_guest_123456"},
                    "update": {"$set": {"status": "merged", "is_active": False}},
                    "description": "Mark guest cart as merged"
                }
            ],
            "sample_input": {
                "session_id": "sess_guest_123456",
                "user_id": "507f1f77bcf86cd799439011"
            },
            "sample_output": {
                "merged_items_count": 1,
                "user_cart": {
                    "items": [
                        {"product_name": "Existing Item", "quantity": 2},
                        {"product_name": "Guest Added Item", "quantity": 1}
                    ],
                    "totals": {
                        "item_count": 3,
                        "total_amount": 383.96
                    }
                }
            },
            "transaction": True,
            "indexes_used": ["session_id_idx", "user_id_unique"],
            "business_logic": "Seamless guest-to-user cart transition"
        }


class CartAnalyticsQueries:
    """
    Advanced analytics queries for cart behavior and business intelligence
    """
    
    @staticmethod
    def cart_abandonment_analysis() -> Dict[str, Any]:
        """
        Comprehensive cart abandonment analytics
        
        MongoDB Operation: db.carts.aggregate()
        Index Used: status_activity_idx, created_at index
        Performance: Optimized aggregation with proper indexing
        """
        return {
            "operation": "aggregate",
            "collection": "carts",
            "description": "Cart abandonment trends and recovery opportunities",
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
                    "$addFields": {
                        "abandonment_hours": {
                            "$divide": [
                                {"$subtract": ["$$NOW", "$last_activity_at"]},
                                3600000  # Convert to hours
                            ]
                        },
                        "has_items": {"$gt": [{"$size": {"$ifNull": ["$items", []]}}, 0]}
                    }
                },
                {
                    "$group": {
                        "_id": {
                            "date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                            "status": "$status"
                        },
                        "total_carts": {"$sum": 1},
                        "carts_with_items": {"$sum": {"$cond": ["$has_items", 1, 0]}},
                        "avg_abandonment_hours": {"$avg": "$abandonment_hours"},
                        "avg_cart_value": {"$avg": "$totals.total_amount"},
                        "total_potential_revenue": {"$sum": "$totals.total_amount"}
                    }
                },
                {
                    "$sort": {"_id.date": 1}
                }
            ],
            "sample_output": [
                {
                    "_id": {"date": "2025-01-15", "status": "active"},
                    "total_carts": 45,
                    "carts_with_items": 32,
                    "avg_abandonment_hours": 72.5,
                    "avg_cart_value": 156.78,
                    "total_potential_revenue": 5017.00
                }
            ],
            "business_insights": ["Recovery campaign targeting", "Revenue impact analysis", "Abandonment pattern identification"]
        }


# Performance Guidelines for Cart Operations
CART_PERFORMANCE_GUIDELINES = {
    "cart_operations": {
        "atomic_updates": "Always use atomic operations for cart modifications",
        "totals_calculation": "Recalculate totals on every cart change",
        "item_limits": "Consider item count limits to prevent performance issues",
        "guest_cart_cleanup": "Implement TTL for expired guest carts"
    },
    
    "indexing_strategy": {
        "user_carts": "Unique index on user_id for one active cart per user",
        "guest_carts": "Session ID index for guest cart retrieval",
        "abandonment": "Activity timestamp index for marketing automation",
        "cleanup": "Expiration index for automated cart cleanup"
    },
    
    "scalability": {
        "embedded_items": "Use embedded documents for cart items (reasonable limit)",
        "denormalization": "Cache product info in cart items for faster access",
        "read_preferences": "Use appropriate read preferences for analytics",
        "sharding": "Consider cart_id or user_id for horizontal scaling"
    }
}