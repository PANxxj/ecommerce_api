"""
Orders Module Payload Examples
==============================

This file contains comprehensive payload examples for all order-related endpoints
including order creation, management, tracking, returns, and analytics.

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
# ORDER CREATION PAYLOADS
# =============================================================================

class OrderCreationPayloads:
    """Payloads for order creation endpoints"""
    
    # POST /api/v1/orders
    CREATE_ORDER_REQUEST = {
        "cart_id": "CART_123456789",
        "shipping_address": {
            "first_name": "John",
            "last_name": "Doe",
            "company": None,
            "address_line_1": "123 Main Street",
            "address_line_2": "Apartment 4B",
            "city": "New York",
            "state": "New York",
            "postal_code": "10001",
            "country": "United States",
            "phone": "+1234567890"
        },
        "billing_address": {
            "first_name": "John",
            "last_name": "Doe",
            "address_line_1": "123 Main Street",
            "address_line_2": "Apartment 4B",
            "city": "New York",
            "state": "New York",
            "postal_code": "10001",
            "country": "United States",
            "phone": "+1234567890"
        },
        "shipping_method": {
            "id": "standard_shipping",
            "name": "Standard Shipping",
            "cost": 9.99,
            "estimated_delivery": "5-7 business days"
        },
        "payment_method": {
            "type": "credit_card",
            "card_id": "card_1234567890",
            "billing_address_same": True
        },
        "applied_coupons": ["WINTER2025"],
        "loyalty_points_used": 100,
        "gift_cards_used": [
            {
                "code": "GIFT_ABC123",
                "amount": 50.00
            }
        ],
        "order_notes": "Please handle with care - fragile items",
        "gift_order": False,
        "marketing_consent": True
    }
    
    CREATE_ORDER_RESPONSE = {
        "success": True,
        "message": "Order created successfully",
        "data": {
            "id": "60f7o1o1o1o1o1o1o1o1o1o1",
            "order_id": "ORD_2025011500123",
            "order_number": "123456",
            "status": "pending_payment",
            "payment_status": "pending",
            "fulfillment_status": "pending",
            "customer_info": {
                "user_id": "60f7u1u1u1u1u1u1u1u1u1u1",
                "customer_name": "John Doe",
                "customer_email": "john.doe@example.com",
                "customer_phone": "+1234567890"
            },
            "order_totals": {
                "subtotal": 549.97,
                "shipping_cost": 9.99,
                "tax_amount": 49.50,
                "discount_amount": 82.50,
                "loyalty_points_discount": 10.00,
                "gift_card_amount": 50.00,
                "total_amount": 466.96,
                "currency": "USD"
            },
            "items": [
                {
                    "id": "60f7oi1oi1oi1oi1oi1oi1",
                    "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                    "product_name": "Premium Wireless Headphones",
                    "sku": "PWH-BLK-STD-001",
                    "quantity": 2,
                    "unit_price": 199.99,
                    "total_price": 399.98,
                    "discount_applied": 60.00,
                    "variant_attributes": {
                        "color": "Black",
                        "size": "Standard"
                    },
                    "vendor_id": "60f7ven1ven1ven1ven1ven1",
                    "vendor_name": "TechStore Pro"
                },
                {
                    "id": "60f7oi2oi2oi2oi2oi2oi2",
                    "product_id": "60f7p2p2p2p2p2p2p2p2p2p2",
                    "product_name": "Smart Fitness Tracker",
                    "sku": "SFT-BLU-MED-001",
                    "quantity": 1,
                    "unit_price": 149.99,
                    "total_price": 149.99,
                    "discount_applied": 22.50,
                    "variant_attributes": {
                        "color": "Blue",
                        "size": "Medium"
                    },
                    "vendor_id": "60f7ven2ven2ven2ven2ven2",
                    "vendor_name": "Fitness Hub"
                }
            ],
            "shipping_address": {
                "first_name": "John",
                "last_name": "Doe",
                "address_line_1": "123 Main Street",
                "address_line_2": "Apartment 4B",
                "city": "New York",
                "state": "New York",
                "postal_code": "10001",
                "country": "United States",
                "phone": "+1234567890"
            },
            "estimated_delivery": {
                "min_date": "2025-01-22",
                "max_date": "2025-01-24",
                "shipping_method": "Standard Shipping"
            },
            "payment_intent_id": "pi_1234567890abcdef",
            "tracking_number": None,
            "created_at": "2025-01-15T18:00:00Z",
            "updated_at": "2025-01-15T18:00:00Z"
        }
    }
    
    # POST /api/v1/orders/quick-order
    QUICK_ORDER_REQUEST = {
        "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
        "product_variant_id": "60f7v1v1v1v1v1v1v1v1v1v1",
        "quantity": 1,
        "shipping_address_id": "60f7addr1addr1addr1addr1",
        "payment_method_id": "pm_1234567890",
        "use_express_checkout": True
    }
    
    QUICK_ORDER_RESPONSE = {
        "success": True,
        "message": "Quick order placed successfully",
        "data": {
            "order_id": "ORD_2025011500124",
            "status": "confirmed",
            "total_amount": 219.98,
            "estimated_delivery": "2025-01-17 - 2025-01-18",
            "tracking_available_from": "2025-01-16T09:00:00Z",
            "created_at": "2025-01-15T18:15:00Z"
        }
    }


# =============================================================================
# ORDER MANAGEMENT PAYLOADS
# =============================================================================

class OrderManagementPayloads:
    """Payloads for order management endpoints"""
    
    # GET /api/v1/orders
    GET_ORDERS_RESPONSE = {
        "success": True,
        "data": [
            {
                "id": "60f7o1o1o1o1o1o1o1o1o1o1",
                "order_id": "ORD_2025011500123",
                "order_number": "123456",
                "status": "shipped",
                "payment_status": "paid",
                "fulfillment_status": "shipped",
                "customer_name": "John Doe",
                "order_date": "2025-01-15T18:00:00Z",
                "total_amount": 466.96,
                "currency": "USD",
                "items_count": 3,
                "shipping_method": "Standard Shipping",
                "estimated_delivery": "2025-01-22 - 2025-01-24",
                "tracking_number": "TRK_1234567890",
                "vendor_count": 2,
                "can_cancel": False,
                "can_return": True,
                "return_window_expires": "2025-02-14T18:00:00Z"
            },
            {
                "id": "60f7o2o2o2o2o2o2o2o2o2o2",
                "order_id": "ORD_2025011400098",
                "order_number": "123455",
                "status": "delivered",
                "payment_status": "paid",
                "fulfillment_status": "delivered",
                "customer_name": "John Doe",
                "order_date": "2025-01-14T14:30:00Z",
                "total_amount": 89.99,
                "currency": "USD",
                "items_count": 1,
                "shipping_method": "Express Shipping",
                "actual_delivery": "2025-01-15T16:45:00Z",
                "tracking_number": "TRK_9876543210",
                "vendor_count": 1,
                "can_cancel": False,
                "can_return": True,
                "can_review": True,
                "return_window_expires": "2025-02-13T14:30:00Z"
            }
        ],
        "pagination": {
            "page": 1,
            "per_page": 20,
            "total": 45,
            "pages": 3
        },
        "filters": {
            "status": "all",
            "date_range": "last_6_months",
            "vendor": "all"
        },
        "summary": {
            "total_orders": 45,
            "total_spent": 2567.83,
            "pending_orders": 2,
            "shipped_orders": 8,
            "delivered_orders": 35
        }
    }
    
    # GET /api/v1/orders/{order_id}
    GET_ORDER_BY_ID_RESPONSE = {
        "success": True,
        "data": {
            "id": "60f7o1o1o1o1o1o1o1o1o1o1",
            "order_id": "ORD_2025011500123",
            "order_number": "123456",
            "status": "shipped",
            "payment_status": "paid",
            "fulfillment_status": "shipped",
            "created_at": "2025-01-15T18:00:00Z",
            "updated_at": "2025-01-16T14:30:00Z",
            "customer_info": {
                "user_id": "60f7u1u1u1u1u1u1u1u1u1u1",
                "customer_name": "John Doe",
                "customer_email": "john.doe@example.com",
                "customer_phone": "+1234567890",
                "customer_type": "registered"
            },
            "order_totals": {
                "subtotal": 549.97,
                "shipping_cost": 9.99,
                "tax_amount": 49.50,
                "discount_amount": 82.50,
                "loyalty_points_discount": 10.00,
                "gift_card_amount": 50.00,
                "total_amount": 466.96,
                "currency": "USD",
                "exchange_rate": 1.0
            },
            "items": [
                {
                    "id": "60f7oi1oi1oi1oi1oi1oi1",
                    "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                    "product_name": "Premium Wireless Headphones",
                    "product_image": "https://example.com/products/headphones.jpg",
                    "sku": "PWH-BLK-STD-001",
                    "quantity": 2,
                    "unit_price": 199.99,
                    "total_price": 399.98,
                    "discount_applied": 60.00,
                    "tax_amount": 36.00,
                    "variant_attributes": {
                        "color": "Black",
                        "size": "Standard",
                        "material": "Premium ABS"
                    },
                    "vendor_id": "60f7ven1ven1ven1ven1ven1",
                    "vendor_name": "TechStore Pro",
                    "fulfillment_status": "shipped",
                    "tracking_number": "TRK_1234567890A",
                    "shipped_at": "2025-01-16T10:00:00Z",
                    "estimated_delivery": "2025-01-18T17:00:00Z",
                    "return_eligible": True,
                    "return_window_expires": "2025-02-15T18:00:00Z"
                },
                {
                    "id": "60f7oi2oi2oi2oi2oi2oi2",
                    "product_id": "60f7p2p2p2p2p2p2p2p2p2p2",
                    "product_name": "Smart Fitness Tracker",
                    "product_image": "https://example.com/products/fitness-tracker.jpg",
                    "sku": "SFT-BLU-MED-001",
                    "quantity": 1,
                    "unit_price": 149.99,
                    "total_price": 149.99,
                    "discount_applied": 22.50,
                    "tax_amount": 13.50,
                    "variant_attributes": {
                        "color": "Blue",
                        "size": "Medium",
                        "band_material": "Silicone"
                    },
                    "vendor_id": "60f7ven2ven2ven2ven2ven2",
                    "vendor_name": "Fitness Hub",
                    "fulfillment_status": "shipped",
                    "tracking_number": "TRK_1234567890B",
                    "shipped_at": "2025-01-16T12:30:00Z",
                    "estimated_delivery": "2025-01-19T17:00:00Z",
                    "return_eligible": True,
                    "return_window_expires": "2025-02-15T18:00:00Z",
                    "gift_wrap": True,
                    "gift_message": "Happy Birthday! Hope you reach your fitness goals!"
                }
            ],
            "shipping_address": {
                "first_name": "John",
                "last_name": "Doe",
                "company": None,
                "address_line_1": "123 Main Street",
                "address_line_2": "Apartment 4B",
                "city": "New York",
                "state": "New York",
                "postal_code": "10001",
                "country": "United States",
                "phone": "+1234567890"
            },
            "billing_address": {
                "first_name": "John",
                "last_name": "Doe",
                "address_line_1": "123 Main Street",
                "address_line_2": "Apartment 4B",
                "city": "New York",
                "state": "New York",
                "postal_code": "10001",
                "country": "United States",
                "phone": "+1234567890"
            },
            "shipping_info": {
                "method": "Standard Shipping",
                "cost": 9.99,
                "carrier": "UPS",
                "service": "UPS Ground",
                "tracking_number": "TRK_1234567890",
                "tracking_url": "https://tracking.ups.com/track?tracknum=TRK_1234567890",
                "estimated_delivery": "2025-01-22 - 2025-01-24",
                "shipped_at": "2025-01-16T10:00:00Z",
                "delivery_instructions": "Leave at front door"
            },
            "payment_info": {
                "method": "Credit Card",
                "last_four": "1234",
                "card_type": "Visa",
                "payment_processor": "Stripe",
                "transaction_id": "txn_1234567890",
                "payment_intent_id": "pi_1234567890abcdef",
                "paid_at": "2025-01-15T18:02:00Z"
            },
            "promotions_applied": [
                {
                    "type": "coupon",
                    "code": "WINTER2025",
                    "name": "Winter Sale 2025",
                    "discount_amount": 82.50
                },
                {
                    "type": "loyalty_points",
                    "points_used": 100,
                    "discount_amount": 10.00
                },
                {
                    "type": "gift_card",
                    "code": "GIFT_ABC123",
                    "amount_used": 50.00
                }
            ],
            "order_timeline": [
                {
                    "status": "pending",
                    "timestamp": "2025-01-15T18:00:00Z",
                    "description": "Order placed",
                    "details": "Order created and payment processing initiated"
                },
                {
                    "status": "confirmed",
                    "timestamp": "2025-01-15T18:02:00Z",
                    "description": "Payment confirmed",
                    "details": "Payment of $466.96 successfully processed"
                },
                {
                    "status": "processing",
                    "timestamp": "2025-01-16T08:00:00Z",
                    "description": "Order processing",
                    "details": "Items are being prepared for shipment"
                },
                {
                    "status": "shipped",
                    "timestamp": "2025-01-16T14:30:00Z",
                    "description": "Order shipped",
                    "details": "Package dispatched via UPS - Tracking: TRK_1234567890"
                }
            ],
            "notifications_sent": [
                {
                    "type": "order_confirmation",
                    "channel": "email",
                    "sent_at": "2025-01-15T18:05:00Z",
                    "status": "delivered"
                },
                {
                    "type": "shipping_notification",
                    "channel": "email",
                    "sent_at": "2025-01-16T14:35:00Z",
                    "status": "delivered"
                },
                {
                    "type": "shipping_notification",
                    "channel": "sms",
                    "sent_at": "2025-01-16T14:35:00Z",
                    "status": "delivered"
                }
            ],
            "actions_available": {
                "can_cancel": False,
                "can_modify": False,
                "can_return": True,
                "can_exchange": True,
                "can_track": True,
                "can_reorder": True,
                "can_review": False
            },
            "vendor_breakdown": {
                "60f7ven1ven1ven1ven1ven1": {
                    "vendor_name": "TechStore Pro",
                    "items_count": 1,
                    "subtotal": 399.98,
                    "shipping_cost": 4.99,
                    "tax_amount": 36.00,
                    "total": 440.97,
                    "fulfillment_status": "shipped",
                    "tracking_number": "TRK_1234567890A"
                },
                "60f7ven2ven2ven2ven2ven2": {
                    "vendor_name": "Fitness Hub",
                    "items_count": 1,
                    "subtotal": 149.99,
                    "shipping_cost": 5.00,
                    "tax_amount": 13.50,
                    "total": 168.49,
                    "fulfillment_status": "shipped",
                    "tracking_number": "TRK_1234567890B"
                }
            },
            "notes": "Please handle with care - fragile items",
            "tags": ["standard_shipping", "multiple_vendors", "gift_items"],
            "metadata": {
                "source": "web",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "referrer": "https://google.com",
                "utm_source": "google",
                "utm_medium": "organic"
            }
        }
    }
    
    # PUT /api/v1/orders/{order_id}/cancel
    CANCEL_ORDER_REQUEST = {
        "reason": "customer_request",
        "comments": "Changed my mind, no longer needed",
        "refund_preference": "original_payment_method"
    }
    
    CANCEL_ORDER_RESPONSE = {
        "success": True,
        "message": "Order cancelled successfully",
        "data": {
            "order_id": "ORD_2025011500123",
            "previous_status": "processing",
            "new_status": "cancelled",
            "cancelled_at": "2025-01-15T20:00:00Z",
            "cancellation_reason": "customer_request",
            "refund_info": {
                "refund_amount": 466.96,
                "refund_method": "Credit Card (****1234)",
                "estimated_refund_time": "3-5 business days",
                "refund_reference": "ref_1234567890"
            },
            "inventory_restored": True,
            "cancelled_items": [
                {
                    "product_name": "Premium Wireless Headphones",
                    "quantity": 2,
                    "refund_amount": 339.98
                },
                {
                    "product_name": "Smart Fitness Tracker", 
                    "quantity": 1,
                    "refund_amount": 127.49
                }
            ]
        }
    }


# =============================================================================
# ORDER TRACKING PAYLOADS
# =============================================================================

class OrderTrackingPayloads:
    """Payloads for order tracking endpoints"""
    
    # GET /api/v1/orders/{order_id}/tracking
    GET_ORDER_TRACKING_RESPONSE = {
        "success": True,
        "data": {
            "order_id": "ORD_2025011500123",
            "tracking_number": "TRK_1234567890",
            "carrier": "UPS",
            "service": "UPS Ground",
            "current_status": "in_transit",
            "estimated_delivery": "2025-01-22T17:00:00Z",
            "actual_delivery": None,
            "tracking_url": "https://tracking.ups.com/track?tracknum=TRK_1234567890",
            "package_location": {
                "city": "Philadelphia",
                "state": "PA",
                "country": "United States",
                "facility": "UPS Distribution Center",
                "last_scan": "2025-01-18T08:30:00Z"
            },
            "delivery_address": {
                "city": "New York",
                "state": "NY",
                "postal_code": "10001"
            },
            "tracking_events": [
                {
                    "status": "label_created",
                    "description": "Shipping label created",
                    "location": "New York, NY",
                    "timestamp": "2025-01-16T10:00:00Z",
                    "details": "Package information sent to UPS"
                },
                {
                    "status": "picked_up",
                    "description": "Package picked up",
                    "location": "New York, NY",
                    "timestamp": "2025-01-16T14:30:00Z",
                    "details": "Package picked up by UPS driver"
                },
                {
                    "status": "departed_facility",
                    "description": "Departed from facility",
                    "location": "New York, NY",
                    "timestamp": "2025-01-16T20:15:00Z",
                    "details": "Package departed from New York distribution center"
                },
                {
                    "status": "in_transit",
                    "description": "In transit to next facility",
                    "location": "Philadelphia, PA",
                    "timestamp": "2025-01-17T15:45:00Z",
                    "details": "Package arrived at Philadelphia distribution center"
                },
                {
                    "status": "out_for_delivery",
                    "description": "Out for delivery",
                    "location": "Philadelphia, PA",
                    "timestamp": "2025-01-18T08:30:00Z",
                    "details": "Package is on delivery truck"
                }
            ],
            "delivery_updates": {
                "delivery_window": "10:00 AM - 6:00 PM",
                "delivery_instructions": "Leave at front door",
                "signature_required": False,
                "delivery_attempts": 0,
                "next_attempt": None
            },
            "vendor_tracking": [
                {
                    "vendor_id": "60f7ven1ven1ven1ven1ven1",
                    "vendor_name": "TechStore Pro",
                    "items": ["Premium Wireless Headphones"],
                    "tracking_number": "TRK_1234567890A",
                    "status": "out_for_delivery"
                },
                {
                    "vendor_id": "60f7ven2ven2ven2ven2ven2",
                    "vendor_name": "Fitness Hub",
                    "items": ["Smart Fitness Tracker"],
                    "tracking_number": "TRK_1234567890B",
                    "status": "in_transit"
                }
            ],
            "last_updated": "2025-01-18T09:00:00Z"
        }
    }
    
    # GET /api/v1/orders/{order_id}/delivery-estimate
    GET_DELIVERY_ESTIMATE_RESPONSE = {
        "success": True,
        "data": {
            "order_id": "ORD_2025011500123",
            "original_estimate": {
                "min_date": "2025-01-22",
                "max_date": "2025-01-24",
                "confidence": "high"
            },
            "updated_estimate": {
                "min_date": "2025-01-21",
                "max_date": "2025-01-22",
                "confidence": "high",
                "reason": "Package ahead of schedule"
            },
            "delivery_options": {
                "standard_delivery": {
                    "date": "2025-01-22T17:00:00Z",
                    "available": True,
                    "cost": 0.00
                },
                "priority_delivery": {
                    "date": "2025-01-21T12:00:00Z",
                    "available": True,
                    "additional_cost": 15.99
                },
                "scheduled_delivery": {
                    "available": True,
                    "time_slots": [
                        {
                            "slot": "morning",
                            "time": "9:00 AM - 12:00 PM",
                            "date": "2025-01-22",
                            "additional_cost": 5.99
                        },
                        {
                            "slot": "afternoon",
                            "time": "1:00 PM - 5:00 PM",
                            "date": "2025-01-22",
                            "additional_cost": 5.99
                        },
                        {
                            "slot": "evening",
                            "time": "5:00 PM - 8:00 PM",
                            "date": "2025-01-22",
                            "additional_cost": 9.99
                        }
                    ]
                }
            },
            "factors_affecting_delivery": [
                {
                    "factor": "weather",
                    "impact": "none",
                    "description": "Clear weather expected"
                },
                {
                    "factor": "traffic",
                    "impact": "minimal",
                    "description": "Normal traffic patterns"
                },
                {
                    "factor": "carrier_capacity",
                    "impact": "positive",
                    "description": "Ahead of schedule due to efficient routing"
                }
            ]
        }
    }
    
    # POST /api/v1/orders/{order_id}/delivery-instructions
    UPDATE_DELIVERY_INSTRUCTIONS_REQUEST = {
        "instructions": "Please ring doorbell and wait for signature. Do not leave unattended.",
        "access_code": "1234",
        "preferred_location": "front_porch",
        "backup_instructions": "If nobody home, deliver to neighbor at Apt 4A"
    }
    
    UPDATE_DELIVERY_INSTRUCTIONS_RESPONSE = {
        "success": True,
        "message": "Delivery instructions updated successfully",
        "data": {
            "order_id": "ORD_2025011500123",
            "delivery_instructions": "Please ring doorbell and wait for signature. Do not leave unattended.",
            "access_code": "****",
            "preferred_location": "front_porch",
            "instructions_sent_to_carrier": True,
            "updated_at": "2025-01-18T10:15:00Z"
        }
    }


# =============================================================================
# RETURNS AND EXCHANGES PAYLOADS
# =============================================================================

class ReturnsPayloads:
    """Payloads for returns and exchanges endpoints"""
    
    # POST /api/v1/orders/{order_id}/returns
    CREATE_RETURN_REQUEST = {
        "items": [
            {
                "order_item_id": "60f7oi1oi1oi1oi1oi1oi1",
                "quantity": 1,
                "reason": "defective_product",
                "condition": "unopened",
                "comments": "Headphones have crackling sound in left ear",
                "photos": [
                    {
                        "url": "https://example.com/return_photos/defect1.jpg",
                        "description": "Close-up of defective speaker"
                    }
                ]
            }
        ],
        "return_reason": "product_defect",
        "preferred_resolution": "refund",
        "return_shipping_method": "carrier_pickup",
        "contact_phone": "+1234567890",
        "additional_comments": "Very disappointed with the quality. Expected better from this brand."
    }
    
    CREATE_RETURN_RESPONSE = {
        "success": True,
        "message": "Return request submitted successfully",
        "data": {
            "return_id": "RTN_2025011800001",
            "order_id": "ORD_2025011500123",
            "status": "pending_approval",
            "return_items": [
                {
                    "order_item_id": "60f7oi1oi1oi1oi1oi1oi1",
                    "product_name": "Premium Wireless Headphones",
                    "quantity": 1,
                    "refund_amount": 199.99,
                    "reason": "defective_product"
                }
            ],
            "total_refund_amount": 199.99,
            "return_shipping": {
                "method": "carrier_pickup",
                "cost": 0.00,
                "return_label_url": "https://example.com/return_labels/RTN_2025011800001.pdf",
                "pickup_scheduled": False
            },
            "estimated_processing_time": "3-5 business days",
            "return_address": {
                "company": "TechStore Pro Returns",
                "address_line_1": "123 Return Center Dr",
                "city": "Los Angeles",
                "state": "CA",
                "postal_code": "90210",
                "country": "United States"
            },
            "instructions": [
                "Package items securely in original packaging if available",
                "Print and attach the return label",
                "Schedule pickup or drop off at UPS location",
                "Keep tracking number for reference"
            ],
            "created_at": "2025-01-18T11:00:00Z",
            "approval_deadline": "2025-01-20T11:00:00Z"
        }
    }
    
    # GET /api/v1/returns/{return_id}
    GET_RETURN_STATUS_RESPONSE = {
        "success": True,
        "data": {
            "id": "60f7r1r1r1r1r1r1r1r1r1r1",
            "return_id": "RTN_2025011800001",
            "order_id": "ORD_2025011500123",
            "status": "approved",
            "created_at": "2025-01-18T11:00:00Z",
            "updated_at": "2025-01-18T15:30:00Z",
            "return_items": [
                {
                    "order_item_id": "60f7oi1oi1oi1oi1oi1oi1",
                    "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                    "product_name": "Premium Wireless Headphones",
                    "sku": "PWH-BLK-STD-001",
                    "quantity": 1,
                    "original_price": 199.99,
                    "refund_amount": 199.99,
                    "reason": "defective_product",
                    "condition": "unopened",
                    "status": "approved"
                }
            ],
            "financial_details": {
                "total_refund_amount": 199.99,
                "refund_breakdown": {
                    "item_refund": 199.99,
                    "shipping_refund": 0.00,
                    "tax_refund": 18.00
                },
                "refund_method": "original_payment_method",
                "processing_fee": 0.00,
                "net_refund": 217.99
            },
            "return_shipping": {
                "method": "carrier_pickup",
                "carrier": "UPS",
                "tracking_number": "RTN_UPS_123456",
                "return_label_url": "https://example.com/return_labels/RTN_2025011800001.pdf",
                "pickup_scheduled": True,
                "pickup_date": "2025-01-19T14:00:00Z",
                "shipped_date": None,
                "received_date": None
            },
            "timeline": [
                {
                    "status": "submitted",
                    "timestamp": "2025-01-18T11:00:00Z",
                    "description": "Return request submitted by customer",
                    "actor": "customer"
                },
                {
                    "status": "under_review",
                    "timestamp": "2025-01-18T13:00:00Z",
                    "description": "Return request under review",
                    "actor": "system"
                },
                {
                    "status": "approved",
                    "timestamp": "2025-01-18T15:30:00Z",
                    "description": "Return request approved - refund authorized",
                    "actor": "support_agent",
                    "actor_name": "Sarah Johnson"
                }
            ],
            "vendor_info": {
                "vendor_id": "60f7ven1ven1ven1ven1ven1",
                "vendor_name": "TechStore Pro",
                "return_policy": "30-day return policy for defective items",
                "contact_email": "returns@techstore.com"
            },
            "estimated_completion": "2025-01-25T17:00:00Z",
            "instructions": [
                "Return shipping label has been generated",
                "Package items securely with original packaging",
                "UPS pickup scheduled for Jan 19 at 2:00 PM",
                "Refund will be processed within 3-5 business days after receipt"
            ]
        }
    }
    
    # POST /api/v1/orders/{order_id}/exchanges
    CREATE_EXCHANGE_REQUEST = {
        "return_items": [
            {
                "order_item_id": "60f7oi1oi1oi1oi1oi1oi1",
                "quantity": 1,
                "reason": "wrong_size",
                "condition": "unopened"
            }
        ],
        "exchange_items": [
            {
                "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                "product_variant_id": "60f7v2v2v2v2v2v2v2v2v2v2",
                "quantity": 1,
                "variant_attributes": {
                    "color": "White",
                    "size": "Standard"
                }
            }
        ],
        "exchange_reason": "size_color_preference",
        "shipping_method": "standard",
        "additional_comments": "Need white color instead of black"
    }
    
    CREATE_EXCHANGE_RESPONSE = {
        "success": True,
        "message": "Exchange request submitted successfully",
        "data": {
            "exchange_id": "EXC_2025011800001",
            "order_id": "ORD_2025011500123",
            "status": "pending_approval",
            "return_items": [
                {
                    "product_name": "Premium Wireless Headphones - Black",
                    "quantity": 1,
                    "value": 199.99
                }
            ],
            "exchange_items": [
                {
                    "product_name": "Premium Wireless Headphones - White",
                    "quantity": 1,
                    "price": 199.99
                }
            ],
            "price_difference": 0.00,
            "additional_cost": 0.00,
            "return_shipping": {
                "method": "carrier_pickup",
                "cost": 0.00
            },
            "exchange_shipping": {
                "method": "standard",
                "cost": 0.00,
                "estimated_delivery": "2025-01-28 - 2025-01-30"
            },
            "estimated_completion": "2025-01-28T17:00:00Z",
            "created_at": "2025-01-18T12:00:00Z"
        }
    }


# =============================================================================
# ORDER ANALYTICS PAYLOADS
# =============================================================================

class OrderAnalyticsPayloads:
    """Payloads for order analytics endpoints"""
    
    # GET /api/v1/orders/analytics/summary
    GET_ORDER_ANALYTICS_RESPONSE = {
        "success": True,
        "data": {
            "period": "last_30_days",
            "date_range": {
                "start": "2024-12-19T00:00:00Z",
                "end": "2025-01-18T23:59:59Z"
            },
            "order_metrics": {
                "total_orders": 342,
                "completed_orders": 298,
                "pending_orders": 23,
                "cancelled_orders": 21,
                "average_order_value": 156.78,
                "total_revenue": 53620.45,
                "order_growth": {
                    "percentage": 15.3,
                    "direction": "up",
                    "comparison_period": "previous_30_days"
                }
            },
            "customer_metrics": {
                "new_customers": 89,
                "returning_customers": 253,
                "customer_retention_rate": 73.9,
                "repeat_purchase_rate": 41.2
            },
            "product_performance": {
                "best_selling_products": [
                    {
                        "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                        "product_name": "Premium Wireless Headphones",
                        "units_sold": 45,
                        "revenue": 8999.55
                    },
                    {
                        "product_id": "60f7p2p2p2p2p2p2p2p2p2p2",
                        "product_name": "Smart Fitness Tracker",
                        "units_sold": 38,
                        "revenue": 5699.62
                    }
                ],
                "categories_performance": [
                    {
                        "category": "Electronics",
                        "orders": 198,
                        "revenue": 31245.67,
                        "growth": 18.5
                    },
                    {
                        "category": "Fashion",
                        "orders": 89,
                        "revenue": 15432.89,
                        "growth": 12.3
                    }
                ]
            },
            "fulfillment_metrics": {
                "average_processing_time": "1.2 days",
                "average_shipping_time": "3.4 days",
                "on_time_delivery_rate": 94.2,
                "return_rate": 5.8,
                "exchange_rate": 2.1
            },
            "payment_metrics": {
                "payment_methods": [
                    {
                        "method": "Credit Card",
                        "percentage": 78.5,
                        "orders": 268
                    },
                    {
                        "method": "PayPal",
                        "percentage": 15.2,
                        "orders": 52
                    },
                    {
                        "method": "Digital Wallet",
                        "percentage": 6.3,
                        "orders": 22
                    }
                ],
                "failed_payment_rate": 2.1,
                "average_payment_processing_time": "2.3 seconds"
            },
            "geographical_distribution": [
                {
                    "region": "North America",
                    "orders": 256,
                    "revenue": 40123.45,
                    "percentage": 74.9
                },
                {
                    "region": "Europe",
                    "orders": 67,
                    "revenue": 10234.56,
                    "percentage": 19.6
                },
                {
                    "region": "Asia Pacific",
                    "orders": 19,
                    "revenue": 3262.44,
                    "percentage": 5.5
                }
            ],
            "trends": {
                "daily_orders": [
                    {"date": "2025-01-18", "orders": 18, "revenue": 2845.67},
                    {"date": "2025-01-17", "orders": 22, "revenue": 3456.78},
                    {"date": "2025-01-16", "orders": 15, "revenue": 2234.56}
                ],
                "peak_hours": [
                    {"hour": "14:00", "orders": 23, "percentage": 12.5},
                    {"hour": "20:00", "orders": 19, "percentage": 10.3},
                    {"hour": "12:00", "orders": 17, "percentage": 9.2}
                ]
            }
        }
    }
    
    # GET /api/v1/admin/orders/analytics/detailed
    GET_DETAILED_ANALYTICS_RESPONSE = {
        "success": True,
        "data": {
            "cohort_analysis": {
                "customer_cohorts": [
                    {
                        "cohort": "2024-12",
                        "customers": 45,
                        "retention_rates": {
                            "month_1": 67.8,
                            "month_2": 44.4,
                            "month_3": 31.1
                        }
                    }
                ]
            },
            "vendor_performance": [
                {
                    "vendor_id": "60f7ven1ven1ven1ven1ven1",
                    "vendor_name": "TechStore Pro",
                    "orders": 123,
                    "revenue": 24567.89,
                    "average_order_value": 199.74,
                    "fulfillment_rate": 97.5,
                    "return_rate": 4.2,
                    "customer_rating": 4.7
                }
            ],
            "inventory_impact": {
                "stock_outs": 12,
                "low_stock_alerts": 45,
                "overstocked_items": 8,
                "inventory_turnover": 6.7
            },
            "seasonal_trends": {
                "current_season": "winter",
                "seasonal_growth": 23.4,
                "top_seasonal_products": [
                    {
                        "product_name": "Winter Accessories Bundle",
                        "seasonal_increase": 145.6
                    }
                ]
            }
        }
    }


# =============================================================================
# ERROR RESPONSE PAYLOADS
# =============================================================================

class OrderErrorPayloads:
    """Error response payloads for order endpoints"""
    
    ORDER_NOT_FOUND = {
        "success": False,
        "error": "order_not_found",
        "message": "Order not found",
        "code": "ORD_001"
    }
    
    INVALID_ORDER_STATUS = {
        "success": False,
        "error": "invalid_order_status",
        "message": "Cannot perform this action on order with current status",
        "code": "ORD_002",
        "data": {
            "current_status": "shipped",
            "required_status": ["pending", "processing"],
            "action": "cancel_order"
        }
    }
    
    PAYMENT_FAILED = {
        "success": False,
        "error": "payment_failed",
        "message": "Payment processing failed",
        "code": "PAY_001",
        "data": {
            "payment_method": "Credit Card",
            "failure_reason": "insufficient_funds",
            "retry_possible": True
        }
    }
    
    INSUFFICIENT_INVENTORY = {
        "success": False,
        "error": "insufficient_inventory",
        "message": "Insufficient inventory for one or more items",
        "code": "INV_001",
        "data": {
            "unavailable_items": [
                {
                    "product_id": "60f7p1p1p1p1p1p1p1p1p1p1",
                    "product_name": "Premium Wireless Headphones",
                    "requested_quantity": 5,
                    "available_quantity": 2
                }
            ]
        }
    }
    
    RETURN_WINDOW_EXPIRED = {
        "success": False,
        "error": "return_window_expired",
        "message": "Return window has expired for this order",
        "code": "RTN_001",
        "data": {
            "order_date": "2024-11-15T18:00:00Z",
            "return_window_days": 30,
            "expired_on": "2024-12-15T18:00:00Z"
        }
    }
    
    INVALID_RETURN_REASON = {
        "success": False,
        "error": "invalid_return_reason",
        "message": "Invalid return reason provided",
        "code": "RTN_002",
        "data": {
            "provided_reason": "changed_mind_final_sale",
            "valid_reasons": ["defective_product", "wrong_item", "damaged_shipping"],
            "product_return_policy": "Final sale items cannot be returned"
        }
    }
    
    SHIPPING_ADDRESS_INVALID = {
        "success": False,
        "error": "invalid_shipping_address",
        "message": "Shipping address validation failed",
        "code": "SHIP_001",
        "data": {
            "validation_errors": [
                {
                    "field": "postal_code",
                    "message": "Invalid postal code format"
                },
                {
                    "field": "state",
                    "message": "State does not match postal code"
                }
            ]
        }
    }


# =============================================================================
# COMPLETE ENDPOINT PAYLOAD MAPPING
# =============================================================================

ORDER_ENDPOINT_PAYLOADS = {
    # Order creation endpoints
    "POST /api/v1/orders": {
        "request": OrderCreationPayloads.CREATE_ORDER_REQUEST,
        "response_success": OrderCreationPayloads.CREATE_ORDER_RESPONSE,
        "response_error": OrderErrorPayloads.PAYMENT_FAILED,
        "auth_required": True
    },
    
    "POST /api/v1/orders/quick-order": {
        "request": OrderCreationPayloads.QUICK_ORDER_REQUEST,
        "response_success": OrderCreationPayloads.QUICK_ORDER_RESPONSE,
        "auth_required": True
    },
    
    # Order management endpoints
    "GET /api/v1/orders": {
        "response_success": OrderManagementPayloads.GET_ORDERS_RESPONSE,
        "query_parameters": ["status", "date_from", "date_to", "vendor", "page", "per_page"],
        "auth_required": True
    },
    
    "GET /api/v1/orders/{order_id}": {
        "response_success": OrderManagementPayloads.GET_ORDER_BY_ID_RESPONSE,
        "response_error": OrderErrorPayloads.ORDER_NOT_FOUND,
        "auth_required": True
    },
    
    "PUT /api/v1/orders/{order_id}/cancel": {
        "request": OrderManagementPayloads.CANCEL_ORDER_REQUEST,
        "response_success": OrderManagementPayloads.CANCEL_ORDER_RESPONSE,
        "response_error": OrderErrorPayloads.INVALID_ORDER_STATUS,
        "auth_required": True
    },
    
    # Order tracking endpoints
    "GET /api/v1/orders/{order_id}/tracking": {
        "response_success": OrderTrackingPayloads.GET_ORDER_TRACKING_RESPONSE,
        "auth_required": True
    },
    
    "GET /api/v1/orders/{order_id}/delivery-estimate": {
        "response_success": OrderTrackingPayloads.GET_DELIVERY_ESTIMATE_RESPONSE,
        "auth_required": True
    },
    
    "POST /api/v1/orders/{order_id}/delivery-instructions": {
        "request": OrderTrackingPayloads.UPDATE_DELIVERY_INSTRUCTIONS_REQUEST,
        "response_success": OrderTrackingPayloads.UPDATE_DELIVERY_INSTRUCTIONS_RESPONSE,
        "auth_required": True
    },
    
    # Returns and exchanges endpoints
    "POST /api/v1/orders/{order_id}/returns": {
        "request": ReturnsPayloads.CREATE_RETURN_REQUEST,
        "response_success": ReturnsPayloads.CREATE_RETURN_RESPONSE,
        "response_error": OrderErrorPayloads.RETURN_WINDOW_EXPIRED,
        "auth_required": True
    },
    
    "GET /api/v1/returns/{return_id}": {
        "response_success": ReturnsPayloads.GET_RETURN_STATUS_RESPONSE,
        "auth_required": True
    },
    
    "POST /api/v1/orders/{order_id}/exchanges": {
        "request": ReturnsPayloads.CREATE_EXCHANGE_REQUEST,
        "response_success": ReturnsPayloads.CREATE_EXCHANGE_RESPONSE,
        "auth_required": True
    },
    
    # Analytics endpoints
    "GET /api/v1/orders/analytics/summary": {
        "response_success": OrderAnalyticsPayloads.GET_ORDER_ANALYTICS_RESPONSE,
        "query_parameters": ["period", "date_from", "date_to"],
        "auth_required": True,
        "roles": ["admin", "analyst"]
    },
    
    "GET /api/v1/admin/orders/analytics/detailed": {
        "response_success": OrderAnalyticsPayloads.GET_DETAILED_ANALYTICS_RESPONSE,
        "auth_required": True,
        "roles": ["admin"]
    }
}