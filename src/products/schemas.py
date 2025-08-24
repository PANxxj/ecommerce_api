from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from decimal import Decimal
from src.helper import model_fuctions
from src.products.models_new import (
    ProductStatus, ProductType, InventoryManagement, WeightUnit, DimensionUnit,
    PriceType, ProductVisibility, ProductDimensions, ProductWeight, ProductSEO,
    ProductShipping, ProductInventory, ProductPricing, ProductMedia, ProductAttribute,
    ProductReview, VariantAttribute
)


# Base response schema matching CreationBaseModel structure
class BaseProductResponseSchema(BaseModel):
    """Base response schema with common fields matching CreationBaseModel"""
    id: Optional[str] = Field(None, alias="_id", description="Unique identifier")
    is_active: Optional[bool] = Field(None, description="Active status")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None,
            Decimal: lambda v: float(v) if v else None
        }


# Product Schemas
class ProductCreateSchema(BaseModel):
    """Schema for creating a new product"""
    name: str = Field(..., min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, max_length=5000, description="Product description")
    short_description: Optional[str] = Field(None, max_length=500, description="Short description")
    
    # Product classification
    product_type: Optional[ProductType] = Field(ProductType.PHYSICAL, description="Product type")
    status: Optional[ProductStatus] = Field(ProductStatus.ACTIVE, description="Product status")
    visibility: Optional[ProductVisibility] = Field(ProductVisibility.PUBLIC, description="Product visibility")
    
    # Categories and tags
    category_ids: List[str] = Field(default_factory=list, description="Category IDs")
    sub_category_ids: List[str] = Field(default_factory=list, description="Sub-category IDs")
    tags: Optional[List[str]] = Field(default_factory=list, description="Product tags")
    
    # Pricing - simplified for creation
    base_price: Decimal = Field(..., ge=0, description="Base price")
    sale_price: Optional[Decimal] = Field(None, ge=0, description="Sale price")
    cost_price: Optional[Decimal] = Field(None, ge=0, description="Cost price")
    mrp: Optional[Decimal] = Field(None, ge=0, description="Maximum retail price")
    currency: Optional[str] = Field("USD", max_length=3, description="Currency code")
    
    # Basic inventory
    stock_quantity: Optional[int] = Field(None, ge=0, description="Stock quantity")
    track_inventory: Optional[bool] = Field(True, description="Track inventory")
    allow_backorders: Optional[bool] = Field(False, description="Allow backorders")
    
    # Basic attributes
    sku: Optional[str] = Field(None, max_length=100, description="Stock Keeping Unit")
    barcode: Optional[str] = Field(None, max_length=100, description="Barcode")
    brand_id: Optional[str] = Field(None, description="Brand ID")
    manufacturer: Optional[str] = Field(None, max_length=255, description="Manufacturer")
    
    # Media
    featured_image: Optional[str] = Field(None, description="Featured image URL")
    images: Optional[List[str]] = Field(default_factory=list, description="Additional image URLs")
    
    # Features and specifications
    features: Optional[List[str]] = Field(default_factory=list, description="Key features")
    specifications: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Technical specifications")
    
    # Shipping info
    is_shippable: Optional[bool] = Field(True, description="Whether product can be shipped")
    weight_value: Optional[Decimal] = Field(None, ge=0, description="Weight value")
    weight_unit: Optional[WeightUnit] = Field(WeightUnit.KG, description="Weight unit")
    
    # Dimensions
    length: Optional[Decimal] = Field(None, ge=0, description="Length")
    width: Optional[Decimal] = Field(None, ge=0, description="Width")
    height: Optional[Decimal] = Field(None, ge=0, description="Height")
    dimension_unit: Optional[DimensionUnit] = Field(DimensionUnit.CM, description="Dimension unit")
    
    # SEO
    meta_title: Optional[str] = Field(None, max_length=60, description="SEO meta title")
    meta_description: Optional[str] = Field(None, max_length=160, description="SEO meta description")
    meta_keywords: Optional[List[str]] = Field(default_factory=list, description="SEO keywords")
    
    # Multi-vendor
    vendor_id: Optional[str] = Field(None, description="Vendor ID")
    
    @validator('sale_price')
    def validate_sale_price(cls, v, values):
        if v and 'base_price' in values and v >= values['base_price']:
            raise ValueError('Sale price must be less than base price')
        return v
    
    @validator('currency')
    def validate_currency(cls, v):
        if v and (len(v) != 3 or not v.isalpha()):
            raise ValueError('Currency must be a 3-letter ISO code')
        return v.upper() if v else v


