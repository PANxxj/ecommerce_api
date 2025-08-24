"""
Database Indexes Configuration for E-commerce Application

This module centralizes all MongoDB index definitions for optimal query performance
across all collections in the e-commerce system.

Author: System
Created: 2025
"""

from typing import Dict, List, Any
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT, HASHED
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging

logger = logging.getLogger(__name__)


class DatabaseIndexManager:
    """
    Centralized database index management for all collections
    """
    
    def __init__(self, database: AsyncIOMotorDatabase):
        self.db = database
        self.logger = logging.getLogger(__name__)
    
    async def create_all_indexes(self) -> None:
        """
        Create all indexes for all collections in the database
        
        This method creates indexes in dependency order to avoid conflicts
        and provides comprehensive error handling and logging.
        """
        try:
            # Create indexes in order of dependency and importance
            await self._create_user_indexes()
            await self._create_product_indexes()
            await self._create_cart_indexes()
            await self._create_order_indexes()
            await self._create_payment_indexes()
            await self._create_analytics_indexes()
            await self._create_review_indexes()
            await self._create_notification_indexes()
            
            self.logger.info("All database indexes created successfully")
            
        except Exception as e:
            self.logger.error(f"Error creating database indexes: {str(e)}")
            raise
    
    async def _create_user_indexes(self) -> None:
        """
        Create indexes for users and related collections
        
        User collection indexes for authentication, authorization, and user management
        """
        # Main users collection indexes
        user_indexes = [
            # Unique constraints for user identification
            IndexModel([("email", ASCENDING)], unique=True, name="email_unique"),
            IndexModel([("username", ASCENDING)], unique=True, sparse=True, name="username_unique"),
            IndexModel([("user_id", ASCENDING)], unique=True, name="user_id_unique"),
            IndexModel([("phone", ASCENDING)], unique=True, sparse=True, name="phone_unique"),
            
            # Authentication and status queries
            IndexModel([("account_status", ASCENDING)], name="account_status_idx"),
            IndexModel([("role", ASCENDING)], name="role_idx"),
            IndexModel([("email_verified", ASCENDING)], name="email_verified_idx"),
            
            # User management compound indexes
            IndexModel([("account_status", ASCENDING), ("role", ASCENDING)], name="status_role_idx"),
            IndexModel([("created_at", DESCENDING), ("account_status", ASCENDING)], name="created_status_idx"),
            IndexModel([("is_active", ASCENDING), ("updated_at", DESCENDING)], name="is_active_updated_idx"),
            
            # Text search for user management
            IndexModel([("first_name", TEXT), ("last_name", TEXT), ("email", TEXT)], 
                      name="user_text_search_idx"),
            
            # Referral system
            IndexModel([("referral_code", ASCENDING)], unique=True, sparse=True, name="referral_code_unique"),
            IndexModel([("referred_by", ASCENDING)], name="referred_by_idx"),
            
            # Privacy and compliance
            IndexModel([("last_login", DESCENDING)], name="last_login_desc_idx"),
            IndexModel([("data_retention_date", ASCENDING)], sparse=True, name="data_retention_idx"),
        ]
        
        await self.db.users.create_indexes(user_indexes)
        self.logger.info(f"Created {len(user_indexes)} user indexes")
        
        # User activities collection
        activity_indexes = [
            IndexModel([("user_id", ASCENDING), ("activity_type", ASCENDING)], name="user_activity_idx"),
            IndexModel([("timestamp", DESCENDING)], name="activity_timestamp_idx"),
            IndexModel([("ip_address", ASCENDING), ("timestamp", DESCENDING)], name="ip_security_idx"),
            # TTL index for activity cleanup (90 days)
            IndexModel([("timestamp", ASCENDING)], expireAfterSeconds=7776000, name="activity_ttl"),
        ]
        
        await self.db.user_activities.create_indexes(activity_indexes)
        self.logger.info(f"Created {len(activity_indexes)} user activity indexes")
        
        # Login history collection
        login_indexes = [
            IndexModel([("user_id", ASCENDING), ("login_timestamp", DESCENDING)], name="user_login_history_idx"),
            IndexModel([("ip_address", ASCENDING), ("login_timestamp", DESCENDING)], name="ip_login_idx"),
            IndexModel([("success", ASCENDING), ("login_timestamp", DESCENDING)], name="login_success_idx"),
            IndexModel([("is_suspicious", ASCENDING), ("login_timestamp", DESCENDING)], name="suspicious_login_idx"),
            # TTL index for login history cleanup (2 years)
            IndexModel([("login_timestamp", ASCENDING)], expireAfterSeconds=63072000, name="login_history_ttl"),
        ]
        
        await self.db.login_history.create_indexes(login_indexes)
        self.logger.info(f"Created {len(login_indexes)} login history indexes")
    
    async def _create_product_indexes(self) -> None:
        """
        Create indexes for products, variants, and related collections
        
        Product collection indexes optimized for catalog browsing, search, and management
        """
        # Main products collection indexes
        product_indexes = [
            # Unique constraints
            IndexModel([("product_id", ASCENDING)], unique=True, sparse=True, name="product_id_unique"),
            IndexModel([("sku", ASCENDING)], unique=True, sparse=True, name="sku_unique"),
            IndexModel([("slug", ASCENDING)], unique=True, sparse=True, name="slug_unique"),
            
            # Basic filtering and sorting
            IndexModel([("status", ASCENDING)], name="status_idx"),
            IndexModel([("is_active", ASCENDING), ("status", ASCENDING)], name="active_status_idx"),
            IndexModel([("created_at", DESCENDING)], name="created_at_desc_idx"),
            IndexModel([("updated_at", DESCENDING)], name="updated_at_desc_idx"),
            
            # Category and taxonomy
            IndexModel([("category_ids", ASCENDING), ("status", ASCENDING)], name="category_status_idx"),
            IndexModel([("sub_category_ids", ASCENDING), ("status", ASCENDING)], name="subcategory_status_idx"),
            IndexModel([("brand_id", ASCENDING), ("status", ASCENDING)], name="brand_status_idx"),
            
            # Pricing and inventory
            IndexModel([("pricing.base_price", ASCENDING)], name="base_price_idx"),
            IndexModel([("pricing.sale_price", ASCENDING)], name="sale_price_idx"),
            IndexModel([("pricing.base_price", ASCENDING), ("status", ASCENDING)], name="price_status_idx"),
            IndexModel([("inventory.stock_quantity", ASCENDING)], name="stock_quantity_idx"),
            
            # Product performance and analytics
            IndexModel([("analytics.popularity_score", DESCENDING), ("status", ASCENDING)], 
                      name="popularity_status_idx"),
            IndexModel([("analytics.view_count", DESCENDING)], name="view_count_desc_idx"),
            IndexModel([("analytics.purchase_count", DESCENDING)], name="purchase_count_desc_idx"),
            
            # Text search with weighted fields
            IndexModel([("name", TEXT), ("description", TEXT), ("tags", TEXT)], 
                      name="product_text_search_idx",
                      weights={"name": 10, "description": 5, "tags": 1}),
            
            # Vendor and marketplace
            IndexModel([("vendor_id", ASCENDING), ("status", ASCENDING)], 
                      sparse=True, name="vendor_status_idx"),
            
            # Product type and visibility
            IndexModel([("product_type", ASCENDING), ("status", ASCENDING)], name="type_status_idx"),
            IndexModel([("visibility", ASCENDING), ("status", ASCENDING)], name="visibility_status_idx"),
            
            # Inventory management
            IndexModel([("inventory.track_inventory", ASCENDING), ("inventory.stock_quantity", ASCENDING)], 
                      name="inventory_tracking_idx"),
            
            # Geospatial for location-based inventory
            IndexModel([("warehouse.location", "2dsphere")], sparse=True, name="warehouse_location_idx"),
        ]
        
        await self.db.products.create_indexes(product_indexes)
        self.logger.info(f"Created {len(product_indexes)} product indexes")
        
        # Product variants collection
        variant_indexes = [
            IndexModel([("variant_id", ASCENDING)], unique=True, sparse=True, name="variant_id_unique"),
            IndexModel([("sku", ASCENDING)], unique=True, sparse=True, name="variant_sku_unique"),
            IndexModel([("product_id", ASCENDING), ("status", ASCENDING)], name="product_status_idx"),
            IndexModel([("product_id", ASCENDING), ("position", ASCENDING)], name="product_position_idx"),
            IndexModel([("pricing.base_price", ASCENDING)], name="variant_price_idx"),
            IndexModel([("inventory.stock_quantity", ASCENDING)], name="variant_stock_idx"),
            IndexModel([("is_default", ASCENDING), ("product_id", ASCENDING)], name="default_variant_idx"),
        ]
        
        await self.db.product_variants.create_indexes(variant_indexes)
        self.logger.info(f"Created {len(variant_indexes)} product variant indexes")
        
        # Product images collection
        image_indexes = [
            IndexModel([("product_id", ASCENDING), ("is_primary", ASCENDING)], name="product_primary_image_idx"),
            IndexModel([("product_id", ASCENDING), ("sort_order", ASCENDING)], name="product_image_order_idx"),
            IndexModel([("variant_id", ASCENDING)], sparse=True, name="variant_image_idx"),
        ]
        
        await self.db.product_images.create_indexes(image_indexes)
        self.logger.info(f"Created {len(image_indexes)} product image indexes")
        
        # Product categories collection
        category_indexes = [
            IndexModel([("slug", ASCENDING)], unique=True, name="category_slug_unique"),
            IndexModel([("parent_id", ASCENDING)], sparse=True, name="parent_category_idx"),
            IndexModel([("is_active", ASCENDING), ("sort_order", ASCENDING)], name="active_category_order_idx"),
        ]
        
        await self.db.product_categories.create_indexes(category_indexes)
        self.logger.info(f"Created {len(category_indexes)} product category indexes")
    
    async def _create_cart_indexes(self) -> None:
        """
        Create indexes for shopping cart operations
        
        Cart collection indexes optimized for user cart management and analytics
        """
        cart_indexes = [
            # User cart relationship (one cart per user)
            IndexModel([("user_id", ASCENDING)], unique=True, name="user_id_unique"),
            
            # Guest cart support
            IndexModel([("session_id", ASCENDING)], sparse=True, name="session_id_idx"),
            
            # Cart status and lifecycle management
            IndexModel([("user_id", ASCENDING), ("status", ASCENDING)], name="user_status_idx"),
            IndexModel([("status", ASCENDING), ("last_activity_at", DESCENDING)], name="status_activity_idx"),
            IndexModel([("is_active", ASCENDING), ("updated_at", DESCENDING)], name="is_active_updated_idx"),
            
            # Cart abandonment and recovery
            IndexModel([("last_activity_at", DESCENDING)], name="last_activity_desc_idx"),
            IndexModel([("status", ASCENDING), ("last_activity_at", ASCENDING)], name="abandonment_tracking_idx"),
            
            # Cart expiration and cleanup
            IndexModel([("expires_at", ASCENDING)], name="expires_at_idx"),
            # TTL index for guest cart cleanup
            IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0, name="cart_expiry_ttl"),
            
            # Cart analytics
            IndexModel([("created_at", DESCENDING)], name="created_at_desc_idx"),
            IndexModel([("source", ASCENDING), ("created_at", DESCENDING)], sparse=True, name="source_created_idx"),
            IndexModel([("currency", ASCENDING)], name="currency_idx"),
            
            # Multi-vendor support
            IndexModel([("vendor_id", ASCENDING), ("status", ASCENDING)], sparse=True, name="vendor_status_idx"),
        ]
        
        await self.db.carts.create_indexes(cart_indexes)
        self.logger.info(f"Created {len(cart_indexes)} cart indexes")
    
    async def _create_order_indexes(self) -> None:
        """
        Create indexes for orders and order management
        
        Order collection indexes for order processing, tracking, and analytics
        """
        order_indexes = [
            # Unique order identifiers
            IndexModel([("order_number", ASCENDING)], unique=True, name="order_number_unique"),
            IndexModel([("order_id", ASCENDING)], unique=True, name="order_id_unique"),
            
            # Customer order queries
            IndexModel([("user_id", ASCENDING)], name="user_id_idx"),
            IndexModel([("user_id", ASCENDING), ("status", ASCENDING)], name="user_status_idx"),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_created_idx"),
            
            # Order status and workflow
            IndexModel([("status", ASCENDING)], name="status_idx"),
            IndexModel([("payment_status", ASCENDING)], name="payment_status_idx"),
            IndexModel([("fulfillment_status", ASCENDING)], sparse=True, name="fulfillment_status_idx"),
            IndexModel([("status", ASCENDING), ("created_at", DESCENDING)], name="status_created_idx"),
            
            # Order processing and operations
            IndexModel([("created_at", DESCENDING)], name="created_at_desc_idx"),
            IndexModel([("updated_at", DESCENDING)], name="updated_at_desc_idx"),
            IndexModel([("is_active", ASCENDING), ("updated_at", DESCENDING)], name="is_active_updated_idx"),
            
            # Financial reporting
            IndexModel([("total_amount", DESCENDING)], name="total_amount_desc_idx"),
            IndexModel([("currency", ASCENDING), ("created_at", DESCENDING)], name="currency_created_idx"),
            IndexModel([("payment_status", ASCENDING), ("total_amount", DESCENDING)], name="payment_amount_idx"),
            
            # Order fulfillment and shipping
            IndexModel([("shipping_method", ASCENDING)], sparse=True, name="shipping_method_idx"),
            IndexModel([("delivery_date", ASCENDING)], sparse=True, name="delivery_date_idx"),
            IndexModel([("tracking_number", ASCENDING)], sparse=True, name="tracking_number_idx"),
            
            # Multi-vendor marketplace
            IndexModel([("vendor_id", ASCENDING), ("status", ASCENDING)], sparse=True, name="vendor_status_idx"),
            
            # Returns and refunds
            IndexModel([("return_status", ASCENDING), ("created_at", DESCENDING)], 
                      sparse=True, name="return_status_idx"),
            
            # Order type and classification
            IndexModel([("order_type", ASCENDING)], name="order_type_idx"),
            
            # Text search for order management
            IndexModel([("customer_name", TEXT), ("notes", TEXT), ("items.product_name", TEXT)], 
                      name="order_text_search_idx"),
            
            # Geographic and location-based
            IndexModel([("shipping_address.country", ASCENDING)], name="shipping_country_idx"),
            IndexModel([("shipping_address.postal_code", ASCENDING)], name="shipping_postal_idx"),
        ]
        
        await self.db.orders.create_indexes(order_indexes)
        self.logger.info(f"Created {len(order_indexes)} order indexes")
        
        # Order items collection (if using separate collection)
        order_item_indexes = [
            IndexModel([("order_id", ASCENDING)], name="order_id_idx"),
            IndexModel([("product_id", ASCENDING)], name="product_id_idx"),
            IndexModel([("order_id", ASCENDING), ("product_id", ASCENDING)], name="order_product_idx"),
        ]
        
        await self.db.order_items.create_indexes(order_item_indexes)
        self.logger.info(f"Created {len(order_item_indexes)} order item indexes")
    
    async def _create_payment_indexes(self) -> None:
        """
        Create indexes for payment processing and financial operations
        
        Payment collection indexes for financial transactions and compliance
        """
        payment_indexes = [
            # Unique payment identifiers
            IndexModel([("payment_id", ASCENDING)], unique=True, name="payment_id_unique"),
            IndexModel([("transaction_id", ASCENDING)], unique=True, sparse=True, name="transaction_id_unique"),
            
            # Order and user relationships
            IndexModel([("order_id", ASCENDING)], name="order_id_idx"),
            IndexModel([("user_id", ASCENDING)], name="user_id_idx"),
            IndexModel([("user_id", ASCENDING), ("status", ASCENDING)], name="user_status_idx"),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_created_idx"),
            
            # Payment status and processing
            IndexModel([("status", ASCENDING)], name="status_idx"),
            IndexModel([("payment_method", ASCENDING)], name="payment_method_idx"),
            IndexModel([("payment_gateway", ASCENDING)], name="payment_gateway_idx"),
            IndexModel([("payment_gateway", ASCENDING), ("status", ASCENDING)], name="gateway_status_idx"),
            
            # Financial reporting and analytics
            IndexModel([("created_at", DESCENDING)], name="created_at_desc_idx"),
            IndexModel([("processed_at", DESCENDING)], sparse=True, name="processed_at_idx"),
            IndexModel([("amount", DESCENDING), ("currency", ASCENDING)], name="amount_currency_idx"),
            IndexModel([("currency", ASCENDING), ("created_at", DESCENDING)], name="currency_created_idx"),
            
            # Payment processing workflow
            IndexModel([("status", ASCENDING), ("created_at", DESCENDING)], name="status_created_idx"),
            IndexModel([("retry_count", ASCENDING), ("last_retry_at", ASCENDING)], name="retry_tracking_idx"),
            
            # Risk and fraud detection
            IndexModel([("risk_assessment.score", DESCENDING)], name="risk_score_idx"),
            IndexModel([("risk_assessment.level", ASCENDING)], name="risk_level_idx"),
            
            # Refunds and disputes
            IndexModel([("refund_status", ASCENDING)], sparse=True, name="refund_status_idx"),
            IndexModel([("dispute_status", ASCENDING)], sparse=True, name="dispute_status_idx"),
            
            # Subscription and recurring payments
            IndexModel([("subscription_id", ASCENDING)], sparse=True, name="subscription_id_idx"),
            IndexModel([("payment_type", ASCENDING)], name="payment_type_idx"),
            
            # Compliance and audit
            IndexModel([("is_active", ASCENDING), ("updated_at", DESCENDING)], name="is_active_updated_idx"),
        ]
        
        await self.db.payments.create_indexes(payment_indexes)
        self.logger.info(f"Created {len(payment_indexes)} payment indexes")
        
        # Payment methods collection
        payment_method_indexes = [
            IndexModel([("user_id", ASCENDING), ("is_default", ASCENDING)], name="user_default_method_idx"),
            IndexModel([("payment_method_id", ASCENDING)], unique=True, name="payment_method_id_unique"),
            IndexModel([("user_id", ASCENDING), ("payment_method_type", ASCENDING)], name="user_method_type_idx"),
            IndexModel([("is_active", ASCENDING)], name="active_methods_idx"),
        ]
        
        await self.db.payment_methods.create_indexes(payment_method_indexes)
        self.logger.info(f"Created {len(payment_method_indexes)} payment method indexes")
        
        # Refunds collection
        refund_indexes = [
            IndexModel([("refund_id", ASCENDING)], unique=True, name="refund_id_unique"),
            IndexModel([("payment_id", ASCENDING)], name="payment_id_idx"),
            IndexModel([("order_id", ASCENDING)], name="order_id_idx"),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_created_idx"),
            IndexModel([("status", ASCENDING), ("created_at", DESCENDING)], name="status_created_idx"),
        ]
        
        await self.db.refunds.create_indexes(refund_indexes)
        self.logger.info(f"Created {len(refund_indexes)} refund indexes")
    
    async def _create_analytics_indexes(self) -> None:
        """
        Create indexes for analytics and reporting collections
        """
        # Analytics events collection
        analytics_indexes = [
            IndexModel([("event_type", ASCENDING), ("timestamp", DESCENDING)], name="event_type_timestamp_idx"),
            IndexModel([("user_id", ASCENDING), ("timestamp", DESCENDING)], name="user_timestamp_idx"),
            IndexModel([("session_id", ASCENDING)], name="session_id_idx"),
            IndexModel([("product_id", ASCENDING), ("event_type", ASCENDING)], name="product_event_idx"),
            # TTL index for analytics cleanup (1 year)
            IndexModel([("timestamp", ASCENDING)], expireAfterSeconds=31536000, name="analytics_ttl"),
        ]
        
        await self.db.analytics_events.create_indexes(analytics_indexes)
        self.logger.info(f"Created {len(analytics_indexes)} analytics indexes")
        
        # Dashboard analytics collection
        dashboard_indexes = [
            IndexModel([("dashboard_type", ASCENDING), ("date", DESCENDING)], name="dashboard_date_idx"),
            IndexModel([("generated_at", DESCENDING)], name="generated_at_desc_idx"),
        ]
        
        await self.db.dashboard_analytics.create_indexes(dashboard_indexes)
        self.logger.info(f"Created {len(dashboard_indexes)} dashboard analytics indexes")
    
    async def _create_review_indexes(self) -> None:
        """
        Create indexes for product reviews and ratings
        """
        review_indexes = [
            # Product review relationships
            IndexModel([("product_id", ASCENDING), ("rating", DESCENDING)], name="product_rating_idx"),
            IndexModel([("product_id", ASCENDING), ("created_at", DESCENDING)], name="product_created_idx"),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_created_idx"),
            
            # Review moderation
            IndexModel([("status", ASCENDING), ("created_at", DESCENDING)], name="status_created_idx"),
            IndexModel([("is_verified_purchase", ASCENDING)], name="verified_purchase_idx"),
            IndexModel([("moderation_status", ASCENDING)], name="moderation_status_idx"),
            
            # Review quality and helpfulness
            IndexModel([("rating", DESCENDING)], name="rating_desc_idx"),
            IndexModel([("helpful_count", DESCENDING)], name="helpful_count_desc_idx"),
            
            # Text search in reviews
            IndexModel([("title", TEXT), ("content", TEXT)], name="review_text_search_idx"),
            
            # Review analytics
            IndexModel([("sentiment_score", DESCENDING)], name="sentiment_score_idx"),
        ]
        
        await self.db.reviews.create_indexes(review_indexes)
        self.logger.info(f"Created {len(review_indexes)} review indexes")
    
    async def _create_notification_indexes(self) -> None:
        """
        Create indexes for notification system
        """
        notification_indexes = [
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_created_idx"),
            IndexModel([("user_id", ASCENDING), ("is_read", ASCENDING)], name="user_read_status_idx"),
            IndexModel([("notification_type", ASCENDING), ("created_at", DESCENDING)], name="type_created_idx"),
            IndexModel([("is_read", ASCENDING), ("created_at", DESCENDING)], name="read_status_created_idx"),
            # TTL index for notification cleanup (6 months)
            IndexModel([("created_at", ASCENDING)], expireAfterSeconds=15552000, name="notification_ttl"),
        ]
        
        await self.db.notifications.create_indexes(notification_indexes)
        self.logger.info(f"Created {len(notification_indexes)} notification indexes")
    
    async def drop_all_indexes(self) -> None:
        """
        Drop all indexes (for development/testing purposes only)
        
        WARNING: This should NEVER be run in production!
        """
        collections = [
            'users', 'user_activities', 'login_history', 
            'products', 'product_variants', 'product_images', 'product_categories',
            'carts', 'orders', 'order_items',
            'payments', 'payment_methods', 'refunds',
            'analytics_events', 'dashboard_analytics',
            'reviews', 'notifications'
        ]
        
        for collection_name in collections:
            try:
                collection = getattr(self.db, collection_name)
                await collection.drop_indexes()
                self.logger.info(f"Dropped indexes for {collection_name}")
            except Exception as e:
                self.logger.warning(f"Could not drop indexes for {collection_name}: {str(e)}")
    
    async def get_index_statistics(self) -> Dict[str, Any]:
        """
        Get index usage statistics for performance monitoring
        """
        stats = {}
        
        collections = [
            'users', 'products', 'carts', 'orders', 'payments',
            'reviews', 'analytics_events'
        ]
        
        for collection_name in collections:
            try:
                collection = getattr(self.db, collection_name)
                index_stats = await collection.index_stats().to_list(None)
                stats[collection_name] = index_stats
            except Exception as e:
                self.logger.error(f"Error getting stats for {collection_name}: {str(e)}")
                stats[collection_name] = {"error": str(e)}
        
        return stats


