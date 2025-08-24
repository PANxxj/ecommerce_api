"""
MongoDB Query Documentation for Payments Module

This module provides comprehensive documentation for all MongoDB queries used
in the payments repository with detailed explanations, sample data, and responses.

Author: System
Created: 2025
"""

from typing import Dict, List, Any


# Index Definitions for Payments Collection
PAYMENT_INDEXES = {
    "unique_indexes": [
        {
            "name": "payment_id_unique",
            "fields": [("payment_id", 1)],
            "unique": True,
            "description": "External payment ID from payment processors",
            "usage": "Prevent duplicate payment processing"
        },
        {
            "name": "transaction_id_unique", 
            "fields": [("transaction_id", 1)],
            "unique": True,
            "sparse": True,
            "description": "Payment gateway transaction identifier",
            "usage": "Reconciliation with payment providers"
        }
    ],
    "single_field_indexes": [
        {
            "name": "order_id_idx",
            "fields": [("order_id", 1)],
            "description": "Payment lookup by associated order",
            "usage": "Order payment status and history",
            "sample_query": {"order_id": "507f1f77bcf86cd799439015"}
        },
        {
            "name": "user_id_idx",
            "fields": [("user_id", 1)],
            "description": "Customer payment history",
            "usage": "User payment methods and transaction history"
        },
        {
            "name": "status_idx",
            "fields": [("status", 1)],
            "description": "Payment status filtering for operations",
            "usage": "Process pending payments, refund tracking"
        },
        {
            "name": "payment_method_idx",
            "fields": [("payment_method", 1)],
            "description": "Payment method analytics and filtering",
            "usage": "Payment method popularity and processing"
        }
    ],
    "compound_indexes": [
        {
            "name": "user_status_idx",
            "fields": [("user_id", 1), ("status", 1)],
            "description": "User payment status filtering",
            "usage": "Customer successful/failed payment history"
        },
        {
            "name": "created_status_idx",
            "fields": [("created_at", -1), ("status", 1)],
            "description": "Payment timeline by status",
            "usage": "Recent payments processing and analytics"
        },
        {
            "name": "amount_currency_idx",
            "fields": [("amount", -1), ("currency", 1)],
            "description": "Payment amount analysis by currency",
            "usage": "Financial reporting and analytics"
        },
        {
            "name": "gateway_status_idx",
            "fields": [("payment_gateway", 1), ("status", 1)],
            "description": "Gateway-specific payment tracking",
            "usage": "Payment processor success rates and issues"
        }
    ],
    "date_indexes": [
        {
            "name": "created_at_desc_idx",
            "fields": [("created_at", -1)],
            "description": "Recent payments first ordering",
            "usage": "Payment history chronological listing"
        },
        {
            "name": "processed_at_idx",
            "fields": [("processed_at", -1)],
            "sparse": True,
            "description": "Payment processing timeline",
            "usage": "Settlement and reconciliation reporting"
        }
    ]
}