class ProductUpdateSchema(BaseModel):
    """Schema for updating a product"""
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Product name")
    description: Optional[str] = Field(None, max_length=5000, description="Product description")
    short_description: Optional[str] = Field(None, max_length=500, description="Short description")
    
    # Product classification
    product_type: Optional[ProductType] = Field(None, description="Product type")
    status: Optional[ProductStatus] = Field(None, description="Product status")
    visibility: Optional[ProductVisibility] = Field(None, description="Product visibility")
    
    # Categories and tags
    category_ids: Optional[List[str]] = Field(None, description="Category IDs")
    sub_category_ids: Optional[List[str]] = Field(None, description="Sub-category IDs")
    tags: Optional[List[str]] = Field(None, description="Product tags")
    
    # Pricing
    base_price: Optional[Decimal] = Field(None, ge=0, description="Base price")
    sale_price: Optional[Decimal] = Field(None, ge=0, description="Sale price")
    cost_price: Optional[Decimal] = Field(None, ge=0, description="Cost price")
    mrp: Optional[Decimal] = Field(None, ge=0, description="Maximum retail price")
    
    # Inventory
    stock_quantity: Optional[int] = Field(None, ge=0, description="Stock quantity")
    track_inventory: Optional[bool] = Field(None, description="Track inventory")
    allow_backorders: Optional[bool] = Field(None, description="Allow backorders")
    
    # Attributes
    sku: Optional[str] = Field(None, max_length=100, description="Stock Keeping Unit")
    barcode: Optional[str] = Field(None, max_length=100, description="Barcode")
    manufacturer: Optional[str] = Field(None, max_length=255, description="Manufacturer")
    
    # Media
    featured_image: Optional[str] = Field(None, description="Featured image URL")
    
    # Features
    features: Optional[List[str]] = Field(None, description="Key features")
    specifications: Optional[Dict[str, Any]] = Field(None, description="Technical specifications")
    
    # Flags
    featured: Optional[bool] = Field(None, description="Is featured product")
    bestseller: Optional[bool] = Field(None, description="Is bestseller")
    new_arrival: Optional[bool] = Field(None, description="Is new arrival")


class ProductSearchSchema(BaseModel):
    """Schema for product search queries"""
    query: Optional[str] = Field(None, description="Search query")
    category_ids: Optional[List[str]] = Field(None, description="Filter by category IDs")
    sub_category_ids: Optional[List[str]] = Field(None, description="Filter by sub-category IDs")
    brand_ids: Optional[List[str]] = Field(None, description="Filter by brand IDs")
    vendor_ids: Optional[List[str]] = Field(None, description="Filter by vendor IDs")
    tags: Optional[List[str]] = Field(None, description="Filter by tags")
    
    # Price range
    min_price: Optional[Decimal] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[Decimal] = Field(None, ge=0, description="Maximum price")
    
    # Filters
    in_stock_only: Optional[bool] = Field(None, description="Show only in-stock products")
    on_sale_only: Optional[bool] = Field(None, description="Show only products on sale")
    featured_only: Optional[bool] = Field(None, description="Show only featured products")
    status: Optional[ProductStatus] = Field(None, description="Filter by status")
    
    # Sorting
    sort_by: Optional[str] = Field("created_at", description="Sort field")
    sort_order: Optional[str] = Field("desc", description="Sort order (asc/desc)")
    
    # Pagination
    page: Optional[int] = Field(1, ge=1, description="Page number")
    limit: Optional[int] = Field(20, ge=1, le=100, description="Items per page")


