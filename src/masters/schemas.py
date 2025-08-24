from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Dict, Any
from src.helper import model_fuctions
from bson import ObjectId


# Request Schemas
class CategoryCreateRequest(BaseModel):
    """Schema for creating a new category."""
    
    name: str = Field(..., min_length=2, max_length=100, description="Category name")
    slug: Optional[str] = Field(None, max_length=120, description="URL-friendly identifier")
    description: Optional[str] = Field(None, max_length=1000, description="Category description")
    
    # Hierarchy
    parent_category_id: Optional[str] = Field(None, description="Parent category ID")
    
    # SEO and display
    meta_title: Optional[str] = Field(None, max_length=60)
    meta_description: Optional[str] = Field(None, max_length=160)
    image_url: Optional[str] = Field(None, description="Category image URL")
    icon: Optional[str] = Field(None, description="Category icon")
    
    # Status and sorting
    status: Optional[str] = Field("active", description="Category status: active, inactive, archived")
    sort_order: Optional[int] = Field(0, description="Display order")
    is_featured: Optional[bool] = Field(False, description="Whether category is featured")
    
    # Metadata
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict)


class CategoryUpdateRequest(BaseModel):
    """Schema for updating a category."""
    
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    parent_category_id: Optional[str] = None
    meta_title: Optional[str] = Field(None, max_length=60)
    meta_description: Optional[str] = Field(None, max_length=160)
    image_url: Optional[str] = None
    icon: Optional[str] = None
    status: Optional[str] = None
    sort_order: Optional[int] = None
    is_featured: Optional[bool] = None
    attributes: Optional[Dict[str, Any]] = None


class SubCategoryCreateRequest(BaseModel):
    """Schema for creating a new subcategory."""
    
    name: str = Field(..., min_length=2, max_length=100, description="Subcategory name")
    slug: Optional[str] = Field(None, max_length=120, description="URL-friendly identifier")
    description: Optional[str] = Field(None, max_length=1000, description="Subcategory description")
    
    # Parent categories
    category_ids: List[str] = Field(..., min_items=1, description="List of parent category IDs")
    primary_category_id: str = Field(..., description="Primary parent category ID")
    
    # SEO and display
    meta_title: Optional[str] = Field(None, max_length=60)
    meta_description: Optional[str] = Field(None, max_length=160)
    image_url: Optional[str] = None
    icon: Optional[str] = None
    
    # Status and sorting
    status: Optional[str] = Field("active", description="Subcategory status")
    sort_order: Optional[int] = Field(0, description="Display order")
    is_featured: Optional[bool] = Field(False, description="Whether subcategory is featured")
    
    # Metadata
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict)


class SubCategoryUpdateRequest(BaseModel):
    """Schema for updating a subcategory."""
    
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    category_ids: Optional[List[str]] = Field(None, min_items=1)
    primary_category_id: Optional[str] = None
    meta_title: Optional[str] = Field(None, max_length=60)
    meta_description: Optional[str] = Field(None, max_length=160)
    image_url: Optional[str] = None
    icon: Optional[str] = None
    status: Optional[str] = None
    sort_order: Optional[int] = None
    is_featured: Optional[bool] = None
    attributes: Optional[Dict[str, Any]] = None


class BrandCreateRequest(BaseModel):
    """Schema for creating a new brand."""
    
    name: str = Field(..., min_length=2, max_length=100, description="Brand name")
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    country: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = Field("active")
    is_verified: Optional[bool] = Field(False)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class BrandUpdateRequest(BaseModel):
    """Schema for updating a brand."""
    
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    slug: Optional[str] = Field(None, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    country: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = None
    is_verified: Optional[bool] = None
    metadata: Optional[Dict[str, Any]] = None


# Response Schemas
class CategoryResponse(BaseModel):
    """Schema for category response."""
    
    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={ObjectId: str},
        from_attributes=True
    )
    
    id: str = Field(..., alias="_id", description="Category ID")
    name: str = Field(..., description="Category name")
    slug: Optional[str] = Field(None, description="URL-friendly identifier")
    description: Optional[str] = Field(None, description="Category description")
    
    # Hierarchy
    parent_category_id: Optional[str] = Field(None, description="Parent category ID")
    level: int = Field(default=0, description="Category hierarchy level")
    
    # SEO and display
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    image_url: Optional[str] = None
    icon: Optional[str] = None
    
    # Status and sorting
    status: str = Field(default="active")
    sort_order: int = Field(default=0)
    is_featured: bool = Field(default=False)
    
    # Analytics
    product_count: int = Field(default=0)
    
    # Metadata
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    is_active: bool = Field(default=True)


