"""
Cart Module Payload Examples
============================

This file contains comprehensive payload examples for all cart-related endpoints
including cart management, item operations, checkout preparation, and cart analytics.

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
# CART MANAGEMENT PAYLOADS
# =============================================================================

class CartPayloads:
    """Payloads for cart management endpoints"""
    
    # GET /api/v1/cart
    GET_CART_RESPONSE = {
        "success": True,
        "data": {
            "id": "60f7c1c1c1c1c1c1c1c1c1c1",
            "cart_id": "CART_123456789",
            "user_id": "60f7u1u1u1u1u1u1u1u1u1u1",
            "session_id": "SES_987654321",
            "status": "active",
            "currency": "USD",
            "items": [
                {
                    "id": "60f7i1i1i1i1i1i1i1i1i1i1",
                    "cart_item_id": "ITEM_001",
                    "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                    "product_variant_id": "60f7v1v1v1v1v1v1v1v1v1v1",
                    "product_name": "Premium Wireless Headphones",
                    "product_sku": "PWH-BLK-STD-001",
                    "product_image_url": "https://example.com/products/headphones.jpg",
                    "variant_attributes": {
                        "color": "Black",
                        "size": "Standard",
                        "material": "Premium ABS"
                    },
                    "quantity": 2,
                    "unit_price": 199.99,
                    "original_price": 249.99,
                    "discount_amount": 100.00,
                    "discount_percentage": 20.0,
                    "price_type": "sale",
                    "item_total": 399.98,
                    "savings": 100.00,
                    "status": "active",
                    "vendor_id": "60f7ven1ven1ven1ven1ven1",
                    "vendor_name": "TechStore Pro",
                    "stock_quantity": 45,
                    "availability": "in_stock",
                    "gift_wrap": False,
                    "gift_message": None,
                    "special_instructions": None,
                    "promotion_codes": ["NEWYEAR20"],
                    "added_from_source": "web",
                    "added_at": "2025-01-15T10:30:00Z",
                    "last_updated": "2025-01-15T14:20:00Z"
                },
                {
                    "id": "60f7i2i2i2i2i2i2i2i2i2i2",
                    "cart_item_id": "ITEM_002",
                    "product_id": "60f7p2p2p2p2p2p2p2p2p2p2",
                    "product_variant_id": "60f7v2v2v2v2v2v2v2v2v2v2",
                    "product_name": "Smart Fitness Tracker",
                    "product_sku": "SFT-BLU-MED-001",
                    "product_image_url": "https://example.com/products/fitness-tracker.jpg",
                    "variant_attributes": {
                        "color": "Blue",
                        "size": "Medium",
                        "band_material": "Silicone"
                    },
                    "quantity": 1,
                    "unit_price": 149.99,
                    "original_price": 199.99,
                    "discount_amount": 50.00,
                    "discount_percentage": 25.0,
                    "price_type": "promotion",
                    "item_total": 149.99,
                    "savings": 50.00,
                    "status": "active",
                    "vendor_id": "60f7ven2ven2ven2ven2ven2",
                    "vendor_name": "Fitness Hub",
                    "stock_quantity": 15,
                    "availability": "in_stock",
                    "gift_wrap": True,
                    "gift_message": "Happy Birthday! Hope you reach your fitness goals!",
                    "special_instructions": "Handle with care - fragile electronics",
                    "promotion_codes": ["FITNESS25"],
                    "added_from_source": "mobile",
                    "added_at": "2025-01-14T16:45:00Z",
                    "last_updated": "2025-01-15T12:10:00Z"
                }
            ],
            "saved_for_later_items": [
                {
                    "id": "60f7i3i3i3i3i3i3i3i3i3i3",
                    "product_id": "60f7p3p3p3p3p3p3p3p3p3p3",
                    "product_name": "Wireless Charging Pad",
                    "product_image_url": "https://example.com/products/charging-pad.jpg",
                    "current_price": 39.99,
                    "original_price": 49.99,
                    "availability": "in_stock",
                    "saved_at": "2025-01-13T09:20:00Z"
                }
            ],
            "totals": {
                "subtotal": 549.97,
                "total_discount": 150.00,
                "total_savings": 150.00,
                "tax_amount": 49.50,
                "shipping_amount": 0.00,
                "total_amount": 599.47,
                "item_count": 3,
                "unique_item_count": 2
            },
            "shipping_info": {
                "shipping_address_id": "60f7addr1addr1addr1addr1",
                "shipping_method_id": "free_standard",
                "shipping_method_name": "Free Standard Shipping",
                "estimated_delivery": "2025-01-20 - 2025-01-22",
                "delivery_instructions": "Leave at front door",
                "preferred_delivery_date": None
            },
            "promotions": {
                "applied_coupons": ["NEWYEAR20", "FITNESS25"],
                "applied_promotions": [
                    {
                        "promotion_id": "PROMO_001",
                        "promotion_name": "New Year Sale",
                        "discount_amount": 40.00,
                        "description": "20% off electronics"
                    }
                ],
                "loyalty_points_used": 0,
                "gift_card_codes": []
            },
            "vendor_breakdown": {
                "60f7ven1ven1ven1ven1ven1": {
                    "vendor_name": "TechStore Pro",
                    "items_count": 1,
                    "subtotal": 399.98,
                    "shipping_required": True
                },
                "60f7ven2ven2ven2ven2ven2": {
                    "vendor_name": "Fitness Hub",
                    "items_count": 1,
                    "subtotal": 149.99,
                    "shipping_required": True
                }
            },
            "recommendations": [
                {
                    "product_id": "PROD_REC_001",
                    "product_name": "Phone Case Compatible",
                    "price": 24.99,
                    "image_url": "https://example.com/products/phone-case.jpg",
                    "reason": "frequently_bought_together"
                }
            ],
            "analytics": {
                "abandonment_score": 0.2,
                "conversion_probability": 0.8,
                "estimated_checkout_time": "2025-01-15T18:00:00Z"
            },
            "expires_at": "2025-02-14T10:30:00Z",
            "last_activity_at": "2025-01-15T14:20:00Z",
            "created_at": "2025-01-14T10:30:00Z",
            "updated_at": "2025-01-15T14:20:00Z"
        }
    }
    
    # POST /api/v1/cart/clear
    CLEAR_CART_RESPONSE = {
        "success": True,
        "message": "Cart cleared successfully",
        "data": {
            "cart_id": "CART_123456789",
            "items_removed": 2,
            "cleared_at": "2025-01-15T15:00:00Z"
        }
    }
    
    # GET /api/v1/cart/summary
    GET_CART_SUMMARY_RESPONSE = {
        "success": True,
        "data": {
            "cart_id": "CART_123456789",
            "item_count": 3,
            "unique_item_count": 2,
            "subtotal": 549.97,
            "total_discount": 150.00,
            "estimated_tax": 49.50,
            "estimated_shipping": 0.00,
            "estimated_total": 599.47,
            "currency": "USD",
            "has_out_of_stock_items": False,
            "requires_shipping": True,
            "multiple_vendors": True,
            "gift_items_count": 1,
            "last_updated": "2025-01-15T14:20:00Z"
        }
    }


# =============================================================================
# CART ITEM MANAGEMENT PAYLOADS
# =============================================================================

class CartItemPayloads:
    """Payloads for cart item management endpoints"""
    
    # POST /api/v1/cart/items
    ADD_ITEM_REQUEST = {
        "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
        "product_variant_id": "60f7v1v1v1v1v1v1v1v1v1v1",
        "quantity": 2,
        "gift_wrap": False,
        "gift_message": None,
        "special_instructions": "Please handle with care",
        "source": "web"
    }
    
    ADD_ITEM_RESPONSE = {
        "success": True,
        "message": "Item added to cart successfully",
        "data": {
            "cart_item_id": "ITEM_003",
            "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
            "product_name": "Premium Wireless Headphones",
            "variant_name": "Black - Standard",
            "quantity": 2,
            "unit_price": 199.99,
            "item_total": 399.98,
            "added_at": "2025-01-15T15:15:00Z",
            "cart_summary": {
                "total_items": 4,
                "subtotal": 949.95,
                "estimated_total": 1049.45
            }
        }
    }
    
    # PUT /api/v1/cart/items/{item_id}
    UPDATE_ITEM_REQUEST = {
        "quantity": 3,
        "gift_wrap": True,
        "gift_message": "Happy Anniversary!",
        "special_instructions": "Please wrap in premium gift box"
    }
    
    UPDATE_ITEM_RESPONSE = {
        "success": True,
        "message": "Cart item updated successfully",
        "data": {
            "cart_item_id": "ITEM_001",
            "product_name": "Premium Wireless Headphones",
            "old_quantity": 2,
            "new_quantity": 3,
            "old_item_total": 399.98,
            "new_item_total": 599.97,
            "price_change": 199.99,
            "updated_at": "2025-01-15T15:30:00Z",
            "cart_summary": {
                "total_items": 5,
                "subtotal": 749.96,
                "estimated_total": 849.46
            }
        }
    }
    
    # DELETE /api/v1/cart/items/{item_id}
    REMOVE_ITEM_RESPONSE = {
        "success": True,
        "message": "Item removed from cart successfully",
        "data": {
            "removed_item": {
                "cart_item_id": "ITEM_001",
                "product_name": "Premium Wireless Headphones",
                "quantity": 3,
                "item_total": 599.97
            },
            "cart_summary": {
                "total_items": 1,
                "subtotal": 149.99,
                "estimated_total": 169.49
            }
        }
    }
    
    # POST /api/v1/cart/items/{item_id}/save-for-later
    SAVE_FOR_LATER_RESPONSE = {
        "success": True,
        "message": "Item saved for later",
        "data": {
            "cart_item_id": "ITEM_002",
            "product_name": "Smart Fitness Tracker",
            "moved_to_saved": True,
            "saved_at": "2025-01-15T15:45:00Z",
            "cart_summary": {
                "total_items": 0,
                "saved_items": 2,
                "subtotal": 0.00
            }
        }
    }
    
    # POST /api/v1/cart/items/{item_id}/move-to-cart
    MOVE_TO_CART_REQUEST = {
        "quantity": 1
    }
    
    MOVE_TO_CART_RESPONSE = {
        "success": True,
        "message": "Item moved to cart successfully",
        "data": {
            "cart_item_id": "ITEM_003",
            "product_name": "Wireless Charging Pad",
            "quantity": 1,
            "unit_price": 39.99,
            "moved_at": "2025-01-15T16:00:00Z",
            "cart_summary": {
                "total_items": 1,
                "saved_items": 1,
                "subtotal": 39.99,
                "estimated_total": 43.59
            }
        }
    }
    
    # POST /api/v1/cart/items/bulk-add
    BULK_ADD_ITEMS_REQUEST = {
        "items": [
            {
                "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                "product_variant_id": "60f7v1v1v1v1v1v1v1v1v1v1",
                "quantity": 2
            },
            {
                "product_id": "60f7p2p2p2p2p2p2p2p2p2p2",
                "product_variant_id": "60f7v2v2v2v2v2v2v2v2v2v2",
                "quantity": 1
            },
            {
                "product_id": "60f7p3p3p3p3p3p3p3p3p3p3",
                "product_variant_id": "60f7v3v3v3v3v3v3v3v3v3v3",
                "quantity": 1
            }
        ],
        "source": "wishlist_import"
    }
    
    BULK_ADD_ITEMS_RESPONSE = {
        "success": True,
        "message": "Items added to cart successfully",
        "data": {
            "items_added": 3,
            "items_failed": 0,
            "total_value": 589.97,
            "failed_items": [],
            "cart_summary": {
                "total_items": 4,
                "subtotal": 589.97,
                "estimated_total": 639.47
            },
            "added_at": "2025-01-15T16:15:00Z"
        }
    }


# =============================================================================
# CART CHECKOUT PREPARATION PAYLOADS
# =============================================================================

class CheckoutPayloads:
    """Payloads for checkout preparation endpoints"""
    
    # POST /api/v1/cart/validate
    VALIDATE_CART_RESPONSE = {
        "success": True,
        "data": {
            "is_valid": True,
            "validation_results": {
                "items_available": True,
                "prices_current": True,
                "shipping_address_set": True,
                "payment_method_ready": False,
                "promotions_valid": True
            },
            "issues": [
                {
                    "type": "warning",
                    "code": "PAYMENT_METHOD_REQUIRED",
                    "message": "No payment method selected",
                    "action_required": "select_payment_method"
                }
            ],
            "recommendations": [
                {
                    "type": "shipping",
                    "message": "Express shipping available for $9.99 - receive by Jan 17",
                    "action": "upgrade_shipping"
                }
            ],
            "updated_items": [],
            "cart_totals": {
                "subtotal": 549.97,
                "tax_amount": 49.50,
                "shipping_amount": 0.00,
                "total_amount": 599.47
            },
            "validated_at": "2025-01-15T16:30:00Z"
        }
    }
    
    # GET /api/v1/cart/shipping-options
    GET_SHIPPING_OPTIONS_REQUEST_PARAMS = {
        "address_id": "60f7addr1addr1addr1addr1"
    }
    
    GET_SHIPPING_OPTIONS_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "free_standard",
                "name": "Free Standard Shipping",
                "description": "5-7 business days",
                "cost": 0.00,
                "estimated_delivery_min": "2025-01-22",
                "estimated_delivery_max": "2025-01-24",
                "is_default": True,
                "available": True,
                "restrictions": None
            },
            {
                "id": "express",
                "name": "Express Shipping",
                "description": "2-3 business days",
                "cost": 9.99,
                "estimated_delivery_min": "2025-01-17",
                "estimated_delivery_max": "2025-01-18",
                "is_default": False,
                "available": True,
                "restrictions": None
            },
            {
                "id": "overnight",
                "name": "Overnight Shipping",
                "description": "Next business day",
                "cost": 24.99,
                "estimated_delivery_min": "2025-01-16",
                "estimated_delivery_max": "2025-01-16",
                "is_default": False,
                "available": True,
                "restrictions": "Order by 3 PM EST"
            }
        ],
        "vendor_specific_shipping": {
            "60f7ven1ven1ven1ven1ven1": {
                "vendor_name": "TechStore Pro",
                "shipping_from": "New York, NY",
                "processing_time": "1-2 business days",
                "available_methods": ["free_standard", "express", "overnight"]
            },
            "60f7ven2ven2ven2ven2ven2": {
                "vendor_name": "Fitness Hub", 
                "shipping_from": "Los Angeles, CA",
                "processing_time": "2-3 business days",
                "available_methods": ["free_standard", "express"]
            }
        }
    }
    
    # POST /api/v1/cart/apply-coupon
    APPLY_COUPON_REQUEST = {
        "coupon_code": "WINTER2025"
    }
    
    APPLY_COUPON_RESPONSE = {
        "success": True,
        "message": "Coupon applied successfully",
        "data": {
            "coupon_code": "WINTER2025",
            "coupon_name": "Winter Sale 2025",
            "discount_type": "percentage",
            "discount_value": 15.0,
            "discount_amount": 82.50,
            "minimum_order_amount": 500.00,
            "maximum_discount": 100.00,
            "applicable_items": [
                {
                    "cart_item_id": "ITEM_001",
                    "product_name": "Premium Wireless Headphones",
                    "discount_applied": 60.00
                },
                {
                    "cart_item_id": "ITEM_002",
                    "product_name": "Smart Fitness Tracker",
                    "discount_applied": 22.50
                }
            ],
            "updated_totals": {
                "subtotal": 549.97,
                "coupon_discount": 82.50,
                "total_discount": 232.50,
                "tax_amount": 42.08,
                "total_amount": 559.55
            },
            "applied_at": "2025-01-15T16:45:00Z"
        }
    }
    
    # DELETE /api/v1/cart/coupons/{coupon_code}
    REMOVE_COUPON_RESPONSE = {
        "success": True,
        "message": "Coupon removed successfully",
        "data": {
            "removed_coupon": "WINTER2025",
            "discount_removed": 82.50,
            "updated_totals": {
                "subtotal": 549.97,
                "total_discount": 150.00,
                "tax_amount": 49.50,
                "total_amount": 599.47
            },
            "removed_at": "2025-01-15T17:00:00Z"
        }
    }
    
    # POST /api/v1/cart/estimate-tax
    ESTIMATE_TAX_REQUEST = {
        "shipping_address": {
            "city": "New York",
            "state": "New York",
            "postal_code": "10001",
            "country": "United States"
        }
    }
    
    ESTIMATE_TAX_RESPONSE = {
        "success": True,
        "data": {
            "tax_breakdown": [
                {
                    "type": "state_tax",
                    "name": "New York State Tax",
                    "rate": 8.0,
                    "amount": 44.00
                },
                {
                    "type": "city_tax",
                    "name": "NYC Local Tax",
                    "rate": 1.0,
                    "amount": 5.50
                }
            ],
            "total_tax_rate": 9.0,
            "total_tax_amount": 49.50,
            "taxable_amount": 549.97,
            "tax_exempt_amount": 0.00,
            "calculation_method": "destination_based",
            "estimated_at": "2025-01-15T17:15:00Z"
        }
    }


# =============================================================================
# CART ANALYTICS PAYLOADS
# =============================================================================

class CartAnalyticsPayloads:
    """Payloads for cart analytics endpoints"""
    
    # GET /api/v1/cart/analytics
    GET_CART_ANALYTICS_RESPONSE = {
        "success": True,
        "data": {
            "abandonment_analysis": {
                "abandonment_score": 0.3,
                "risk_level": "medium",
                "factors": [
                    {
                        "factor": "time_since_last_activity",
                        "value": "4 hours",
                        "impact": "medium"
                    },
                    {
                        "factor": "cart_value",
                        "value": "$599.47",
                        "impact": "positive"
                    },
                    {
                        "factor": "item_count",
                        "value": "3 items",
                        "impact": "positive"
                    }
                ],
                "predicted_abandonment_time": "2025-01-16T06:00:00Z",
                "recovery_recommendations": [
                    "Send abandonment reminder email",
                    "Offer limited-time discount",
                    "Show stock scarcity alerts"
                ]
            },
            "conversion_insights": {
                "conversion_probability": 0.75,
                "expected_conversion_time": "2025-01-15T20:30:00Z",
                "conversion_blockers": [
                    {
                        "blocker": "no_payment_method",
                        "severity": "high",
                        "recommendation": "Prompt payment method selection"
                    }
                ],
                "conversion_accelerators": [
                    {
                        "accelerator": "free_shipping_threshold_met",
                        "value": "Cart qualifies for free shipping"
                    },
                    {
                        "accelerator": "popular_products",
                        "value": "Cart contains bestselling items"
                    }
                ]
            },
            "user_behavior": {
                "session_duration": "4h 15m",
                "pages_visited": 12,
                "product_views": 8,
                "comparison_actions": 3,
                "wishlist_interactions": 2,
                "price_tracking": True,
                "mobile_vs_desktop": "desktop_primary"
            },
            "recommendations": {
                "cross_sell_opportunities": [
                    {
                        "product_id": "PROD_ACC_001",
                        "product_name": "Premium Headphone Case",
                        "price": 29.99,
                        "confidence": 0.85,
                        "reason": "frequently_bought_together"
                    }
                ],
                "upsell_opportunities": [
                    {
                        "product_id": "PROD_PREM_001",
                        "product_name": "Premium Wireless Headphones Pro",
                        "price": 299.99,
                        "upgrade_value": 100.00,
                        "confidence": 0.65,
                        "reason": "higher_tier_product"
                    }
                ],
                "optimization_suggestions": [
                    "Consider adding express shipping promotion",
                    "Highlight limited stock on popular items",
                    "Show customer reviews for undecided items"
                ]
            }
        }
    }
    
    # GET /api/v1/cart/price-tracking
    GET_PRICE_TRACKING_RESPONSE = {
        "success": True,
        "data": {
            "cart_items_tracking": [
                {
                    "cart_item_id": "ITEM_001",
                    "product_name": "Premium Wireless Headphones",
                    "current_price": 199.99,
                    "price_when_added": 199.99,
                    "lowest_price_30_days": 179.99,
                    "price_change": 0.00,
                    "price_trend": "stable",
                    "price_alerts_enabled": True,
                    "price_history": [
                        {
                            "price": 199.99,
                            "date": "2025-01-15T00:00:00Z"
                        },
                        {
                            "price": 179.99,
                            "date": "2025-01-05T00:00:00Z"
                        },
                        {
                            "price": 199.99,
                            "date": "2025-01-10T00:00:00Z"
                        }
                    ],
                    "recommendations": [
                        {
                            "type": "price_drop_alert",
                            "message": "This item was $20 cheaper on Jan 5th. Consider waiting for another price drop.",
                            "confidence": 0.7
                        }
                    ]
                }
            ],
            "overall_cart_tracking": {
                "current_total": 599.47,
                "total_when_items_added": 599.47,
                "potential_savings": 40.00,
                "savings_opportunities": [
                    {
                        "type": "price_drop_waiting",
                        "item_count": 1,
                        "potential_savings": 20.00
                    },
                    {
                        "type": "coupon_stacking",
                        "potential_savings": 20.00
                    }
                ]
            }
        }
    }


# =============================================================================
# ERROR RESPONSE PAYLOADS
# =============================================================================

class CartErrorPayloads:
    """Error response payloads for cart endpoints"""
    
    CART_NOT_FOUND = {
        "success": False,
        "error": "cart_not_found",
        "message": "Cart not found",
        "code": "CART_001"
    }
    
    CART_ITEM_NOT_FOUND = {
        "success": False,
        "error": "cart_item_not_found",
        "message": "Cart item not found",
        "code": "CART_002"
    }
    
    PRODUCT_OUT_OF_STOCK = {
        "success": False,
        "error": "product_out_of_stock",
        "message": "Product is currently out of stock",
        "code": "CART_003",
        "data": {
            "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
            "product_name": "Premium Wireless Headphones",
            "requested_quantity": 5,
            "available_stock": 0,
            "estimated_restock": "2025-01-25T00:00:00Z"
        }
    }
    
    INSUFFICIENT_STOCK = {
        "success": False,
        "error": "insufficient_stock",
        "message": "Insufficient stock available",
        "code": "CART_004",
        "data": {
            "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
            "product_name": "Premium Wireless Headphones",
            "requested_quantity": 10,
            "available_stock": 5,
            "max_quantity_allowed": 5
        }
    }
    
    INVALID_QUANTITY = {
        "success": False,
        "error": "invalid_quantity",
        "message": "Quantity must be between 1 and 999",
        "code": "CART_005",
        "data": {
            "provided_quantity": 0,
            "min_quantity": 1,
            "max_quantity": 999
        }
    }
    
    COUPON_NOT_FOUND = {
        "success": False,
        "error": "coupon_not_found",
        "message": "Coupon code not found or expired",
        "code": "COUPON_001",
        "data": {
            "coupon_code": "INVALID2025"
        }
    }
    
    COUPON_NOT_APPLICABLE = {
        "success": False,
        "error": "coupon_not_applicable",
        "message": "Coupon is not applicable to current cart",
        "code": "COUPON_002",
        "data": {
            "coupon_code": "ELECTRONICS50",
            "reasons": [
                "Minimum order amount not met",
                "No eligible products in cart"
            ],
            "requirements": {
                "minimum_order_amount": 500.00,
                "current_cart_value": 350.00,
                "eligible_categories": ["electronics", "gadgets"]
            }
        }
    }
    
    CART_EXPIRED = {
        "success": False,
        "error": "cart_expired",
        "message": "Cart has expired",
        "code": "CART_006",
        "data": {
            "expired_at": "2025-01-10T10:30:00Z",
            "items_count": 3,
            "recovery_possible": True,
            "recovery_deadline": "2025-01-17T10:30:00Z"
        }
    }
    
    PRICE_CHANGED = {
        "success": False,
        "error": "price_changed",
        "message": "Product prices have changed since items were added to cart",
        "code": "CART_007",
        "data": {
            "affected_items": [
                {
                    "cart_item_id": "ITEM_001",
                    "product_name": "Premium Wireless Headphones",
                    "old_price": 199.99,
                    "new_price": 219.99,
                    "price_difference": 20.00
                }
            ],
            "total_price_increase": 20.00,
            "action_required": "confirm_new_prices"
        }
    }
    
    MAX_CART_ITEMS_EXCEEDED = {
        "success": False,
        "error": "max_cart_items_exceeded",
        "message": "Maximum number of cart items exceeded",
        "code": "CART_008",
        "data": {
            "current_items": 100,
            "max_items_allowed": 100,
            "items_trying_to_add": 2
        }
    }


# =============================================================================
# COMPLETE ENDPOINT PAYLOAD MAPPING
# =============================================================================

CART_ENDPOINT_PAYLOADS = {
    # Cart management endpoints
    "GET /api/v1/cart": {
        "response_success": CartPayloads.GET_CART_RESPONSE,
        "response_error": CartErrorPayloads.CART_NOT_FOUND,
        "auth_required": True
    },
    
    "POST /api/v1/cart/clear": {
        "response_success": CartPayloads.CLEAR_CART_RESPONSE,
        "auth_required": True
    },
    
    "GET /api/v1/cart/summary": {
        "response_success": CartPayloads.GET_CART_SUMMARY_RESPONSE,
        "auth_required": True
    },
    
    # Cart item management endpoints
    "POST /api/v1/cart/items": {
        "request": CartItemPayloads.ADD_ITEM_REQUEST,
        "response_success": CartItemPayloads.ADD_ITEM_RESPONSE,
        "response_error": CartErrorPayloads.PRODUCT_OUT_OF_STOCK,
        "auth_required": True
    },
    
    "PUT /api/v1/cart/items/{item_id}": {
        "request": CartItemPayloads.UPDATE_ITEM_REQUEST,
        "response_success": CartItemPayloads.UPDATE_ITEM_RESPONSE,
        "response_error": CartErrorPayloads.INSUFFICIENT_STOCK,
        "auth_required": True
    },
    
    "DELETE /api/v1/cart/items/{item_id}": {
        "response_success": CartItemPayloads.REMOVE_ITEM_RESPONSE,
        "response_error": CartErrorPayloads.CART_ITEM_NOT_FOUND,
        "auth_required": True
    },
    
    "POST /api/v1/cart/items/{item_id}/save-for-later": {
        "response_success": CartItemPayloads.SAVE_FOR_LATER_RESPONSE,
        "auth_required": True
    },
    
    "POST /api/v1/cart/items/{item_id}/move-to-cart": {
        "request": CartItemPayloads.MOVE_TO_CART_REQUEST,
        "response_success": CartItemPayloads.MOVE_TO_CART_RESPONSE,
        "auth_required": True
    },
    
    "POST /api/v1/cart/items/bulk-add": {
        "request": CartItemPayloads.BULK_ADD_ITEMS_REQUEST,
        "response_success": CartItemPayloads.BULK_ADD_ITEMS_RESPONSE,
        "auth_required": True
    },
    
    # Checkout preparation endpoints
    "POST /api/v1/cart/validate": {
        "response_success": CheckoutPayloads.VALIDATE_CART_RESPONSE,
        "response_error": CartErrorPayloads.PRICE_CHANGED,
        "auth_required": True
    },
    
    "GET /api/v1/cart/shipping-options": {
        "response_success": CheckoutPayloads.GET_SHIPPING_OPTIONS_RESPONSE,
        "query_parameters": ["address_id"],
        "auth_required": True
    },
    
    "POST /api/v1/cart/apply-coupon": {
        "request": CheckoutPayloads.APPLY_COUPON_REQUEST,
        "response_success": CheckoutPayloads.APPLY_COUPON_RESPONSE,
        "response_error": CartErrorPayloads.COUPON_NOT_APPLICABLE,
        "auth_required": True
    },
    
    "DELETE /api/v1/cart/coupons/{coupon_code}": {
        "response_success": CheckoutPayloads.REMOVE_COUPON_RESPONSE,
        "auth_required": True
    },
    
    "POST /api/v1/cart/estimate-tax": {
        "request": CheckoutPayloads.ESTIMATE_TAX_REQUEST,
        "response_success": CheckoutPayloads.ESTIMATE_TAX_RESPONSE,
        "auth_required": True
    },
    
    # Analytics endpoints
    "GET /api/v1/cart/analytics": {
        "response_success": CartAnalyticsPayloads.GET_CART_ANALYTICS_RESPONSE,
        "auth_required": True,
        "roles": ["admin", "analyst"]
    },
    
    "GET /api/v1/cart/price-tracking": {
        "response_success": CartAnalyticsPayloads.GET_PRICE_TRACKING_RESPONSE,
        "auth_required": True
    }
}