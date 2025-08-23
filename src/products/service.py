from .schemas import ProductCreateSchema,ProductImageCreateSchema,ProductVariantCreateSchema,ProductResponseSchema,ProductImageResponseSchema,ProductVariantResponseSchema
from src.exceptions.custom_exceptions import DatabaseError,NotFoundError,DuplicateError,ValidationError
from .repository import ProductRepository,ProductVariantRepository
from typing import List,Optional,Dict,Any
import logging

class ProductService:
    def __init__(self):
        self.repository = ProductRepository()
        self.logger  = logging.getLogger(__name__)
        
        
    async def create_product(self,product_data:ProductCreateSchema)->ProductResponseSchema:
        """ create product schema"""
        try:
            product = await self.repository.create_product(product_data.model_dump())
            return ProductResponseSchema(**product.model_dump())
        except Exception as e:
            print(f"Error in create product service : {e}")
            raise
        
    async def get_product_by_id(self,product_id:str)->ProductResponseSchema:
        """get product by id"""
        try:
            product = await self.repository.get_product_by_id(product_id)
            if not product:
                raise NotFoundError(f"Product with id {product_id} not found")
            return ProductResponseSchema(**product.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Product not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving product: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product: {str(e)}")
        
    async def update_product(self,product_id:str,product_update_data:ProductCreateSchema)->Optional[ProductResponseSchema]:
        """update product by id"""
        try:
            product_data = product_update_data.model_dump(exclude_unset=True)
            updated_product = await self.repository.update_product(product_id, product_data)
            if not updated_product:
                raise NotFoundError(f"Product with id {product_id} not found")
            return ProductResponseSchema(**updated_product.model_dump())
        except NotFoundError as e:
            print(f"Product not found: {str(e)}")
            raise
        except Exception as e:
            print(f"Error updating product: {str(e)}")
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
        """Get all products with pagination"""
        try:
            products = await self.repository.get_all_products(skip=skip, limit=limit)
            return [ProductResponseSchema(**product.model_dump()) for product in products]
        except Exception as e:
            self.logger.error(f"Error retrieving products: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products: {str(e)}")
    
    async def get_product_by_category(self,category_id: str, skip: int = 0, limit: int = 10) -> List[ProductResponseSchema]:
        """Get products by category id with pagination"""
        try:
            products = await self.repository.get_products_by_category(category_id, skip=skip, limit=limit)
            return [ProductResponseSchema(**product.model_dump()) for product in products]
        except Exception as e:
            self.logger.error(f"Error retrieving products by category {category_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by category: {str(e)}")
        
    async def get_product_by_subcategory(self,subcategory_id: str, skip: int = 0, limit: int = 10) -> List[ProductResponseSchema]:
        """Get products by subcategory id with pagination"""
        try:
            products = await self.repository.get_products_by_subcategory(subcategory_id, skip=skip, limit=limit)
            return [ProductResponseSchema(**product.model_dump()) for product in products]
        except Exception as e:
            self.logger.error(f"Error retrieving products by subcategory {subcategory_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by subcategory: {str(e)}")
        
        
        
class ProductVariantService:
    def __init__(self):
        self.repository = ProductVariantRepository()
        self.logger = logging.getLogger(__name__)
        
    async def create_variant(self, variant_data: ProductVariantCreateSchema) -> ProductVariantResponseSchema:
        """Create a new product variant"""
        try:
            variant = await self.repository.create_product_variant(variant_data.model_dump())
            return ProductVariantResponseSchema(**variant)
        except Exception as e:
            self.logger.error(f"Error in create_variant service: {str(e)}")
            raise DatabaseError(f"Failed to create product variant: {str(e)}")
             
    async def get_variant_by_id(self, variant_id: str) -> ProductVariantResponseSchema:
        """get variant by id"""
        try:
            variant = await self.repository.get_product_variant_by_id(variant_id)
            if not variant:
                raise NotFoundError(f"Variant with id {variant_id} not found")
            return ProductVariantResponseSchema(**variant.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Variant not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving variant: {str(e)}")
            raise DatabaseError(f"Failed to retrieve variant: {str(e)}")
        
    async def update_variant(self, variant_id: str, variant_update_data: ProductVariantCreateSchema) -> Optional[ProductVariantResponseSchema]:
        """update product variant by id"""
        try:
            variant_data = variant_update_data.model_dump(exclude_unset=True)
            updated_variant = await self.repository.update_product_variant(variant_id, variant_data)
            if not updated_variant:
                raise NotFoundError(f"Variant with id {variant_id} not found")
            return ProductVariantResponseSchema(**updated_variant.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Variant not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating variant: {str(e)}")
            raise DatabaseError(f"Failed to update variant: {str(e)}")
        
    async def delete_variant(self, variant_id: str) -> bool:
        """Delete product variant by id"""
        try:
            result = await self.repository.delete_product_variant(variant_id)
            if not result:
                raise NotFoundError(f"Variant with id {variant_id} not found")
            return True
        except NotFoundError as e:
            self.logger.error(f"Variant not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error deleting variant: {str(e)}")
            raise DatabaseError(f"Failed to delete variant: {str(e)}")
        
    async def get_varaint_by_product_id(self, product_id: str, skip: int = 0, limit: int = 10) -> List[ProductVariantResponseSchema]:
        """Get variants by product id with pagination"""
        try:
            variants = await self.repository.get_variant_by_product_id(product_id, skip=skip, limit=limit)
            return [ProductVariantResponseSchema(**variant.model_dump()) for variant in variants]
        except Exception as e:
            self.logger.error(f"Error retrieving variants for product {product_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve variants for product: {str(e)}")