# Index Creation Helper Functions
def get_compound_index_model(fields: List[tuple], **kwargs) -> IndexModel:
    """
    Helper function to create compound indexes with proper field ordering
    
    Args:
        fields: List of (field_name, direction) tuples
        **kwargs: Additional index options
    
    Returns:
        IndexModel: Configured compound index
    """
    return IndexModel(fields, **kwargs)


def get_text_search_index_model(fields: Dict[str, str], weights: Dict[str, int] = None, **kwargs) -> IndexModel:
    """
    Helper function to create text search indexes with weights
    
    Args:
        fields: Dictionary of field_name: "text" mappings
        weights: Optional weights for fields
        **kwargs: Additional index options
    
    Returns:
        IndexModel: Configured text search index
    """
    index_fields = [(field, TEXT) for field in fields.keys()]
    if weights:
        kwargs['weights'] = weights
    
    return IndexModel(index_fields, **kwargs)


def get_ttl_index_model(field: str, expire_after_seconds: int, **kwargs) -> IndexModel:
    """
    Helper function to create TTL (Time To Live) indexes
    
    Args:
        field: Field name (should be a date field)
        expire_after_seconds: Seconds after which documents should expire
        **kwargs: Additional index options
    
    Returns:
        IndexModel: Configured TTL index
    """
    return IndexModel([(field, ASCENDING)], expireAfterSeconds=expire_after_seconds, **kwargs)


# Index Performance Guidelines
INDEX_PERFORMANCE_GUIDELINES = {
    "compound_index_order": {
        "rule": "Equality filters first, then sort fields, then range filters",
        "example": {
            "good": [("user_id", 1), ("created_at", -1), ("amount", 1)],
            "bad": [("amount", 1), ("user_id", 1), ("created_at", -1)]
        }
    },
    
    "index_selectivity": {
        "rule": "High selectivity fields should come first in compound indexes",
        "high_selectivity": ["user_id", "order_id", "payment_id", "email"],
        "low_selectivity": ["status", "payment_method", "country"]
    },
    
    "sparse_indexes": {
        "rule": "Use sparse indexes for fields that are null/missing in many documents",
        "examples": ["phone", "middle_name", "vendor_id", "subscription_id"]
    },
    
    "partial_indexes": {
        "rule": "Use partial indexes to index only documents matching a condition",
        "example": {
            "index": {"status": 1},
            "condition": {"is_active": True}
        }
    },
    
    "text_search_weights": {
        "rule": "Weight important fields higher in text searches",
        "example": {
            "product_name": 10,
            "description": 5,
            "tags": 1
        }
    }
}