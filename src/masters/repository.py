from .models import Category, SubCategory, Brand, Tag, Attribute
from src.helper import model_fuctions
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
import logging
from bson import ObjectId


class CategoryRepository:
    """Repository for Category operations."""
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
        self.logger = logging.getLogger(__name__)

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.categories
        return self._collection
    
    async def create_indexes(self):
        """Create database indexes for optimal performance."""
        try:
            await self.collection.create_index("name", unique=True)
            await self.collection.create_index("slug", unique=True)
            await self.collection.create_index("status")
            await self.collection.create_index("parent_category_id")
            await self.collection.create_index("is_featured")
            await self.collection.create_index("sort_order")
            await self.collection.create_index([("name", "text"), ("description", "text")])
            self.logger.info("Category indexes created successfully")
        except Exception as e:
            self.logger.error(f"Error creating category indexes: {str(e)}")
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    async def create_category(self, category_data: Dict[str, Any]) -> Category:
        """Create a new category."""
        try:
            now = datetime.utcnow()
            category_data.update({
                "created_at": now, 
                "updated_at": now,
                "is_active": True,
                "level": 0,
                "product_count": 0
            })
            
            # Convert parent_category_id to ObjectId if provided
            if category_data.get("parent_category_id"):
                category_data["parent_category_id"] = model_fuctions.PyObjectId(
                    category_data["parent_category_id"]
                )
                # Set level based on parent
                parent = await self.get_category_by_id(str(category_data["parent_category_id"]))
                if parent:
                    category_data["level"] = parent.level + 1
            
            result = await self.collection.insert_one(category_data)
            category_data["_id"] = result.inserted_id
            self.logger.info(f"Category created with ID: {result.inserted_id}")
            return Category(**category_data)
        except DuplicateError:
            self.logger.warning(f"Duplicate category creation attempt: {category_data.get('name')}")
            raise DuplicateError("Category with this name already exists")
        except Exception as e:
            self.logger.error(f"Error creating category: {str(e)}")
            raise DatabaseError(f"Failed to create category: {str(e)}")

    async def get_category_by_id(self, category_id: str) -> Optional[Category]:
        """Retrieve a category by its ID."""
        try:
            category = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(category_id), "is_active": True}
            )
            if not category:
                return None
            return Category(**category)
        except Exception as e:
            self.logger.error(f"Error retrieving category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve category: {str(e)}")

    async def get_all_categories(self, limit: int = 100, offset: int = 0, 
                               status: Optional[str] = None) -> List[Category]:
        """Retrieve all categories with pagination and filtering."""
        try:
            query = {"is_active": True}
            if status:
                query["status"] = status
                
            cursor = self.collection.find(query).sort("sort_order", 1).sort("name", 1)
            cursor = cursor.skip(offset).limit(limit)
            categories = await cursor.to_list(length=limit)
            return [Category(**cat) for cat in categories]
        except Exception as e:
            self.logger.error(f"Error retrieving categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve categories: {str(e)}")

    async def update_category(self, category_id: str, update_data: Dict[str, Any]) -> Optional[Category]:
        """Update an existing category."""
        try:
            update_data["updated_at"] = datetime.utcnow()
            
            # Convert parent_category_id to ObjectId if provided
            if "parent_category_id" in update_data and update_data["parent_category_id"]:
                update_data["parent_category_id"] = model_fuctions.PyObjectId(
                    update_data["parent_category_id"]
                )
            
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(category_id), "is_active": True}, 
                {"$set": update_data}
            )
            if result.modified_count == 0:
                return None
            
            updated_category = await self.get_category_by_id(category_id)
            self.logger.info(f"Category with ID {category_id} updated successfully")
            return updated_category
        except Exception as e:
            self.logger.error(f"Error updating category: {str(e)}")
            raise DatabaseError(f"Failed to update category: {str(e)}")

    async def delete_category(self, category_id: str) -> bool:
        """Soft delete a category by setting is_active to False."""
        try:
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(category_id), "is_active": True},
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
            )
            if result.modified_count == 0:
                return False
            self.logger.info(f"Category with ID {category_id} deleted successfully")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting category: {str(e)}")
            raise DatabaseError(f"Failed to delete category: {str(e)}")

    async def search_categories(self, query: str, limit: int = 20) -> List[Category]:
        """Search categories by name and description."""
        try:
            search_results = await self.collection.find(
                {
                    "$text": {"$search": query},
                    "is_active": True
                }
            ).limit(limit).to_list(length=limit)
            return [Category(**cat) for cat in search_results]
        except Exception as e:
            self.logger.error(f"Error searching categories: {str(e)}")
            raise DatabaseError(f"Failed to search categories: {str(e)}")

    async def get_categories_by_parent(self, parent_id: str) -> List[Category]:
        """Get all child categories of a parent category."""
        try:
            categories = await self.collection.find(
                {
                    "parent_category_id": model_fuctions.PyObjectId(parent_id),
                    "is_active": True
                }
            ).sort("sort_order", 1).to_list(length=100)
            return [Category(**cat) for cat in categories]
        except Exception as e:
            self.logger.error(f"Error retrieving child categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve child categories: {str(e)}")


class SubCategoryRepository:
    """Repository for SubCategory operations."""
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
        self.logger = logging.getLogger(__name__)

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.subcategories
        return self._collection
    
    async def create_indexes(self):
        """Create database indexes for optimal performance."""
        try:
            await self.collection.create_index("name", unique=True)
            await self.collection.create_index("slug", unique=True)
            await self.collection.create_index("status")
            await self.collection.create_index("category_ids")
            await self.collection.create_index("primary_category_id")
            await self.collection.create_index("is_featured")
            await self.collection.create_index("sort_order")
            await self.collection.create_index([("name", "text"), ("description", "text")])
            self.logger.info("SubCategory indexes created successfully")
        except Exception as e:
            self.logger.error(f"Error creating subcategory indexes: {str(e)}")
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    async def create_subcategory(self, subcategory_data: Dict[str, Any]) -> SubCategory:
        """Create a new subcategory."""
        try:
            now = datetime.utcnow()
            subcategory_data.update({
                "created_at": now, 
                "updated_at": now,
                "is_active": True,
                "product_count": 0
            })
            
            # Convert category IDs to ObjectIds
            if "category_ids" in subcategory_data:
                subcategory_data["category_ids"] = [
                    model_fuctions.PyObjectId(cat_id) for cat_id in subcategory_data["category_ids"]
                ]
            
            if "primary_category_id" in subcategory_data:
                subcategory_data["primary_category_id"] = model_fuctions.PyObjectId(
                    subcategory_data["primary_category_id"]
                )
            
            result = await self.collection.insert_one(subcategory_data)
            subcategory_data["_id"] = result.inserted_id
            self.logger.info(f"SubCategory created with ID: {result.inserted_id}")
            return SubCategory(**subcategory_data)
        except DuplicateError:
            self.logger.warning(f"Duplicate subcategory creation attempt: {subcategory_data.get('name')}")
            raise DuplicateError("SubCategory with this name already exists")
        except Exception as e:
            self.logger.error(f"Error creating subcategory: {str(e)}")
            raise DatabaseError(f"Failed to create subcategory: {str(e)}")

    async def get_subcategory_by_id(self, subcategory_id: str) -> Optional[SubCategory]:
        """Retrieve a subcategory by its ID."""
        try:
            subcategory = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(subcategory_id), "is_active": True}
            )
            if not subcategory:
                return None
            return SubCategory(**subcategory)
        except Exception as e:
            self.logger.error(f"Error retrieving subcategory: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategory: {str(e)}")

    async def get_all_subcategories(self, limit: int = 100, offset: int = 0) -> List[SubCategory]:
        """Retrieve all subcategories with pagination."""
        try:
            cursor = self.collection.find({"is_active": True}).sort("sort_order", 1).sort("name", 1)
            cursor = cursor.skip(offset).limit(limit)
            subcategories = await cursor.to_list(length=limit)
            return [SubCategory(**subcat) for subcat in subcategories]
        except Exception as e:
            self.logger.error(f"Error retrieving subcategories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategories: {str(e)}")

    async def update_subcategory(self, subcategory_id: str, update_data: Dict[str, Any]) -> Optional[SubCategory]:
        """Update an existing subcategory."""
        try:
            update_data["updated_at"] = datetime.utcnow()
            
            # Convert category IDs to ObjectIds if provided
            if "category_ids" in update_data:
                update_data["category_ids"] = [
                    model_fuctions.PyObjectId(cat_id) for cat_id in update_data["category_ids"]
                ]
            
            if "primary_category_id" in update_data:
                update_data["primary_category_id"] = model_fuctions.PyObjectId(
                    update_data["primary_category_id"]
                )
            
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(subcategory_id), "is_active": True}, 
                {"$set": update_data}
            )
            if result.modified_count == 0:
                return None
                
            updated_subcategory = await self.get_subcategory_by_id(subcategory_id)
            self.logger.info(f"SubCategory with ID {subcategory_id} updated successfully")
            return updated_subcategory
        except Exception as e:
            self.logger.error(f"Error updating subcategory: {str(e)}")
            raise DatabaseError(f"Failed to update subcategory: {str(e)}")

    async def delete_subcategory(self, subcategory_id: str) -> bool:
        """Soft delete a subcategory by setting is_active to False."""
        try:
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(subcategory_id), "is_active": True},
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
            )
            if result.modified_count == 0:
                return False
            self.logger.info(f"SubCategory with ID {subcategory_id} deleted successfully")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting subcategory: {str(e)}")
            raise DatabaseError(f"Failed to delete subcategory: {str(e)}")

    async def get_subcategories_by_category_id(self, category_id: str) -> List[SubCategory]:
        """Retrieve all subcategories for a given category ID."""
        try:
            subcategories = await self.collection.find(
                {
                    "category_ids": model_fuctions.PyObjectId(category_id),
                    "is_active": True
                }
            ).sort("sort_order", 1).to_list(length=100)
            return [SubCategory(**subcat) for subcat in subcategories]
        except Exception as e:
            self.logger.error(f"Error retrieving subcategories by category ID: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategories by category ID: {str(e)}")


class BrandRepository:
    """Repository for Brand operations."""
    
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None
        self.logger = logging.getLogger(__name__)

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.brands
        return self._collection
    
    async def create_indexes(self):
        """Create database indexes for optimal performance."""
        try:
            await self.collection.create_index("name", unique=True)
            await self.collection.create_index("slug", unique=True)
            await self.collection.create_index("status")
            await self.collection.create_index("is_verified")
            await self.collection.create_index("country")
            await self.collection.create_index([("name", "text"), ("description", "text")])
            self.logger.info("Brand indexes created successfully")
        except Exception as e:
            self.logger.error(f"Error creating brand indexes: {str(e)}")
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    async def create_brand(self, brand_data: Dict[str, Any]) -> Brand:
        """Create a new brand."""
        try:
            now = datetime.utcnow()
            brand_data.update({
                "created_at": now, 
                "updated_at": now,
                "is_active": True,
                "product_count": 0,
                "rating": 0.0
            })
            
            result = await self.collection.insert_one(brand_data)
            brand_data["_id"] = result.inserted_id
            self.logger.info(f"Brand created with ID: {result.inserted_id}")
            return Brand(**brand_data)
        except DuplicateError:
            self.logger.warning(f"Duplicate brand creation attempt: {brand_data.get('name')}")
            raise DuplicateError("Brand with this name already exists")
        except Exception as e:
            self.logger.error(f"Error creating brand: {str(e)}")
            raise DatabaseError(f"Failed to create brand: {str(e)}")

    async def get_brand_by_id(self, brand_id: str) -> Optional[Brand]:
        """Retrieve a brand by its ID."""
        try:
            brand = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(brand_id), "is_active": True}
            )
            if not brand:
                return None
            return Brand(**brand)
        except Exception as e:
            self.logger.error(f"Error retrieving brand: {str(e)}")
            raise DatabaseError(f"Failed to retrieve brand: {str(e)}")

    async def get_all_brands(self, limit: int = 100, offset: int = 0) -> List[Brand]:
        """Retrieve all brands with pagination."""
        try:
            cursor = self.collection.find({"is_active": True}).sort("name", 1)
            cursor = cursor.skip(offset).limit(limit)
            brands = await cursor.to_list(length=limit)
            return [Brand(**brand) for brand in brands]
        except Exception as e:
            self.logger.error(f"Error retrieving brands: {str(e)}")
            raise DatabaseError(f"Failed to retrieve brands: {str(e)}")

    async def update_brand(self, brand_id: str, update_data: Dict[str, Any]) -> Optional[Brand]:
        """Update an existing brand."""
        try:
            update_data["updated_at"] = datetime.utcnow()
            
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(brand_id), "is_active": True}, 
                {"$set": update_data}
            )
            if result.modified_count == 0:
                return None
                
            updated_brand = await self.get_brand_by_id(brand_id)
            self.logger.info(f"Brand with ID {brand_id} updated successfully")
            return updated_brand
        except Exception as e:
            self.logger.error(f"Error updating brand: {str(e)}")
            raise DatabaseError(f"Failed to update brand: {str(e)}")

    async def delete_brand(self, brand_id: str) -> bool:
        """Soft delete a brand by setting is_active to False."""
        try:
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(brand_id), "is_active": True},
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
            )
            if result.modified_count == 0:
                return False
            self.logger.info(f"Brand with ID {brand_id} deleted successfully")
            return True
        except Exception as e:
            self.logger.error(f"Error deleting brand: {str(e)}")
            raise DatabaseError(f"Failed to delete brand: {str(e)}")