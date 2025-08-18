from .service import ProductService, ProductVariantService
from .schemas import (
    ProductCreateSchema,
    ProductResponseSchema,
    ProductVariantCreateSchema,
    ProductVariantResponseSchema,
)
from fastapi import status, Depends, APIRouter

product_router = APIRouter()


def get_product_service():
    return ProductService()


def get_product_variant_service():
    return ProductVariantService()


@product_router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=ProductResponseSchema,
    summary="Create Product",
    description="create a new product with the provided details",
    tags=["products"],
)
async def create_product(
    product_data: ProductCreateSchema,
    product_service: ProductService = Depends(get_product_service),
) -> ProductResponseSchema:
    return await product_service.create_product(product_data)


@product_router.get(
    "/{product_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductResponseSchema,
    summary="Get Product by ID",
    description="Get a product by its unique identifier",
    tags=["products"],
)
async def get_product_by_id(
    product_id: str, product_service: ProductService = Depends(get_product_service)
) -> ProductResponseSchema:
    return await product_service.get_product_by_id(product_id)


@product_router.put(
    "/{product_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductResponseSchema,
    summary="Update Product by ID",
    description="Update a product with the provided ID using the given data",
    tags=["products"],
)
async def update_product(
    product_id: str,
    product_data: ProductCreateSchema,
    product_service: ProductService = Depends(get_product_service),
) -> ProductResponseSchema:
    return await product_service.update_product(product_id, product_data)


@product_router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Product by ID",
    description="Delete a product with the provided ID",
    tags=["products"],
)
async def delete_product(
    product_id: str, product_service: ProductService = Depends(get_product_service)
):
    await product_service.delete_product(product_id)
    return {"detail": "Product deleted successfully"}


# @product_router.get("/{product_id}/variants",
#     status_code=status.HTTP_200_OK,
#     response_model=list[ProductVariantResponseSchema],
#     summary="Get Product Variants by Product ID",
#     description="Retrieve all variants for a product by its unique identifier")
# async def get_product_variants_by_product_id(
#     product_id: str,
#     product_variant_service: ProductVariantService = Depends(get_product_variant_service)
# ) -> list[ProductVariantResponseSchema]:
#     return await product_variant_service.get_variants_by_product_id(product_id)


@product_router.get(
    "/category/{category_id}",
    status_code=status.HTTP_200_OK,
    response_model=list[ProductResponseSchema],
    summary="Get Products by Category ID",
    description="Retrieve products by their category ID with pagination support",
    tags=["products"],
)
async def get_products_by_category(
    category_id: str,
    skip: int = 0,
    limit: int = 10,
    product_service: ProductService = Depends(get_product_service),
) -> list[ProductResponseSchema]:
    return await product_service.get_product_by_category(category_id, skip, limit)


@product_router.get(
    "/subcategory/{subcategory_id}",
    status_code=status.HTTP_200_OK,
    response_model=list[ProductResponseSchema],
    summary="Get Products by Subcategory ID",
    description="Retrieve products by their subcategory ID with pagination support",
    tags=["products"],
)
async def get_products_by_subcategory(
    subcategory_id: str,
    skip: int = 0,
    limit: int = 10,
    product_service: ProductService = Depends(get_product_service),
) -> list[ProductResponseSchema]:
    return await product_service.get_product_by_subcategory(subcategory_id, skip, limit)


""" Product Variant Endpoints """


@product_router.post(
    "/variants",
    status_code=status.HTTP_201_CREATED,
    response_model=ProductVariantResponseSchema,
    summary="Create Product Variant",
    description="Create a new product variant with the provided details",
    tags=["product variants"],
)
async def create_variant(
    variant_data: ProductVariantCreateSchema,
    product_variant_service: ProductVariantService = Depends(
        get_product_variant_service
    ),
) -> ProductVariantResponseSchema:
    return await product_variant_service.create_variant(variant_data)


@product_router.get(
    "/variants/{variant_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductVariantResponseSchema,
    summary="Get Product Variant by ID",
    description="Retrieve a product variant by its unique identifier",
    tags=["product variants"],
)
async def get_variant_by_id(
    variant_id: str,
    product_variant_service: ProductVariantService = Depends(
        get_product_variant_service
    ),
) -> ProductVariantResponseSchema:
    return await product_variant_service.get_variant_by_id(variant_id)


@product_router.put(
    "/variants/{variant_id}",
    status_code=status.HTTP_200_OK,
    response_model=ProductVariantResponseSchema,
    summary="Update Product Variant by ID",
    description="Update a product variant with the provided ID using the given data",
    tags=["product variants"],
)
async def update_variant(
    variant_id: str,
    variant_update_data: ProductVariantCreateSchema,
    product_variant_service: ProductVariantService = Depends(
        get_product_variant_service
    ),
) -> ProductVariantResponseSchema:
    return await product_variant_service.update_variant(variant_id, variant_update_data)


@product_router.delete(
    "/variants/{variant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Product Variant by ID",
    description="Delete a product variant with the provided ID",
    tags=["product variants"],
)
async def delete_variant(
    variant_id: str,
    product_variant_service: ProductVariantService = Depends(
        get_product_variant_service
    ),
):
    await product_variant_service.delete_variant(variant_id)
    return {"detail": "Product variant deleted successfully"}


@product_router.get(
    "/variants/product/{product_id}",
    status_code=status.HTTP_200_OK,
    response_model=list[ProductVariantResponseSchema],
    summary="Get Product Variants by Product ID",
    description="Retrieve all variants for a product by its unique identifier",
    tags=["product variants"],
)
async def get_product_variants_by_product_id(
    product_id: str,
    product_variant_service: ProductVariantService = Depends(
        get_product_variant_service
    ),
) -> list[ProductVariantResponseSchema]:
    return await product_variant_service.get_varaint_by_product_id(product_id)
