"""
MongoDB Query Documentation for Products Module

This module provides comprehensive documentation for all MongoDB queries used
in the products repository with detailed explanations, sample data, and responses.

Author: System
Created: 2025
"""

from typing import Dict, List, Any


# Index Definitions for Products Collection
PRODUCT_INDEXES = {
    "unique_indexes": [
        {
            "name": "product_id_unique",
            "fields": [("product_id", 1)],
            "unique": True,
            "sparse": True,
            "description": "Custom product ID for external integrations",
            "usage": "API-friendly product identification"
        },
        {
            "name": "sku_unique", 
            "fields": [("sku", 1)],
            "unique": True,
            "sparse": True,
            "description": "Stock Keeping Unit uniqueness constraint",
            "usage": "Inventory management and product identification"
        },
        {
            "name": "slug_unique",
            "fields": [("slug", 1)],
            "unique": True,
            "sparse": True,
            "description": "SEO-friendly URL slug uniqueness",
            "usage": "SEO-optimized product URLs"
        }
    ],
    "single_field_indexes": [
        {
            "name": "status_idx",
            "fields": [("status", 1)],
            "description": "Product status filtering for catalog display",
            "usage": "Show only active products to customers",
            "sample_query": {"status": "active"}
        },
        {
            "name": "brand_idx",
            "fields": [("brand_id", 1)],
            "description": "Brand-based product filtering",
            "usage": "Brand pages and filtered search",
            "sample_query": {"brand_id": "507f1f77bcf86cd799439020"}
        },
        {
            "name": "created_at_desc_idx",
            "fields": [("created_at", -1)],
            "description": "Newest products first sorting",
            "usage": "New arrivals and chronological listing"
        }
    ],
    "compound_indexes": [
        {
            "name": "category_status_idx",
            "fields": [("category_ids", 1), ("status", 1)],
            "description": "Active products by category",
            "usage": "Category pages with active products only",
            "sample_query": {"category_ids": "507f1f77bcf86cd799439015", "status": "active"}
        },
        {
            "name": "subcategory_status_idx", 
            "fields": [("sub_category_ids", 1), ("status", 1)],
            "description": "Active products by subcategory",
            "usage": "Subcategory pages filtering"
        },
        {
            "name": "price_status_idx",
            "fields": [("pricing.base_price", 1), ("status", 1)],
            "description": "Price-based filtering with status",
            "usage": "Price range filters in search"
        },
        {
            "name": "popularity_status_idx",
            "fields": [("analytics.popularity_score", -1), ("status", 1)],
            "description": "Popular products sorting",
            "usage": "Featured and trending product lists"
        }
    ],
    "text_indexes": [
        {
            "name": "product_text_search_idx",
            "fields": [("name", "text"), ("description", "text"), ("tags", "text")],
            "description": "Full-text search across product content",
            "usage": "Product search functionality",
            "weights": {"name": 10, "description": 5, "tags": 1}
        }
    ],
    "geospatial_indexes": [
        {
            "name": "warehouse_location_idx",
            "fields": [("warehouse.location", "2dsphere")],
            "description": "Geospatial queries for local inventory",
            "usage": "Find products available in nearby warehouses"
        }
    ]
}


