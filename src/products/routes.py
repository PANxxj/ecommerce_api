from .service import ProductService, ProductVariantService
from .schemas import (
    ProductCreateSchema, ProductUpdateSchema, ProductResponseSchema, ProductSummarySchema,
    ProductVariantCreateSchema, ProductVariantUpdateSchema, ProductVariantResponseSchema,
    ProductImageCreateSchema, ProductImageResponseSchema,
    ProductSearchSchema, ProductAnalyticsSchema
)
from pydantic import BaseModel
from fastapi import status, Depends, APIRouter, HTTPException, Query
from typing import List
from src.exceptions.custom_exceptions import NotFoundError, DuplicateError
import logging

logger = logging.getLogger(__name__)

# Simple response schemas
class SuccessResponse(BaseModel):
    success: bool = True
    message: str

product_router = APIRouter(tags=["products"])


def get_product_service():
    return ProductService()


def get_product_variant_service():
    return ProductVariantService()


# ===== PRODUCT ROUTES =====

@product_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=ProductResponseSchema,
    summary="Create Product",
    description="Create a new product with comprehensive details",
    tags=["products"],
)
async def create_product(
    product_data: ProductCreateSchema,
    product_service: ProductService = Depends(get_product_service),
) -> ProductResponseSchema:
    """Create a new product."""
    try:
        return await product_service.create_product(product_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating product: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create product"
        )


@product_router.get(
    "/{product_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductResponseSchema,
    summary="Get Product by ID",
    description="Get a product by its unique identifier",
    tags=["products"],
)
async def get_product_by_id(
    product_id: str, 
    product_service: ProductService = Depends(get_product_service)
) -> ProductResponseSchema:
    """Get a product by ID."""
    try:
        return await product_service.get_product_by_id(product_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error retrieving product {product_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve product"
        )


@product_router.put(
    "/{product_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductResponseSchema,
    summary="Update Product",
    description="Update a product with new data",
    tags=["products"],
)
async def update_product(
    product_id: str,
    product_data: ProductUpdateSchema,
    product_service: ProductService = Depends(get_product_service),
) -> ProductResponseSchema:
    """Update a product."""
    try:
        return await product_service.update_product(product_id, product_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating product {product_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update product"
        )


@product_router.delete(
    "/{product_id}",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse,
    summary="Delete Product",
    description="Delete a product",
    tags=["products"],
)
async def delete_product(
    product_id: str, 
    product_service: ProductService = Depends(get_product_service)
) -> SuccessResponse:
    """Delete a product."""
    try:
        result = await product_service.delete_product(product_id)
        if not result:
            raise NotFoundError(f"Product with id {product_id} not found")
        return SuccessResponse(message="Product deleted successfully")
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting product {product_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete product"
        )


@product_router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=List[ProductResponseSchema],
    summary="Get All Products",
    description="Retrieve all products with pagination",
    tags=["products"],
)
async def get_all_products(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of items to return"),
    product_service: ProductService = Depends(get_product_service),
) -> List[ProductResponseSchema]:
    """Get all products with pagination."""
    try:
        return await product_service.get_all_products(skip, limit)
    except Exception as e:
        logger.error(f"Error retrieving all products: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve products"
        )


@product_router.get(
    "/category/{category_id}",
    status_code=status.HTTP_200_OK,
    response_model=List[ProductResponseSchema],
    summary="Get Products by Category",
    description="Retrieve products by category with pagination",
    tags=["products"],
)
async def get_products_by_category(
    category_id: str,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of items to return"),
    product_service: ProductService = Depends(get_product_service),
) -> List[ProductResponseSchema]:
    """Get products by category."""
    try:
        return await product_service.get_product_by_category(category_id, skip, limit)
    except Exception as e:
        logger.error(f"Error retrieving products for category {category_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve products by category"
        )


@product_router.get(
    "/subcategory/{subcategory_id}",
    status_code=status.HTTP_200_OK,
    response_model=List[ProductResponseSchema],
    summary="Get Products by Subcategory",
    description="Retrieve products by subcategory with pagination",
    tags=["products"],
)
async def get_products_by_subcategory(
    subcategory_id: str,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of items to return"),
    product_service: ProductService = Depends(get_product_service),
) -> List[ProductResponseSchema]:
    """Get products by subcategory."""
    try:
        return await product_service.get_product_by_subcategory(subcategory_id, skip, limit)
    except Exception as e:
        logger.error(f"Error retrieving products for subcategory {subcategory_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve products by subcategory"
        )


# ===== PRODUCT VARIANT ROUTES =====

@product_router.post(
    "/variants",
    status_code=status.HTTP_201_CREATED,
    response_model=ProductVariantResponseSchema,
    summary="Create Product Variant",
    description="Create a new product variant",
    tags=["product-variants"],
)
async def create_variant(
    variant_data: ProductVariantCreateSchema,
    product_variant_service: ProductVariantService = Depends(get_product_variant_service),
) -> ProductVariantResponseSchema:
    """Create a new product variant."""
    try:
        return await product_variant_service.create_variant(variant_data)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating variant: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create product variant"
        )


@product_router.get(
    "/variants/{variant_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductVariantResponseSchema,
    summary="Get Product Variant by ID",
    description="Retrieve a product variant by its unique identifier",
    tags=["product-variants"],
)
async def get_variant_by_id(
    variant_id: str,
    product_variant_service: ProductVariantService = Depends(get_product_variant_service),
) -> ProductVariantResponseSchema:
    """Get a product variant by ID."""
    try:
        return await product_variant_service.get_variant_by_id(variant_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error retrieving variant {variant_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve product variant"
        )


@product_router.put(
    "/variants/{variant_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductVariantResponseSchema,
    summary="Update Product Variant",
    description="Update a product variant with new data",
    tags=["product-variants"],
)
async def update_variant(
    variant_id: str,
    variant_update_data: ProductVariantUpdateSchema,
    product_variant_service: ProductVariantService = Depends(get_product_variant_service),
) -> ProductVariantResponseSchema:
    """Update a product variant."""
    try:
        return await product_variant_service.update_variant(variant_id, variant_update_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating variant {variant_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update product variant"
        )


@product_router.delete(
    "/variants/{variant_id}",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse,
    summary="Delete Product Variant",
    description="Delete a product variant",
    tags=["product-variants"],
)
async def delete_variant(
    variant_id: str,
    product_variant_service: ProductVariantService = Depends(get_product_variant_service),
) -> SuccessResponse:
    """Delete a product variant."""
    try:
        result = await product_variant_service.delete_variant(variant_id)
        if not result:
            raise NotFoundError(f"Product variant with id {variant_id} not found")
        return SuccessResponse(message="Product variant deleted successfully")
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting variant {variant_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete product variant"
        )


@product_router.get(
    "/{product_id}/variants",
    status_code=status.HTTP_200_OK,
    response_model=List[ProductVariantResponseSchema],
    summary="Get Product Variants",
    description="Retrieve all variants for a specific product",
    tags=["product-variants"],
)
async def get_product_variants_by_product_id(
    product_id: str,
    product_variant_service: ProductVariantService = Depends(get_product_variant_service),
) -> List[ProductVariantResponseSchema]:
    """Get all variants for a product."""
    try:
        return await product_variant_service.get_variants_by_product_id(product_id)
    except Exception as e:
        logger.error(f"Error retrieving variants for product {product_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve product variants"
        )