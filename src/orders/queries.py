"""
MongoDB Query Documentation for Orders Module

This module provides comprehensive documentation for all MongoDB queries used
in the orders repository with detailed explanations, sample data, and responses.

Author: System
Created: 2025
"""

from typing import Dict, List, Any


# Index Definitions
ORDER_INDEXES = {
    "unique_indexes": [
        {
            "name": "order_number_unique",
            "fields": [("order_number", 1)],
            "unique": True,
            "description": "Ensures unique order numbers across all orders",
            "usage": "Prevents duplicate order creation with same order number"
        },
        {
            "name": "order_id_unique", 
            "fields": [("order_id", 1)],
            "unique": True,
            "description": "Ensures unique order IDs for tracking",
            "usage": "Alternative unique identifier for orders"
        }
    ],
    "single_field_indexes": [
        {
            "name": "user_id_idx",
            "fields": [("user_id", 1)],
            "description": "Fast user order lookups",
            "usage": "Finding all orders for a specific customer",
            "sample_query": {"user_id": "507f1f77bcf86cd799439011"}
        },
        {
            "name": "status_idx",
            "fields": [("status", 1)],
            "description": "Order status filtering",
            "usage": "Admin dashboards filtering by order status",
            "sample_query": {"status": "pending"}
        },
        {
            "name": "payment_status_idx",
            "fields": [("payment_status", 1)], 
            "description": "Payment status queries for financial operations",
            "usage": "Finding unpaid or failed payment orders",
            "sample_query": {"payment_status": "failed"}
        }
    ],
    "compound_indexes": [
        {
            "name": "user_status_compound_idx",
            "fields": [("user_id", 1), ("status", 1)],
            "description": "User's orders filtered by status",
            "usage": "Customer's pending/completed orders",
            "sample_query": {"user_id": "507f1f77bcf86cd799439011", "status": "pending"}
        },
        {
            "name": "user_created_compound_idx",
            "fields": [("user_id", 1), ("created_at", -1)],
            "description": "User's order history chronologically",
            "usage": "Customer order history with pagination",
            "sample_query": {"user_id": "507f1f77bcf86cd799439011"}
        }
    ]
}


