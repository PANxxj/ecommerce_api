from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from decimal import Decimal
from enum import Enum
from src.helper import model_fuctions, base_models


class ProductStatus(str, Enum):
    """Product status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"
    OUT_OF_STOCK = "out_of_stock"
    COMING_SOON = "coming_soon"
    DRAFT = "draft"


class ProductType(str, Enum):
    """Product type enumeration"""
    PHYSICAL = "physical"
    DIGITAL = "digital"
    SERVICE = "service"
    SUBSCRIPTION = "subscription"
    BUNDLE = "bundle"


class InventoryManagement(str, Enum):
    """Inventory management type"""
    TRACK_QUANTITY = "track_quantity"
    DONT_TRACK = "dont_track"
    TRACK_BY_VARIANT = "track_by_variant"


class WeightUnit(str, Enum):
    """Weight unit enumeration"""
    KG = "kg"
    GRAM = "gram"
    POUND = "pound"
    OUNCE = "ounce"


class DimensionUnit(str, Enum):
    """Dimension unit enumeration"""
    CM = "cm"
    INCH = "inch"
    METER = "meter"
    FEET = "feet"


class PriceType(str, Enum):
    """Price type enumeration"""
    FIXED = "fixed"
    VARIABLE = "variable"
    TIERED = "tiered"


class ProductVisibility(str, Enum):
    """Product visibility enumeration"""
    PUBLIC = "public"
    PRIVATE = "private"
    HIDDEN = "hidden"
    PASSWORD_PROTECTED = "password_protected"


# Core Product Models
class ProductDimensions(BaseModel):
    """Product dimensions model"""
    length: Optional[Decimal] = Field(None, ge=0, description="Length")
    width: Optional[Decimal] = Field(None, ge=0, description="Width")
    height: Optional[Decimal] = Field(None, ge=0, description="Height")
    unit: DimensionUnit = Field(default=DimensionUnit.CM, description="Dimension unit")


class ProductWeight(BaseModel):
    """Product weight model"""
    value: Optional[Decimal] = Field(None, ge=0, description="Weight value")
    unit: WeightUnit = Field(default=WeightUnit.KG, description="Weight unit")


class ProductSEO(BaseModel):
    """Product SEO information"""
    meta_title: Optional[str] = Field(None, max_length=60, description="SEO meta title")
    meta_description: Optional[str] = Field(None, max_length=160, description="SEO meta description")
    meta_keywords: Optional[List[str]] = Field(default_factory=list, description="SEO keywords")
    canonical_url: Optional[str] = Field(None, description="Canonical URL")
    og_title: Optional[str] = Field(None, description="Open Graph title")
    og_description: Optional[str] = Field(None, description="Open Graph description")
    og_image: Optional[str] = Field(None, description="Open Graph image URL")


class ProductShipping(BaseModel):
    """Product shipping information"""
    is_shippable: bool = Field(default=True, description="Whether product can be shipped")
    shipping_class_id: Optional[str] = Field(None, description="Shipping class ID")
    free_shipping: bool = Field(default=False, description="Free shipping eligible")
    shipping_cost: Optional[Decimal] = Field(None, ge=0, description="Additional shipping cost")
    estimated_delivery_days: Optional[int] = Field(None, ge=0, description="Estimated delivery days")
    dimensions: Optional[ProductDimensions] = Field(None, description="Shipping dimensions")
    weight: Optional[ProductWeight] = Field(None, description="Shipping weight")


class ProductInventory(BaseModel):
    """Product inventory management"""
    management_type: InventoryManagement = Field(default=InventoryManagement.TRACK_QUANTITY, description="Inventory management type")
    stock_quantity: Optional[int] = Field(None, ge=0, description="Current stock quantity")
    min_stock_level: Optional[int] = Field(None, ge=0, description="Minimum stock level")
    max_stock_level: Optional[int] = Field(None, ge=0, description="Maximum stock level")
    reorder_point: Optional[int] = Field(None, ge=0, description="Reorder point")
    allow_backorders: bool = Field(default=False, description="Allow backorders")
    track_inventory: bool = Field(default=True, description="Track inventory")


class ProductPricing(BaseModel):
    """Product pricing information"""
    price_type: PriceType = Field(default=PriceType.FIXED, description="Price type")
    base_price: Decimal = Field(..., ge=0, description="Base price")
    sale_price: Optional[Decimal] = Field(None, ge=0, description="Sale price")
    cost_price: Optional[Decimal] = Field(None, ge=0, description="Cost price")
    mrp: Optional[Decimal] = Field(None, ge=0, description="Maximum retail price")
    compare_at_price: Optional[Decimal] = Field(None, ge=0, description="Compare at price (was price)")
    currency: str = Field(default="USD", max_length=3, description="Currency code")
    tax_class_id: Optional[str] = Field(None, description="Tax class ID")
    is_taxable: bool = Field(default=True, description="Whether product is taxable")


class ProductMedia(BaseModel):
    """Product media item"""
    url: str = Field(..., description="Media URL")
    alt_text: Optional[str] = Field(None, description="Alt text for accessibility")
    caption: Optional[str] = Field(None, description="Media caption")
    media_type: str = Field(default="image", description="Media type (image, video)")
    sort_order: int = Field(default=0, description="Sort order")
    is_primary: bool = Field(default=False, description="Is primary media")


class ProductAttribute(BaseModel):
    """Product attribute"""
    name: str = Field(..., description="Attribute name")
    value: Union[str, int, float, bool] = Field(..., description="Attribute value")
    display_name: Optional[str] = Field(None, description="Display name")
    is_variation: bool = Field(default=False, description="Is used for variations")
    is_visible: bool = Field(default=True, description="Is visible to customers")
    sort_order: int = Field(default=0, description="Sort order")


class ProductReview(BaseModel):
    """Product review summary"""
    average_rating: Decimal = Field(default=Decimal('0'), ge=0, le=5, description="Average rating")
    total_reviews: int = Field(default=0, ge=0, description="Total number of reviews")
    rating_distribution: Dict[int, int] = Field(default_factory=dict, description="Rating distribution (1-5 stars)")


class Product(base_models.CreationBaseModel):
    """
    Enhanced Product model with comprehensive production-grade features
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    product_id: Optional[str] = Field(None, description="Custom product ID (auto-generated)")
    name: str = Field(..., min_length=1, max_length=255, description="Product name")
    slug: Optional[str] = Field(None, max_length=255, description="URL slug (auto-generated from name)")
    description: Optional[str] = Field(None, max_length=5000, description="Product description")
    short_description: Optional[str] = Field(None, max_length=500, description="Short description")
    
    # Product classification
    product_type: ProductType = Field(default=ProductType.PHYSICAL, description="Product type")
    status: ProductStatus = Field(default=ProductStatus.ACTIVE, description="Product status")
    visibility: ProductVisibility = Field(default=ProductVisibility.PUBLIC, description="Product visibility")
    
    # Categories and tags
    category_ids: List[model_fuctions.PyObjectId] = Field(default_factory=list, description="Category IDs")
    sub_category_ids: List[model_fuctions.PyObjectId] = Field(default_factory=list, description="Sub-category IDs")
    tags: List[str] = Field(default_factory=list, description="Product tags")
    
    # Pricing
    pricing: ProductPricing = Field(..., description="Product pricing information")
    
    # Inventory
    inventory: ProductInventory = Field(default_factory=ProductInventory, description="Inventory management")
    
    # Physical attributes
    sku: Optional[str] = Field(None, max_length=100, description="Stock Keeping Unit")
    barcode: Optional[str] = Field(None, max_length=100, description="Barcode (UPC, EAN, etc.)")
    isbn: Optional[str] = Field(None, max_length=20, description="ISBN for books")
    brand_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Brand ID")
    manufacturer: Optional[str] = Field(None, max_length=255, description="Manufacturer name")
    model_number: Optional[str] = Field(None, max_length=100, description="Model number")
    
    # Media
    media: List[ProductMedia] = Field(default_factory=list, description="Product media (images, videos)")
    featured_image: Optional[str] = Field(None, description="Featured image URL")
    
    # Attributes and variations
    attributes: List[ProductAttribute] = Field(default_factory=list, description="Product attributes")
    has_variants: bool = Field(default=False, description="Whether product has variants")
    variant_count: int = Field(default=0, description="Number of variants")
    
    # Shipping and fulfillment
    shipping: ProductShipping = Field(default_factory=ProductShipping, description="Shipping information")
    
    # SEO and marketing
    seo: ProductSEO = Field(default_factory=ProductSEO, description="SEO information")
    
    # Multi-vendor support
    vendor_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Vendor ID for marketplace")
    
    # Review and rating
    reviews: ProductReview = Field(default_factory=ProductReview, description="Review summary")
    
    # Additional features
    featured: bool = Field(default=False, description="Is featured product")
    bestseller: bool = Field(default=False, description="Is bestseller")
    new_arrival: bool = Field(default=False, description="Is new arrival")
    on_sale: bool = Field(default=False, description="Is on sale")
    
    # Analytics and metrics
    view_count: int = Field(default=0, description="Number of views")
    purchase_count: int = Field(default=0, description="Number of purchases")
    wishlist_count: int = Field(default=0, description="Number of times added to wishlist")
    
    # Content and documentation
    specifications: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Technical specifications")
    features: List[str] = Field(default_factory=list, description="Key features")
    care_instructions: Optional[str] = Field(None, description="Care instructions")
    warranty_info: Optional[str] = Field(None, description="Warranty information")
    
    # Dates
    launch_date: Optional[datetime] = Field(None, description="Product launch date")
    discontinue_date: Optional[datetime] = Field(None, description="Discontinue date")
    sale_start_date: Optional[datetime] = Field(None, description="Sale start date")
    sale_end_date: Optional[datetime] = Field(None, description="Sale end date")
    
    # Custom fields for extensibility
    custom_fields: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom fields")
    
    @validator('slug', always=True)
    def generate_slug(cls, v, values):
        """Generate slug from name if not provided"""
        if not v and 'name' in values:
            import re
            slug = re.sub(r'[^a-zA-Z0-9\s-]', '', values['name'].lower())
            slug = re.sub(r'\s+', '-', slug.strip())
            return slug[:255]
        return v
    
    @validator('pricing')
    def validate_pricing(cls, v):
        """Validate pricing information"""
        if v.sale_price and v.sale_price >= v.base_price:
            raise ValueError('Sale price must be less than base price')
        if v.cost_price and v.cost_price >= v.base_price:
            raise ValueError('Cost price should be less than base price')
        return v
    
    def calculate_discount_percentage(self) -> Optional[Decimal]:
        """Calculate discount percentage if on sale"""
        if self.pricing.sale_price and self.pricing.base_price > 0:
            discount = (self.pricing.base_price - self.pricing.sale_price) / self.pricing.base_price * 100
            return round(discount, 2)
        return None
    
    def get_selling_price(self) -> Decimal:
        """Get current selling price (sale price if available, otherwise base price)"""
        if self.on_sale and self.pricing.sale_price:
            return self.pricing.sale_price
        return self.pricing.base_price
    
    def is_in_stock(self) -> bool:
        """Check if product is in stock"""
        if self.inventory.management_type == InventoryManagement.DONT_TRACK:
            return True
        if self.inventory.stock_quantity is None:
            return True
        return self.inventory.stock_quantity > 0
    
    def get_primary_image(self) -> Optional[str]:
        """Get primary image URL"""
        if self.featured_image:
            return self.featured_image
        
        for media in self.media:
            if media.is_primary and media.media_type == "image":
                return media.url
        
        # Return first image if no primary is set
        for media in self.media:
            if media.media_type == "image":
                return media.url
        
        return None