class ProductResponseSchema(BaseProductResponseSchema):
    """Comprehensive product response schema"""
    product_id: Optional[str] = Field(None, description="Custom product ID")
    name: str = Field(..., description="Product name")
    slug: Optional[str] = Field(None, description="URL slug")
    description: Optional[str] = Field(None, description="Product description")
    short_description: Optional[str] = Field(None, description="Short description")
    
    # Product classification
    product_type: ProductType = Field(..., description="Product type")
    status: ProductStatus = Field(..., description="Product status")
    visibility: ProductVisibility = Field(..., description="Product visibility")
    
    # Categories and tags
    category_ids: List[str] = Field(..., description="Category IDs")
    sub_category_ids: List[str] = Field(..., description="Sub-category IDs")
    tags: List[str] = Field(..., description="Product tags")
    
    # Pricing
    pricing: ProductPricing = Field(..., description="Product pricing information")
    
    # Inventory
    inventory: ProductInventory = Field(..., description="Inventory information")
    
    # Attributes
    sku: Optional[str] = Field(None, description="SKU")
    barcode: Optional[str] = Field(None, description="Barcode")
    brand_id: Optional[str] = Field(None, description="Brand ID")
    manufacturer: Optional[str] = Field(None, description="Manufacturer")
    
    # Media
    media: List[ProductMedia] = Field(..., description="Product media")
    featured_image: Optional[str] = Field(None, description="Featured image URL")
    
    # Attributes and variations
    attributes: List[ProductAttribute] = Field(..., description="Product attributes")
    has_variants: bool = Field(..., description="Has variants")
    variant_count: int = Field(..., description="Number of variants")
    
    # Shipping
    shipping: ProductShipping = Field(..., description="Shipping information")
    
    # SEO
    seo: ProductSEO = Field(..., description="SEO information")
    
    # Multi-vendor
    vendor_id: Optional[str] = Field(None, description="Vendor ID")
    
    # Reviews
    reviews: ProductReview = Field(..., description="Review summary")
    
    # Features
    featured: bool = Field(..., description="Is featured")
    bestseller: bool = Field(..., description="Is bestseller")
    new_arrival: bool = Field(..., description="Is new arrival")
    on_sale: bool = Field(..., description="Is on sale")
    
    # Analytics
    view_count: int = Field(..., description="View count")
    purchase_count: int = Field(..., description="Purchase count")
    wishlist_count: int = Field(..., description="Wishlist count")
    
    # Additional info
    specifications: Dict[str, Any] = Field(..., description="Specifications")
    features: List[str] = Field(..., description="Features")
    
    # Computed fields
    selling_price: Optional[Decimal] = Field(None, description="Current selling price")
    discount_percentage: Optional[Decimal] = Field(None, description="Discount percentage")
    in_stock: Optional[bool] = Field(None, description="Is in stock")
    primary_image: Optional[str] = Field(None, description="Primary image URL")


class ProductSummarySchema(BaseModel):
    """Lightweight product summary for lists"""
    id: str = Field(..., description="Product ID")
    product_id: Optional[str] = Field(None, description="Custom product ID")
    name: str = Field(..., description="Product name")
    slug: Optional[str] = Field(None, description="URL slug")
    short_description: Optional[str] = Field(None, description="Short description")
    status: ProductStatus = Field(..., description="Product status")
    
    # Pricing
    base_price: Decimal = Field(..., description="Base price")
    sale_price: Optional[Decimal] = Field(None, description="Sale price")
    selling_price: Decimal = Field(..., description="Current selling price")
    discount_percentage: Optional[Decimal] = Field(None, description="Discount percentage")
    currency: str = Field(..., description="Currency")
    
    # Basic info
    sku: Optional[str] = Field(None, description="SKU")
    featured_image: Optional[str] = Field(None, description="Featured image")
    in_stock: bool = Field(..., description="Is in stock")
    stock_quantity: Optional[int] = Field(None, description="Stock quantity")
    
    # Flags
    featured: bool = Field(..., description="Is featured")
    on_sale: bool = Field(..., description="Is on sale")
    new_arrival: bool = Field(..., description="Is new arrival")
    
    # Reviews
    average_rating: Decimal = Field(..., description="Average rating")
    total_reviews: int = Field(..., description="Total reviews")


