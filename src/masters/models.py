from src.helper import model_fuctions, base_models
from pydantic import Field, BaseModel, validator
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class CategoryStatus(str, Enum):
    """Category status options."""
    
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class Category(base_models.CreationBaseModel):
    """Category model representing a product category."""
    
    name: str = Field(..., min_length=2, max_length=100, description="Category name")
    slug: Optional[str] = Field(None, max_length=120, description="URL-friendly category identifier")
    description: Optional[str] = Field(None, max_length=1000, description="Category description")
    
    # Hierarchy
    parent_category_id: Optional[model_fuctions.PyObjectId] = Field(None, alias="parent_category_id")
    level: int = Field(default=0, ge=0, le=5, description="Category hierarchy level")
    
    # SEO and display
    meta_title: Optional[str] = Field(None, max_length=60)
    meta_description: Optional[str] = Field(None, max_length=160)
    image_url: Optional[str] = None
    icon: Optional[str] = None
    
    # Status and sorting
    status: CategoryStatus = Field(default=CategoryStatus.ACTIVE)
    sort_order: int = Field(default=0, description="Display order")
    
    # Analytics
    product_count: int = Field(default=0, ge=0, description="Number of products in category")
    is_featured: bool = Field(default=False, description="Whether category is featured")
    
    # Metadata
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    @validator('slug', pre=True, always=True)
    def generate_slug(cls, v, values):
        """Generate slug from name if not provided."""
        if not v and 'name' in values:
            return values['name'].lower().replace(' ', '-').replace('_', '-')
        return v
    
    def is_active(self) -> bool:
        """Check if category is active."""
        return self.status == CategoryStatus.ACTIVE
    
    def is_parent_category(self) -> bool:
        """Check if this is a parent category."""
        return self.level == 0 and self.parent_category_id is None
    
    def get_full_path(self) -> str:
        """Get the full category path (for breadcrumbs)."""
        # This would need to be implemented with parent category lookup
        return self.name


class SubCategory(base_models.CreationBaseModel):
    """SubCategory model representing a product subcategory."""
    
    name: str = Field(..., min_length=2, max_length=100, description="Subcategory name")
    slug: Optional[str] = Field(None, max_length=120, description="URL-friendly subcategory identifier")
    description: Optional[str] = Field(None, max_length=1000, description="Subcategory description")
    
    # Parent categories (can belong to multiple categories)
    category_ids: List[model_fuctions.PyObjectId] = Field(..., min_items=1, alias="category_ids")
    primary_category_id: model_fuctions.PyObjectId = Field(..., alias="primary_category_id")
    
    # SEO and display
    meta_title: Optional[str] = Field(None, max_length=60)
    meta_description: Optional[str] = Field(None, max_length=160)
    image_url: Optional[str] = None
    icon: Optional[str] = None
    
    # Status and sorting
    status: CategoryStatus = Field(default=CategoryStatus.ACTIVE)
    sort_order: int = Field(default=0, description="Display order within parent category")
    
    # Analytics
    product_count: int = Field(default=0, ge=0, description="Number of products in subcategory")
    is_featured: bool = Field(default=False, description="Whether subcategory is featured")
    
    # Metadata
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    @validator('slug', pre=True, always=True)
    def generate_slug(cls, v, values):
        """Generate slug from name if not provided."""
        if not v and 'name' in values:
            return values['name'].lower().replace(' ', '-').replace('_', '-')
        return v
    
    @validator('primary_category_id')
    def validate_primary_category(cls, v, values):
        """Ensure primary category is in category_ids list."""
        if 'category_ids' in values and v not in values['category_ids']:
            raise ValueError('Primary category must be included in category_ids list')
        return v
    
    def is_active(self) -> bool:
        """Check if subcategory is active."""
        return self.status == CategoryStatus.ACTIVE
    
    def get_category_count(self) -> int:
        """Get number of parent categories."""
        return len(self.category_ids)


class Brand(base_models.CreationBaseModel):
    """Brand model for product brands."""
    
    name: str = Field(..., min_length=2, max_length=100, unique=True)
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    
    # Brand details
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    country: Optional[str] = None
    
    # Status
    status: CategoryStatus = Field(default=CategoryStatus.ACTIVE)
    is_verified: bool = Field(default=False, description="Whether brand is verified")
    
    # Analytics
    product_count: int = Field(default=0, ge=0)
    rating: float = Field(default=0.0, ge=0.0, le=5.0)
    
    # Metadata
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    @validator('slug', pre=True, always=True)
    def generate_slug(cls, v, values):
        """Generate slug from name if not provided."""
        if not v and 'name' in values:
            return values['name'].lower().replace(' ', '-').replace('_', '-')
        return v
    
    def is_active(self) -> bool:
        """Check if brand is active."""
        return self.status == CategoryStatus.ACTIVE


class Tag(base_models.CreationBaseModel):
    """Tag model for product tags."""
    
    name: str = Field(..., min_length=2, max_length=50, unique=True)
    slug: Optional[str] = Field(None, max_length=60)
    description: Optional[str] = Field(None, max_length=200)
    
    # Tag properties
    color: Optional[str] = Field(None, regex=r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$')
    is_featured: bool = Field(default=False)
    
    # Analytics
    usage_count: int = Field(default=0, ge=0, description="Number of products using this tag")
    
    @validator('slug', pre=True, always=True)
    def generate_slug(cls, v, values):
        """Generate slug from name if not provided."""
        if not v and 'name' in values:
            return values['name'].lower().replace(' ', '-').replace('_', '-')
        return v


class Attribute(base_models.CreationBaseModel):
    """Attribute model for product attributes (like size, color, etc)."""
    
    name: str = Field(..., min_length=2, max_length=100)
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=500)
    
    # Attribute type and values
    attribute_type: str = Field(..., description="Type of attribute: text, number, select, multiselect, boolean, date")
    is_required: bool = Field(default=False, description="Whether this attribute is required for products")
    is_filterable: bool = Field(default=True, description="Whether this attribute can be used for filtering")
    is_variation: bool = Field(default=False, description="Whether this attribute creates product variations")
    
    # For select/multiselect attributes
    possible_values: Optional[List[str]] = Field(default_factory=list)
    
    # Display properties
    sort_order: int = Field(default=0)
    unit: Optional[str] = Field(None, max_length=20, description="Unit of measurement")
    
    # Category associations
    category_ids: Optional[List[model_fuctions.PyObjectId]] = Field(default_factory=list)
    
    @validator('slug', pre=True, always=True)
    def generate_slug(cls, v, values):
        """Generate slug from name if not provided."""
        if not v and 'name' in values:
            return values['name'].lower().replace(' ', '-').replace('_', '-')
        return v
    
    @validator('attribute_type')
    def validate_attribute_type(cls, v):
        """Validate attribute type."""
        valid_types = ['text', 'number', 'select', 'multiselect', 'boolean', 'date', 'url', 'email']
        if v not in valid_types:
            raise ValueError(f'Invalid attribute type. Must be one of: {valid_types}')
        return v