# Query Documentation with Examples
class OrderQueries:
    """
    Comprehensive MongoDB query documentation for the Orders collection
    """
    
    @staticmethod
    def create_order() -> Dict[str, Any]:
        """
        Insert a new order document
        
        MongoDB Operation: db.orders.insertOne()
        Index Used: Validates against unique indexes on order_number and order_id
        Performance: O(1) insertion with unique constraint validation
        """
        return {
            "operation": "insertOne",
            "collection": "orders",
            "description": "Creates a new order with comprehensive initialization",
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "order_number": "ORD-2025-001234",
                "order_id": "ord_2025_001234_abc123",
                "items": [
                    {
                        "product_id": "507f1f77bcf86cd799439012",
                        "product_name": "Premium Wireless Headphones",
                        "quantity": 2,
                        "unit_price": 149.99,
                        "total_price": 299.98,
                        "sku": "WH-1000XM4"
                    },
                    {
                        "product_id": "507f1f77bcf86cd799439013", 
                        "product_name": "USB-C Cable 2m",
                        "quantity": 1,
                        "unit_price": 19.99,
                        "total_price": 19.99,
                        "sku": "USB-C-2M"
                    }
                ],
                "shipping_address": {
                    "name": "John Doe",
                    "street": "123 Main St",
                    "city": "New York",
                    "state": "NY",
                    "postal_code": "10001",
                    "country": "USA"
                },
                "billing_address": {
                    "name": "John Doe",
                    "street": "123 Main St", 
                    "city": "New York",
                    "state": "NY",
                    "postal_code": "10001",
                    "country": "USA"
                },
                "payment_method": "credit_card",
                "subtotal": 319.97,
                "tax_amount": 25.60,
                "shipping_amount": 9.99,
                "discount_amount": 0.00,
                "total_amount": 355.56,
                "currency": "USD",
                "status": "pending",
                "payment_status": "pending"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439014",
                "user_id": "507f1f77bcf86cd799439011", 
                "order_number": "ORD-2025-001234",
                "order_id": "ord_2025_001234_abc123",
                "status": "pending",
                "payment_status": "pending",
                "items": "...", # Same as input
                "total_amount": 355.56,
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-15T10:30:00.000Z",
                "status_history": [
                    {
                        "status": "pending",
                        "updated_at": "2025-01-15T10:30:00.000Z",
                        "updated_by": "507f1f77bcf86cd799439011",
                        "notes": "Order created"
                    }
                ]
            },
            "indexes_used": ["order_number_unique", "order_id_unique"],
            "write_concern": "acknowledged"
        }
    
    @staticmethod
    def get_order_by_id() -> Dict[str, Any]:
        """
        Retrieve order by ObjectId
        
        MongoDB Operation: db.orders.findOne()
        Index Used: Primary index on _id
        Performance: O(1) primary key lookup
        """
        return {
            "operation": "findOne",
            "collection": "orders",
            "description": "Fast primary key lookup for order retrieval",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439011')",
                "is_active": True
            },
            "sample_input": {
                "order_id": "507f1f77bcf86cd799439011"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439011",
                "order_number": "ORD-2025-001234", 
                "user_id": "507f1f77bcf86cd799439010",
                "status": "confirmed",
                "payment_status": "paid",
                "items": [
                    {
                        "product_id": "507f1f77bcf86cd799439012",
                        "product_name": "Premium Wireless Headphones",
                        "quantity": 1,
                        "unit_price": 149.99,
                        "total_price": 149.99
                    }
                ],
                "total_amount": 164.98,
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-15T11:45:00.000Z"
            },
            "indexes_used": ["_id (primary)"],
            "performance": "O(1) - fastest possible lookup"
        }
    
    @staticmethod
    def get_orders_by_user() -> Dict[str, Any]:
        """
        Get all orders for a specific user
        
        MongoDB Operation: db.orders.find()
        Index Used: user_id_idx
        Performance: O(log n) with proper indexing
        """
        return {
            "operation": "find",
            "collection": "orders",
            "description": "Retrieve all orders for a customer with pagination",
            "query": {
                "user_id": "507f1f77bcf86cd799439011",
                "is_active": True
            },
            "sort": {"created_at": -1},
            "limit": 20,
            "skip": 0,
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "skip": 0,
                "limit": 20
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439015",
                    "order_number": "ORD-2025-001235",
                    "status": "delivered",
                    "total_amount": 89.99,
                    "created_at": "2025-01-14T14:20:00.000Z"
                },
                {
                    "_id": "507f1f77bcf86cd799439014", 
                    "order_number": "ORD-2025-001234",
                    "status": "confirmed",
                    "total_amount": 164.98,
                    "created_at": "2025-01-15T10:30:00.000Z"
                }
            ],
            "indexes_used": ["user_created_compound_idx"],
            "performance": "O(log n) with compound index optimization"
        }
    
    @staticmethod
    def update_order_status() -> Dict[str, Any]:
        """
        Update order status with history tracking
        
        MongoDB Operation: db.orders.findOneAndUpdate()
        Index Used: Primary index on _id
        Performance: O(1) for primary key updates
        """
        return {
            "operation": "findOneAndUpdate", 
            "collection": "orders",
            "description": "Atomically update order status with audit trail",
            "query": {
                "_id": "ObjectId('507f1f77bcf86cd799439011')",
                "is_active": True
            },
            "update": {
                "$set": {
                    "status": "confirmed",
                    "updated_at": "2025-01-15T11:45:00.000Z"
                },
                "$push": {
                    "status_history": {
                        "status": "confirmed",
                        "updated_at": "2025-01-15T11:45:00.000Z", 
                        "updated_by": "admin_user_id",
                        "notes": "Order confirmed by admin"
                    }
                }
            },
            "options": {"returnDocument": "after"},
            "sample_input": {
                "order_id": "507f1f77bcf86cd799439011",
                "new_status": "confirmed",
                "updated_by": "admin_user_id",
                "notes": "Order confirmed by admin"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439011",
                "status": "confirmed",
                "updated_at": "2025-01-15T11:45:00.000Z",
                "status_history": [
                    {
                        "status": "pending", 
                        "updated_at": "2025-01-15T10:30:00.000Z",
                        "updated_by": "507f1f77bcf86cd799439011",
                        "notes": "Order created"
                    },
                    {
                        "status": "confirmed",
                        "updated_at": "2025-01-15T11:45:00.000Z",
                        "updated_by": "admin_user_id", 
                        "notes": "Order confirmed by admin"
                    }
                ]
            },
            "indexes_used": ["_id (primary)"],
            "atomicity": "Single atomic operation with $set and $push"
        }
    
    @staticmethod 
    def get_orders_by_status() -> Dict[str, Any]:
        """
        Filter orders by status for admin dashboards
        
        MongoDB Operation: db.orders.find()
        Index Used: status_idx
        Performance: O(log n) with status index
        """
        return {
            "operation": "find",
            "collection": "orders",
            "description": "Admin dashboard filtering orders by status",
            "query": {
                "status": "pending",
                "is_active": True
            },
            "sort": {"created_at": -1},
            "limit": 50,
            "sample_input": {
                "status": "pending",
                "skip": 0,
                "limit": 50
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439016",
                    "order_number": "ORD-2025-001236", 
                    "user_id": "507f1f77bcf86cd799439012",
                    "status": "pending",
                    "payment_status": "pending",
                    "total_amount": 234.56,
                    "created_at": "2025-01-15T09:15:00.000Z"
                },
                {
                    "_id": "507f1f77bcf86cd799439017",
                    "order_number": "ORD-2025-001237",
                    "user_id": "507f1f77bcf86cd799439013", 
                    "status": "pending",
                    "payment_status": "paid",
                    "total_amount": 145.99,
                    "created_at": "2025-01-15T08:30:00.000Z"
                }
            ],
            "indexes_used": ["status_idx"],
            "performance": "O(log n) with proper status indexing"
        }
    
    @staticmethod
    def search_orders() -> Dict[str, Any]:
        """
        Text search across orders for admin functionality
        
        MongoDB Operation: db.orders.find() with $text
        Index Used: order_text_search_idx 
        Performance: O(log n) with text index
        """
        return {
            "operation": "find",
            "collection": "orders",
            "description": "Full-text search across order content",
            "query": {
                "$text": {"$search": "headphones wireless"},
                "is_active": True
            },
            "projection": {"score": {"$meta": "textScore"}},
            "sort": {"score": {"$meta": "textScore"}},
            "sample_input": {
                "search_term": "headphones wireless",
                "limit": 20
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439014",
                    "order_number": "ORD-2025-001234",
                    "customer_name": "John Doe",
                    "items": [
                        {
                            "product_name": "Premium Wireless Headphones",
                            "quantity": 1
                        }
                    ],
                    "total_amount": 164.98,
                    "score": 1.2 
                }
            ],
            "indexes_used": ["order_text_search_idx"],
            "performance": "O(log n) with text search optimization"
        }
    
    @staticmethod
    def aggregate_order_analytics() -> Dict[str, Any]:
        """
        Complex aggregation for order analytics and reporting
        
        MongoDB Operation: db.orders.aggregate()
        Index Used: Multiple indexes depending on match stage
        Performance: Varies based on aggregation pipeline complexity
        """
        return {
            "operation": "aggregate",
            "collection": "orders", 
            "description": "Daily sales analytics with revenue breakdown",
            "pipeline": [
                {
                    "$match": {
                        "created_at": {
                            "$gte": "2025-01-01T00:00:00.000Z",
                            "$lt": "2025-02-01T00:00:00.000Z" 
                        },
                        "status": {"$ne": "cancelled"},
                        "is_active": True
                    }
                },
                {
                    "$group": {
                        "_id": {
                            "date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                            "status": "$status"
                        },
                        "order_count": {"$sum": 1},
                        "total_revenue": {"$sum": "$total_amount"},
                        "avg_order_value": {"$avg": "$total_amount"},
                        "orders": {"$push": "$order_number"}
                    }
                },
                {
                    "$sort": {"_id.date": 1, "_id.status": 1}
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
                        "status": "confirmed"
                    },
                    "order_count": 45,
                    "total_revenue": 12450.75,
                    "avg_order_value": 276.68,
                    "orders": ["ORD-2025-001234", "ORD-2025-001235", "..."]
                },
                {
                    "_id": {
                        "date": "2025-01-15", 
                        "status": "pending"
                    },
                    "order_count": 23,
                    "total_revenue": 5678.90,
                    "avg_order_value": 246.91,
                    "orders": ["ORD-2025-001240", "ORD-2025-001241", "..."]
                }
            ],
            "indexes_used": ["created_at_desc_idx", "status_idx"],
            "performance": "Depends on date range and data volume"
        }
    
    @staticmethod
    def get_user_order_stats() -> Dict[str, Any]:
        """
        Get comprehensive order statistics for a user
        
        MongoDB Operation: db.orders.aggregate()
        Index Used: user_id_idx for initial match
        Performance: O(n) where n is user's order count
        """
        return {
            "operation": "aggregate",
            "collection": "orders",
            "description": "User order statistics and spending analysis", 
            "pipeline": [
                {
                    "$match": {
                        "user_id": "507f1f77bcf86cd799439011",
                        "is_active": True
                    }
                },
                {
                    "$group": {
                        "_id": "$user_id",
                        "total_orders": {"$sum": 1},
                        "total_spent": {"$sum": "$total_amount"},
                        "avg_order_value": {"$avg": "$total_amount"},
                        "first_order": {"$min": "$created_at"},
                        "last_order": {"$max": "$created_at"},
                        "status_breakdown": {
                            "$push": {
                                "status": "$status",
                                "amount": "$total_amount",
                                "date": "$created_at"
                            }
                        }
                    }
                }
            ],
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011"
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439011",
                    "total_orders": 12,
                    "total_spent": 1847.63,
                    "avg_order_value": 153.97,
                    "first_order": "2024-11-15T10:30:00.000Z",
                    "last_order": "2025-01-15T10:30:00.000Z",
                    "status_breakdown": [
                        {"status": "delivered", "amount": 164.98, "date": "2025-01-15T10:30:00.000Z"},
                        {"status": "delivered", "amount": 89.99, "date": "2025-01-14T14:20:00.000Z"}
                    ]
                }
            ],
            "indexes_used": ["user_id_idx"],
            "performance": "O(n) where n is number of user orders"
        }