# Product Variant Schemas
class ProductVariantCreateSchema(BaseModel):
    """Schema for creating a product variant"""
    product_id: str = Field(..., description="Parent product ID")
    variant_name: str = Field(..., min_length=1, max_length=255, description="Variant name")
    
    # Pricing
    price: Decimal = Field(..., ge=0, description="Variant price")
    sale_price: Optional[Decimal] = Field(None, ge=0, description="Sale price")
    cost_price: Optional[Decimal] = Field(None, ge=0, description="Cost price")
    mrp: Optional[Decimal] = Field(None, ge=0, description="MRP")
    
    # Inventory
    stock_quantity: Optional[int] = Field(0, ge=0, description="Stock quantity")
    allow_backorders: Optional[bool] = Field(False, description="Allow backorders")
    track_inventory: Optional[bool] = Field(True, description="Track inventory")
    
    # Attributes
    sku: Optional[str] = Field(None, max_length=100, description="Variant SKU")
    barcode: Optional[str] = Field(None, max_length=100, description="Barcode")
    
    # Physical attributes
    weight_value: Optional[Decimal] = Field(None, ge=0, description="Weight value")
    weight_unit: Optional[WeightUnit] = Field(WeightUnit.KG, description="Weight unit")
    
    # Dimensions
    length: Optional[Decimal] = Field(None, ge=0, description="Length")
    width: Optional[Decimal] = Field(None, ge=0, description="Width")
    height: Optional[Decimal] = Field(None, ge=0, description="Height")
    dimension_unit: Optional[DimensionUnit] = Field(DimensionUnit.CM, description="Dimension unit")
    
    # Variant attributes (color, size, etc.)
    attributes: Optional[List[Dict[str, str]]] = Field(default_factory=list, description="Variant attributes")
    
    # Media
    image_url: Optional[str] = Field(None, description="Variant image")
    
    # Status
    status: Optional[ProductStatus] = Field(ProductStatus.ACTIVE, description="Variant status")
    position: Optional[int] = Field(0, description="Sort position")
    
    @validator('sale_price')
    def validate_sale_price(cls, v, values):
        if v and 'price' in values and v >= values['price']:
            raise ValueError('Sale price must be less than regular price')
        return v
    
    @validator('attributes')
    def validate_attributes(cls, v):
        """Validate attribute format"""
        if v:
            for attr in v:
                if not isinstance(attr, dict) or 'name' not in attr or 'value' not in attr:
                    raise ValueError('Each attribute must have "name" and "value" fields')
        return v


class ProductVariantUpdateSchema(BaseModel):
    """Schema for updating a product variant"""
    variant_name: Optional[str] = Field(None, min_length=1, max_length=255, description="Variant name")
    
    # Pricing
    price: Optional[Decimal] = Field(None, ge=0, description="Variant price")
    sale_price: Optional[Decimal] = Field(None, ge=0, description="Sale price")
    cost_price: Optional[Decimal] = Field(None, ge=0, description="Cost price")
    mrp: Optional[Decimal] = Field(None, ge=0, description="MRP")
    
    # Inventory
    stock_quantity: Optional[int] = Field(None, ge=0, description="Stock quantity")
    allow_backorders: Optional[bool] = Field(None, description="Allow backorders")
    track_inventory: Optional[bool] = Field(None, description="Track inventory")
    
    # Attributes
    sku: Optional[str] = Field(None, max_length=100, description="Variant SKU")
    barcode: Optional[str] = Field(None, max_length=100, description="Barcode")
    
    # Media
    image_url: Optional[str] = Field(None, description="Variant image")
    
    # Status
    status: Optional[ProductStatus] = Field(None, description="Variant status")
    position: Optional[int] = Field(None, description="Sort position")


class ProductVariantResponseSchema(BaseProductResponseSchema):
    """Product variant response schema"""
    variant_id: Optional[str] = Field(None, description="Custom variant ID")
    product_id: str = Field(..., description="Parent product ID")
    variant_name: str = Field(..., description="Variant name")
    
    # Pricing
    price: Decimal = Field(..., description="Variant price")
    sale_price: Optional[Decimal] = Field(None, description="Sale price")
    cost_price: Optional[Decimal] = Field(None, description="Cost price")
    mrp: Optional[Decimal] = Field(None, description="MRP")
    compare_at_price: Optional[Decimal] = Field(None, description="Compare at price")
    
    # Inventory
    stock_quantity: int = Field(..., description="Stock quantity")
    min_stock_level: Optional[int] = Field(None, description="Min stock level")
    allow_backorders: bool = Field(..., description="Allow backorders")
    track_inventory: bool = Field(..., description="Track inventory")
    
    # Attributes
    sku: Optional[str] = Field(None, description="SKU")
    barcode: Optional[str] = Field(None, description="Barcode")
    
    # Physical attributes
    weight: Optional[ProductWeight] = Field(None, description="Weight")
    dimensions: Optional[ProductDimensions] = Field(None, description="Dimensions")
    
    # Variant attributes
    attributes: List[VariantAttribute] = Field(..., description="Variant attributes")
    
    # Media
    image_url: Optional[str] = Field(None, description="Variant image")
    media: List[ProductMedia] = Field(..., description="Variant media")
    
    # Status
    status: ProductStatus = Field(..., description="Variant status")
    position: int = Field(..., description="Sort position")
    
    # Analytics
    view_count: int = Field(..., description="View count")
    purchase_count: int = Field(..., description="Purchase count")
    
    # Computed fields
    selling_price: Optional[Decimal] = Field(None, description="Current selling price")
    discount_percentage: Optional[Decimal] = Field(None, description="Discount percentage")
    in_stock: Optional[bool] = Field(None, description="Is in stock")


