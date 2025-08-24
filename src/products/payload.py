"""
Product Module Payload Examples
===============================

This file contains comprehensive payload examples for all product-related endpoints
including product management, variants, categories, reviews, and search functionality.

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
# PRODUCT MANAGEMENT PAYLOADS
# =============================================================================

class ProductPayloads:
    """Payloads for product management endpoints"""
    
    # GET /api/v1/products
    GET_PRODUCTS_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7b3b3b3b3b3b3b3b3b3b1",
                "product_id": "PROD_001234567890",
                "name": "Premium Wireless Bluetooth Headphones",
                "description": "High-quality wireless headphones with active noise cancellation, 30-hour battery life, and premium sound quality perfect for music lovers and professionals.",
                "category_ids": ["60f7a1a1a1a1a1a1a1a1a1a1", "60f7a2a2a2a2a2a2a2a2a2a2"],
                "sub_category_ids": ["60f7b1b1b1b1b1b1b1b1b1b1"],
                "images": [
                    {
                        "id": "60f7c1c1c1c1c1c1c1c1c1c1",
                        "image_url": "https://example.com/products/headphones_main.jpg",
                        "is_primary": True,
                        "alt_text": "Premium Wireless Headphones - Main View"
                    },
                    {
                        "id": "60f7c2c2c2c2c2c2c2c2c2c2",
                        "image_url": "https://example.com/products/headphones_side.jpg",
                        "is_primary": False,
                        "alt_text": "Premium Wireless Headphones - Side View"
                    }
                ],
                "variants": [
                    {
                        "id": "60f7d1d1d1d1d1d1d1d1d1d1",
                        "variant_name": "Black - Standard",
                        "price": 199.99,
                        "mrp": 249.99,
                        "sku": "PWH-BLK-STD-001",
                        "stock": 45,
                        "unit": "piece",
                        "discount": 20.0,
                        "dimension": "18cm x 15cm x 8cm",
                        "attributes": {
                            "color": "Black",
                            "size": "Standard",
                            "weight": "250g",
                            "material": "Premium ABS Plastic"
                        }
                    },
                    {
                        "id": "60f7d2d2d2d2d2d2d2d2d2d2",
                        "variant_name": "White - Standard",
                        "price": 199.99,
                        "mrp": 249.99,
                        "sku": "PWH-WHT-STD-001",
                        "stock": 32,
                        "unit": "piece",
                        "discount": 20.0,
                        "dimension": "18cm x 15cm x 8cm",
                        "attributes": {
                            "color": "White",
                            "size": "Standard",
                            "weight": "250g",
                            "material": "Premium ABS Plastic"
                        }
                    }
                ],
                "reviews_summary": {
                    "average_rating": 4.6,
                    "total_reviews": 127,
                    "rating_distribution": {
                        "5": 78,
                        "4": 32,
                        "3": 12,
                        "2": 3,
                        "1": 2
                    }
                },
                "vendor_info": {
                    "vendor_id": "VEN_123456789",
                    "vendor_name": "TechStore Pro",
                    "vendor_rating": 4.8
                },
                "pricing": {
                    "min_price": 199.99,
                    "max_price": 199.99,
                    "min_mrp": 249.99,
                    "max_mrp": 249.99,
                    "max_discount": 20.0
                },
                "availability": {
                    "in_stock": True,
                    "total_stock": 77,
                    "low_stock_threshold": 10,
                    "is_low_stock": False
                },
                "seo": {
                    "slug": "premium-wireless-bluetooth-headphones",
                    "meta_title": "Premium Wireless Bluetooth Headphones - TechStore",
                    "meta_description": "High-quality wireless headphones with noise cancellation and 30-hour battery"
                },
                "is_active": True,
                "created_at": "2024-06-15T08:20:00Z",
                "updated_at": "2025-01-15T12:00:00Z"
            }
        ],
        "pagination": {
            "page": 1,
            "per_page": 20,
            "total": 1250,
            "pages": 63
        },
        "filters_applied": {
            "category": "electronics",
            "price_range": {
                "min": 100,
                "max": 300
            },
            "in_stock_only": True,
            "sort_by": "popularity"
        }
    }
    
    # GET /api/v1/products/{product_id}
    GET_PRODUCT_BY_ID_RESPONSE = {
        "success": True,
        "data": {
            "id": "60f7b3b3b3b3b3b3b3b3b3b1",
            "product_id": "PROD_001234567890",
            "name": "Premium Wireless Bluetooth Headphones",
            "description": "High-quality wireless headphones with active noise cancellation, 30-hour battery life, and premium sound quality perfect for music lovers and professionals.",
            "detailed_description": "Experience audio like never before with our Premium Wireless Bluetooth Headphones. Featuring advanced active noise cancellation technology, these headphones deliver crystal-clear sound quality whether you're listening to music, taking calls, or watching videos. The 30-hour battery life ensures uninterrupted listening, while the comfortable over-ear design makes them perfect for extended use.",
            "specifications": {
                "driver_size": "40mm",
                "frequency_response": "20Hz - 20kHz",
                "impedance": "32 ohms",
                "sensitivity": "105dB",
                "bluetooth_version": "5.0",
                "battery_life": "30 hours",
                "charging_time": "2 hours",
                "weight": "250g"
            },
            "category_ids": ["60f7a1a1a1a1a1a1a1a1a1a1", "60f7a2a2a2a2a2a2a2a2a2a2"],
            "sub_category_ids": ["60f7b1b1b1b1b1b1b1b1b1b1"],
            "categories": [
                {
                    "id": "60f7a1a1a1a1a1a1a1a1a1a1",
                    "name": "Electronics",
                    "slug": "electronics"
                },
                {
                    "id": "60f7a2a2a2a2a2a2a2a2a2a2",
                    "name": "Audio & Video",
                    "slug": "audio-video"
                }
            ],
            "sub_categories": [
                {
                    "id": "60f7b1b1b1b1b1b1b1b1b1b1",
                    "name": "Headphones",
                    "slug": "headphones"
                }
            ],
            "images": [
                {
                    "id": "60f7c1c1c1c1c1c1c1c1c1c1",
                    "image_url": "https://example.com/products/headphones_main.jpg",
                    "is_primary": True,
                    "alt_text": "Premium Wireless Headphones - Main View",
                    "order": 1
                },
                {
                    "id": "60f7c2c2c2c2c2c2c2c2c2c2",
                    "image_url": "https://example.com/products/headphones_side.jpg",
                    "is_primary": False,
                    "alt_text": "Premium Wireless Headphones - Side View",
                    "order": 2
                },
                {
                    "id": "60f7c3c3c3c3c3c3c3c3c3c3",
                    "image_url": "https://example.com/products/headphones_accessories.jpg",
                    "is_primary": False,
                    "alt_text": "Premium Wireless Headphones - Accessories",
                    "order": 3
                }
            ],
            "variants": [
                {
                    "id": "60f7d1d1d1d1d1d1d1d1d1d1",
                    "variant_name": "Black - Standard",
                    "price": 199.99,
                    "mrp": 249.99,
                    "sku": "PWH-BLK-STD-001",
                    "stock": 45,
                    "unit": "piece",
                    "discount": 20.0,
                    "dimension": "18cm x 15cm x 8cm",
                    "attributes": {
                        "color": "Black",
                        "size": "Standard",
                        "weight": "250g",
                        "material": "Premium ABS Plastic",
                        "warranty": "2 years"
                    },
                    "is_available": True
                }
            ],
            "reviews_summary": {
                "average_rating": 4.6,
                "total_reviews": 127,
                "rating_distribution": {
                    "5": 78,
                    "4": 32,
                    "3": 12,
                    "2": 3,
                    "1": 2
                }
            },
            "vendor_info": {
                "vendor_id": "VEN_123456789",
                "vendor_name": "TechStore Pro",
                "vendor_rating": 4.8,
                "vendor_verified": True,
                "fulfillment_time": "1-2 business days"
            },
            "shipping_info": {
                "free_shipping": True,
                "shipping_cost": 0.00,
                "estimated_delivery": "3-5 business days",
                "express_delivery_available": True,
                "express_delivery_cost": 9.99,
                "express_delivery_time": "1-2 business days"
            },
            "warranty_info": {
                "warranty_period": "2 years",
                "warranty_type": "Manufacturer warranty",
                "warranty_details": "Covers manufacturing defects and hardware failures"
            },
            "tags": ["wireless", "bluetooth", "noise-cancellation", "premium", "audio"],
            "related_products": ["PROD_002", "PROD_003", "PROD_004"],
            "is_active": True,
            "created_at": "2024-06-15T08:20:00Z",
            "updated_at": "2025-01-15T12:00:00Z"
        }
    }
    
    # POST /api/v1/products (Admin/Vendor endpoint)
    CREATE_PRODUCT_REQUEST = {
        "name": "Smart Fitness Tracker Pro",
        "description": "Advanced fitness tracker with heart rate monitoring, GPS tracking, sleep analysis, and 7-day battery life.",
        "detailed_description": "Take your fitness journey to the next level with the Smart Fitness Tracker Pro. This advanced wearable device offers comprehensive health and fitness monitoring with features like continuous heart rate tracking, built-in GPS for accurate workout mapping, detailed sleep analysis, and smart notifications. With a vibrant color display and 7-day battery life, it's the perfect companion for your active lifestyle.",
        "specifications": {
            "display": "1.4 inch AMOLED",
            "battery_life": "7 days",
            "water_resistance": "5ATM",
            "sensors": ["Heart rate", "GPS", "Accelerometer", "Gyroscope", "SpO2"],
            "compatibility": "iOS 12+, Android 6.0+",
            "connectivity": "Bluetooth 5.0, Wi-Fi"
        },
        "category_ids": ["60f7a1a1a1a1a1a1a1a1a1a1", "60f7a3a3a3a3a3a3a3a3a3a3"],
        "sub_category_ids": ["60f7b2b2b2b2b2b2b2b2b2b2"],
        "images": [
            {
                "image_url": "https://example.com/products/fitness_tracker_main.jpg",
                "is_primary": True,
                "alt_text": "Smart Fitness Tracker Pro - Main View"
            },
            {
                "image_url": "https://example.com/products/fitness_tracker_display.jpg",
                "is_primary": False,
                "alt_text": "Smart Fitness Tracker Pro - Display View"
            }
        ],
        "variants": [
            {
                "variant_name": "Black - Small",
                "price": 149.99,
                "mrp": 199.99,
                "sku": "SFT-BLK-SML-001",
                "stock": 50,
                "unit": "piece",
                "discount": 25.0,
                "dimension": "4.2cm x 3.6cm x 1.2cm",
                "attributes": {
                    "color": "Black",
                    "size": "Small",
                    "band_width": "20mm",
                    "weight": "32g"
                }
            },
            {
                "variant_name": "Blue - Medium",
                "price": 149.99,
                "mrp": 199.99,
                "sku": "SFT-BLU-MED-001",
                "stock": 35,
                "unit": "piece",
                "discount": 25.0,
                "dimension": "4.2cm x 3.6cm x 1.2cm",
                "attributes": {
                    "color": "Blue",
                    "size": "Medium",
                    "band_width": "20mm",
                    "weight": "32g"
                }
            }
        ],
        "tags": ["fitness", "tracker", "smartwatch", "health", "gps"],
        "warranty_period": "1 year",
        "return_policy": "30-day return policy"
    }
    
    CREATE_PRODUCT_RESPONSE = {
        "success": True,
        "message": "Product created successfully",
        "data": {
            "id": "60f7b4b4b4b4b4b4b4b4b4b4",
            "product_id": "PROD_001234567891",
            "name": "Smart Fitness Tracker Pro",
            "slug": "smart-fitness-tracker-pro",
            "variants_count": 2,
            "images_count": 2,
            "status": "draft",
            "created_at": "2025-01-15T16:00:00Z"
        }
    }
    
    # PUT /api/v1/products/{product_id}
    UPDATE_PRODUCT_REQUEST = {
        "name": "Smart Fitness Tracker Pro Max",
        "description": "Enhanced fitness tracker with advanced features including ECG monitoring, stress tracking, and extended battery life.",
        "specifications": {
            "display": "1.4 inch AMOLED",
            "battery_life": "10 days",
            "water_resistance": "5ATM",
            "sensors": ["Heart rate", "GPS", "Accelerometer", "Gyroscope", "SpO2", "ECG"],
            "compatibility": "iOS 12+, Android 6.0+",
            "connectivity": "Bluetooth 5.2, Wi-Fi"
        },
        "tags": ["fitness", "tracker", "smartwatch", "health", "gps", "ecg"],
        "warranty_period": "2 years"
    }
    
    UPDATE_PRODUCT_RESPONSE = {
        "success": True,
        "message": "Product updated successfully",
        "data": {
            "id": "60f7b4b4b4b4b4b4b4b4b4b4",
            "name": "Smart Fitness Tracker Pro Max",
            "updated_at": "2025-01-15T16:15:00Z"
        }
    }
    
    # DELETE /api/v1/products/{product_id}
    DELETE_PRODUCT_RESPONSE = {
        "success": True,
        "message": "Product deleted successfully"
    }


# =============================================================================
# PRODUCT VARIANT PAYLOADS
# =============================================================================

class VariantPayloads:
    """Payloads for product variant management endpoints"""
    
    # GET /api/v1/products/{product_id}/variants
    GET_VARIANTS_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7d1d1d1d1d1d1d1d1d1d1",
                "variant_id": "VAR_001234567890",
                "product_id": "60f7b3b3b3b3b3b3b3b3b3b1",
                "variant_name": "Black - Standard",
                "price": 199.99,
                "mrp": 249.99,
                "sku": "PWH-BLK-STD-001",
                "stock": 45,
                "unit": "piece",
                "discount": 20.0,
                "discount_amount": 50.00,
                "final_price": 199.99,
                "dimension": "18cm x 15cm x 8cm",
                "weight": "250g",
                "attributes": {
                    "color": "Black",
                    "size": "Standard",
                    "material": "Premium ABS Plastic",
                    "warranty": "2 years"
                },
                "images": [
                    {
                        "id": "60f7c1c1c1c1c1c1c1c1c1c1",
                        "image_url": "https://example.com/variants/headphones_black.jpg",
                        "is_primary": True
                    }
                ],
                "availability": {
                    "is_available": True,
                    "stock_status": "in_stock",
                    "estimated_restock": None
                },
                "is_active": True,
                "created_at": "2024-06-15T08:25:00Z",
                "updated_at": "2025-01-15T12:00:00Z"
            },
            {
                "id": "60f7d2d2d2d2d2d2d2d2d2d2",
                "variant_id": "VAR_001234567891",
                "product_id": "60f7b3b3b3b3b3b3b3b3b3b1",
                "variant_name": "White - Standard",
                "price": 199.99,
                "mrp": 249.99,
                "sku": "PWH-WHT-STD-001",
                "stock": 5,
                "unit": "piece",
                "discount": 20.0,
                "discount_amount": 50.00,
                "final_price": 199.99,
                "dimension": "18cm x 15cm x 8cm",
                "weight": "250g",
                "attributes": {
                    "color": "White",
                    "size": "Standard",
                    "material": "Premium ABS Plastic",
                    "warranty": "2 years"
                },
                "images": [
                    {
                        "id": "60f7c2c2c2c2c2c2c2c2c2c2",
                        "image_url": "https://example.com/variants/headphones_white.jpg",
                        "is_primary": True
                    }
                ],
                "availability": {
                    "is_available": True,
                    "stock_status": "low_stock",
                    "estimated_restock": "2025-01-20T00:00:00Z"
                },
                "is_active": True,
                "created_at": "2024-06-15T08:25:00Z",
                "updated_at": "2025-01-15T12:00:00Z"
            }
        ]
    }
    
    # GET /api/v1/products/{product_id}/variants/{variant_id}
    GET_VARIANT_BY_ID_RESPONSE = {
        "success": True,
        "data": {
            "id": "60f7d1d1d1d1d1d1d1d1d1d1",
            "variant_id": "VAR_001234567890",
            "product_id": "60f7b3b3b3b3b3b3b3b3b3b1",
            "variant_name": "Black - Standard",
            "price": 199.99,
            "mrp": 249.99,
            "sku": "PWH-BLK-STD-001",
            "stock": 45,
            "reserved_stock": 3,
            "available_stock": 42,
            "unit": "piece",
            "discount": 20.0,
            "discount_amount": 50.00,
            "final_price": 199.99,
            "dimension": "18cm x 15cm x 8cm",
            "weight": "250g",
            "attributes": {
                "color": "Black",
                "size": "Standard",
                "material": "Premium ABS Plastic",
                "warranty": "2 years",
                "compatibility": "Universal"
            },
            "inventory_details": {
                "low_stock_threshold": 10,
                "reorder_level": 20,
                "max_stock_level": 100,
                "supplier_code": "SUPP_001",
                "last_restocked": "2025-01-10T14:30:00Z"
            },
            "pricing_history": [
                {
                    "price": 199.99,
                    "mrp": 249.99,
                    "effective_from": "2025-01-01T00:00:00Z",
                    "reason": "New Year promotion"
                }
            ],
            "images": [
                {
                    "id": "60f7c1c1c1c1c1c1c1c1c1c1",
                    "image_url": "https://example.com/variants/headphones_black_main.jpg",
                    "is_primary": True,
                    "alt_text": "Black Headphones - Main View"
                },
                {
                    "id": "60f7c1c1c1c1c1c1c1c1c1c2",
                    "image_url": "https://example.com/variants/headphones_black_detail.jpg",
                    "is_primary": False,
                    "alt_text": "Black Headphones - Detail View"
                }
            ],
            "availability": {
                "is_available": True,
                "stock_status": "in_stock",
                "estimated_restock": None,
                "backorder_allowed": True
            },
            "shipping_details": {
                "weight": "250g",
                "dimensions": {
                    "length": "18cm",
                    "width": "15cm", 
                    "height": "8cm"
                },
                "shipping_class": "standard",
                "fragile": False
            },
            "is_active": True,
            "created_at": "2024-06-15T08:25:00Z",
            "updated_at": "2025-01-15T12:00:00Z"
        }
    }
    
    # POST /api/v1/products/{product_id}/variants
    CREATE_VARIANT_REQUEST = {
        "variant_name": "Red - Standard",
        "price": 199.99,
        "mrp": 249.99,
        "sku": "PWH-RED-STD-001",
        "stock": 30,
        "unit": "piece",
        "discount": 20.0,
        "dimension": "18cm x 15cm x 8cm",
        "attributes": {
            "color": "Red",
            "size": "Standard",
            "weight": "250g",
            "material": "Premium ABS Plastic",
            "warranty": "2 years"
        },
        "images": [
            {
                "image_url": "https://example.com/variants/headphones_red.jpg",
                "is_primary": True,
                "alt_text": "Red Headphones - Main View"
            }
        ]
    }
    
    CREATE_VARIANT_RESPONSE = {
        "success": True,
        "message": "Product variant created successfully",
        "data": {
            "id": "60f7d3d3d3d3d3d3d3d3d3d3",
            "variant_id": "VAR_001234567892",
            "variant_name": "Red - Standard",
            "sku": "PWH-RED-STD-001",
            "price": 199.99,
            "stock": 30,
            "created_at": "2025-01-15T16:30:00Z"
        }
    }
    
    # PUT /api/v1/products/{product_id}/variants/{variant_id}
    UPDATE_VARIANT_REQUEST = {
        "price": 189.99,
        "stock": 55,
        "discount": 24.0,
        "attributes": {
            "color": "Black",
            "size": "Standard",
            "weight": "245g",
            "material": "Premium ABS Plastic",
            "warranty": "2 years",
            "updated_feature": "Enhanced bass response"
        }
    }
    
    UPDATE_VARIANT_RESPONSE = {
        "success": True,
        "message": "Product variant updated successfully",
        "data": {
            "id": "60f7d1d1d1d1d1d1d1d1d1d1",
            "variant_name": "Black - Standard",
            "price": 189.99,
            "stock": 55,
            "discount": 24.0,
            "updated_at": "2025-01-15T16:45:00Z"
        }
    }
    
    # DELETE /api/v1/products/{product_id}/variants/{variant_id}
    DELETE_VARIANT_RESPONSE = {
        "success": True,
        "message": "Product variant deleted successfully"
    }


# =============================================================================
# PRODUCT SEARCH PAYLOADS
# =============================================================================

class SearchPayloads:
    """Payloads for product search endpoints"""
    
    # GET /api/v1/products/search
    SEARCH_PRODUCTS_REQUEST_PARAMS = {
        "q": "wireless headphones",
        "category": "electronics",
        "min_price": "50",
        "max_price": "300",
        "brand": "Apple,Sony,Bose",
        "rating": "4",
        "in_stock": "true",
        "sort_by": "popularity",
        "sort_order": "desc",
        "page": "1",
        "per_page": "20"
    }
    
    SEARCH_PRODUCTS_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7b3b3b3b3b3b3b3b3b3b1",
                "name": "Premium Wireless Bluetooth Headphones",
                "slug": "premium-wireless-bluetooth-headphones",
                "description": "High-quality wireless headphones with active noise cancellation",
                "images": [
                    {
                        "image_url": "https://example.com/products/headphones_main.jpg",
                        "is_primary": True
                    }
                ],
                "pricing": {
                    "min_price": 199.99,
                    "max_price": 199.99,
                    "min_mrp": 249.99,
                    "max_mrp": 249.99,
                    "max_discount": 20.0,
                    "currency": "USD"
                },
                "availability": {
                    "in_stock": True,
                    "total_stock": 77
                },
                "reviews": {
                    "average_rating": 4.6,
                    "total_reviews": 127
                },
                "vendor": {
                    "vendor_name": "TechStore Pro",
                    "vendor_rating": 4.8
                },
                "badges": ["bestseller", "fast_delivery", "top_rated"],
                "search_relevance_score": 0.95
            },
            {
                "id": "60f7b5b5b5b5b5b5b5b5b5b5",
                "name": "Professional Wireless Headphones Studio",
                "slug": "professional-wireless-headphones-studio",
                "description": "Professional-grade wireless headphones for studio recording and music production",
                "images": [
                    {
                        "image_url": "https://example.com/products/studio_headphones.jpg",
                        "is_primary": True
                    }
                ],
                "pricing": {
                    "min_price": 299.99,
                    "max_price": 299.99,
                    "min_mrp": 349.99,
                    "max_mrp": 349.99,
                    "max_discount": 14.3,
                    "currency": "USD"
                },
                "availability": {
                    "in_stock": True,
                    "total_stock": 23
                },
                "reviews": {
                    "average_rating": 4.8,
                    "total_reviews": 89
                },
                "vendor": {
                    "vendor_name": "Audio Pro Store",
                    "vendor_rating": 4.9
                },
                "badges": ["professional", "premium_quality"],
                "search_relevance_score": 0.87
            }
        ],
        "search_metadata": {
            "query": "wireless headphones",
            "total_results": 48,
            "search_time_ms": 125,
            "filters_applied": {
                "category": "electronics",
                "price_range": "50-300",
                "in_stock": True
            },
            "suggestions": [
                "wireless earbuds",
                "bluetooth speakers",
                "noise cancelling headphones"
            ]
        },
        "pagination": {
            "page": 1,
            "per_page": 20,
            "total": 48,
            "pages": 3
        }
    }
    
    # GET /api/v1/products/autocomplete
    AUTOCOMPLETE_REQUEST_PARAMS = {
        "q": "wirele",
        "limit": "10"
    }
    
    AUTOCOMPLETE_RESPONSE = {
        "success": True,
        "data": {
            "suggestions": [
                {
                    "text": "wireless headphones",
                    "category": "Electronics",
                    "result_count": 48,
                    "type": "product"
                },
                {
                    "text": "wireless charger",
                    "category": "Electronics",
                    "result_count": 32,
                    "type": "product"
                },
                {
                    "text": "wireless mouse",
                    "category": "Electronics",
                    "result_count": 25,
                    "type": "product"
                },
                {
                    "text": "wireless keyboard",
                    "category": "Electronics",
                    "result_count": 18,
                    "type": "product"
                },
                {
                    "text": "wireless earbuds",
                    "category": "Electronics",
                    "result_count": 67,
                    "type": "product"
                }
            ],
            "popular_searches": [
                "wireless headphones",
                "bluetooth speakers",
                "smartwatch"
            ]
        }
    }
    
    # GET /api/v1/products/filters
    GET_SEARCH_FILTERS_RESPONSE = {
        "success": True,
        "data": {
            "categories": [
                {
                    "id": "60f7a1a1a1a1a1a1a1a1a1a1",
                    "name": "Electronics",
                    "product_count": 1250,
                    "subcategories": [
                        {
                            "id": "60f7b1b1b1b1b1b1b1b1b1b1",
                            "name": "Headphones",
                            "product_count": 125
                        },
                        {
                            "id": "60f7b2b2b2b2b2b2b2b2b2b2",
                            "name": "Speakers",
                            "product_count": 89
                        }
                    ]
                }
            ],
            "brands": [
                {
                    "name": "Apple",
                    "product_count": 89,
                    "logo_url": "https://example.com/brands/apple.jpg"
                },
                {
                    "name": "Sony",
                    "product_count": 145,
                    "logo_url": "https://example.com/brands/sony.jpg"
                },
                {
                    "name": "Bose",
                    "product_count": 67,
                    "logo_url": "https://example.com/brands/bose.jpg"
                }
            ],
            "price_ranges": [
                {
                    "label": "Under $50",
                    "min": 0,
                    "max": 50,
                    "product_count": 234
                },
                {
                    "label": "$50 - $100",
                    "min": 50,
                    "max": 100,
                    "product_count": 445
                },
                {
                    "label": "$100 - $200",
                    "min": 100,
                    "max": 200,
                    "product_count": 332
                },
                {
                    "label": "Over $200",
                    "min": 200,
                    "max": null,
                    "product_count": 189
                }
            ],
            "ratings": [
                {
                    "stars": 5,
                    "label": "5 stars",
                    "product_count": 445
                },
                {
                    "stars": 4,
                    "label": "4 stars & up",
                    "product_count": 889
                },
                {
                    "stars": 3,
                    "label": "3 stars & up", 
                    "product_count": 1156
                }
            ],
            "attributes": [
                {
                    "name": "Color",
                    "values": [
                        {"value": "Black", "product_count": 445},
                        {"value": "White", "product_count": 332},
                        {"value": "Silver", "product_count": 223}
                    ]
                },
                {
                    "name": "Size",
                    "values": [
                        {"value": "Small", "product_count": 156},
                        {"value": "Medium", "product_count": 234},
                        {"value": "Large", "product_count": 178}
                    ]
                }
            ]
        }
    }


# =============================================================================
# PRODUCT CATEGORIES PAYLOADS
# =============================================================================

class CategoryPayloads:
    """Payloads for product category endpoints"""
    
    # GET /api/v1/categories
    GET_CATEGORIES_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7a1a1a1a1a1a1a1a1a1a1",
                "name": "Electronics",
                "slug": "electronics",
                "description": "Electronic devices and gadgets",
                "image_url": "https://example.com/categories/electronics.jpg",
                "icon_url": "https://example.com/icons/electronics.svg",
                "product_count": 1250,
                "parent_id": None,
                "level": 1,
                "sort_order": 1,
                "subcategories": [
                    {
                        "id": "60f7b1b1b1b1b1b1b1b1b1b1",
                        "name": "Headphones & Audio",
                        "slug": "headphones-audio",
                        "product_count": 125,
                        "image_url": "https://example.com/categories/headphones.jpg"
                    },
                    {
                        "id": "60f7b2b2b2b2b2b2b2b2b2b2",
                        "name": "Mobile & Accessories",
                        "slug": "mobile-accessories",
                        "product_count": 445,
                        "image_url": "https://example.com/categories/mobile.jpg"
                    }
                ],
                "is_active": True,
                "created_at": "2024-01-15T10:00:00Z"
            },
            {
                "id": "60f7a2a2a2a2a2a2a2a2a2a2",
                "name": "Fashion",
                "slug": "fashion",
                "description": "Clothing, shoes, and accessories",
                "image_url": "https://example.com/categories/fashion.jpg",
                "icon_url": "https://example.com/icons/fashion.svg",
                "product_count": 2150,
                "parent_id": None,
                "level": 1,
                "sort_order": 2,
                "subcategories": [
                    {
                        "id": "60f7b3b3b3b3b3b3b3b3b3b3",
                        "name": "Men's Fashion",
                        "slug": "mens-fashion",
                        "product_count": 890,
                        "image_url": "https://example.com/categories/mens-fashion.jpg"
                    },
                    {
                        "id": "60f7b4b4b4b4b4b4b4b4b4b4",
                        "name": "Women's Fashion",
                        "slug": "womens-fashion", 
                        "product_count": 1260,
                        "image_url": "https://example.com/categories/womens-fashion.jpg"
                    }
                ],
                "is_active": True,
                "created_at": "2024-01-15T10:00:00Z"
            }
        ],
        "metadata": {
            "total_categories": 12,
            "active_categories": 12,
            "total_products": 5430
        }
    }
    
    # GET /api/v1/categories/{category_id}/products
    GET_CATEGORY_PRODUCTS_RESPONSE = {
        "success": True,
        "data": {
            "category_info": {
                "id": "60f7a1a1a1a1a1a1a1a1a1a1",
                "name": "Electronics",
                "slug": "electronics",
                "description": "Electronic devices and gadgets",
                "breadcrumb": [
                    {
                        "name": "Home",
                        "slug": "home"
                    },
                    {
                        "name": "Electronics", 
                        "slug": "electronics"
                    }
                ]
            },
            "products": [
                {
                    "id": "60f7b3b3b3b3b3b3b3b3b3b1",
                    "name": "Premium Wireless Bluetooth Headphones",
                    "slug": "premium-wireless-bluetooth-headphones",
                    "images": [
                        {
                            "image_url": "https://example.com/products/headphones_main.jpg",
                            "is_primary": True
                        }
                    ],
                    "pricing": {
                        "min_price": 199.99,
                        "max_price": 199.99,
                        "currency": "USD"
                    },
                    "reviews": {
                        "average_rating": 4.6,
                        "total_reviews": 127
                    },
                    "availability": {
                        "in_stock": True
                    }
                }
            ],
            "subcategories": [
                {
                    "id": "60f7b1b1b1b1b1b1b1b1b1b1",
                    "name": "Headphones & Audio",
                    "slug": "headphones-audio",
                    "product_count": 125,
                    "image_url": "https://example.com/categories/headphones.jpg"
                }
            ]
        },
        "pagination": {
            "page": 1,
            "per_page": 20,
            "total": 1250,
            "pages": 63
        }
    }


# =============================================================================
# PRODUCT REVIEWS PAYLOADS
# =============================================================================

class ReviewPayloads:
    """Payloads for product review endpoints"""
    
    # GET /api/v1/products/{product_id}/reviews
    GET_PRODUCT_REVIEWS_RESPONSE = {
        "success": True,
        "data": {
            "reviews_summary": {
                "average_rating": 4.6,
                "total_reviews": 127,
                "rating_distribution": {
                    "5": 78,
                    "4": 32,
                    "3": 12,
                    "2": 3,
                    "1": 2
                },
                "verified_purchases": 89,
                "with_photos": 34,
                "with_videos": 8
            },
            "reviews": [
                {
                    "id": "60f7r1r1r1r1r1r1r1r1r1r1",
                    "user_id": "60f7u1u1u1u1u1u1u1u1u1u1",
                    "user_name": "John D.",
                    "user_avatar": "https://example.com/avatars/user1.jpg",
                    "rating": 5,
                    "title": "Excellent sound quality!",
                    "content": "These headphones exceeded my expectations. The sound quality is amazing, the noise cancellation works perfectly, and the battery life is as advertised. Highly recommended!",
                    "pros": ["Great sound quality", "Long battery life", "Comfortable fit"],
                    "cons": ["Slightly heavy", "Expensive"],
                    "verified_purchase": True,
                    "helpful_votes": 23,
                    "total_votes": 27,
                    "images": [
                        {
                            "image_url": "https://example.com/reviews/review1_img1.jpg",
                            "caption": "Unboxing experience"
                        }
                    ],
                    "variant_info": {
                        "variant_name": "Black - Standard",
                        "attributes": {"color": "Black", "size": "Standard"}
                    },
                    "purchase_date": "2024-12-15T00:00:00Z",
                    "review_date": "2025-01-05T14:30:00Z",
                    "updated_at": "2025-01-05T14:30:00Z"
                },
                {
                    "id": "60f7r2r2r2r2r2r2r2r2r2r2",
                    "user_id": "60f7u2u2u2u2u2u2u2u2u2u2",
                    "user_name": "Sarah M.",
                    "user_avatar": "https://example.com/avatars/user2.jpg",
                    "rating": 4,
                    "title": "Good but could be better",
                    "content": "Overall satisfied with the purchase. Sound quality is good but not exceptional. The noise cancellation feature works well. Battery life is impressive.",
                    "pros": ["Good battery life", "Effective noise cancellation"],
                    "cons": ["Sound quality could be better", "Build quality feels cheap"],
                    "verified_purchase": True,
                    "helpful_votes": 15,
                    "total_votes": 18,
                    "images": [],
                    "variant_info": {
                        "variant_name": "White - Standard",
                        "attributes": {"color": "White", "size": "Standard"}
                    },
                    "purchase_date": "2024-11-20T00:00:00Z",
                    "review_date": "2024-12-05T09:15:00Z",
                    "updated_at": "2024-12-05T09:15:00Z"
                }
            ]
        },
        "filters": {
            "rating": "all",
            "verified_only": False,
            "with_photos": False,
            "sort_by": "most_helpful"
        },
        "pagination": {
            "page": 1,
            "per_page": 10,
            "total": 127,
            "pages": 13
        }
    }
    
    # POST /api/v1/products/{product_id}/reviews
    CREATE_REVIEW_REQUEST = {
        "order_id": "ORD_123456789",
        "variant_id": "60f7d1d1d1d1d1d1d1d1d1d1",
        "rating": 5,
        "title": "Outstanding quality and performance!",
        "content": "I've been using these headphones for over a month now, and I'm thoroughly impressed. The sound quality is crystal clear across all frequencies, the noise cancellation is industry-leading, and the comfort level is exceptional even for long listening sessions. The build quality feels premium and durable. Worth every penny!",
        "pros": ["Exceptional sound quality", "Superior noise cancellation", "Very comfortable", "Premium build quality", "Long battery life"],
        "cons": ["Price is on the higher side", "Case could be more compact"],
        "images": [
            {
                "image_data": "base64_encoded_image_data_here...",
                "caption": "Product in use",
                "filename": "review_photo_1.jpg"
            }
        ],
        "recommend_to_friend": True
    }
    
    CREATE_REVIEW_RESPONSE = {
        "success": True,
        "message": "Review submitted successfully",
        "data": {
            "id": "60f7r3r3r3r3r3r3r3r3r3r3",
            "rating": 5,
            "title": "Outstanding quality and performance!",
            "status": "published",
            "review_date": "2025-01-15T17:00:00Z",
            "moderation_required": False,
            "reward_points_earned": 50
        }
    }
    
    # PUT /api/v1/reviews/{review_id}
    UPDATE_REVIEW_REQUEST = {
        "rating": 4,
        "title": "Good quality with minor issues",
        "content": "After using for 2 months, I've noticed the headphones are great but have some minor connectivity issues occasionally. Still recommend but not perfect.",
        "pros": ["Good sound quality", "Comfortable", "Good battery life"],
        "cons": ["Occasional connectivity issues", "Expensive"],
        "recommend_to_friend": True
    }
    
    UPDATE_REVIEW_RESPONSE = {
        "success": True,
        "message": "Review updated successfully",
        "data": {
            "id": "60f7r3r3r3r3r3r3r3r3r3r3",
            "rating": 4,
            "title": "Good quality with minor issues",
            "updated_at": "2025-01-15T17:15:00Z"
        }
    }
    
    # POST /api/v1/reviews/{review_id}/helpful
    MARK_REVIEW_HELPFUL_REQUEST = {
        "helpful": True
    }
    
    MARK_REVIEW_HELPFUL_RESPONSE = {
        "success": True,
        "message": "Thank you for your feedback",
        "data": {
            "review_id": "60f7r1r1r1r1r1r1r1r1r1r1",
            "helpful_votes": 24,
            "total_votes": 28
        }
    }


# =============================================================================
# ERROR RESPONSE PAYLOADS
# =============================================================================

class ProductErrorPayloads:
    """Error response payloads for product endpoints"""
    
    PRODUCT_NOT_FOUND = {
        "success": False,
        "error": "product_not_found",
        "message": "Product not found",
        "code": "PROD_001"
    }
    
    VARIANT_NOT_FOUND = {
        "success": False,
        "error": "variant_not_found",
        "message": "Product variant not found",
        "code": "PROD_002"
    }
    
    OUT_OF_STOCK = {
        "success": False,
        "error": "out_of_stock",
        "message": "Product is currently out of stock",
        "code": "PROD_003",
        "data": {
            "available_stock": 0,
            "estimated_restock": "2025-01-25T00:00:00Z"
        }
    }
    
    INSUFFICIENT_STOCK = {
        "success": False,
        "error": "insufficient_stock",
        "message": "Insufficient stock available",
        "code": "PROD_004",
        "data": {
            "requested_quantity": 10,
            "available_stock": 5
        }
    }
    
    INVALID_SEARCH_QUERY = {
        "success": False,
        "error": "invalid_search_query",
        "message": "Search query must be at least 2 characters long",
        "code": "SEARCH_001"
    }
    
    CATEGORY_NOT_FOUND = {
        "success": False,
        "error": "category_not_found",
        "message": "Category not found",
        "code": "CAT_001"
    }
    
    DUPLICATE_SKU = {
        "success": False,
        "error": "duplicate_sku",
        "message": "SKU already exists",
        "code": "PROD_005",
        "data": {
            "sku": "PWH-BLK-STD-001",
            "existing_product_id": "PROD_987654321"
        }
    }
    
    UNAUTHORIZED_VENDOR = {
        "success": False,
        "error": "unauthorized",
        "message": "You are not authorized to modify this product",
        "code": "AUTH_003"
    }


# =============================================================================
# COMPLETE ENDPOINT PAYLOAD MAPPING
# =============================================================================

PRODUCT_ENDPOINT_PAYLOADS = {
    # Product management endpoints
    "GET /api/v1/products": {
        "response_success": ProductPayloads.GET_PRODUCTS_RESPONSE,
        "query_parameters": ["page", "per_page", "category", "min_price", "max_price", "sort_by", "in_stock"]
    },
    
    "GET /api/v1/products/{product_id}": {
        "response_success": ProductPayloads.GET_PRODUCT_BY_ID_RESPONSE,
        "response_error": ProductErrorPayloads.PRODUCT_NOT_FOUND
    },
    
    "POST /api/v1/products": {
        "request": ProductPayloads.CREATE_PRODUCT_REQUEST,
        "response_success": ProductPayloads.CREATE_PRODUCT_RESPONSE,
        "response_error": ProductErrorPayloads.DUPLICATE_SKU,
        "auth_required": True,
        "roles": ["vendor", "admin"]
    },
    
    "PUT /api/v1/products/{product_id}": {
        "request": ProductPayloads.UPDATE_PRODUCT_REQUEST,
        "response_success": ProductPayloads.UPDATE_PRODUCT_RESPONSE,
        "response_error": ProductErrorPayloads.PRODUCT_NOT_FOUND,
        "auth_required": True
    },
    
    "DELETE /api/v1/products/{product_id}": {
        "response_success": ProductPayloads.DELETE_PRODUCT_RESPONSE,
        "response_error": ProductErrorPayloads.UNAUTHORIZED_VENDOR,
        "auth_required": True
    },
    
    # Product variant endpoints
    "GET /api/v1/products/{product_id}/variants": {
        "response_success": VariantPayloads.GET_VARIANTS_RESPONSE
    },
    
    "GET /api/v1/products/{product_id}/variants/{variant_id}": {
        "response_success": VariantPayloads.GET_VARIANT_BY_ID_RESPONSE,
        "response_error": VariantPayloads.VARIANT_NOT_FOUND
    },
    
    "POST /api/v1/products/{product_id}/variants": {
        "request": VariantPayloads.CREATE_VARIANT_REQUEST,
        "response_success": VariantPayloads.CREATE_VARIANT_RESPONSE,
        "auth_required": True
    },
    
    "PUT /api/v1/products/{product_id}/variants/{variant_id}": {
        "request": VariantPayloads.UPDATE_VARIANT_REQUEST,
        "response_success": VariantPayloads.UPDATE_VARIANT_RESPONSE,
        "auth_required": True
    },
    
    "DELETE /api/v1/products/{product_id}/variants/{variant_id}": {
        "response_success": VariantPayloads.DELETE_VARIANT_RESPONSE,
        "auth_required": True
    },
    
    # Search endpoints
    "GET /api/v1/products/search": {
        "response_success": SearchPayloads.SEARCH_PRODUCTS_RESPONSE,
        "query_parameters": ["q", "category", "min_price", "max_price", "brand", "rating", "sort_by"]
    },
    
    "GET /api/v1/products/autocomplete": {
        "response_success": SearchPayloads.AUTOCOMPLETE_RESPONSE,
        "query_parameters": ["q", "limit"]
    },
    
    "GET /api/v1/products/filters": {
        "response_success": SearchPayloads.GET_SEARCH_FILTERS_RESPONSE
    },
    
    # Category endpoints
    "GET /api/v1/categories": {
        "response_success": CategoryPayloads.GET_CATEGORIES_RESPONSE
    },
    
    "GET /api/v1/categories/{category_id}/products": {
        "response_success": CategoryPayloads.GET_CATEGORY_PRODUCTS_RESPONSE,
        "response_error": ProductErrorPayloads.CATEGORY_NOT_FOUND
    },
    
    # Review endpoints
    "GET /api/v1/products/{product_id}/reviews": {
        "response_success": ReviewPayloads.GET_PRODUCT_REVIEWS_RESPONSE,
        "query_parameters": ["rating", "verified_only", "with_photos", "sort_by", "page"]
    },
    
    "POST /api/v1/products/{product_id}/reviews": {
        "request": ReviewPayloads.CREATE_REVIEW_REQUEST,
        "response_success": ReviewPayloads.CREATE_REVIEW_RESPONSE,
        "auth_required": True
    },
    
    "PUT /api/v1/reviews/{review_id}": {
        "request": ReviewPayloads.UPDATE_REVIEW_REQUEST,
        "response_success": ReviewPayloads.UPDATE_REVIEW_RESPONSE,
        "auth_required": True
    },
    
    "POST /api/v1/reviews/{review_id}/helpful": {
        "request": ReviewPayloads.MARK_REVIEW_HELPFUL_REQUEST,
        "response_success": ReviewPayloads.MARK_REVIEW_HELPFUL_RESPONSE
    }
}