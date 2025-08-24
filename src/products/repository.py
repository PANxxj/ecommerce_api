"""
Production-grade Product Repository Module

This module provides comprehensive data access layer for product management
with advanced MongoDB operations, caching, and performance optimizations.

Author: System
Created: 2025
"""

from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from decimal import Decimal
import logging
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo.errors import DuplicateKeyError
from pymongo import IndexModel, ASCENDING, DESCENDING, TEXT

from src.db.main import db
from src.exceptions.custom_exceptions import (
    DatabaseError, NotFoundError, DuplicateError, ValidationError
)
from src.helper import model_fuctions
from src.helper.pagination import PaginationParams, paginate_collection, build_date_range_filter
from .models import (
    Product, ProductVariant, ProductImage, ProductReview, ProductCategory,
    ProductStatus, VariantStatus, ImageType
)

logger = logging.getLogger(__name__)


class ProductRepository:
    """
    Production-grade Product Repository
    
    This repository handles all product-related database operations with comprehensive
    MongoDB queries, indexing strategies, and performance optimizations.
    """
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
        self._variant_collection: Optional[AsyncIOMotorCollection] = None
        self._image_collection: Optional[AsyncIOMotorCollection] = None
        self._review_collection: Optional[AsyncIOMotorCollection] = None
        self._category_collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        """Get the main products collection with lazy initialization"""
        if self._collection is None:
            self._collection = db.database.products
        return self._collection

    @property
    def variant_collection(self) -> AsyncIOMotorCollection:
        """Get the product variants collection with lazy initialization"""
        if self._variant_collection is None:
            self._variant_collection = db.database.product_variants
        return self._variant_collection

    @property
    def image_collection(self) -> AsyncIOMotorCollection:
        """Get the product images collection with lazy initialization"""
        if self._image_collection is None:
            self._image_collection = db.database.product_images
        return self._image_collection

    @property
    def review_collection(self) -> AsyncIOMotorCollection:
        """Get the product reviews collection with lazy initialization"""
        if self._review_collection is None:
            self._review_collection = db.database.product_reviews
        return self._review_collection

    @property
    def category_collection(self) -> AsyncIOMotorCollection:
        """Get the product categories collection with lazy initialization"""
        if self._category_collection is None:
            self._category_collection = db.database.product_categories
        return self._category_collection

    def _to_object_id(self, id_str: str) -> model_fuctions.PyObjectId:
        """Convert string ID to PyObjectId with validation"""
        if model_fuctions.PyObjectId.is_valid(id_str):
            return model_fuctions.PyObjectId(id_str)
        raise ValueError(f"Invalid ObjectId format: {id_str}")

    async def create_indexes(self) -> None:
        """
        Create comprehensive database indexes for optimal performance
        """
        try:
            # Main products collection indexes
            product_indexes = [
                # Unique constraint on product_id for custom identification
                IndexModel([("product_id", ASCENDING)], unique=True, sparse=True, name="product_id_unique"),
                
                # Unique constraint on slug for SEO URLs
                IndexModel([("slug", ASCENDING)], unique=True, sparse=True, name="slug_unique"),
                
                # Status-based queries
                IndexModel([("status", ASCENDING)], name="status_index"),
                
                # Category-based queries
                IndexModel([("category_ids", ASCENDING)], name="category_index"),
                
                # Vendor-based queries
                IndexModel([("vendor_id", ASCENDING)], sparse=True, name="vendor_index"),
                
                # Brand-based queries
                IndexModel([("brand", ASCENDING)], sparse=True, name="brand_index"),
                
                # Featured products
                IndexModel([("is_featured", ASCENDING)], name="featured_index"),
                
                # Price range queries
                IndexModel([("base_price", ASCENDING)], sparse=True, name="price_index"),
                
                # Text search on product details
                IndexModel([("name", TEXT), ("description", TEXT), ("tags", TEXT)], name="product_text_search"),
                
                # Rating and sales
                IndexModel([("average_rating", DESCENDING)], sparse=True, name="rating_desc_index"),
                IndexModel([("total_sales", DESCENDING)], name="sales_desc_index"),
                
                # Date-based queries
                IndexModel([("created_at", DESCENDING)], name="created_desc_index"),
                IndexModel([("publish_date", ASCENDING)], sparse=True, name="publish_date_index"),
                
                # Active status filtering
                IndexModel([("is_active", ASCENDING)], name="is_active_index"),
                
                # Compound indexes for complex queries
                IndexModel([("status", ASCENDING), ("is_featured", ASCENDING)], name="status_featured_compound"),
                IndexModel([("category_ids", ASCENDING), ("status", ASCENDING)], name="category_status_compound"),
                IndexModel([("vendor_id", ASCENDING), ("status", ASCENDING)], name="vendor_status_compound"),
            ]
            
            await self.collection.create_indexes(product_indexes)
            logger.info(f"Created {len(product_indexes)} indexes for products collection")

            # Product variants collection indexes
            variant_indexes = [
                # Product-variant relationship
                IndexModel([("product_id", ASCENDING)], name="variant_product_index"),
                
                # SKU uniqueness
                IndexModel([("sku", ASCENDING)], unique=True, sparse=True, name="sku_unique"),
                
                # Barcode uniqueness
                IndexModel([("barcode", ASCENDING)], unique=True, sparse=True, name="barcode_unique"),
                
                # Status and availability
                IndexModel([("status", ASCENDING)], name="variant_status_index"),
                IndexModel([("stock_quantity", ASCENDING)], name="stock_index"),
                
                # Price queries
                IndexModel([("price", ASCENDING)], name="variant_price_index"),
                
                # Default variant lookup
                IndexModel([("product_id", ASCENDING), ("is_default", ASCENDING)], name="default_variant_index"),
                
                # Active status filtering
                IndexModel([("is_active", ASCENDING)], name="variant_is_active_index"),
            ]
            
            await self.variant_collection.create_indexes(variant_indexes)
            logger.info(f"Created {len(variant_indexes)} indexes for product variants collection")

            # Product images collection indexes
            image_indexes = [
                # Product-image relationship
                IndexModel([("product_id", ASCENDING)], name="image_product_index"),
                
                # Variant-specific images
                IndexModel([("variant_id", ASCENDING)], sparse=True, name="image_variant_index"),
                
                # Primary image lookup
                IndexModel([("product_id", ASCENDING), ("is_primary", ASCENDING)], name="primary_image_index"),
                
                # Image type filtering
                IndexModel([("image_type", ASCENDING)], name="image_type_index"),
                
                # Display order
                IndexModel([("product_id", ASCENDING), ("display_order", ASCENDING)], name="image_order_index"),
                
                # Active status filtering
                IndexModel([("is_active", ASCENDING)], name="image_is_active_index"),
            ]
            
            await self.image_collection.create_indexes(image_indexes)
            logger.info(f"Created {len(image_indexes)} indexes for product images collection")

        except Exception as e:
            logger.error(f"Error creating product indexes: {str(e)}")
            raise DatabaseError(f"Failed to create product database indexes: {str(e)}")

    # Product CRUD operations
    async def create_product(self, product_data: Dict[str, Any]) -> Product:
        """
        Create a new product with comprehensive validation
        
        MongoDB Query Explanation:
        - Uses insert_one() to create a new product document
        - Leverages unique indexes on product_id and slug to prevent duplicates
        - Automatically generates product_id if not provided
        """
        try:
            # Generate custom product ID if not provided
            if "product_id" not in product_data or not product_data["product_id"]:
                from src.helper.id_generator import generate_user_id  # Reuse for product IDs
                product_data["product_id"] = await generate_user_id()
            
            # Generate slug if not provided
            if not product_data.get("slug") and product_data.get("name"):
                import re
                slug = re.sub(r'[^a-zA-Z0-9]+', '-', product_data["name"].lower()).strip('-')
                product_data["slug"] = slug
            
            # Set default metadata
            product_data.update({
                "status": product_data.get("status", ProductStatus.DRAFT.value),
                "is_featured": product_data.get("is_featured", False),
                "is_digital": product_data.get("is_digital", False),
                "requires_shipping": product_data.get("requires_shipping", True),
                "track_inventory": product_data.get("track_inventory", True),
                "allow_backorder": product_data.get("allow_backorder", False),
                "average_rating": 0.0,
                "review_count": 0,
                "total_sales": 0,
            })
            
            # MongoDB Insert Operation
            result = await self.collection.insert_one(product_data)
            product_data["_id"] = result.inserted_id
            
            logger.info(f"Created new product with ID: {result.inserted_id}, product_id: {product_data.get('product_id')}")
            
            return Product(**product_data)
            
        except DuplicateKeyError as e:
            error_msg = str(e)
            if "product_id" in error_msg:
                field = "product_id"
            elif "slug" in error_msg:
                field = "slug"
            else:
                field = "product"
                
            logger.warning(f"Duplicate product creation attempt - {field}: {product_data.get(field)}")
            raise DuplicateError(f"Product with this {field} already exists")
            
        except Exception as e:
            logger.error(f"Error creating product: {str(e)}")
            raise DatabaseError(f"Failed to create product: {str(e)}")

    async def get_product_by_id(self, product_id: str) -> Optional[Product]:
        """
        Retrieve product by ObjectId
        
        MongoDB Query Explanation:
        - Uses find_one() with ObjectId lookup for primary key search
        - Includes is_active filter to exclude soft-deleted products
        """
        try:
            if not model_fuctions.PyObjectId.is_valid(product_id):
                return None
            
            query = {
                "_id": self._to_object_id(product_id),
                "is_active": True
            }
            
            result = await self.collection.find_one(query)
            
            if result:
                logger.debug(f"Retrieved product by ID: {product_id}")
                return Product(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving product by ID {product_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product: {str(e)}")

    async def get_product_by_slug(self, slug: str) -> Optional[Product]:
        """
        Retrieve product by slug for SEO URLs
        """
        try:
            query = {
                "slug": slug,
                "is_active": True,
                "status": {"$ne": ProductStatus.DRAFT.value}
            }
            
            result = await self.collection.find_one(query)
            
            if result:
                logger.debug(f"Retrieved product by slug: {slug}")
                return Product(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error retrieving product by slug {slug}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product by slug: {str(e)}")

    async def update_product(self, product_id: str, update_data: Dict[str, Any]) -> Optional[Product]:
        """
        Update product information
        """
        try:
            if not model_fuctions.PyObjectId.is_valid(product_id):
                return None
                
            # Add updated timestamp
            update_data["updated_at"] = datetime.utcnow()
            
            query = {
                "_id": self._to_object_id(product_id),
                "is_active": True
            }
            
            update_operation = {"$set": update_data}
            
            result = await self.collection.find_one_and_update(
                query,
                update_operation,
                return_document=True
            )
            
            if result:
                logger.info(f"Updated product: {product_id}")
                return Product(**result)
                
            return None
            
        except Exception as e:
            logger.error(f"Error updating product {product_id}: {str(e)}")
            raise DatabaseError(f"Failed to update product: {str(e)}")

    async def search_products(
        self, 
        pagination: PaginationParams,
        search_query: Optional[str] = None,
        category_ids: Optional[List[str]] = None,
        vendor_id: Optional[str] = None,
        brand: Optional[str] = None,
        status: Optional[ProductStatus] = None,
        is_featured: Optional[bool] = None,
        min_price: Optional[Decimal] = None,
        max_price: Optional[Decimal] = None,
        in_stock_only: Optional[bool] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> Tuple[List[Product], int]:
        """
        Advanced product search with multiple filters
        """
        try:
            # Build the base filter
            base_filter = {"is_active": True}
            
            # Add status filter
            if status:
                base_filter["status"] = status.value
            else:
                # Exclude draft products by default
                base_filter["status"] = {"$ne": ProductStatus.DRAFT.value}
            
            # Add category filter
            if category_ids:
                category_object_ids = [self._to_object_id(cat_id) for cat_id in category_ids]
                base_filter["category_ids"] = {"$in": category_object_ids}
            
            # Add vendor filter
            if vendor_id:
                base_filter["vendor_id"] = self._to_object_id(vendor_id)
            
            # Add brand filter
            if brand:
                base_filter["brand"] = {"$regex": f"^{brand}$", "$options": "i"}
            
            # Add featured filter
            if is_featured is not None:
                base_filter["is_featured"] = is_featured
            
            # Add price range filter
            if min_price is not None or max_price is not None:
                price_filter = {}
                if min_price is not None:
                    price_filter["$gte"] = float(min_price)
                if max_price is not None:
                    price_filter["$lte"] = float(max_price)
                base_filter["base_price"] = price_filter
            
            # Add date range filter
            date_filter = build_date_range_filter(date_from, date_to)
            if date_filter:
                base_filter.update(date_filter)
            
            # Build search pipeline
            pipeline = []
            
            # Add text search if query provided
            if search_query:
                pipeline.extend([
                    {
                        "$match": {
                            **base_filter,
                            "$text": {"$search": search_query}
                        }
                    },
                    {"$addFields": {"search_score": {"$meta": "textScore"}}},
                    {"$sort": {"search_score": {"$meta": "textScore"}, "created_at": -1}}
                ])
            else:
                # No text search - just filter and sort by date
                pipeline.extend([
                    {"$match": base_filter},
                    {"$sort": {"created_at": -1}}
                ])
            
            # Handle in_stock_only filter with variant lookup
            if in_stock_only:
                pipeline.insert(-1, {
                    "$lookup": {
                        "from": "product_variants",
                        "localField": "_id",
                        "foreignField": "product_id",
                        "as": "variants"
                    }
                })
                pipeline.insert(-1, {
                    "$match": {
                        "$or": [
                            {"track_inventory": False},
                            {"variants.stock_quantity": {"$gt": 0}}
                        ]
                    }
                })
            
            # Use the pagination helper
            products_data, total_count = await paginate_collection(
                self.collection,
                base_filter,
                pagination,
                [("created_at", -1)],
                pipeline if search_query or in_stock_only else None
            )
            
            # Convert to Product objects
            products = [Product(**product_data) for product_data in products_data]
            
            logger.info(f"Product search completed - found {total_count} products, returned {len(products)}")
            
            return products, total_count
            
        except Exception as e:
            logger.error(f"Error searching products: {str(e)}")
            raise DatabaseError(f"Failed to search products: {str(e)}")

    # Product Variant operations
    async def create_product_variant(self, variant_data: Dict[str, Any]) -> ProductVariant:
        """Create a new product variant"""
        try:
            # Generate custom variant ID if not provided
            if "variant_id" not in variant_data or not variant_data["variant_id"]:
                from src.helper.id_generator import generate_user_id
                variant_data["variant_id"] = await generate_user_id()
            
            # Set default values
            variant_data.update({
                "status": variant_data.get("status", VariantStatus.ACTIVE.value),
                "stock_quantity": variant_data.get("stock_quantity", 0),
                "reserved_quantity": variant_data.get("reserved_quantity", 0),
                "is_default": variant_data.get("is_default", False),
            })
            
            result = await self.variant_collection.insert_one(variant_data)
            variant_data["_id"] = result.inserted_id
            
            logger.info(f"Created new product variant with ID: {result.inserted_id}")
            
            return ProductVariant(**variant_data)
            
        except DuplicateKeyError as e:
            error_msg = str(e)
            if "sku" in error_msg:
                field = "SKU"
            elif "barcode" in error_msg:
                field = "barcode"
            else:
                field = "variant"
            
            logger.warning(f"Duplicate variant creation attempt - {field}: {variant_data.get('sku', variant_data.get('barcode'))}")
            raise DuplicateError(f"Product variant with this {field} already exists")
            
        except Exception as e:
            logger.error(f"Error creating product variant: {str(e)}")
            raise DatabaseError(f"Failed to create product variant: {str(e)}")

    async def get_product_variants(self, product_id: str, include_inactive: bool = False) -> List[ProductVariant]:
        """Get all variants for a product"""
        try:
            if not model_fuctions.PyObjectId.is_valid(product_id):
                return []
            
            query = {
                "product_id": self._to_object_id(product_id),
                "is_active": True if not include_inactive else {"$in": [True, False]}
            }
            
            cursor = self.variant_collection.find(query).sort("is_default", -1).sort("created_at", 1)
            variants_data = await cursor.to_list(None)
            
            variants = [ProductVariant(**variant_data) for variant_data in variants_data]
            
            logger.info(f"Retrieved {len(variants)} variants for product: {product_id}")
            return variants
            
        except Exception as e:
            logger.error(f"Error retrieving variants for product {product_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product variants: {str(e)}")

    async def get_product_analytics(self, date_from: Optional[datetime] = None, date_to: Optional[datetime] = None) -> Dict[str, Any]:
        """Get comprehensive product analytics"""
        try:
            # Build date filter
            match_stage = {"is_active": True}
            if date_from or date_to:
                date_filter = {}
                if date_from:
                    date_filter["$gte"] = date_from
                if date_to:
                    date_filter["$lte"] = date_to
                match_stage["created_at"] = date_filter
            
            # MongoDB Aggregation Pipeline for analytics
            pipeline = [
                {"$match": match_stage},
                {
                    "$facet": {
                        # Product status distribution
                        "status_distribution": [
                            {
                                "$group": {
                                    "_id": "$status",
                                    "count": {"$sum": 1},
                                    "avg_price": {"$avg": "$base_price"}
                                }
                            }
                        ],
                        
                        # Category distribution
                        "category_distribution": [
                            {"$unwind": "$category_ids"},
                            {
                                "$group": {
                                    "_id": "$category_ids",
                                    "product_count": {"$sum": 1}
                                }
                            },
                            {"$sort": {"product_count": -1}},
                            {"$limit": 10}
                        ],
                        
                        # Brand distribution
                        "brand_distribution": [
                            {"$match": {"brand": {"$exists": True, "$ne": None}}},
                            {
                                "$group": {
                                    "_id": "$brand",
                                    "product_count": {"$sum": 1},
                                    "avg_price": {"$avg": "$base_price"}
                                }
                            },
                            {"$sort": {"product_count": -1}},
                            {"$limit": 10}
                        ],
                        
                        # Vendor distribution
                        "vendor_distribution": [
                            {"$match": {"vendor_id": {"$exists": True, "$ne": None}}},
                            {
                                "$group": {
                                    "_id": "$vendor_id",
                                    "product_count": {"$sum": 1}
                                }
                            },
                            {"$sort": {"product_count": -1}},
                            {"$limit": 10}
                        ],
                        
                        # Pricing metrics
                        "pricing_metrics": [
                            {"$match": {"base_price": {"$exists": True, "$ne": None}}},
                            {
                                "$group": {
                                    "_id": None,
                                    "avg_price": {"$avg": "$base_price"},
                                    "min_price": {"$min": "$base_price"},
                                    "max_price": {"$max": "$base_price"},
                                    "total_products_with_price": {"$sum": 1}
                                }
                            }
                        ],
                        
                        # Top selling products
                        "top_selling": [
                            {"$match": {"total_sales": {"$gt": 0}}},
                            {"$sort": {"total_sales": -1}},
                            {"$limit": 10},
                            {
                                "$project": {
                                    "name": 1,
                                    "total_sales": 1,
                                    "average_rating": 1,
                                    "base_price": 1
                                }
                            }
                        ],
                        
                        # Overall metrics
                        "overall_metrics": [
                            {
                                "$group": {
                                    "_id": None,
                                    "total_products": {"$sum": 1},
                                    "active_products": {"$sum": {"$cond": [{"$eq": ["$status", "active"]}, 1, 0]}},
                                    "featured_products": {"$sum": {"$cond": ["$is_featured", 1, 0]}},
                                    "out_of_stock_products": {"$sum": {"$cond": [{"$eq": ["$status", "out_of_stock"]}, 1, 0]}},
                                    "avg_rating": {"$avg": "$average_rating"},
                                    "total_sales": {"$sum": "$total_sales"}
                                }
                            }
                        ]
                    }
                }
            ]
            
            result = await self.collection.aggregate(pipeline).to_list(1)
            
            if result:
                analytics_data = result[0]
                logger.info("Generated comprehensive product analytics")
                return analytics_data
            
            return {}
            
        except Exception as e:
            logger.error(f"Error generating product analytics: {str(e)}")
            raise DatabaseError(f"Failed to generate product analytics: {str(e)}")


class ProductImageRepository:
    """Repository for product image management"""
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.product_images
        return self._collection

    async def create_product_image(self, image_data: Dict[str, Any]) -> ProductImage:
        """Create a new product image"""
        try:
            if "image_id" not in image_data:
                from src.helper.id_generator import generate_user_id
                image_data["image_id"] = await generate_user_id()
            
            result = await self.collection.insert_one(image_data)
            image_data["_id"] = result.inserted_id
            
            logger.info(f"Created new product image with ID: {result.inserted_id}")
            return ProductImage(**image_data)
            
        except Exception as e:
            logger.error(f"Error creating product image: {str(e)}")
            raise DatabaseError(f"Failed to create product image: {str(e)}")

    async def get_product_images(self, product_id: str, variant_id: Optional[str] = None) -> List[ProductImage]:
        """Get images for a product or variant"""
        try:
            query = {
                "product_id": model_fuctions.PyObjectId(product_id),
                "is_active": True
            }
            
            if variant_id:
                query["variant_id"] = model_fuctions.PyObjectId(variant_id)
            
            cursor = self.collection.find(query).sort([("is_primary", -1), ("display_order", 1)])
            images_data = await cursor.to_list(None)
            
            images = [ProductImage(**image_data) for image_data in images_data]
            
            logger.info(f"Retrieved {len(images)} images for product: {product_id}")
            return images
            
        except Exception as e:
            logger.error(f"Error retrieving images for product {product_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product images: {str(e)}")


class ProductCategoryRepository:
    """Repository for product category management"""
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.product_categories
        return self._collection

    async def create_category(self, category_data: Dict[str, Any]) -> ProductCategory:
        """Create a new product category"""
        try:
            if "category_id" not in category_data:
                from src.helper.id_generator import generate_user_id
                category_data["category_id"] = await generate_user_id()
            
            result = await self.collection.insert_one(category_data)
            category_data["_id"] = result.inserted_id
            
            logger.info(f"Created new product category with ID: {result.inserted_id}")
            return ProductCategory(**category_data)
            
        except Exception as e:
            logger.error(f"Error creating product category: {str(e)}")
            raise DatabaseError(f"Failed to create product category: {str(e)}")

    async def get_categories(self, parent_id: Optional[str] = None) -> List[ProductCategory]:
        """Get categories, optionally filtered by parent"""
        try:
            query = {"is_active": True}
            
            if parent_id:
                query["parent_category_id"] = model_fuctions.PyObjectId(parent_id)
            
            cursor = self.collection.find(query).sort([("sort_order", 1), ("name", 1)])
            categories_data = await cursor.to_list(None)
            
            categories = [ProductCategory(**cat_data) for cat_data in categories_data]
            
            logger.info(f"Retrieved {len(categories)} categories")
            return categories
            
        except Exception as e:
            logger.error(f"Error retrieving categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve categories: {str(e)}")