class SubCategoryResponse(BaseModel):
    """Schema for subcategory response."""
    
    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={ObjectId: str},
        from_attributes=True
    )
    
    id: str = Field(..., alias="_id", description="Subcategory ID")
    name: str = Field(..., description="Subcategory name")
    slug: Optional[str] = Field(None, description="URL-friendly identifier")
    description: Optional[str] = Field(None, description="Subcategory description")
    
    # Parent categories
    category_ids: List[str] = Field(..., description="List of parent category IDs")
    primary_category_id: str = Field(..., description="Primary parent category ID")
    
    # SEO and display
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    image_url: Optional[str] = None
    icon: Optional[str] = None
    
    # Status and sorting
    status: str = Field(default="active")
    sort_order: int = Field(default=0)
    is_featured: bool = Field(default=False)
    
    # Analytics
    product_count: int = Field(default=0)
    
    # Metadata
    attributes: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    is_active: bool = Field(default=True)


class BrandResponse(BaseModel):
    """Schema for brand response."""
    
    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={ObjectId: str},
        from_attributes=True
    )
    
    id: str = Field(..., alias="_id", description="Brand ID")
    name: str = Field(..., description="Brand name")
    slug: Optional[str] = Field(None, description="URL-friendly identifier")
    description: Optional[str] = Field(None, description="Brand description")
    logo_url: Optional[str] = None
    website_url: Optional[str] = None
    country: Optional[str] = None
    status: str = Field(default="active")
    is_verified: bool = Field(default=False)
    product_count: int = Field(default=0)
    rating: float = Field(default=0.0)
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
    is_active: bool = Field(default=True)


# List Response Schemas
class CategoryListResponse(BaseModel):
    """Schema for category list response with pagination."""
    
    categories: List[CategoryResponse]
    total: int
    page: int
    per_page: int
    pages: int


class SubCategoryListResponse(BaseModel):
    """Schema for subcategory list response with pagination."""
    
    subcategories: List[SubCategoryResponse]
    total: int
    page: int
    per_page: int
    pages: int


class BrandListResponse(BaseModel):
    """Schema for brand list response with pagination."""
    
    brands: List[BrandResponse]
    total: int
    page: int
    per_page: int
    pages: int


# Search and Filter Schemas
class CategorySearchRequest(BaseModel):
    """Schema for category search requests."""
    
    query: Optional[str] = Field(None, description="Search query")
    status: Optional[str] = Field(None, description="Filter by status")
    parent_category_id: Optional[str] = Field(None, description="Filter by parent category")
    is_featured: Optional[bool] = Field(None, description="Filter by featured status")
    page: int = Field(1, ge=1, description="Page number")
    per_page: int = Field(20, ge=1, le=100, description="Items per page")
    sort_by: Optional[str] = Field("name", description="Sort field")
    sort_order: Optional[str] = Field("asc", description="Sort order: asc or desc")


# Error Response Schema
class ErrorResponse(BaseModel):
    """Schema for error responses."""
    
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None


# Success Response Schema
class SuccessResponse(BaseModel):
    """Schema for success responses."""
    
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None


# Legacy schemas for backward compatibility
CategoryCreateSchema = CategoryCreateRequest
CategorySchema = CategoryResponse
SubCategoryCreateSchema = SubCategoryCreateRequest
SubCategorySchema = SubCategoryResponse