from .schemas import ProductCreateSchema,ProductImageCreateSchema,ProductVariantCreateSchema,ProductResponseSchema,ProductImageResponseSchema,ProductVariantResponseSchema
from src.exceptions.custom_exceptions import DatabaseError,NotFoundError,DuplicateError,ValidationError
from .repository import ProductRepository,ProductVariantRepository,ProductImageRepository
from .models_new import Product, ProductVariant, ProductImage
from typing import List,Optional,Dict,Any
from decimal import Decimal
import logging

class ProductService:
    def __init__(self):
        self.repository = ProductRepository()
        self.logger = logging.getLogger(__name__)
        
        
    async def create_product(self, product_data: ProductCreateSchema) -> ProductResponseSchema:
        """Create a new product with comprehensive validation"""
        try:
            product = await self.repository.create_product(product_data.model_dump())
            return self._convert_product_to_response_schema(product)
        except DuplicateError as e:
            self.logger.error(f"Duplicate product creation attempt: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error in create product service: {str(e)}")
            raise DatabaseError(f"Failed to create product: {str(e)}")
        
    async def get_product_by_id(self, product_id: str) -> ProductResponseSchema:
        """Get product by id with comprehensive error handling"""
        try:
            product = await self.repository.get_product_by_id(product_id)
            if not product:
                raise NotFoundError(f"Product with id {product_id} not found")
            return self._convert_product_to_response_schema(product)
        except NotFoundError as e:
            self.logger.error(f"Product not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving product: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product: {str(e)}")
        
    async def update_product(self, product_id: str, product_update_data: ProductCreateSchema) -> Optional[ProductResponseSchema]:
        """Update product by id with comprehensive validation"""
        try:
            product_data = product_update_data.model_dump(exclude_unset=True)
            updated_product = await self.repository.update_product(product_id, product_data)
            if not updated_product:
                raise NotFoundError(f"Product with id {product_id} not found")
            return self._convert_product_to_response_schema(updated_product)
        except NotFoundError as e:
            self.logger.error(f"Product not found: {str(e)}")
            raise
        except DuplicateError as e:
            self.logger.error(f"Duplicate constraint violation: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating product: {str(e)}")
            raise DatabaseError(f"Failed to update product: {str(e)}")
        
    async def delete_product(self, product_id: str) -> bool:
        """Delete product by id"""
        try:
            result = await self.repository.delete_product(product_id)
            if not result:
                raise NotFoundError(f"Product with id {product_id} not found")
            return True
        except NotFoundError as e:
            self.logger.error(f"Product not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error deleting product: {str(e)}")
            raise DatabaseError(f"Failed to delete product: {str(e)}")
        
    async def get_all_products(self, skip: int = 0, limit: int = 10) -> List[ProductResponseSchema]:
        """Get all products with pagination and proper conversion"""
        try:
            products = await self.repository.get_all_products(skip=skip, limit=limit)
            return [self._convert_product_to_response_schema(product) for product in products]
        except Exception as e:
            self.logger.error(f"Error retrieving products: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products: {str(e)}")
    
    async def get_product_by_category(self, category_id: str, skip: int = 0, limit: int = 10) -> List[ProductResponseSchema]:
        """Get products by category id with pagination and proper conversion"""
        try:
            products = await self.repository.get_products_by_category(category_id, skip=skip, limit=limit)
            return [self._convert_product_to_response_schema(product) for product in products]
        except ValidationError as e:
            self.logger.error(f"Invalid category ID: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving products by category {category_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by category: {str(e)}")
        
    async def get_product_by_subcategory(self, subcategory_id: str, skip: int = 0, limit: int = 10) -> List[ProductResponseSchema]:
        """Get products by subcategory id with pagination and proper conversion"""
        try:
            products = await self.repository.get_products_by_subcategory(subcategory_id, skip=skip, limit=limit)
            return [self._convert_product_to_response_schema(product) for product in products]
        except ValidationError as e:
            self.logger.error(f"Invalid subcategory ID: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving products by subcategory {subcategory_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by subcategory: {str(e)}")
    async def get_product_by_slug(self, slug: str) -> ProductResponseSchema:
        """Get product by SEO slug for SEO-friendly URLs"""
        try:
            product = await self.repository.get_product_by_slug(slug)
            if not product:
                raise NotFoundError(f"Product with slug '{slug}' not found")
            return self._convert_product_to_response_schema(product)
        except NotFoundError as e:
            self.logger.error(f"Product not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving product by slug: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product: {str(e)}")
    
    async def search_products(
        self, 
        query: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Advanced product search with filtering and sorting"""
        try:
            search_result = await self.repository.search_products(
                query=query,
                filters=filters,
                sort_by=sort_by,
                sort_order=sort_order,
                skip=skip,
                limit=limit
            )
            
            # Convert products to response schemas
            search_result["products"] = [
                self._convert_product_to_response_schema(product) 
                for product in search_result["products"]
            ]
            
            return search_result
        except Exception as e:
            self.logger.error(f"Error searching products: {str(e)}")
            raise DatabaseError(f"Failed to search products: {str(e)}")
    
    def _convert_product_to_response_schema(self, product: Product) -> ProductResponseSchema:
        """Convert Product model to ProductResponseSchema with proper field mapping"""
        try:
            # Map the complex Product model to the simple response schema
            product_dict = product.model_dump()
            
            # Convert ObjectId to string for the response schema
            response_data = {
                "id": str(product_dict.get("id", product_dict.get("_id"))),
                "name": product_dict.get("name", ""),
                "description": product_dict.get("description"),
                "category_ids": [str(cat_id) for cat_id in product_dict.get("category_ids", [])],
                "sub_category_ids": [str(subcat_id) for subcat_id in product_dict.get("sub_category_ids", [])],
                "created_at": product_dict.get("created_at"),
                "updated_at": product_dict.get("updated_at")
            }
            
            return ProductResponseSchema(**response_data)
        except Exception as e:
            self.logger.error(f"Error converting product to response schema: {str(e)}")
            raise ValidationError(f"Failed to convert product data: {str(e)}")
        
class ProductVariantService:
    def __init__(self):
        self.repository = ProductVariantRepository()
        self.logger = logging.getLogger(__name__)
        
    async def create_variant(self, variant_data: ProductVariantCreateSchema) -> ProductVariantResponseSchema:
        """Create a new product variant with comprehensive validation"""
        try:
            variant = await self.repository.create_variant(variant_data.model_dump())
            return self._convert_variant_to_response_schema(variant)
        except DuplicateError as e:
            self.logger.error(f"Duplicate variant creation attempt: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error in create_variant service: {str(e)}")
            raise DatabaseError(f"Failed to create product variant: {str(e)}")
             
    async def get_variant_by_id(self, variant_id: str) -> ProductVariantResponseSchema:
        """Get variant by id with proper conversion"""
        try:
            variant = await self.repository.get_variant_by_id(variant_id)
            if not variant:
                raise NotFoundError(f"Variant with id {variant_id} not found")
            return self._convert_variant_to_response_schema(variant)
        except NotFoundError as e:
            self.logger.error(f"Variant not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving variant: {str(e)}")
            raise DatabaseError(f"Failed to retrieve variant: {str(e)}")
        
    async def update_variant(self, variant_id: str, variant_update_data: ProductVariantCreateSchema) -> Optional[ProductVariantResponseSchema]:
        """Update product variant by id with proper conversion"""
        try:
            variant_data = variant_update_data.model_dump(exclude_unset=True)
            updated_variant = await self.repository.update_variant(variant_id, variant_data)
            if not updated_variant:
                raise NotFoundError(f"Variant with id {variant_id} not found")
            return self._convert_variant_to_response_schema(updated_variant)
        except NotFoundError as e:
            self.logger.error(f"Variant not found: {str(e)}")
            raise
        except DuplicateError as e:
            self.logger.error(f"Duplicate constraint violation: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating variant: {str(e)}")
            raise DatabaseError(f"Failed to update variant: {str(e)}")
        
    async def delete_variant(self, variant_id: str) -> bool:
        """Delete product variant by id"""
        try:
            result = await self.repository.delete_variant(variant_id)
            if not result:
                raise NotFoundError(f"Variant with id {variant_id} not found")
            return True
        except NotFoundError as e:
            self.logger.error(f"Variant not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error deleting variant: {str(e)}")
            raise DatabaseError(f"Failed to delete variant: {str(e)}")
        
    async def get_variants_by_product_id(self, product_id: str, skip: int = 0, limit: int = 10) -> List[ProductVariantResponseSchema]:
        """Get variants by product id with pagination and proper conversion"""
        try:
            variants = await self.repository.get_variants_by_product_id(product_id, skip=skip, limit=limit)
            return [self._convert_variant_to_response_schema(variant) for variant in variants]
        except ValidationError as e:
            self.logger.error(f"Invalid product ID: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving variants for product {product_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve variants for product: {str(e)}")
    
    def _convert_variant_to_response_schema(self, variant: ProductVariant) -> ProductVariantResponseSchema:
        """Convert ProductVariant model to ProductVariantResponseSchema with proper field mapping"""
        try:
            # Map the complex ProductVariant model to the simple response schema
            variant_dict = variant.model_dump()
            
            # Convert ObjectId to string and handle the field mapping
            response_data = {
                "id": str(variant_dict.get("id", variant_dict.get("_id"))),
                "product_id": str(variant_dict.get("product_id")),
                "variant_name": variant_dict.get("variant_name", ""),
                "price": float(variant_dict.get("pricing", {}).get("base_price", variant_dict.get("price", 0))),
                "mrp": float(variant_dict.get("pricing", {}).get("mrp", variant_dict.get("mrp", 0))),
                "sku": variant_dict.get("sku"),
                "stock": variant_dict.get("inventory", {}).get("stock_quantity", variant_dict.get("stock", 0)),
                "unit": variant_dict.get("unit"),
                "discount": variant_dict.get("discount", 0.0),
                "dimension": variant_dict.get("dimension"),
                "attributes": variant_dict.get("attributes", {}),
                "created_at": variant_dict.get("created_at"),
                "updated_at": variant_dict.get("updated_at")
            }
            
            return ProductVariantResponseSchema(**response_data)
        except Exception as e:
            self.logger.error(f"Error converting variant to response schema: {str(e)}")
            raise ValidationError(f"Failed to convert variant data: {str(e)}")