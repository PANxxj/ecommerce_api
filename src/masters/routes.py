from src.masters.schemas import (
    CategoryCreateSchema,
    SubCategoryCreateSchema,
    CategorySchema,
    SubCategorySchema,
)
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
import logging
from typing import Optional, List, Dict, Any
from src.masters.repository import CategoryRepository, SubCategoryRepository
from src.masters.services import CategoryService, SubCategoryService
from src.masters.models import Category, SubCategory
from fastapi import HTTPException, status, Depends, Request, APIRouter


def get_category_service():
    return CategoryService()


def get_sub_category_service():
    return SubCategoryService()


masters_router = APIRouter()


@masters_router.post(
    "/category/",
    response_model=CategorySchema,
    status_code=status.HTTP_201_CREATED,
    tags=["categories"],
)
async def create_category(
    category_data: CategoryCreateSchema,
    category_service: CategoryService = Depends(get_category_service),
):
    """Create a new category"""
    try:
        return await category_service.create_category(category_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/category/{category_id}", response_model=CategorySchema, tags=["categories"]
)
async def get_category_by_id(
    category_id: str, category_service: CategoryService = Depends(get_category_service)
):
    """Get category by id"""
    try:
        return await category_service.get_category_by_id(category_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.put(
    "/category/{category_id}", response_model=CategorySchema, tags=["categories"]
)
async def update_category(
    category_id: str,
    category_update_data: CategoryCreateSchema,
    category_service: CategoryService = Depends(get_category_service),
):
    """Update category by id"""
    try:
        return await category_service.update_category(category_id, category_update_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.delete(
    "/category/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["categories"],
)
async def delete_category(
    category_id: str, category_service: CategoryService = Depends(get_category_service)
):
    """Delete category by id"""
    try:
        result = await category_service.delete_category(category_id)
        if not result:
            raise NotFoundError(f"Category with id {category_id} not found")
        return {"detail": "Category deleted successfully"}
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/category/", response_model=List[CategorySchema], tags=["categories"]
)
async def get_all_categories(
    category_service: CategoryService = Depends(get_category_service),
):
    """Get all categories"""
    try:
        return await category_service.get_all_categories()
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.post(
    "/subcategory/",
    response_model=SubCategorySchema,
    status_code=status.HTTP_201_CREATED,
    tags=["sub-categories"],
)
async def create_sub_category(
    sub_category_data: SubCategoryCreateSchema,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Create a new sub-category"""
    try:
        return await sub_category_service.create_sub_category(sub_category_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/subcategory/{sub_category_id}",
    response_model=SubCategorySchema,
    tags=["sub-categories"],
)
async def get_sub_category_by_id(
    sub_category_id: str,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Get sub-category by id"""
    try:
        return await sub_category_service.get_sub_category_by_id(sub_category_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.put(
    "/subcategory/{sub_category_id}",
    response_model=SubCategorySchema,
    tags=["sub-categories"],
)
async def update_sub_category(
    sub_category_id: str,
    sub_category_update_data: SubCategoryCreateSchema,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Update sub-category by id"""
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
    "/subcategory/{sub_category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["sub-categories"],
)
async def delete_sub_category(
    sub_category_id: str,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Delete sub-category by id"""
    try:
        result = await sub_category_service.delete_sub_category(sub_category_id)
        if not result:
            raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
        return {"detail": "Sub-category deleted successfully"}
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/sub-category/{category_id}",
    response_model=List[SubCategorySchema],
    status_code=status.HTTP_200_OK,
    tags=["sub-categories"],
)
async def get_subcategories_by_category_id(
    category_id: str,
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Get all sub-categories by category id"""
    try:
        return await sub_category_service.get_sub_category_by_id(category_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@masters_router.get(
    "/subcategory/", response_model=List[SubCategorySchema], tags=["categories"]
)
async def get_all_categories(
    sub_category_service: SubCategoryService = Depends(get_sub_category_service),
):
    """Get all categories"""
    try:
        return await sub_category_service.get_all_subcategories()
    except DatabaseError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )