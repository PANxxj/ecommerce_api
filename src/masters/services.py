from .repository import CategoryRepository,SubCategoryRepository
from .models import Category, SubCategory
from .schemas import CategoryCreateSchema, SubCategoryCreateSchema, CategorySchema, SubCategorySchema
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
import logging  
from typing import Optional, List,Dict,Any

class CategoryService:
    def __init__(self):
        self.repository = CategoryRepository()
        self.logger = logging.getLogger(__name__)

    async def create_category(self, category_data: CategoryCreateSchema) -> CategorySchema:
        """Create a new category"""
        try:
            category = category_data.model_dump()
            created_category = await self.repository.create_category(category)
            return CategorySchema(**created_category.model_dump())
        except DuplicateError as e:
            self.logger.warning(f"Duplicate category creation attempt: {str(e)}")
            raise DuplicateError("Category with this name already exists")

    async def get_category_by_id(self, category_id: str) -> CategorySchema:
        """Get category by id"""
        try:
            category = await self.repository.get_category_by_id(category_id)
            if not category:
                raise NotFoundError(f"Category with id {category_id} not found")
            return CategorySchema(**category.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Category not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve category: {str(e)}")
        
    async def update_category(self, category_id: str, category_update_data:CategoryCreateSchema) -> Optional[CategorySchema]:
        """Update category by id"""
        try:
            category = category_update_data.model_dump(exclude_unset=True)
            updated_category = await self.repository.update_category(category_id, category)
            if not updated_category:
                raise NotFoundError(f"Category with id {category_id} not found")
            return CategorySchema(**updated_category.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Category not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating category: {str(e)}")
            raise DatabaseError(f"Failed to update category: {str(e)}")
        
    async def delete_category(self, category_id: str) -> bool:
        """Delete category by id"""
        try:
            result = await self.repository.delete_category(category_id)
            if not result:
                raise NotFoundError(f"Category with id {category_id} not found")
            return True
        except NotFoundError as e:  
            self.logger.error(f"Category not found: {str(e)}")
            raise
        except Exception as e:  
            self.logger.error(f"Error deleting category: {str(e)}")
            raise DatabaseError(f"Failed to delete category: {str(e)}") 
        
    async def get_all_categories(self) -> List[CategorySchema]:
        """Get all categories"""
        try:
            categories = await self.repository.get_all_categories()
            return [CategorySchema(**category.model_dump()) for category in categories]
        except Exception as e:
            self.logger.error(f"Error retrieving categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve categories: {str(e)}")
        

class SubCategoryService:
    def __init__(self):
        self.repository = SubCategoryRepository()
        self.logger = logging.getLogger(__name__)

    async def create_sub_category(self, sub_category_data: SubCategoryCreateSchema) -> SubCategorySchema:
        """Create a new sub-category"""
        try:
            sub_category = sub_category_data.model_dump()
            created_sub_category = await self.repository.create_subcategory(sub_category)
            return SubCategorySchema(**created_sub_category.model_dump())
        except DuplicateError as e:
            self.logger.warning(f"Duplicate sub-category creation attempt: {str(e)}")
            raise DuplicateError("Sub-category with this name already exists")

    async def get_sub_category_by_id(self, sub_category_id: str) -> SubCategorySchema:
        """Get sub-category by id"""
        try:
            sub_category = await self.repository.get_subcategories_by_category_id(sub_category_id)
            if not sub_category:
                raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
            return SubCategorySchema(**sub_category.model_dump())
        except NotFoundError as e:
            self.logger.error(f"Sub-category not found: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving sub-category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve sub-category: {str(e)}")

    async def update_sub_category(self, sub_category_id: str, sub_category_update_data: SubCategoryCreateSchema) -> Optional[SubCategorySchema]:
        """Update sub-category by id"""
        try:
            sub_category = sub_category_update_data.model_dump(exclude_unset=True)
            updated_sub_category = await self.repository.update_sub_category(sub_category_id, sub_category)
            if not updated_sub_category:
                raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
            return SubCategorySchema(**updated_sub_category.model_dump())
        except NotFoundError as e:  
            self.logger.error(f"Sub-category not found: {str(e)}")
            raise   
        except Exception as e:  
            self.logger.error(f"Error updating sub-category: {str(e)}")
            raise DatabaseError(f"Failed to update sub-category: {str(e)}") 
        
    async def delete_sub_category(self, sub_category_id: str) -> bool:
        """Delete sub-category by id"""
        try:
            result = await self.repository.delete_subcategory(sub_category_id)
            if not result:
                raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
            return True
        except NotFoundError as e:  
            self.logger.error(f"Sub-category not found: {str(e)}")
            raise
        except Exception as e:  
            self.logger.error(f"Error deleting sub-category: {str(e)}")
            raise DatabaseError(f"Failed to delete sub-category: {str(e)}")
        
    async def get_all_subcategories(self) -> List[SubCategorySchema]:
        """Get all categories"""
        try:
            categories = await self.repository.get_all_subcategories()
            return [SubCategorySchema(**category.model_dump()) for category in categories]
        except Exception as e:
            self.logger.error(f"Error retrieving categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve categories: {str(e)}")