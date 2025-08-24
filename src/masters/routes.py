from src.masters.schemas import (
    CategoryCreateRequest, CategoryUpdateRequest, CategoryResponse,
    SubCategoryCreateRequest, SubCategoryUpdateRequest, SubCategoryResponse,
    BrandCreateRequest, BrandUpdateRequest, BrandResponse,
    CategoryListResponse, SubCategoryListResponse, BrandListResponse,
    ErrorResponse, SuccessResponse
)
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
import logging
from typing import Optional, List, Dict, Any
from src.masters.services import CategoryService, SubCategoryService, BrandService
from fastapi import HTTPException, status, Depends, Query, APIRouter


def get_category_service():
    """Dependency for CategoryService."""
    return CategoryService()


def get_sub_category_service():
    """Dependency for SubCategoryService."""
    return SubCategoryService()


def get_brand_service():
    """Dependency for BrandService."""
    return BrandService()


masters_router = APIRouter(tags=["masters"])


# ===== CATEGORY ROUTES =====

@masters_router.post(
    "/categories/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["categories"],
    summary="Create a new category",
    description="Create a new product category with the provided details."
)
async def create_category(
    category_data: CategoryCreateRequest,
    category_service: CategoryService = Depends(get_category_service),
):
    """Create a new category."""
    try:
        return await category_service.create_category(category_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/categories/{category_id}",
    response_model=CategoryResponse,
    tags=["categories"],
    summary="Get category by ID",
    description="Retrieve a specific category by its ID."
)
async def get_category_by_id(
    category_id: str, 
    category_service: CategoryService = Depends(get_category_service)
):
    """Get category by ID."""
    try:
        return await category_service.get_category_by_id(category_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.put(
    "/categories/{category_id}",
    response_model=CategoryResponse,
    tags=["categories"],
    summary="Update category",
    description="Update an existing category with new data."
)
async def update_category(
    category_id: str,
    category_update_data: CategoryUpdateRequest,
    category_service: CategoryService = Depends(get_category_service),
):
    """Update category by ID."""
    try:
        return await category_service.update_category(category_id, category_update_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.delete(
    "/categories/{category_id}",
    response_model=SuccessResponse,
    tags=["categories"],
    summary="Delete category",
    description="Soft delete a category by setting it as inactive."
)
async def delete_category(
    category_id: str, 
    category_service: CategoryService = Depends(get_category_service)
):
    """Delete category by ID."""
    try:
        result = await category_service.delete_category(category_id)
        if not result:
            raise NotFoundError(f"Category with id {category_id} not found")
        return SuccessResponse(message="Category deleted successfully")
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/categories/",
    response_model=List[CategoryResponse],
    tags=["categories"],
    summary="Get all categories",
    description="Retrieve all categories with optional filtering and pagination."
)
async def get_all_categories(
    limit: int = Query(100, ge=1, le=500, description="Maximum number of categories to return"),
    offset: int = Query(0, ge=0, description="Number of categories to skip"),
    status: Optional[str] = Query(None, description="Filter by category status"),
    category_service: CategoryService = Depends(get_category_service),
):
    """Get all categories with pagination and filtering."""
    try:
        return await category_service.get_all_categories(limit, offset, status)
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/categories/{parent_id}/children",
    response_model=List[CategoryResponse],
    tags=["categories"],
    summary="Get child categories",
    description="Get all child categories of a parent category."
)
async def get_child_categories(
    parent_id: str,
    category_service: CategoryService = Depends(get_category_service),
):
    """Get child categories of a parent category."""
    try:
        return await category_service.get_categories_by_parent(parent_id)
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/categories/search/",
    response_model=List[CategoryResponse],
    tags=["categories"],
    summary="Search categories",
    description="Search categories by name and description."
)
async def search_categories(
    q: str = Query(..., min_length=2, description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    category_service: CategoryService = Depends(get_category_service),
):
    """Search categories by name and description."""
    try:
        return await category_service.search_categories(q, limit)
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


# ===== SUBCATEGORY ROUTES =====

@masters_router.post(
    "/subcategories/",
    response_model=SubCategoryResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["subcategories"],
    summary="Create a new subcategory",
    description="Create a new product subcategory with the provided details."
)
async def create_sub_category(
    sub_category_data: SubCategoryCreateRequest,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Create a new sub-category."""
    try:
        return await sub_category_service.create_sub_category(sub_category_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/subcategories/{sub_category_id}",
    response_model=SubCategoryResponse,
    tags=["subcategories"],
    summary="Get subcategory by ID",
    description="Retrieve a specific subcategory by its ID."
)
async def get_sub_category_by_id(
    sub_category_id: str,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Get sub-category by ID."""
    try:
        return await sub_category_service.get_sub_category_by_id(sub_category_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.put(
    "/subcategories/{sub_category_id}",
    response_model=SubCategoryResponse,
    tags=["subcategories"],
    summary="Update subcategory",
    description="Update an existing subcategory with new data."
)
async def update_sub_category(
    sub_category_id: str,
    sub_category_update_data: SubCategoryUpdateRequest,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Update sub-category by ID."""
    try:
        return await sub_category_service.update_sub_category(
            sub_category_id, sub_category_update_data
        )
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.delete(
    "/subcategories/{sub_category_id}",
    response_model=SuccessResponse,
    tags=["subcategories"],
    summary="Delete subcategory",
    description="Soft delete a subcategory by setting it as inactive."
)
async def delete_sub_category(
    sub_category_id: str,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Delete sub-category by ID."""
    try:
        result = await sub_category_service.delete_sub_category(sub_category_id)
        if not result:
            raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
        return SuccessResponse(message="Sub-category deleted successfully")
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/subcategories/",
    response_model=List[SubCategoryResponse],
    tags=["subcategories"],
    summary="Get all subcategories",
    description="Retrieve all subcategories with pagination."
)
async def get_all_subcategories(
    limit: int = Query(100, ge=1, le=500, description="Maximum number of subcategories to return"),
    offset: int = Query(0, ge=0, description="Number of subcategories to skip"),
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Get all subcategories with pagination."""
    try:
        return await sub_category_service.get_all_subcategories(limit, offset)
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/categories/{category_id}/subcategories",
    response_model=List[SubCategoryResponse],
    tags=["subcategories"],
    summary="Get subcategories by category",
    description="Get all subcategories that belong to a specific category."
)
async def get_subcategories_by_category_id(
    category_id: str,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Get all sub-categories by category ID."""
    try:
        return await sub_category_service.get_subcategories_by_category_id(category_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


# ===== BRAND ROUTES =====

@masters_router.post(
    "/brands/",
    response_model=BrandResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["brands"],
    summary="Create a new brand",
    description="Create a new product brand with the provided details."
)
async def create_brand(
    brand_data: BrandCreateRequest,
    brand_service: BrandService = Depends(get_brand_service),
):
    """Create a new brand."""
    try:
        return await brand_service.create_brand(brand_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/brands/{brand_id}",
    response_model=BrandResponse,
    tags=["brands"],
    summary="Get brand by ID",
    description="Retrieve a specific brand by its ID."
)
async def get_brand_by_id(
    brand_id: str,
    brand_service: BrandService = Depends(get_brand_service),
):
    """Get brand by ID."""
    try:
        return await brand_service.get_brand_by_id(brand_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.put(
    "/brands/{brand_id}",
    response_model=BrandResponse,
    tags=["brands"],
    summary="Update brand",
    description="Update an existing brand with new data."
)
async def update_brand(
    brand_id: str,
    brand_update_data: BrandUpdateRequest,
    brand_service: BrandService = Depends(get_brand_service),
):
    """Update brand by ID."""
    try:
        return await brand_service.update_brand(brand_id, brand_update_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.delete(
    "/brands/{brand_id}",
    response_model=SuccessResponse,
    tags=["brands"],
    summary="Delete brand",
    description="Soft delete a brand by setting it as inactive."
)
async def delete_brand(
    brand_id: str,
    brand_service: BrandService = Depends(get_brand_service),
):
    """Delete brand by ID."""
    try:
        result = await brand_service.delete_brand(brand_id)
        if not result:
            raise NotFoundError(f"Brand with id {brand_id} not found")
        return SuccessResponse(message="Brand deleted successfully")
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/brands/",
    response_model=List[BrandResponse],
    tags=["brands"],
    summary="Get all brands",
    description="Retrieve all brands with pagination."
)
async def get_all_brands(
    limit: int = Query(100, ge=1, le=500, description="Maximum number of brands to return"),
    offset: int = Query(0, ge=0, description="Number of brands to skip"),
    brand_service: BrandService = Depends(get_brand_service),
):
    """Get all brands with pagination."""
    try:
        return await brand_service.get_all_brands(limit, offset)
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )