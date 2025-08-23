from .models import Category, SubCategory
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


class CategoryRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.categories
        return self._collection

    async def create_category(self, category_data: Dict[str, Any]) -> Category:
        """Create a new category"""
        try:
            now = datetime.utcnow()
            category_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(category_data)
            category_data["_id"] = result.inserted_id
            print(f"Category created with ID: {result.inserted_id}")
            return Category(**category_data)
        except DuplicateError:
            print(
                f"Attempt to create duplicate category with name: {category_data.get('name')}"
            )
            raise DuplicateError("Category with this name already exists")
        except Exception as e:
            print(f"Error creating category: {str(e)}")
            raise DatabaseError(f"Failed to create category: {str(e)}")

    async def get_category_by_id(self, category_id: str) -> Category:
        """Retrieve a category by its ID"""
        try:
            category = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(category_id)}
            )
            if not category:
                print(f"Category with ID {category_id} not found")
                raise NotFoundError(f"Category with ID {category_id} not found")
            return Category(**category)
        except NotFoundError as e:
            print(str(e))
            raise NotFoundError(str(e))
        except Exception as e:
            print(f"Error retrieving category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve category: {str(e)}")

    async def get_all_categories(
        self, limit: int = 100, offset: int = 0
    ) -> List[Category]:
        """Retrieve all categories with pagination"""
        try:
            cursor = self.collection.find().skip(offset).limit(limit)
            categories = await cursor.to_list(length=limit)
            return [Category(**cat) for cat in categories]
        except Exception as e:
            print(f"Error retrieving categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve categories: {str(e)}")

    async def update_category(
        self, category_id: str, update_data: Dict[str, Any]
    ) -> Category:
        """Update an existing category"""
        try:
            update_data["updated_at"] = datetime.utcnow()
            result = await self.collection.update_one(
                {"_id": model_fuctions.PyObjectId(category_id)}, {"$set": update_data}
            )
            if result.modified_count == 0:
                print(f"No changes made to category with ID {category_id}")
                raise NotFoundError(
                    f"Category with ID {category_id} not found or no changes made"
                )
            updated_category = await self.get_category_by_id(category_id)
            print(f"Category with ID {category_id} updated successfully")
            return updated_category
        except NotFoundError as e:
            print(str(e))
            raise NotFoundError(str(e))
        except Exception as e:
            print(f"Error updating category: {str(e)}")
            raise DatabaseError(f"Failed to update category: {str(e)}")

    async def delete_category(self, category_id: str) -> bool:
        """Delete a category by its ID"""
        try:
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(category_id)},
                {"$set": {"is_active": True}},
            )
            if not result:
                print(f"Category with ID {category_id} not found")
                raise NotFoundError(f"Category with ID {category_id} not found")
            print(f"Category with ID {category_id} deleted successfully")
            return True
        except NotFoundError as e:
            print(str(e))
            raise NotFoundError(str(e))
        except Exception as e:
            print(f"Error deleting category: {str(e)}")
            raise DatabaseError(f"Failed to delete category: {str(e)}")


class SubCategoryRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.subcategories
        return self._collection

    # def create_indexes(self):
    #     """Create database indexes for optimal performance"""
    #     try:
    #         self.category_collection.create_index("name", unique=True)
    #         self.category_collection.create_index("category_ids")
    #         self.subcategory_collection.create_index("sub_category_ids")
    #         self.collection.create_index("product_id")
    #         print("Database indexes created successfully")
    #     except Exception as e:
    #         print(f"Error creating indexes: {str(e)}")
    #         raise DatabaseError(f"Failed to create indexes: {str(e)}")

    async def create_subcategory(self, category_data: Dict[str, Any]) -> Category:
        """Create a new category"""
        try:
            now = datetime.utcnow()
            category_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(category_data)
            category_data["_id"] = result.inserted_id
            print(f"Category created with ID: {result.inserted_id}")
            return SubCategory(**category_data)
        except DuplicateError:
            print(
                f"Attempt to create duplicate category with name: {category_data.get('name')}"
            )
            raise DuplicateError("Category with this name already exists")
        except Exception as e:
            print(f"Error creating category: {str(e)}")
            raise DatabaseError(f"Failed to create category: {str(e)}")

    async def get_subcategory_by_id(self, subcategory_id: str) -> SubCategory:
        """Retrieve a subcategory by its ID"""
        try:
            subcategory = await self.collection.find_one(
                {"_id": model_fuctions.PyObjectId(subcategory_id)}
            )
            if not subcategory:
                print(f"SubCategory with ID {subcategory_id} not found")
                raise NotFoundError(f"SubCategory with ID {subcategory_id} not found")
            return SubCategory(**subcategory)
        except NotFoundError as e:
            print(str(e))
            raise NotFoundError(str(e))
        except Exception as e:
            print(f"Error retrieving subcategory: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategory: {str(e)}")

    async def get_all_subcategories(
        self, limit: int = 100, offset: int = 0
    ) -> List[SubCategory]:
        """Retrieve all subcategories with pagination"""
        try:
            cursor = self.collection.find().skip(offset).limit(limit)
            subcategories = await cursor.to_list(length=limit)
            return [SubCategory(**subcat) for subcat in subcategories]
        except Exception as e:
            print(f"Error retrieving subcategories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategories: {str(e)}")

    async def update_subcategory(
        self, subcategory_id: str, update_data: Dict[str, Any]
    ) -> SubCategory:
        """Update an existing subcategory"""
        try:
            update_data["updated_at"] = datetime.utcnow()
            result = await self.collection.update_one(
                {"_id": subcategory_id}, {"$set": update_data}
            )
            if result.modified_count == 0:
                print(f"No changes made to subcategory with ID {subcategory_id}")
                raise NotFoundError(
                    f"SubCategory with ID {subcategory_id} not found or no changes made"
                )
            updated_subcategory = await self.get_subcategory_by_id(subcategory_id)
            print(f"SubCategory with ID {subcategory_id} updated successfully")
            return updated_subcategory
        except NotFoundError as e:
            print(str(e))
            raise NotFoundError(str(e))
        except Exception as e:
            print(f"Error updating subcategory: {str(e)}")
            raise DatabaseError(f"Failed to update subcategory: {str(e)}")

    async def delete_subcategory(self, subcategory_id: str) -> bool:
        """Delete a subcategory by its ID"""
        try:
            result = await self.collection.find_one_and_update(
                {"_id": model_fuctions.PyObjectId(subcategory_id)},
                {"$set": {"is_active": True}},
            )
            if not result:
                print(f"SubCategory with ID {subcategory_id} not found")
                raise NotFoundError(f"SubCategory with ID {subcategory_id} not found")
            print(f"SubCategory with ID {subcategory_id} deleted successfully")
            return True
        except NotFoundError as e:
            print(str(e))
            raise NotFoundError(str(e))
        except Exception as e:
            print(f"Error deleting subcategory: {str(e)}")
            raise DatabaseError(f"Failed to delete subcategory: {str(e)}")

    async def get_subcategories_by_category_id(
        self, category_id: str
    ) -> List[SubCategory]:
        """Retrieve all subcategories for a given category ID"""
        try:
            cursor = await self.collection.find(
                {"category": model_fuctions.PyObjectId(category_id)}
            )
            subcategories = await cursor.to_list(length=100)
            return [SubCategory(**subcat) for subcat in subcategories]
        except Exception as e:
            print(f"Error retrieving subcategories by category ID: {str(e)}")
            raise DatabaseError(
                f"Failed to retrieve subcategories by category ID: {str(e)}"
            )