class PaymentQueries:
    """
    Comprehensive MongoDB query documentation for the Payments collection
    """
    
    @staticmethod
    def create_payment() -> Dict[str, Any]:
        """
        Create new payment record with comprehensive tracking
        
        MongoDB Operation: db.payments.insertOne()
        
        Financial data considerations:
        - Decimal precision for monetary amounts
        - Currency standardization (ISO 4217 codes)
        - Audit trail requirements for financial compliance
        - Immutable transaction records
        """
        return {
            "operation": "insertOne",
            "collection": "payments",
            "description": "Initialize payment with full financial tracking",
            "financial_compliance": {
                "decimal_precision": "Use Decimal128 for monetary amounts to avoid floating-point errors",
                "audit_trail": "All payment records are immutable once created",
                "currency_codes": "ISO 4217 standard currency codes (USD, EUR, GBP, etc.)",
                "idempotency": "payment_id ensures idempotent payment creation"
            },
            "sample_input": {
                "payment_id": "pay_2025_abc123def456",
                "order_id": "507f1f77bcf86cd799439015",
                "user_id": "507f1f77bcf86cd799439011",
                "amount": 299.99,
                "currency": "USD",
                "payment_method": "credit_card",
                "payment_gateway": "stripe",
                "status": "pending",
                "payment_intent_id": "pi_1234567890abcdef",
                "payment_details": {
                    "card": {
                        "last4": "4242",
                        "brand": "visa",
                        "exp_month": 12,
                        "exp_year": 2027,
                        "funding": "credit"
                    },
                    "billing_address": {
                        "name": "John Doe",
                        "line1": "123 Main St",
                        "city": "New York",
                        "state": "NY",
                        "postal_code": "10001",
                        "country": "US"
                    }
                },
                "fees": {
                    "processing_fee": 8.97,  # 2.9% + 0.30
                    "platform_fee": 0.00,
                    "total_fees": 8.97
                },
                "metadata": {
                    "source": "web_checkout",
                    "user_agent": "Mozilla/5.0...",
                    "ip_address": "192.168.1.100"
                },
                "risk_assessment": {
                    "score": 32,  # Lower = less risky
                    "level": "low",
                    "checks": {
                        "cvc_check": "pass",
                        "address_check": "pass",
                        "postal_code_check": "pass"
                    }
                }
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439040",
                "payment_id": "pay_2025_abc123def456",
                "order_id": "507f1f77bcf86cd799439015",
                "user_id": "507f1f77bcf86cd799439011",
                "amount": 299.99,
                "currency": "USD",
                "payment_method": "credit_card",
                "payment_gateway": "stripe",
                "status": "pending",
                "payment_intent_id": "pi_1234567890abcdef",
                "fees": {
                    "processing_fee": 8.97,
                    "total_fees": 8.97
                },
                "risk_assessment": {
                    "score": 32,
                    "level": "low"
                },
                "is_active": True,
                "created_at": "2025-01-15T10:30:00.000Z",
                "updated_at": "2025-01-15T10:30:00.000Z",
                "status_history": [
                    {
                        "status": "pending",
                        "timestamp": "2025-01-15T10:30:00.000Z",
                        "reason": "Payment initiated"
                    }
                ]
            },
            "indexes_used": ["payment_id_unique"],
            "compliance": "PCI DSS Level 1 - No sensitive card data stored"
        }
    
    @staticmethod
    def process_payment_webhook() -> Dict[str, Any]:
        """
        Update payment status from payment gateway webhook
        
        MongoDB Operation: db.payments.findOneAndUpdate()
        
        Webhook processing explained:
        - Idempotent processing to handle duplicate webhooks
        - Status transition validation
        - Atomic updates for financial data integrity
        - Comprehensive audit logging
        """
        return {
            "operation": "findOneAndUpdate",
            "collection": "payments",
            "description": "Process payment gateway webhook with status update",
            "webhook_concepts": {
                "idempotency": "Webhooks may be sent multiple times - handle gracefully",
                "status_transitions": "Validate allowed status changes (pending→succeeded, pending→failed)",
                "atomic_updates": "Use single atomic operation to update payment status",
                "webhook_verification": "Always verify webhook authenticity before processing"
            },
            "query_pattern": {
                "payment_id": "pay_2025_abc123def456",
                "status": {"$in": ["pending", "processing"]},  # Only update if in valid state
                "is_active": True
            },
            "update_pattern": {
                "$set": {
                    "status": "succeeded",
                    "processed_at": "2025-01-15T10:32:15.000Z",
                    "transaction_id": "txn_stripe_9876543210",
                    "gateway_response": {
                        "id": "ch_1234567890abcdef",
                        "status": "succeeded",
                        "receipt_url": "https://pay.stripe.com/receipts/...",
                        "network_transaction_id": "1234567890"
                    },
                    "updated_at": "2025-01-15T10:32:15.000Z"
                },
                "$push": {
                    "status_history": {
                        "status": "succeeded",
                        "timestamp": "2025-01-15T10:32:15.000Z",
                        "reason": "Payment processed successfully by Stripe",
                        "gateway_event_id": "evt_1234567890abcdef"
                    }
                }
            },
            "sample_input": {
                "payment_id": "pay_2025_abc123def456",
                "webhook_data": {
                    "status": "succeeded",
                    "transaction_id": "txn_stripe_9876543210",
                    "processed_at": "2025-01-15T10:32:15.000Z"
                }
            },
            "sample_output": {
                "_id": "507f1f77bcf86cd799439040",
                "payment_id": "pay_2025_abc123def456",
                "status": "succeeded",  # Updated
                "processed_at": "2025-01-15T10:32:15.000Z",  # New
                "transaction_id": "txn_stripe_9876543210",  # New
                "gateway_response": {
                    "status": "succeeded",
                    "receipt_url": "https://pay.stripe.com/receipts/..."
                },
                "status_history": [
                    {
                        "status": "pending",
                        "timestamp": "2025-01-15T10:30:00.000Z",
                        "reason": "Payment initiated"
                    },
                    {
                        "status": "succeeded",  # New entry
                        "timestamp": "2025-01-15T10:32:15.000Z",
                        "reason": "Payment processed successfully by Stripe"
                    }
                ],
                "updated_at": "2025-01-15T10:32:15.000Z"
            },
            "indexes_used": ["payment_id_unique"],
            "business_logic": "Webhook idempotency and status transition validation"
        }
    
    @staticmethod
    def get_user_payment_history() -> Dict[str, Any]:
        """
        Get customer's payment history with privacy controls
        
        MongoDB Operation: db.payments.find()
        
        Privacy and security considerations:
        - Mask sensitive payment details
        - Filter by user authorization
        - Pagination for large payment histories
        - Sort by most recent first
        """
        return {
            "operation": "find",
            "collection": "payments", 
            "description": "Customer payment history with privacy protection",
            "privacy_controls": {
                "data_masking": "Mask sensitive card details (show only last 4 digits)",
                "user_authorization": "Only show payments for authenticated user",
                "field_projection": "Exclude internal processing details",
                "retention_policy": "Consider data retention requirements"
            },
            "query_pattern": {
                "user_id": "507f1f77bcf86cd799439011",
                "is_active": True
            },
            "projection": {
                "payment_id": 1,
                "order_id": 1,
                "amount": 1,
                "currency": 1,
                "payment_method": 1,
                "status": 1,
                "created_at": 1,
                "processed_at": 1,
                "payment_details.card.last4": 1,
                "payment_details.card.brand": 1,
                # Exclude sensitive fields
                "payment_details.billing_address": 0,
                "gateway_response": 0,
                "risk_assessment": 0,
                "metadata.ip_address": 0
            },
            "sort_pattern": {"created_at": -1},
            "pagination": {"skip": 0, "limit": 20},
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "skip": 0,
                "limit": 20
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439040",
                    "payment_id": "pay_2025_abc123def456",
                    "order_id": "507f1f77bcf86cd799439015",
                    "amount": 299.99,
                    "currency": "USD",
                    "payment_method": "credit_card",
                    "status": "succeeded",
                    "created_at": "2025-01-15T10:30:00.000Z",
                    "processed_at": "2025-01-15T10:32:15.000Z",
                    "payment_details": {
                        "card": {
                            "last4": "4242",
                            "brand": "visa"
                        }
                    }
                },
                {
                    "_id": "507f1f77bcf86cd799439041", 
                    "payment_id": "pay_2025_def789ghi012",
                    "order_id": "507f1f77bcf86cd799439016",
                    "amount": 89.99,
                    "currency": "USD",
                    "payment_method": "paypal",
                    "status": "succeeded",
                    "created_at": "2025-01-12T14:15:00.000Z",
                    "processed_at": "2025-01-12T14:16:30.000Z"
                }
            ],
            "indexes_used": ["user_id_idx", "created_at_desc_idx"],
            "performance": "O(log n) with compound user indexing"
        }
    
    @staticmethod
    def get_failed_payments_for_retry() -> Dict[str, Any]:
        """
        Find failed payments eligible for retry processing
        
        MongoDB Operation: db.payments.find()
        
        Retry logic explained:
        - Time-based retry delays (exponential backoff)
        - Maximum retry attempt limits
        - Different retry rules for different failure types
        - Temporary vs permanent failure classification
        """
        return {
            "operation": "find",
            "collection": "payments",
            "description": "Failed payments queue for intelligent retry processing",
            "retry_strategy": {
                "exponential_backoff": "Increase delay between retries exponentially",
                "max_attempts": "Limit total retry attempts to prevent infinite loops",
                "failure_classification": "Distinguish temporary (network) vs permanent (declined) failures",
                "cooling_period": "Wait period before next retry attempt"
            },
            "query_pattern": {
                "status": "failed",
                "is_active": True,
                "retry_count": {"$lt": 3},  # Less than max retry limit
                "last_retry_at": {
                    "$lt": "2025-01-15T09:30:00.000Z"  # Cooling period expired
                },
                "$or": [
                    {"failure_reason": {"$regex": "network|timeout|temporary"}},  # Retryable failures
                    {"failure_code": {"$in": ["card_declined_temporary", "insufficient_funds"]}}
                ]
            },
            "sort_pattern": {"created_at": 1},  # Oldest failures first
            "sample_input": {
                "max_retry_count": 3,
                "cooling_period_minutes": 60
            },
            "sample_output": [
                {
                    "_id": "507f1f77bcf86cd799439042",
                    "payment_id": "pay_2025_failed_001",
                    "order_id": "507f1f77bcf86cd799439017",
                    "user_id": "507f1f77bcf86cd799439012",
                    "amount": 149.99,
                    "currency": "USD",
                    "payment_method": "credit_card",
                    "status": "failed",
                    "failure_reason": "Your card was declined due to insufficient funds.",
                    "failure_code": "insufficient_funds",
                    "retry_count": 1,
                    "last_retry_at": "2025-01-15T08:15:00.000Z",
                    "created_at": "2025-01-15T08:00:00.000Z",
                    "next_retry_at": "2025-01-15T10:15:00.000Z"  # 2-hour exponential backoff
                }
            ],
            "indexes_used": ["status_idx", "created_at_desc_idx"],
            "business_logic": "Intelligent retry scheduling for failed payments"
        }
    
    @staticmethod
    def aggregate_payment_analytics() -> Dict[str, Any]:
        """
        Comprehensive payment analytics and financial reporting
        
        MongoDB Operation: db.payments.aggregate()
        
        Financial aggregation patterns:
        - Revenue calculations by time periods
        - Payment method performance analysis  
        - Currency conversion and reporting
        - Success rate and failure analysis
        """
        return {
            "operation": "aggregate",
            "collection": "payments",
            "description": "Financial analytics and payment performance metrics",
            "financial_aggregation": {
                "revenue_calculation": "Sum successful payments by time period",
                "success_rates": "Calculate payment success vs failure ratios", 
                "method_analysis": "Compare performance across payment methods",
                "currency_handling": "Group and convert multi-currency transactions"
            },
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
                            "payment_method": "$payment_method",
                            "currency": "$currency"
                        },
                        "total_attempts": {"$sum": 1},
                        "successful_payments": {
                            "$sum": {"$cond": [{"$eq": ["$status", "succeeded"]}, 1, 0]}
                        },
                        "failed_payments": {
                            "$sum": {"$cond": [{"$eq": ["$status", "failed"]}, 1, 0]}
                        },
                        "total_amount": {
                            "$sum": {"$cond": [{"$eq": ["$status", "succeeded"]}, "$amount", 0]}
                        },
                        "total_fees": {
                            "$sum": {"$cond": [{"$eq": ["$status", "succeeded"]}, "$fees.total_fees", 0]}
                        },
                        "avg_transaction_amount": {
                            "$avg": {"$cond": [{"$eq": ["$status", "succeeded"]}, "$amount", null]}
                        },
                        "payment_ids": {"$push": "$payment_id"}
                    }
                },
                {
                    "$project": {
                        "date": "$_id.date",
                        "payment_method": "$_id.payment_method",
                        "currency": "$_id.currency",
                        "total_attempts": 1,
                        "successful_payments": 1,
                        "failed_payments": 1,
                        "total_amount": {"$round": ["$total_amount", 2]},
                        "total_fees": {"$round": ["$total_fees", 2]},
                        "net_revenue": {
                            "$round": [{"$subtract": ["$total_amount", "$total_fees"]}, 2]
                        },
                        "success_rate": {
                            "$round": [
                                {"$multiply": [
                                    {"$divide": ["$successful_payments", "$total_attempts"]},
                                    100
                                ]},
                                2
                            ]
                        },
                        "avg_transaction_amount": {"$round": ["$avg_transaction_amount", 2]},
                        "_id": 0
                    }
                },
                {
                    "$sort": {"date": 1, "payment_method": 1}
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
                    "date": "2025-01-15",
                    "payment_method": "credit_card",
                    "currency": "USD",
                    "total_attempts": 245,
                    "successful_payments": 231,
                    "failed_payments": 14,
                    "total_amount": 45670.85,
                    "total_fees": 1364.12,
                    "net_revenue": 44306.73,
                    "success_rate": 94.29,
                    "avg_transaction_amount": 197.71
                },
                {
                    "date": "2025-01-15",
                    "payment_method": "paypal", 
                    "currency": "USD",
                    "total_attempts": 89,
                    "successful_payments": 87,
                    "failed_payments": 2,
                    "total_amount": 12456.90,
                    "total_fees": 436.00,
                    "net_revenue": 12020.90,
                    "success_rate": 97.75,
                    "avg_transaction_amount": 143.18
                }
            ],
            "indexes_used": ["created_status_idx", "payment_method_idx"],
            "business_insights": ["Payment method performance", "Daily revenue trends", "Processing fee analysis"]
        }
    
    @staticmethod
    def create_refund() -> Dict[str, Any]:
        """
        Process payment refund with comprehensive tracking
        
        MongoDB Operation: db.payments.findOneAndUpdate() + db.refunds.insertOne()
        
        Refund processing explained:
        - Partial vs full refunds handling
        - Original payment status validation
        - Refund reason categorization
        - Audit trail maintenance
        """
        return {
            "operation": "transaction",
            "collections": ["payments", "refunds"],
            "description": "Process refund with payment status update and refund record creation",
            "refund_concepts": {
                "partial_refunds": "Allow multiple partial refunds up to original amount",
                "refund_validation": "Verify original payment was successful",
                "idempotency": "Prevent duplicate refund processing",
                "audit_compliance": "Maintain complete refund audit trail"
            },
            "transaction_steps": [
                {
                    "step": 1,
                    "operation": "findOneAndUpdate",
                    "collection": "payments",
                    "query": {
                        "payment_id": "pay_2025_abc123def456",
                        "status": "succeeded",
                        "is_active": True
                    },
                    "update": {
                        "$set": {
                            "refund_status": "partial_refunded",  # or "fully_refunded"
                            "refunded_amount": 50.00,
                            "updated_at": "2025-01-16T11:45:00.000Z"
                        },
                        "$push": {
                            "status_history": {
                                "status": "partial_refunded",
                                "timestamp": "2025-01-16T11:45:00.000Z",
                                "reason": "Customer requested partial refund"
                            }
                        }
                    }
                },
                {
                    "step": 2,
                    "operation": "insertOne",
                    "collection": "refunds",
                    "document": {
                        "refund_id": "ref_2025_xyz789abc123",
                        "payment_id": "pay_2025_abc123def456",
                        "order_id": "507f1f77bcf86cd799439015",
                        "user_id": "507f1f77bcf86cd799439011",
                        "amount": 50.00,
                        "currency": "USD",
                        "reason": "defective_product",
                        "refund_method": "original_payment_method",
                        "status": "pending",
                        "requested_by": "customer",
                        "processed_by": "admin_user_123"
                    }
                }
            ],
            "sample_input": {
                "payment_id": "pay_2025_abc123def456", 
                "refund_amount": 50.00,
                "refund_reason": "defective_product",
                "initiated_by": "customer"
            },
            "sample_output": {
                "refund_created": {
                    "_id": "507f1f77bcf86cd799439050",
                    "refund_id": "ref_2025_xyz789abc123",
                    "payment_id": "pay_2025_abc123def456",
                    "amount": 50.00,
                    "currency": "USD",
                    "status": "pending",
                    "created_at": "2025-01-16T11:45:00.000Z"
                },
                "payment_updated": {
                    "payment_id": "pay_2025_abc123def456",
                    "refund_status": "partial_refunded",
                    "refunded_amount": 50.00,
                    "remaining_amount": 249.99
                }
            },
            "transaction": True,
            "business_logic": "Atomic refund processing with payment status tracking"
        }