# Product Variant Models
class VariantAttribute(BaseModel):
    """Variant-specific attribute"""
    name: str = Field(..., description="Attribute name (e.g., 'Color', 'Size')")
    value: str = Field(..., description="Attribute value (e.g., 'Red', 'Large')")


class ProductVariant(base_models.CreationBaseModel):
    """
    Enhanced Product Variant model with comprehensive features
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    variant_id: Optional[str] = Field(None, description="Custom variant ID (auto-generated)")
    product_id: model_fuctions.PyObjectId = Field(..., description="Parent product ID")
    
    # Basic information
    variant_name: str = Field(..., min_length=1, max_length=255, description="Variant name")
    sku: Optional[str] = Field(None, max_length=100, description="Variant SKU")
    barcode: Optional[str] = Field(None, max_length=100, description="Variant barcode")
    
    # Pricing (inherits from parent but can be overridden)
    price: Decimal = Field(..., ge=0, description="Variant price")
    sale_price: Optional[Decimal] = Field(None, ge=0, description="Variant sale price")
    cost_price: Optional[Decimal] = Field(None, ge=0, description="Variant cost price")
    mrp: Optional[Decimal] = Field(None, ge=0, description="Maximum retail price")
    compare_at_price: Optional[Decimal] = Field(None, ge=0, description="Compare at price")
    
    # Inventory specific to variant
    stock_quantity: int = Field(default=0, ge=0, description="Variant stock quantity")
    min_stock_level: Optional[int] = Field(None, ge=0, description="Minimum stock level")
    allow_backorders: bool = Field(default=False, description="Allow backorders")
    track_inventory: bool = Field(default=True, description="Track inventory for this variant")
    
    # Physical attributes
    weight: Optional[ProductWeight] = Field(None, description="Variant weight")
    dimensions: Optional[ProductDimensions] = Field(None, description="Variant dimensions")
    
    # Variant-specific attributes (color, size, etc.)
    attributes: List[VariantAttribute] = Field(default_factory=list, description="Variant attributes")
    
    # Media specific to variant
    image_url: Optional[str] = Field(None, description="Variant-specific image")
    media: List[ProductMedia] = Field(default_factory=list, description="Variant-specific media")
    
    # Status and availability
    status: ProductStatus = Field(default=ProductStatus.ACTIVE, description="Variant status")
    position: int = Field(default=0, description="Sort position")
    
    # Shipping overrides
    shipping_cost: Optional[Decimal] = Field(None, ge=0, description="Additional shipping cost")
    
    # Custom fields
    custom_fields: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom fields")
    
    # Analytics
    view_count: int = Field(default=0, description="Variant view count")
    purchase_count: int = Field(default=0, description="Variant purchase count")
    
    @validator('sale_price')
    def validate_sale_price(cls, v, values):
        """Validate sale price is less than regular price"""
        if v and 'price' in values and v >= values['price']:
            raise ValueError('Sale price must be less than regular price')
        return v
    
    def calculate_discount_percentage(self) -> Optional[Decimal]:
        """Calculate discount percentage for variant"""
        if self.sale_price and self.price > 0:
            discount = (self.price - self.sale_price) / self.price * 100
            return round(discount, 2)
        return None
    
    def get_selling_price(self) -> Decimal:
        """Get current selling price for variant"""
        if self.sale_price:
            return self.sale_price
        return self.price
    
    def is_in_stock(self) -> bool:
        """Check if variant is in stock"""
        if not self.track_inventory:
            return True
        return self.stock_quantity > 0 or self.allow_backorders
    
    def get_attribute_value(self, attribute_name: str) -> Optional[str]:
        """Get value for a specific attribute"""
        for attr in self.attributes:
            if attr.name.lower() == attribute_name.lower():
                return attr.value
        return None


# Product Image Model (Enhanced)
class ProductImage(base_models.CreationBaseModel):
    """
    Enhanced Product Image model
    
    Inherits from CreationBaseModel: id, is_active, created_at, updated_at
    """
    product_id: model_fuctions.PyObjectId = Field(..., description="Product ID")
    variant_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Variant ID (if variant-specific)")
    image_url: str = Field(..., description="Image URL")
    alt_text: Optional[str] = Field(None, max_length=255, description="Alt text for accessibility")
    caption: Optional[str] = Field(None, max_length=500, description="Image caption")
    is_primary: bool = Field(default=False, description="Is primary image")
    sort_order: int = Field(default=0, description="Sort order")
    
    # Image metadata
    width: Optional[int] = Field(None, description="Image width in pixels")
    height: Optional[int] = Field(None, description="Image height in pixels")
    file_size: Optional[int] = Field(None, description="File size in bytes")
    format: Optional[str] = Field(None, description="Image format (jpg, png, webp)")
    
    # SEO and optimization
    optimized_url: Optional[str] = Field(None, description="Optimized/compressed image URL")
    thumbnail_url: Optional[str] = Field(None, description="Thumbnail URL")


# Additional Product-related Models
class ProductCategory(base_models.CreationBaseModel):
    """Product Category model (if not defined elsewhere)"""
    name: str = Field(..., min_length=1, max_length=255, description="Category name")
    slug: Optional[str] = Field(None, max_length=255, description="URL slug")
    description: Optional[str] = Field(None, max_length=1000, description="Category description")
    parent_id: Optional[model_fuctions.PyObjectId] = Field(None, description="Parent category ID")
    image_url: Optional[str] = Field(None, description="Category image URL")
    sort_order: int = Field(default=0, description="Sort order")
    seo: Optional[ProductSEO] = Field(None, description="SEO information")


class ProductBrand(base_models.CreationBaseModel):
    """Product Brand model"""
    name: str = Field(..., min_length=1, max_length=255, description="Brand name")
    slug: Optional[str] = Field(None, max_length=255, description="URL slug")
    description: Optional[str] = Field(None, max_length=1000, description="Brand description")
    logo_url: Optional[str] = Field(None, description="Brand logo URL")
    website_url: Optional[str] = Field(None, description="Brand website URL")
    seo: Optional[ProductSEO] = Field(None, description="SEO information")


class ProductCollection(base_models.CreationBaseModel):
    """Product Collection model for grouping products"""
    name: str = Field(..., min_length=1, max_length=255, description="Collection name")
    slug: Optional[str] = Field(None, max_length=255, description="URL slug")
    description: Optional[str] = Field(None, max_length=1000, description="Collection description")
    image_url: Optional[str] = Field(None, description="Collection image URL")
    product_ids: List[model_fuctions.PyObjectId] = Field(default_factory=list, description="Product IDs in collection")
    sort_order: int = Field(default=0, description="Sort order")
    is_featured: bool = Field(default=False, description="Is featured collection")
    seo: Optional[ProductSEO] = Field(None, description="SEO information")


# Configuration classes
class Config:
    """Model configuration"""
    use_enum_values = True
    json_encoders = {
        Decimal: lambda v: float(v),
        datetime: lambda v: v.isoformat() if v else None
    }