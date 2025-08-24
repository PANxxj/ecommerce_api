"""
MongoDB Query Operations Fundamentals

This module explains all MongoDB operations from basic to advanced with detailed
explanations, examples, and best practices for the e-commerce application.

Author: System  
Created: 2025
"""

from typing import Dict, List, Any


class MongoDBFundamentals:
    """
    Comprehensive guide to MongoDB operations used in the e-commerce application
    """
    
    @staticmethod
    def basic_operators_explanation() -> Dict[str, Any]:
        """
        Explanation of basic MongoDB operators used throughout the application
        """
        return {
            "field_operators": {
                "$": {
                    "description": "The $ symbol is MongoDB's prefix for operators and special functions",
                    "usage": "Used to denote operations, field references, and array elements",
                    "examples": {
                        "operators": "$set, $push, $pull, $inc",
                        "field_reference": "$field_name in aggregation",
                        "array_position": "items.$ for array element updates"
                    }
                },
                "$set": {
                    "description": "Sets the value of a field in a document",
                    "syntax": {"$set": {"field": "value"}},
                    "example": {
                        "operation": {"$set": {"status": "active", "updated_at": "2025-01-15T10:00:00Z"}},
                        "result": "Updates status and updated_at fields"
                    },
                    "use_cases": ["Update user profile", "Change order status", "Modify product information"]
                },
                "$unset": {
                    "description": "Removes a field from a document",
                    "syntax": {"$unset": {"field": ""}},
                    "example": {
                        "operation": {"$unset": {"temporary_field": ""}},
                        "result": "Removes temporary_field from document"
                    }
                },
                "$inc": {
                    "description": "Increments a numeric field by a specified amount",
                    "syntax": {"$inc": {"field": "number"}},
                    "example": {
                        "operation": {"$inc": {"login_count": 1, "total_orders": 1}},
                        "result": "Increases login_count and total_orders by 1"
                    },
                    "use_cases": ["Track login counts", "Update inventory", "Increment counters"]
                },
                "$push": {
                    "description": "Adds an element to an array field",
                    "syntax": {"$push": {"array_field": "new_element"}},
                    "example": {
                        "operation": {"$push": {"items": {"product_id": "123", "quantity": 2}}},
                        "result": "Adds new item to cart items array"
                    },
                    "modifiers": {
                        "$each": "Add multiple elements: {$push: {items: {$each: [item1, item2]}}}",
                        "$position": "Insert at specific position: {$push: {items: {$each: [item], $position: 0}}}",
                        "$slice": "Limit array size: {$push: {items: {$each: [item], $slice: -10}}}"
                    }
                },
                "$pull": {
                    "description": "Removes elements from an array that match a condition",
                    "syntax": {"$pull": {"array_field": "condition"}},
                    "example": {
                        "operation": {"$pull": {"items": {"item_id": "item_123"}}},
                        "result": "Removes item with item_id 'item_123' from array"
                    }
                },
                "$addToSet": {
                    "description": "Adds element to array only if it doesn't exist (prevents duplicates)",
                    "syntax": {"$addToSet": {"array_field": "value"}},
                    "example": {
                        "operation": {"$addToSet": {"tags": "electronics"}},
                        "result": "Adds 'electronics' tag only if not already present"
                    }
                }
            },
            
            "comparison_operators": {
                "$eq": {
                    "description": "Matches values that are equal to a specified value",
                    "syntax": {"field": {"$eq": "value"}},
                    "example": {"status": {"$eq": "active"}},
                    "shorthand": {"status": "active"}  # Implicit $eq
                },
                "$ne": {
                    "description": "Matches values that are NOT equal to a specified value",
                    "syntax": {"field": {"$ne": "value"}},
                    "example": {"status": {"$ne": "deleted"}},
                    "use_case": "Exclude soft-deleted records"
                },
                "$gt": {
                    "description": "Matches values greater than a specified value",
                    "syntax": {"field": {"$gt": "value"}},
                    "example": {"price": {"$gt": 100}},
                    "use_case": "Find expensive products"
                },
                "$gte": {
                    "description": "Matches values greater than or equal to a specified value",
                    "syntax": {"field": {"$gte": "value"}},
                    "example": {"created_at": {"$gte": "2025-01-01T00:00:00Z"}},
                    "use_case": "Find records from specific date onwards"
                },
                "$lt": {
                    "description": "Matches values less than a specified value",
                    "syntax": {"field": {"$lt": "value"}},
                    "example": {"age": {"$lt": 65}},
                    "use_case": "Age-based filtering"
                },
                "$lte": {
                    "description": "Matches values less than or equal to a specified value", 
                    "syntax": {"field": {"$lte": "value"}},
                    "example": {"discount": {"$lte": 50}},
                    "use_case": "Maximum discount limits"
                },
                "$in": {
                    "description": "Matches any value in an array of values",
                    "syntax": {"field": {"$in": ["value1", "value2"]}},
                    "example": {"status": {"$in": ["active", "pending"]}},
                    "use_case": "Multiple status filtering"
                },
                "$nin": {
                    "description": "Matches values NOT in an array of values",
                    "syntax": {"field": {"$nin": ["value1", "value2"]}},
                    "example": {"role": {"$nin": ["banned", "suspended"]}},
                    "use_case": "Exclude certain user roles"
                }
            },
            
            "logical_operators": {
                "$and": {
                    "description": "Joins query clauses with AND logic (all conditions must match)",
                    "syntax": {"$and": [{"condition1": "value1"}, {"condition2": "value2"}]},
                    "example": {
                        "query": {"$and": [{"age": {"$gte": 18}}, {"status": "active"}]},
                        "result": "Find active users who are 18 or older"
                    },
                    "implicit": "Multiple conditions at same level are implicit $and"
                },
                "$or": {
                    "description": "Joins query clauses with OR logic (any condition can match)",
                    "syntax": {"$or": [{"condition1": "value1"}, {"condition2": "value2"}]},
                    "example": {
                        "query": {"$or": [{"email": "user@example.com"}, {"username": "user123"}]},
                        "result": "Find user by email OR username"
                    }
                },
                "$not": {
                    "description": "Inverts the effect of a query expression",
                    "syntax": {"field": {"$not": {"$operator": "value"}}},
                    "example": {"age": {"$not": {"$gte": 65}}},
                    "equivalent": {"age": {"$lt": 65}}
                },
                "$nor": {
                    "description": "Joins query clauses with NOR logic (none of the conditions should match)",
                    "syntax": {"$nor": [{"condition1": "value1"}, {"condition2": "value2"}]},
                    "example": {
                        "query": {"$nor": [{"status": "deleted"}, {"role": "banned"}]},
                        "result": "Find users that are neither deleted nor banned"
                    }
                }
            },
            
            "element_operators": {
                "$exists": {
                    "description": "Matches documents that have or don't have a specified field",
                    "syntax": {"field": {"$exists": True/False}},
                    "examples": {
                        "has_field": {"phone": {"$exists": True}},
                        "missing_field": {"deleted_at": {"$exists": False}}
                    },
                    "use_case": "Check for optional fields or soft delete flags"
                },
                "$type": {
                    "description": "Matches documents where field is of specified BSON type",
                    "syntax": {"field": {"$type": "bson_type"}},
                    "example": {"price": {"$type": "double"}},
                    "common_types": ["string", "int", "double", "bool", "date", "objectId", "array", "object"]
                },
                "$size": {
                    "description": "Matches arrays with specified number of elements",
                    "syntax": {"array_field": {"$size": "number"}},
                    "example": {"items": {"$size": 0}},
                    "use_case": "Find empty carts or specific array sizes"
                }
            }
        }
    
    @staticmethod
    def aggregation_framework_explanation() -> Dict[str, Any]:
        """
        Detailed explanation of MongoDB Aggregation Framework stages
        """
        return {
            "aggregation_concept": {
                "description": "Aggregation framework processes documents through a pipeline of stages",
                "pipeline": "Documents flow through stages, each stage transforms the data",
                "syntax": "db.collection.aggregate([{stage1}, {stage2}, {stage3}])",
                "advantages": ["Complex data processing", "Real-time analytics", "Data transformation", "Group operations"]
            },
            
            "core_stages": {
                "$match": {
                    "description": "Filters documents (like WHERE clause in SQL)",
                    "position": "Usually first stage to reduce documents early",
                    "syntax": {"$match": {"field": "condition"}},
                    "example": {
                        "stage": {"$match": {"status": "active", "created_at": {"$gte": "2025-01-01"}}},
                        "explanation": "Filter only active records created after Jan 1, 2025",
                        "sql_equivalent": "WHERE status = 'active' AND created_at >= '2025-01-01'"
                    },
                    "performance_tip": "Place $match as early as possible to reduce pipeline workload"
                },
                
                "$group": {
                    "description": "Groups documents by specified identifier and performs aggregations",
                    "syntax": {"$group": {"_id": "grouping_field", "field": {"$operator": "expression"}}},
                    "example": {
                        "stage": {
                            "$group": {
                                "_id": "$status",
                                "count": {"$sum": 1},
                                "total_amount": {"$sum": "$amount"},
                                "avg_amount": {"$avg": "$amount"},
                                "orders": {"$push": "$order_id"}
                            }
                        },
                        "explanation": "Group orders by status, count them, sum amounts, calculate average, collect order IDs",
                        "sql_equivalent": "GROUP BY status"
                    },
                    "accumulators": {
                        "$sum": "Sum numeric values or count documents (use 1 for count)",
                        "$avg": "Calculate average of numeric values", 
                        "$min": "Find minimum value",
                        "$max": "Find maximum value",
                        "$first": "Get first value in each group",
                        "$last": "Get last value in each group",
                        "$push": "Create array of all values in group",
                        "$addToSet": "Create array of unique values in group"
                    }
                },
                
                "$project": {
                    "description": "Selects, reshapes, and computes fields (like SELECT in SQL)",
                    "syntax": {"$project": {"field": 1, "new_field": "$expression"}},
                    "example": {
                        "stage": {
                            "$project": {
                                "order_id": 1,
                                "customer_name": {"$concat": ["$first_name", " ", "$last_name"]},
                                "total_with_tax": {"$multiply": ["$subtotal", 1.08]},
                                "order_age_days": {
                                    "$divide": [
                                        {"$subtract": ["$$NOW", "$created_at"]},
                                        86400000
                                    ]
                                },
                                "_id": 0  # Exclude _id field
                            }
                        },
                        "explanation": "Select order_id, create full name, calculate tax, compute order age in days"
                    },
                    "field_operations": {
                        "1": "Include field as-is",
                        "0": "Exclude field",
                        "$field_name": "Reference another field",
                        "expression": "Computed field using operators"
                    }
                },
                
                "$sort": {
                    "description": "Sorts documents by specified field(s)",
                    "syntax": {"$sort": {"field": 1/-1}},  # 1 = ascending, -1 = descending
                    "example": {
                        "stage": {"$sort": {"created_at": -1, "total_amount": -1}},
                        "explanation": "Sort by creation date (newest first), then by amount (highest first)"
                    },
                    "performance_tip": "Use indexes for sort fields to avoid in-memory sorting"
                },
                
                "$limit": {
                    "description": "Limits number of documents (like LIMIT in SQL)",
                    "syntax": {"$limit": "number"},
                    "example": {
                        "stage": {"$limit": 50},
                        "explanation": "Return only first 50 documents"
                    },
                    "use_with": "Often used after $sort for top-N queries"
                },
                
                "$skip": {
                    "description": "Skips specified number of documents",
                    "syntax": {"$skip": "number"},
                    "example": {
                        "stage": {"$skip": 20},
                        "explanation": "Skip first 20 documents"
                    },
                    "pagination": "Use with $limit for pagination: skip(page * limit)"
                },
                
                "$lookup": {
                    "description": "Performs left outer join with another collection",
                    "syntax": {
                        "$lookup": {
                            "from": "other_collection",
                            "localField": "field_in_current_collection", 
                            "foreignField": "field_in_other_collection",
                            "as": "output_array_name"
                        }
                    },
                    "example": {
                        "stage": {
                            "$lookup": {
                                "from": "products",
                                "localField": "product_id",
                                "foreignField": "_id",
                                "as": "product_details"
                            }
                        },
                        "explanation": "Join order items with product details",
                        "sql_equivalent": "LEFT JOIN products ON orders.product_id = products._id"
                    }
                },
                
                "$unwind": {
                    "description": "Deconstructs array field to create document for each array element",
                    "syntax": {"$unwind": "$array_field"},
                    "example": {
                        "input_document": {
                            "order_id": "ORD123",
                            "items": [
                                {"product": "A", "qty": 2},
                                {"product": "B", "qty": 1}
                            ]
                        },
                        "stage": {"$unwind": "$items"},
                        "output_documents": [
                            {"order_id": "ORD123", "items": {"product": "A", "qty": 2}},
                            {"order_id": "ORD123", "items": {"product": "B", "qty": 1}}
                        ]
                    },
                    "use_case": "Analyze individual array elements or prepare for grouping"
                },
                
                "$addFields": {
                    "description": "Adds new fields to documents (similar to $project but adds rather than reshapes)",
                    "syntax": {"$addFields": {"new_field": "$expression"}},
                    "example": {
                        "stage": {
                            "$addFields": {
                                "full_name": {"$concat": ["$first_name", " ", "$last_name"]},
                                "is_premium": {"$gte": ["$total_spent", 1000]},
                                "days_since_signup": {
                                    "$divide": [
                                        {"$subtract": ["$$NOW", "$created_at"]},
                                        86400000
                                    ]
                                }
                            }
                        },
                        "explanation": "Add full name, premium status flag, and days since signup"
                    }
                },
                
                "$facet": {
                    "description": "Runs multiple aggregation pipelines in parallel on same input",
                    "syntax": {"$facet": {"pipeline1_name": [stages], "pipeline2_name": [stages]}},
                    "example": {
                        "stage": {
                            "$facet": {
                                "by_status": [
                                    {"$group": {"_id": "$status", "count": {"$sum": 1}}}
                                ],
                                "by_month": [
                                    {"$group": {"_id": {"$month": "$created_at"}, "count": {"$sum": 1}}}
                                ],
                                "total_stats": [
                                    {"$group": {"_id": None, "total": {"$sum": 1}, "avg_amount": {"$avg": "$total"}}}
                                ]
                            }
                        },
                        "use_case": "Dashboard analytics with multiple views of same data"
                    }
                }
            }
        }
    
    @staticmethod
    def advanced_concepts() -> Dict[str, Any]:
        """
        Advanced MongoDB concepts and operations
        """
        return {
            "indexing_strategy": {
                "single_field_index": {
                    "description": "Index on single field for fast lookups",
                    "syntax": "db.collection.createIndex({field: 1})",  # 1 = ascending, -1 = descending
                    "use_case": "Equality queries, sorting by single field"
                },
                "compound_index": {
                    "description": "Index on multiple fields - order matters!",
                    "syntax": "db.collection.createIndex({field1: 1, field2: -1, field3: 1})",
                    "rule": "Equality filters first, then sort fields, then range filters",
                    "example": {
                        "index": {"user_id": 1, "created_at": -1, "status": 1},
                        "optimal_query": {"user_id": "123", "created_at": {"$gte": "date"}, "status": "active"},
                        "explanation": "Index supports user lookup, date sorting, and status filtering"
                    }
                },
                "text_index": {
                    "description": "Full-text search across string fields",
                    "syntax": "db.collection.createIndex({field1: 'text', field2: 'text'})",
                    "query": "db.collection.find({$text: {$search: 'search terms'}})"
                },
                "partial_index": {
                    "description": "Index only documents matching a condition",
                    "syntax": "db.collection.createIndex({field: 1}, {partialFilterExpression: {status: 'active'}})",
                    "benefit": "Smaller index size, faster operations on filtered subset"
                },
                "sparse_index": {
                    "description": "Index only documents with the indexed field",
                    "syntax": "db.collection.createIndex({optional_field: 1}, {sparse: true})",
                    "use_case": "Optional fields that are null/missing in many documents"
                }
            },
            
            "performance_optimization": {
                "query_execution_stages": {
                    "1_query_parsing": "MongoDB parses query and selects optimal plan",
                    "2_index_usage": "Uses indexes to find matching documents efficiently",
                    "3_document_examination": "Examines documents to apply additional filters",
                    "4_result_sorting": "Sorts results if requested (can use index for sorting)",
                    "5_result_limiting": "Applies skip/limit for pagination"
                },
                "explain_plan": {
                    "purpose": "Understand query performance and optimization opportunities",
                    "syntax": "db.collection.find(query).explain('executionStats')",
                    "key_metrics": {
                        "totalDocsExamined": "Total documents scanned (lower is better)",
                        "totalDocsReturned": "Documents in result set",
                        "executionTimeMillis": "Query execution time",
                        "indexName": "Index used (null means collection scan)",
                        "stage": "IXSCAN (index scan) vs COLLSCAN (collection scan)"
                    }
                },
                "optimization_techniques": {
                    "use_indexes": "Create indexes for frequently queried fields",
                    "filter_early": "Use $match early in aggregation pipelines",
                    "project_fields": "Use projection to limit returned fields",
                    "avoid_regex": "Avoid regex queries without proper indexing",
                    "batch_writes": "Use bulk operations for multiple writes",
                    "read_preferences": "Use appropriate read preferences for different use cases"
                }
            },
            
            "data_modeling_patterns": {
                "embedding": {
                    "description": "Store related data in single document",
                    "when_to_use": "1-to-few relationships, data accessed together",
                    "example": "Store order items as array within order document",
                    "pros": ["Single query to get all data", "Atomic updates", "Better performance"],
                    "cons": ["Document size limits", "Data duplication", "Complex queries"]
                },
                "referencing": {
                    "description": "Store references to other documents",
                    "when_to_use": "1-to-many or many-to-many relationships",
                    "example": "Store user_id reference in orders instead of full user data",
                    "pros": ["No data duplication", "Smaller documents", "Flexible relationships"],
                    "cons": ["Multiple queries needed", "No foreign key constraints", "Potential orphan references"]
                },
                "denormalization": {
                    "description": "Duplicate frequently accessed data",
                    "when_to_use": "Read-heavy applications, frequently accessed fields",
                    "example": "Store product name in order items for faster display",
                    "trade_off": "Storage space vs query performance"
                }
            },
            
            "transactions": {
                "description": "ACID transactions across multiple operations",
                "when_to_use": ["Financial operations", "Multi-document updates", "Data consistency requirements"],
                "syntax": {
                    "python_example": """
async with await client.start_session() as session:
    async with session.start_transaction():
        await collection1.update_one({...}, {...}, session=session)
        await collection2.insert_one({...}, session=session)
        # Transaction automatically commits if no exceptions
                    """
                },
                "limitations": ["Performance overhead", "WiredTiger storage engine only", "Replica set or sharded cluster required"]
            }
        }
    
    @staticmethod
    def common_patterns_and_examples() -> Dict[str, Any]:
        """
        Real-world examples of common MongoDB patterns in e-commerce
        """
        return {
            "user_authentication": {
                "description": "Common user login and profile queries",
                "examples": {
                    "login_by_email": {
                        "query": {"email": "user@example.com", "is_active": True},
                        "index": "email_unique",
                        "performance": "O(1) with unique index"
                    },
                    "update_last_login": {
                        "query": {"_id": "ObjectId"},
                        "update": {"$set": {"last_login": "timestamp"}, "$inc": {"login_count": 1}},
                        "explanation": "Atomic update of login timestamp and counter"
                    }
                }
            },
            
            "shopping_cart_operations": {
                "description": "Cart management patterns",
                "examples": {
                    "add_item_to_cart": {
                        "query": {"user_id": "user_id", "status": "active"},
                        "update": {
                            "$push": {"items": "item_object"},
                            "$set": {"updated_at": "timestamp"},
                            "$inc": {"item_count": 1}
                        },
                        "explanation": "Add item and update metadata atomically"
                    },
                    "update_item_quantity": {
                        "query": {"_id": "cart_id"},
                        "update": {"$set": {"items.$.quantity": "new_quantity"}},
                        "array_filter": {"item_id": "specific_item_id"},
                        "explanation": "Update specific array element using positional operator"
                    }
                }
            },
            
            "order_analytics": {
                "description": "Business intelligence and reporting queries",
                "examples": {
                    "monthly_sales_report": {
                        "pipeline": [
                            {"$match": {"created_at": {"$gte": "start_date", "$lt": "end_date"}}},
                            {"$group": {
                                "_id": {"$dateToString": {"format": "%Y-%m", "date": "$created_at"}},
                                "total_orders": {"$sum": 1},
                                "total_revenue": {"$sum": "$total_amount"},
                                "avg_order_value": {"$avg": "$total_amount"}
                            }},
                            {"$sort": {"_id": 1}}
                        ],
                        "explanation": "Group orders by month and calculate key metrics"
                    },
                    "top_selling_products": {
                        "pipeline": [
                            {"$unwind": "$items"},
                            {"$group": {
                                "_id": "$items.product_id",
                                "product_name": {"$first": "$items.product_name"},
                                "total_quantity": {"$sum": "$items.quantity"},
                                "total_revenue": {"$sum": "$items.total_price"}
                            }},
                            {"$sort": {"total_quantity": -1}},
                            {"$limit": 10}
                        ],
                        "explanation": "Analyze order items to find best-selling products"
                    }
                }
            }
        }