# Product Image Schemas
class ProductImageCreateSchema(BaseModel):
    """Schema for creating product images"""
    product_id: str = Field(..., description="Product ID")
    variant_id: Optional[str] = Field(None, description="Variant ID")
    image_url: str = Field(..., description="Image URL")
    alt_text: Optional[str] = Field(None, max_length=255, description="Alt text")
    caption: Optional[str] = Field(None, max_length=500, description="Caption")
    is_primary: Optional[bool] = Field(False, description="Is primary image")
    sort_order: Optional[int] = Field(0, description="Sort order")


class ProductImageResponseSchema(BaseProductResponseSchema):
    """Product image response schema"""
    product_id: str = Field(..., description="Product ID")
    variant_id: Optional[str] = Field(None, description="Variant ID")
    image_url: str = Field(..., description="Image URL")
    alt_text: Optional[str] = Field(None, description="Alt text")
    caption: Optional[str] = Field(None, description="Caption")
    is_primary: bool = Field(..., description="Is primary image")
    sort_order: int = Field(..., description="Sort order")
    
    # Metadata
    width: Optional[int] = Field(None, description="Width in pixels")
    height: Optional[int] = Field(None, description="Height in pixels")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    format: Optional[str] = Field(None, description="Image format")


# Analytics and Reporting Schemas
class ProductAnalyticsSchema(BaseModel):
    """Product analytics request schema"""
    product_ids: Optional[List[str]] = Field(None, description="Specific product IDs")
    category_ids: Optional[List[str]] = Field(None, description="Category IDs")
    vendor_ids: Optional[List[str]] = Field(None, description="Vendor IDs")
    start_date: datetime = Field(..., description="Start date")
    end_date: datetime = Field(..., description="End date")
    metrics: Optional[List[str]] = Field(None, description="Specific metrics")
    group_by: Optional[str] = Field(None, description="Group by field")


class ProductStatsSchema(BaseModel):
    """Product statistics schema"""
    total_products: int = Field(..., description="Total products")
    active_products: int = Field(..., description="Active products")
    out_of_stock: int = Field(..., description="Out of stock products")
    low_stock: int = Field(..., description="Low stock products")
    total_variants: int = Field(..., description="Total variants")
    total_value: Decimal = Field(..., description="Total inventory value")
    avg_price: Decimal = Field(..., description="Average product price")


# Bulk operation schemas
class BulkProductUpdateSchema(BaseModel):
    """Schema for bulk product updates"""
    product_ids: List[str] = Field(..., description="Product IDs to update")
    updates: Dict[str, Any] = Field(..., description="Fields to update")


class BulkInventoryUpdateSchema(BaseModel):
    """Schema for bulk inventory updates"""
    updates: List[Dict[str, Any]] = Field(..., description="Inventory updates")
    
    @validator('updates')
    def validate_updates(cls, v):
        """Validate update format"""
        for update in v:
            if 'product_id' not in update and 'variant_id' not in update:
                raise ValueError('Each update must have either product_id or variant_id')
            if 'stock_quantity' not in update:
                raise ValueError('Each update must have stock_quantity')
        return v


# Import/Export schemas
class ProductExportSchema(BaseModel):
    """Schema for product export requests"""
    format: str = Field("csv", description="Export format (csv, xlsx)")
    filters: Optional[ProductSearchSchema] = Field(None, description="Export filters")
    fields: Optional[List[str]] = Field(None, description="Fields to export")


class ProductImportSchema(BaseModel):
    """Schema for product import"""
    file_url: str = Field(..., description="Import file URL")
    format: str = Field(..., description="File format")
    mapping: Dict[str, str] = Field(..., description="Field mapping")
    update_existing: bool = Field(False, description="Update existing products")


# Error response schemas
class ProductErrorSchema(BaseModel):
    """Schema for product-related errors"""
    error_code: str = Field(..., description="Error code")
    error_message: str = Field(..., description="Error message")
    error_details: Optional[Dict[str, Any]] = Field(None, description="Error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }