from .models import  Product, ProductImage, ProductVariant
from src.helper import model_fuctions, base_models
from typing import List, Optional, Dict, Any
from datetime import datetime
from src.db.main import db
from motor.motor_asyncio import AsyncIOMotorCollection
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)


class ProductRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.products
        return self._collection

    async def create_product(self, product_data: Dict[str, Any]) -> Product:
        """Create a new product"""
        try:
            now = datetime.utcnow()
            product_data  = Product(**product_data).model_dump()
            # product_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(product_data)
            product_data["_id"] = result.inserted_id
            print(f"Product created with ID: {result.inserted_id}")
            return Product(**product_data)
        except DuplicateError:
            print(
                f"Attempt to create duplicate product with name: {product_data.get('name')}"
            )
            raise DuplicateError("Product with this name already exists")
        except Exception as e:
            print(f"Error creating product: {str(e)}")
            raise DatabaseError(f"Failed to create product: {str(e)}")

    async def get_product_by_id(self, product_id: str) -> Product:
        """Retrieve a product by its ID"""
        try:
            product = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(product_id)}
            )
            if not product:
                print(f"Product with ID {product_id} not found")
                raise NotFoundError(f"Product with ID {product_id} not found")
            return Product(**product)
        except Exception as e:
            print(f"Error retrieving product: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product: {str(e)}")

    async def update_product(
        self, product_id: str, product_data: Dict[str, Any]
    ) -> Product:
        """Update an existing product"""
        try:
            if not model_fuctions.PyObjectId.is_valid(product_id):
                raise ValidationError(f"Invalid product ID: {product_id}")
            product_data["updated_at"] = datetime.utcnow()
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(product_id)},
                {"$set": product_data},
                return_document=True,
            )
            if not result:
                print(f"Product with ID {product_id} not found")
                raise NotFoundError(f"Product with ID {product_id} not found")
            return Product(**result)
        except DuplicateError:
            print(
                f"Attempt to update product with duplicate name: {product_data.get('name')}"
            )
            raise DuplicateError("Product with this name already exists")
        except Exception as e:
            print(f"Error updating product: {str(e)}")
            raise DatabaseError(f"Failed to update product: {str(e)}")

    async def delete_product(self, product_id: str) -> bool:
        """Delete a product by its ID"""
        try:
            if not model_fuctions.PyObjectId.is_valid(product_id):
                raise ValidationError(f"Invalid product ID: {product_id}")
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(product_id)},
                {"$set": {"is_active": False}},
                return_document=True,
            )
            if not result:
                print(f"Product with ID {product_id} not found")
                raise NotFoundError(f"Product with ID {product_id} not found")
            return True
        except Exception as e:
            print(f"Error deleting product: {str(e)}")
            raise DatabaseError(f"Failed to delete product: {str(e)}")

    async def get_all_products(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """Retrieve all products with pagination"""
        try:
            cursor = self.collection.find({"is_active": True}).skip(skip).limit(limit)
            products = await cursor.to_list(length=limit)
            return [Product(**prod) for prod in products]
        except Exception as e:
            print(f"Error retrieving products: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products: {str(e)}")

    async def get_products_by_category(
        self, category_id: str, skip: int = 0, limit: int = 100
    ) -> List[Product]:
        """Retrieve products by category ID with pagination"""
        try:
            if not model_fuctions.PyObjectId.is_valid(category_id):
                raise ValidationError(f"Invalid category ID: {category_id}")
            prods= await self.collection.count_documents({})
            print('prods',prods)
            cursor = (
                self.collection.find(
                    {
                        "category_ids": category_id,
                        # "is_active": True,
                    }
                )
                .skip(skip)
                .limit(limit)
            )
            products = await cursor.to_list(length=limit)
            print("products",products)
            return [Product(**prod) for prod in products]
        except Exception as e:
            print(f"Error retrieving products by category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by category: {str(e)}")

    async def get_products_by_subcategory(
        self, subcategory_id: str, skip: int = 0, limit: int = 100
    ) -> List[Product]:
        """Retrieve products by subcategory ID with pagination"""
        try:
            if not model_fuctions.PyObjectId.is_valid(subcategory_id):
                raise ValidationError(f"Invalid subcategory ID: {subcategory_id}")
            cursor = (
                self.collection.find(
                    {
                        "sub_category_ids": subcategory_id,
                        # "is_active": True,
                    }
                )
                .skip(skip)
                .limit(limit)
            )
            products = await cursor.to_list(length=limit)
            return [Product(**prod) for prod in products]
        except Exception as e:
            print(f"Error retrieving products by subcategory: {str(e)}")
            raise DatabaseError(f"Failed to retrieve products by subcategory: {str(e)}")


class ProductImageRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.product_images
        return self._collection

    async def create_product_image(self, image_data: Dict[str, Any]) -> ProductImage:
        """Create a new product image"""
        try:
            now = datetime.utcnow()
            image_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(image_data)
            image_data["_id"] = result.inserted_id
            print(f"Product image created with ID: {result.inserted_id}")
            return ProductImage(**image_data)
        except DuplicateError:
            print(
                f"Attempt to create duplicate product image for product ID: {image_data.get('product_id')}"
            )
            raise DuplicateError("Product image for this product already exists")
        except Exception as e:
            print(f"Error creating product image: {str(e)}")
            raise DatabaseError(f"Failed to create product image: {str(e)}")


class ProductVariantRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.product_variants
        return self._collection

    async def create_product_variant(
        self, variant_data: Dict[str, Any]
    ) :
        """Create a new product variant"""
        try:
            now = datetime.utcnow()
            # variant_data.update({"created_at": now, "updated_at": now})
            # variant_data = variant_data
            variant_data = ProductVariant(**variant_data).model_dump()
            result = await self.collection.insert_one(variant_data)
            variant_data["_id"] = result.inserted_id
            print(f"Product variant created with ID: {result.inserted_id}")
            return variant_data
            # return ProductVariant(**variant_data)
        except DuplicateError:
            print(
                f"Attempt to create duplicate product variant for product ID: {variant_data.get('product_id')}"
            )
            raise DuplicateError("Product variant for this product already exists")
        except Exception as e:
            print(f"Error creating product variant: {str(e)}")
            raise DatabaseError(f"Failed to create product variant: {str(e)}")

    async def get_product_variant_by_id(self, variant_id: str) -> ProductVariant:
        """Retrieve a product variant by its ID"""
        try:
            if not model_fuctions.PyObjectId.is_valid(variant_id):
                raise ValidationError(f"Invalid product variant ID: {variant_id}")
            variant = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(variant_id)}
            )
            if not variant:
                print(f"Product variant with ID {variant_id} not found")
                raise NotFoundError(f"Product variant with ID {variant_id} not found")
            return ProductVariant(**variant)
        except Exception as e:
            print(f"Error retrieving product variant: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product variant: {str(e)}")

    async def update_product_variant(
        self, variant_id: str, variant_data: Dict[str, Any]
    ) -> Optional[ProductVariant]:
        """Update an existing product variant"""
        try:
            if not model_fuctions.PyObjectId.is_valid(variant_id):
                raise ValidationError(f"Invalid product variant ID: {variant_id}")
            variant_data["updated_at"] = datetime.utcnow()
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(variant_id)},
                {"$set": variant_data},
                return_document=True,
            )
            if not result:
                print(f"Product variant with ID {variant_id} not found")
                raise NotFoundError(f"Product variant with ID {variant_id} not found")
            return ProductVariant(**result)
        except DuplicateError:
            print(
                f"Attempt to update product variant with duplicate SKU: {variant_data.get('sku')}"
            )
            raise DuplicateError("Product variant with this SKU already exists")
        except Exception as e:
            print(f"Error updating product variant: {str(e)}")
            raise DatabaseError(f"Failed to update product variant: {str(e)}")

    async def delete_product_variant(self, variant_id: str) -> bool:
        """Delete a product variant by its ID"""
        try:
            if not model_fuctions.PyObjectId.is_valid(variant_id):
                raise ValidationError(f"Invalid product variant ID: {variant_id}")
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(variant_id)},
                {"$set": {"is_active": False}},
                return_document=True,
            )
            if not result:
                print(f"Product variant with ID {variant_id} not found")
                raise NotFoundError(f"Product variant with ID {variant_id} not found")
            return True
        except Exception as e:
            print(f"Error deleting product variant: {str(e)}")
            raise DatabaseError(f"Failed to delete product variant: {str(e)}")

    async def get_variant_by_product_id(
        self, product_id: str, skip: int = 0, limit: int = 100
    ) -> Optional[List[ProductVariant]]:
        """Retrieve all variants for a given product ID with pagination"""
        try:
            if not model_fuctions.PyObjectId.is_valid(product_id):
                raise ValidationError(f"Invalid product ID: {product_id}")
            cursor = (
                self.collection.find(
                    {
                        "product_id": product_id,
                        "is_active": True,
                    }
                )
                .skip(skip)
                .limit(limit)
            )
            variants = await cursor.to_list(length=limit)
            return [ProductVariant(**variant) for variant in variants]
        except Exception as e:
            print(f"Error retrieving product variants: {str(e)}")
            raise DatabaseError(f"Failed to retrieve product variants: {str(e)}")