# MongoDB Best Practices for E-commerce Applications
MONGODB_BEST_PRACTICES = {
    "schema_design": {
        "rules": [
            "Design schema based on access patterns, not just data relationships",
            "Embed documents for 1-to-few relationships accessed together",
            "Reference documents for 1-to-many or many-to-many relationships",
            "Denormalize frequently accessed data for better read performance",
            "Keep document size under 16MB limit"
        ]
    },
    
    "indexing_strategy": {
        "guidelines": [
            "Create indexes for all query patterns used in production",
            "Use compound indexes with equality filters first, then sort fields, then range filters",
            "Monitor index usage and remove unused indexes",
            "Use partial indexes for filtered subsets of data",
            "Consider text indexes for search functionality"
        ]
    },
    
    "query_optimization": {
        "techniques": [
            "Use explain() to understand query performance",
            "Place $match stages early in aggregation pipelines",
            "Use projection to limit returned fields",
            "Implement proper pagination with skip/limit",
            "Use appropriate read preferences for different operations"
        ]
    },
    
    "data_consistency": {
        "strategies": [
            "Use transactions for multi-document operations requiring consistency",
            "Implement optimistic concurrency control with version fields",
            "Use atomic operations ($set, $inc, $push) for single document updates",
            "Design documents to minimize need for multi-document transactions",
            "Handle eventual consistency in distributed scenarios"
        ]
    }
}