# Common Query Patterns and Best Practices
QUERY_PATTERNS = {
    "primary_key_lookup": {
        "pattern": {"_id": "ObjectId", "is_active": True},
        "index": "Primary index on _id",
        "performance": "O(1)",
        "use_case": "Single document retrieval"
    },
    
    "user_filtered_queries": {
        "pattern": {"user_id": "string", "additional_filters": "..."},
        "index": "user_id_idx or compound indexes starting with user_id", 
        "performance": "O(log n)",
        "use_case": "User-specific data retrieval"
    },
    
    "status_filtering": {
        "pattern": {"status": "enum_value", "is_active": True},
        "index": "status_idx",
        "performance": "O(log n)",
        "use_case": "Admin dashboards and order management"
    },
    
    "time_range_queries": {
        "pattern": {"created_at": {"$gte": "date", "$lt": "date"}},
        "index": "created_at_desc_idx",
        "performance": "O(log n) to O(n)",
        "use_case": "Analytics and reporting"
    },
    
    "compound_filtering": {
        "pattern": {"user_id": "string", "status": "enum", "created_at": {"$gte": "date"}},
        "index": "Compound indexes with proper field order",
        "performance": "O(log n) with optimal indexing",
        "use_case": "Complex filtered queries"
    }
}


# Performance Guidelines
PERFORMANCE_GUIDELINES = {
    "index_usage": {
        "always_filter_active": "Always include 'is_active: true' filter",
        "compound_index_order": "Place equality filters before range filters in compound indexes",
        "sparse_indexes": "Use sparse indexes for optional fields to save space",
        "background_creation": "Create indexes in background for production systems"
    },
    
    "query_optimization": {
        "limit_results": "Always use limit() for large result sets",
        "project_fields": "Use projection to limit returned fields when possible", 
        "avoid_regex": "Avoid regex queries on large collections without proper indexing",
        "use_aggregation": "Use aggregation pipeline for complex data transformations"
    },
    
    "write_operations": {
        "batch_operations": "Use bulk operations for multiple inserts/updates",
        "atomic_updates": "Use findOneAndUpdate for atomic status changes",
        "write_concern": "Use appropriate write concern for financial operations",
        "validation": "Validate data before database operations"
    }
}