class PaymentMethodQueries:
    """
    Saved payment methods and recurring payment queries
    """
    
    @staticmethod
    def save_payment_method() -> Dict[str, Any]:
        """
        Save customer payment method for future use
        
        Security considerations:
        - Tokenization of sensitive data
        - PCI DSS compliance
        - User consent and permissions
        - Secure storage patterns
        """
        return {
            "operation": "insertOne",
            "collection": "payment_methods",
            "description": "Securely store tokenized payment method for reuse",
            "security_compliance": {
                "tokenization": "Store payment gateway tokens, never raw card data",
                "pci_compliance": "No sensitive payment data stored locally",
                "user_consent": "Explicit user permission required",
                "data_encryption": "Additional encryption for stored tokens"
            },
            "sample_input": {
                "user_id": "507f1f77bcf86cd799439011",
                "payment_method_id": "pm_stripe_1234567890",
                "payment_method_type": "card",
                "card_details": {
                    "last4": "4242",
                    "brand": "visa",
                    "exp_month": 12,
                    "exp_year": 2027,
                    "funding": "credit",
                    "country": "US"
                },
                "billing_address": {
                    "name": "John Doe",
                    "line1": "123 Main St",
                    "city": "New York", 
                    "state": "NY",
                    "postal_code": "10001",
                    "country": "US"
                },
                "is_default": True,
                "metadata": {
                    "source": "checkout_form",
                    "customer_consent": True,
                    "consent_timestamp": "2025-01-15T10:30:00.000Z"
                }
            },
            "pci_compliance": "No raw card numbers or CVV codes stored"
        }