class ProductQueries:
    """
    Comprehensive MongoDB query documentation for the Products collection
    """
    
    @staticmethod
    def create_product() -> Dict[str, Any]:
        """
        Insert a new product with comprehensive data initialization
        
        MongoDB Operation: db.products.insertOne()
        
        The $ symbol explanation:
        - $ is MongoDB's operator prefix
        - Used for operations like $set, $push, $inc
        - Also used in aggregation for field references like $field_name
        """
        return {
            "operation": "insertOne",
            "collection": "products",
            "description": "Create new product with full catalog information",
            "operator_explanation": {
                "$": "MongoDB operator prefix - signals special operations or field references",
                "insertOne": "MongoDB method to add single document to collection",
                "collection": "Named group of documents (like table in SQL)"
            },
            "sample_input": {
                "name": "Premium Wireless Headphones",
                "slug": "premium-wireless-headphones-wh1000xm4",
                "description": "High-quality noise-canceling wireless headphones with premium audio drivers and extended battery life",
                "short_description": "Premium noise-canceling headphones with 30h battery",
                "sku": "WH-1000XM4-BLK",
                "product_id": "PROD_2025_WH_001",
                "category_ids": ["507f1f77bcf86cd799439015"],  # Electronics
                "sub_category_ids": ["507f1f77bcf86cd799439016"], # Audio
                "brand_id": "507f1f77bcf86cd799439020",
                "status": "active",
                "visibility": "public",
                "product_type": "physical",
                "pricing": {
                    "base_price": 299.99,
                    "sale_price": 249.99,
                    "cost_price": 150.00,
                    "currency": "USD",
                    "price_type": "fixed",
                    "is_taxable": True
                },
                "inventory": {
                    "management_type": "track_quantity",
                    "stock_quantity": 100,
                    "min_stock_level": 10,
                    "allow_backorders": False,
                    "track_inventory": True
                },
                "media": [
                    {
                        "url": "https://cdn.example.com/products/wh1000xm4/main.jpg",
                        "alt_text": "Premium Wireless Headphones - Main View",
                        "media_type": "image",
                        "is_primary": True,
                        "sort_order": 0
                    }
                ],
                "attributes": [
                    {"name": "Color", "value": "Black", "is_variation": True},
                    {"name": "Connectivity", "value": "Bluetooth 5.0", "is_variation": False},
                    {"name": "Battery Life", "value": "30 hours", "is_variation": False}
                ],
                "seo": {
                    "meta_title": "Premium Wireless Headphones - Noise Canceling | YourStore",
                    "meta_description": "Experience superior audio quality with our premium wireless headphones featuring active noise cancellation and 30-hour battery life.",
                    "meta_keywords": ["wireless headphones", "noise canceling", "bluetooth", "premium audio"]
                },
                "tags": ["electronics", "audio", "wireless", "premium", "noise-canceling"],
                "weight": {"value": 0.25, "unit": "kg"},
                "dimensions": {"length": 17.8, "width": 15.2, "height": 7.3, "unit": "cm"}
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439025",
                "product_id": "PROD_2025_WH_001",
                "name": "Premium Wireless Headphones",
                "slug": "premium-wireless-headphones-wh1000xm4",
                "sku": "WH-1000XM4-BLK",
                "status": "active",
                "pricing": {
                    "base_price": 299.99,
                    "sale_price": 249.99,
                    "currency": "USD"
                },
                "inventory": {
                    "stock_quantity": 100,
                    "track_inventory": True
                },
                "is_active": True,
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-15T10:30:00.000Z",
                "analytics": {
                    "view_count": 0,
                    "purchase_count": 0,
                    "popularity_score": 0
                }
            },
            "indexes_used": ["product_id_unique", "sku_unique", "slug_unique"],
            "write_concern": "acknowledged"
        }
    
    @staticmethod
    def get_product_by_id() -> Dict[str, Any]:
        """
        Retrieve product by MongoDB ObjectId
        
        MongoDB Operation: db.products.findOne()
        
        Explanation of operators used:
        - findOne(): Returns first document matching query
        - ObjectId(): MongoDB's unique identifier type (12-byte identifier)
        - is_active: Boolean field to implement soft deletes
        """
        return {
            "operation": "findOne",
            "collection": "products", 
            "description": "Fast primary key lookup for single product retrieval",
            "operator_explanation": {
                "findOne": "Returns first document matching the query criteria",
                "ObjectId": "MongoDB's 12-byte unique identifier (4-byte timestamp + 5-byte random + 3-byte counter)",
                "is_active": "Boolean flag for soft delete implementation (true = active, false = deleted)"
            },
            "query_pattern": {
                "_id": "ObjectId('507f1f77bcf86cd799439025')",
                "is_active": True
            },
            "sample_input": {
                "product_id": "507f1f77bcf86cd799439025"
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439025",
                "product_id": "PROD_2025_WH_001",
                "name": "Premium Wireless Headphones",
                "slug": "premium-wireless-headphones-wh1000xm4", 
                "description": "High-quality noise-canceling wireless headphones...",
                "pricing": {
                    "base_price": 299.99,
                    "sale_price": 249.99,
                    "currency": "USD"
                },
                "inventory": {
                    "stock_quantity": 95,
                    "min_stock_level": 10,
                    "track_inventory": True
                },
                "status": "active",
                "analytics": {
                    "view_count": 1247,
                    "purchase_count": 23,
                    "popularity_score": 8.7
                },
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-16T14:22:00.000Z"
            },
            "indexes_used": ["_id (primary)"],
            "performance": "O(1) - fastest possible lookup using primary key"
        }
    
    @staticmethod
    def get_products_by_category() -> Dict[str, Any]:
        """
        Get active products in a specific category with pagination
        
        MongoDB Operation: db.products.find()
        
        Key operators explained:
        - find(): Returns cursor to multiple documents matching query
        - $in: Matches any value in array (like SQL IN clause)
        - sort(): Orders results by specified field(s)
        - skip(): Skips specified number of documents (for pagination)
        - limit(): Limits number of returned documents
        """
        return {
            "operation": "find",
            "collection": "products",
            "description": "Category page product listing with active status filtering",
            "operator_explanation": {
                "find": "Returns cursor for multiple documents matching query criteria",
                "$in": "Matches documents where field value is in specified array (like SQL IN)",
                "sort": "Orders results - 1 for ascending, -1 for descending",
                "skip": "Pagination offset - skips first N documents",
                "limit": "Maximum documents to return"
            },
            "query_pattern": {
                "category_ids": {"$in": ["507f1f77bcf86cd799439015"]},
                "status": "active",
                "is_active": True
            },
            "sort_pattern": {"created_at": -1},  # -1 = descending (newest first)
            "pagination": {"skip": 0, "limit": 20},
            "sample_input": {
                "category_id": "507f1f77bcf86cd799439015",
                "skip": 0,
                "limit": 20
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439025",
                    "name": "Premium Wireless Headphones",
                    "slug": "premium-wireless-headphones-wh1000xm4",
                    "pricing": {
                        "base_price": 299.99,
                        "sale_price": 249.99
                    },
                    "inventory": {
                        "stock_quantity": 95,
                        "track_inventory": True
                    },
                    "media": [
                        {
                            "url": "https://cdn.example.com/products/wh1000xm4/main.jpg",
                            "is_primary": True
                        }
                    ],
                    "created_at": "2025-01-15T10:30:00.000Z"
                },
                {
                    "_id": "507f1f77bcf86cd799439026",
                    "name": "Gaming Mechanical Keyboard",
                    "slug": "gaming-mechanical-keyboard-rgb",
                    "pricing": {
                        "base_price": 149.99,
                        "sale_price": 129.99
                    },
                    "inventory": {
                        "stock_quantity": 67,
                        "track_inventory": True
                    },
                    "created_at": "2025-01-14T16:45:00.000Z"
                }
            ],
            "indexes_used": ["category_status_idx"],
            "performance": "O(log n) with compound index optimization"
        }
    
    @staticmethod
    def search_products_text() -> Dict[str, Any]:
        """
        Full-text search across product content
        
        MongoDB Operation: db.products.find() with $text
        
        Text search operators explained:
        - $text: Performs text search using text index
        - $search: Specifies search terms within $text operator
        - $meta: Retrieves metadata like text search score
        - "textScore": Special metadata for search relevance ranking
        """
        return {
            "operation": "find",
            "collection": "products",
            "description": "Full-text search with relevance scoring",
            "operator_explanation": {
                "$text": "Performs full-text search using text index on specified fields",
                "$search": "Search terms within $text - supports phrases, exclusions, etc.",
                "$meta": "Retrieves query metadata - here used for text search score",
                "textScore": "Relevance score calculated by MongoDB text search algorithm"
            },
            "query_pattern": {
                "$text": {"$search": "wireless headphones bluetooth"},
                "status": "active",
                "is_active": True
            },
            "projection": {"score": {"$meta": "textScore"}},
            "sort_pattern": {"score": {"$meta": "textScore"}},
            "sample_input": {
                "search_terms": "wireless headphones bluetooth",
                "limit": 10
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439025",
                    "name": "Premium Wireless Headphones",
                    "description": "High-quality noise-canceling wireless headphones with Bluetooth 5.0...",
                    "pricing": {"base_price": 299.99, "sale_price": 249.99},
                    "tags": ["electronics", "audio", "wireless", "bluetooth"],
                    "score": 2.8  # Higher score = more relevant
                },
                {
                    "_id": "507f1f77bcf86cd799439027",
                    "name": "Bluetooth Wireless Earbuds",
                    "description": "Compact wireless earbuds with active noise cancellation...",
                    "pricing": {"base_price": 89.99, "sale_price": 79.99},
                    "score": 2.1
                }
            ],
            "indexes_used": ["product_text_search_idx"],
            "performance": "O(log n) with text index optimization"
        }
    
    @staticmethod
    def update_product_inventory() -> Dict[str, Any]:
        """
        Update product stock quantity atomically
        
        MongoDB Operation: db.products.findOneAndUpdate()
        
        Update operators explained:
        - findOneAndUpdate(): Atomically finds and updates document
        - $set: Sets field values to new values
        - $inc: Increments numeric field by specified amount
        - returnDocument: "after" returns updated document, "before" returns original
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "products",
            "description": "Atomic inventory update with stock tracking",
            "operator_explanation": {
                "findOneAndUpdate": "Atomically finds document and updates it - prevents race conditions",
                "$set": "Sets specific fields to new values",
                "$inc": "Increments/decrements numeric fields (positive = increment, negative = decrement)",
                "returnDocument": "'after' returns updated doc, 'before' returns original doc"
            },
            "query_pattern": {
                "_id": "ObjectId('507f1f77bcf86cd799439025')",
                "is_active": True
            },
            "update_pattern": {
                "$set": {
                    "inventory.stock_quantity": 85,
                    "updated_at": "2025-01-16T15:30:00.000Z"
                },
                "$inc": {
                    "analytics.view_count": 1
                }
            },
            "options": {"returnDocument": "after"},
            "sample_input": {
                "product_id": "507f1f77bcf86cd799439025",
                "new_stock_quantity": 85,
                "increment_views": True
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439025",
                "name": "Premium Wireless Headphones",
                "inventory": {
                    "stock_quantity": 85,  # Updated value
                    "min_stock_level": 10,
                    "track_inventory": True
                },
                "analytics": {
                    "view_count": 1248,  # Incremented by 1
                    "purchase_count": 23,
                    "popularity_score": 8.7
                },
                "updated_at": "2025-01-16T15:30:00.000Z"
            },
            "indexes_used": ["_id (primary)"],
            "atomicity": "Single atomic operation prevents race conditions in inventory management"
        }
    
    @staticmethod
    def aggregate_product_analytics() -> Dict[str, Any]:
        """
        Advanced product analytics using aggregation pipeline
        
        MongoDB Operation: db.products.aggregate()
        
        Aggregation stages explained:
        - $match: Filters documents (like WHERE in SQL)
        - $group: Groups documents and performs calculations (like GROUP BY in SQL)  
        - $sort: Orders results
        - $project: Reshapes documents (like SELECT in SQL)
        - $limit: Limits result count
        """
        return {
            "operation": "aggregate",
            "collection": "products",
            "description": "Product performance analytics with sales metrics",
            "operator_explanation": {
                "$match": "First stage filter - reduces documents early for better performance",
                "$group": "Groups documents by specified field and performs aggregation operations",
                "$sort": "Orders grouped results - crucial for meaningful analytics",
                "$project": "Reshapes output documents - controls final structure",
                "$sum": "Aggregation operator that sums values in $group stage",
                "$avg": "Aggregation operator that calculates average in $group stage"
            },
            "pipeline": [
                {
                    "$match": {
                        "status": "active",
                        "is_active": True,
                        "created_at": {
                            "$gte": "2025-01-01T00:00:00.000Z",
                            "$lt": "2025-02-01T00:00:00.000Z"
                        }
                    }
                },
                {
                    "$group": {
                        "_id": {
                            "category": "$category_ids",
                            "brand": "$brand_id"
                        },
                        "product_count": {"$sum": 1},
                        "avg_price": {"$avg": "$pricing.base_price"},
                        "total_inventory_value": {
                            "$sum": {
                                "$multiply": [
                                    "$inventory.stock_quantity",
                                    "$pricing.cost_price"
                                ]
                            }
                        },
                        "total_views": {"$sum": "$analytics.view_count"},
                        "total_purchases": {"$sum": "$analytics.purchase_count"},
                        "products": {"$push": "$name"}
                    }
                },
                {
                    "$project": {
                        "category": "$_id.category",
                        "brand": "$_id.brand", 
                        "product_count": 1,
                        "avg_price": {"$round": ["$avg_price", 2]},
                        "total_inventory_value": {"$round": ["$total_inventory_value", 2]},
                        "total_views": 1,
                        "total_purchases": 1,
                        "conversion_rate": {
                            "$cond": {
                                "if": {"$gt": ["$total_views", 0]},
                                "then": {
                                    "$round": [
                                        {"$multiply": [
                                            {"$divide": ["$total_purchases", "$total_views"]},
                                            100
                                        ]},
                                        2
                                    ]
                                },
                                "else": 0
                            }
                        },
                        "_id": 0
                    }
                },
                {
                    "$sort": {"total_inventory_value": -1}
                },
                {
                    "$limit": 20
                }
            ],
            "sample_input": {
                "date_range": {
                    "start": "2025-01-01T00:00:00.000Z",
                    "end": "2025-02-01T00:00:00.000Z"
                }
            },
            "sample_output": [
                {
                    "category": ["507f1f77bcf86cd799439015"],
                    "brand": "507f1f77bcf86cd799439020",
                    "product_count": 15,
                    "avg_price": 189.67,
                    "total_inventory_value": 125840.50,
                    "total_views": 45672,
                    "total_purchases": 892,
                    "conversion_rate": 1.95
                },
                {
                    "category": ["507f1f77bcf86cd799439016"],
                    "brand": "507f1f77bcf86cd799439021", 
                    "product_count": 8,
                    "avg_price": 299.99,
                    "total_inventory_value": 89760.00,
                    "total_views": 23451,
                    "total_purchases": 445,
                    "conversion_rate": 1.90
                }
            ],
            "indexes_used": ["category_status_idx", "created_at_desc_idx"],
            "performance": "Optimized with early $match filtering and proper indexing"
        }
    
    @staticmethod
    def get_low_stock_products() -> Dict[str, Any]:
        """
        Find products with low inventory for reorder alerts
        
        MongoDB Operation: db.products.find() with comparison operators
        
        Comparison operators explained:
        - $lte: Less than or equal to (≤)
        - $gte: Greater than or equal to (≥)
        - $ne: Not equal to (≠)
        - $exists: Field exists or doesn't exist
        """
        return {
            "operation": "find",
            "collection": "products", 
            "description": "Inventory management - products needing reorder",
            "operator_explanation": {
                "$lte": "Less than or equal - finds values ≤ specified number",
                "$gte": "Greater than or equal - finds values ≥ specified number", 
                "$ne": "Not equal - excludes documents where field ≠ specified value",
                "$exists": "Checks if field exists (true) or doesn't exist (false)"
            },
            "query_pattern": {
                "$expr": {
                    "$lte": [
                        "$inventory.stock_quantity",
                        "$inventory.min_stock_level"
                    ]
                },
                "status": "active",
                "is_active": True,
                "inventory.track_inventory": True
            },
            "sort_pattern": {"inventory.stock_quantity": 1},  # Lowest stock first
            "sample_input": {
                "alert_threshold": "min_stock_level"
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439028",
                    "name": "USB-C Charging Cable 2m",
                    "sku": "USB-C-2M-WHT",
                    "inventory": {
                        "stock_quantity": 5,
                        "min_stock_level": 20,
                        "track_inventory": True
                    },
                    "pricing": {
                        "cost_price": 8.50,
                        "base_price": 19.99
                    },
                    "supplier_info": {
                        "supplier_id": "SUPP_001",
                        "lead_time_days": 7,
                        "min_order_quantity": 100
                    }
                },
                {
                    "_id": "507f1f77bcf86cd799439029",
                    "name": "Phone Screen Protector",
                    "sku": "SCR-PROT-IP14",
                    "inventory": {
                        "stock_quantity": 8,
                        "min_stock_level": 15,
                        "track_inventory": True
                    },
                    "pricing": {
                        "cost_price": 2.75,
                        "base_price": 12.99
                    }
                }
            ],
            "indexes_used": ["Custom compound index needed for $expr queries"],
            "business_use_case": "Automated reorder alerts and inventory management"
        }


class ProductVariantQueries:
    """
    MongoDB queries specific to Product Variants collection
    """
    
    @staticmethod
    def get_variants_by_product() -> Dict[str, Any]:
        """
        Get all variants for a specific product
        
        MongoDB Operation: db.product_variants.find()
        
        Array and reference operators:
        - Product variants are separate documents referencing main product
        - Uses product_id field to establish relationship
        - Allows independent variant inventory and pricing
        """
        return {
            "operation": "find", 
            "collection": "product_variants",
            "description": "Product variant listing for product detail pages",
            "operator_explanation": {
                "product_id_reference": "Foreign key relationship to products collection",
                "variant_attributes": "Key-value pairs defining variant differences (color, size, etc.)",
                "independent_inventory": "Each variant has separate stock tracking"
            },
            "query_pattern": {
                "product_id": "ObjectId('507f1f77bcf86cd799439025')",
                "status": "active",
                "is_active": True
            },
            "sort_pattern": {"position": 1, "created_at": 1},
            "sample_input": {
                "product_id": "507f1f77bcf86cd799439025"
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439030",
                    "variant_id": "VAR_WH_BLK_001",
                    "product_id": "507f1f77bcf86cd799439025",
                    "variant_name": "Black",
                    "sku": "WH-1000XM4-BLK",
                    "pricing": {
                        "base_price": 299.99,
                        "sale_price": 249.99,
                        "currency": "USD"
                    },
                    "inventory": {
                        "stock_quantity": 45,
                        "min_stock_level": 5
                    },
                    "attributes": [
                        {"name": "Color", "value": "Black", "hex_code": "#000000"},
                        {"name": "Material", "value": "Premium Plastic"}
                    ],
                    "media": [
                        {
                            "url": "https://cdn.example.com/variants/wh-black-main.jpg",
                            "is_primary": True
                        }
                    ],
                    "position": 0,
                    "is_default": True
                },
                {
                    "_id": "507f1f77bcf86cd799439031",
                    "variant_id": "VAR_WH_WHT_002", 
                    "product_id": "507f1f77bcf86cd799439025",
                    "variant_name": "White",
                    "sku": "WH-1000XM4-WHT",
                    "pricing": {
                        "base_price": 299.99,
                        "sale_price": 249.99,
                        "currency": "USD"
                    },
                    "inventory": {
                        "stock_quantity": 32,
                        "min_stock_level": 5
                    },
                    "attributes": [
                        {"name": "Color", "value": "White", "hex_code": "#FFFFFF"},
                        {"name": "Material", "value": "Premium Plastic"}
                    ],
                    "position": 1,
                    "is_default": False
                }
            ],
            "indexes_used": ["product_status_compound_idx"],
            "performance": "O(log n) with product_id compound indexing"
        }


# Advanced Product Query Patterns
ADVANCED_PRODUCT_PATTERNS = {
    "price_range_filtering": {
        "description": "Filter products within price range with active status",
        "query": {
            "pricing.sale_price": {"$gte": 50, "$lte": 200},
            "status": "active", 
            "is_active": True
        },
        "index_recommendation": "pricing.sale_price_status_compound_idx",
        "explanation": "Uses $gte (≥) and $lte (≤) for price boundaries"
    },
    
    "inventory_alerts": {
        "description": "Products below reorder point using $expr for field comparison",
        "query": {
            "$expr": {"$lte": ["$inventory.stock_quantity", "$inventory.min_stock_level"]},
            "inventory.track_inventory": True,
            "status": "active"
        },
        "explanation": "$expr allows comparing two fields within same document"
    },
    
    "recently_viewed_products": {
        "description": "Popular products based on view analytics",
        "aggregation": [
            {"$match": {"status": "active", "analytics.view_count": {"$gte": 100}}},
            {"$sort": {"analytics.view_count": -1}},
            {"$limit": 10}
        ],
        "business_logic": "Trending products for homepage display"
    },
    
    "category_tree_navigation": {
        "description": "Navigate product categories hierarchically", 
        "query": {
            "$or": [
                {"category_ids": {"$in": ["parent_category_id"]}},
                {"sub_category_ids": {"$in": ["child_category_ids"]}}
            ],
            "status": "active"
        },
        "explanation": "$or allows matching products in parent OR child categories"
    }
}


# MongoDB Optimization Tips for Products
PRODUCT_OPTIMIZATION_TIPS = {
    "indexing_best_practices": {
        "compound_index_order": "Equality filters first, then sort fields, then range filters",
        "sparse_indexes": "Use sparse indexes for optional fields like SKU or slug",
        "text_search_weights": "Weight product name higher than description in text search",
        "partial_indexes": "Index only active products if inactive products are rarely queried"
    },
    
    "query_performance": {
        "early_filtering": "Always filter by status and is_active first",
        "projection": "Use projection to limit returned fields in list views",
        "aggregation_optimization": "Place $match stages early in aggregation pipelines",
        "avoid_regex": "Use text search instead of regex for product search"
    },
    
    "data_modeling": {
        "embed_vs_reference": "Embed small, stable data (attributes, basic pricing)",
        "separate_analytics": "Consider separate collection for analytics data if frequently updated",
        "variant_strategy": "Separate variant documents for independent inventory tracking",
        "media_optimization": "Store media URLs, not binary data in MongoDB"
    }
}