# Advanced Payment Query Patterns
ADVANCED_PAYMENT_PATTERNS = {
    "payment_reconciliation": {
        "description": "Reconcile payments with external gateway records",
        "aggregation": [
            {"$match": {"created_at": {"$gte": "date_range"}}},
            {"$group": {
                "_id": "$payment_gateway",
                "total_payments": {"$sum": 1},
                "total_amount": {"$sum": "$amount"},
                "successful_count": {"$sum": {"$cond": [{"$eq": ["$status", "succeeded"]}, 1, 0]}},
                "failed_count": {"$sum": {"$cond": [{"$eq": ["$status", "failed"]}, 1, 0]}}
            }}
        ],
        "business_purpose": "Financial reconciliation and audit compliance"
    },
    
    "fraud_detection": {
        "description": "Identify potentially fraudulent payment patterns",
        "query": {
            "$and": [
                {"amount": {"$gte": 1000}},  # High value transactions
                {"risk_assessment.score": {"$gte": 80}},  # High risk score
                {"created_at": {"$gte": "recent_timeframe"}},
                {"user_id": {"$in": "new_user_ids"}}  # New customers
            ]
        },
        "follow_up_actions": "Manual review, additional verification"
    },
    
    "subscription_payment_tracking": {
        "description": "Track recurring subscription payments",
        "query": {
            "payment_type": "subscription",
            "subscription_id": {"$exists": True},
            "status": "succeeded",
            "$expr": {
                "$eq": [
                    {"$month": "$created_at"},
                    {"$month": "$$NOW"}
                ]
            }
        },
        "explanation": "$expr allows comparing extracted month from dates"
    },
    
    "payment_dispute_tracking": {
        "description": "Monitor disputed payments and chargebacks",
        "query": {
            "$or": [
                {"dispute_status": {"$exists": True}},
                {"status": "disputed"},
                {"gateway_response.dispute": {"$exists": True}}
            ],
            "is_active": True
        },
        "business_impact": "Chargeback prevention and dispute management"
    }
}


# Payment Security Best Practices
PAYMENT_SECURITY_GUIDELINES = {
    "data_protection": {
        "tokenization": "Always use payment gateway tokens instead of raw card data",
        "encryption": "Encrypt sensitive fields even when tokenized",
        "access_control": "Restrict payment data access to authorized personnel",
        "audit_logging": "Log all access to payment records"
    },
    
    "pci_compliance": {
        "no_card_storage": "Never store full card numbers, CVV, or PINs",
        "secure_transmission": "Use TLS for all payment communications",
        "regular_audits": "Conduct regular security assessments",
        "vendor_compliance": "Ensure payment processors are PCI compliant"
    },
    
    "fraud_prevention": {
        "risk_scoring": "Implement comprehensive risk assessment",
        "velocity_checks": "Monitor payment frequency and amounts",
        "device_fingerprinting": "Track device patterns for fraud detection",
        "machine_learning": "Use ML models for fraud pattern recognition"
    },
    
    "operational_security": {
        "webhook_verification": "Always verify webhook signatures",
        "idempotency": "Implement idempotent payment processing",
        "timeout_handling": "Handle payment timeouts gracefully",
        "error_masking": "Don't expose internal errors to users"
    }
}