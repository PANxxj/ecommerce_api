from .repository import CategoryRepository, SubCategoryRepository, BrandRepository
from .models import Category, SubCategory, Brand
from .schemas import (
    CategoryCreateRequest, CategoryUpdateRequest, CategoryResponse,
    SubCategoryCreateRequest, SubCategoryUpdateRequest, SubCategoryResponse,
    BrandCreateRequest, BrandUpdateRequest, BrandResponse,
    CategoryListResponse, SubCategoryListResponse, BrandListResponse
)
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
import logging  
from typing import Optional, List, Dict, Any


class CategoryService:
    """Service class for Category operations."""
    
    def __init__(self):
        self.repository = CategoryRepository()
        self.logger = logging.getLogger(__name__)

    async def create_category(self, category_data: CategoryCreateRequest) -> CategoryResponse:
        """Create a new category."""
        try:
            category_dict = category_data.model_dump(exclude_unset=True)
            created_category = await self.repository.create_category(category_dict)
            return CategoryResponse.model_validate(created_category.model_dump())
        except DuplicateError as e:
            self.logger.warning(f"Duplicate category creation attempt: {str(e)}")
            raise DuplicateError("Category with this name already exists")
        except Exception as e:
            self.logger.error(f"Error creating category: {str(e)}")
            raise DatabaseError(f"Failed to create category: {str(e)}")

    async def get_category_by_id(self, category_id: str) -> CategoryResponse:
        """Get category by ID."""
        try:
            category = await self.repository.get_category_by_id(category_id)
            if not category:
                raise NotFoundError(f"Category with id {category_id} not found")
            return CategoryResponse.model_validate(category.model_dump())
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve category: {str(e)}")
        
    async def update_category(self, category_id: str, category_update_data: CategoryUpdateRequest) -> CategoryResponse:
        """Update category by ID."""
        try:
            update_dict = category_update_data.model_dump(exclude_unset=True)
            updated_category = await self.repository.update_category(category_id, update_dict)
            if not updated_category:
                raise NotFoundError(f"Category with id {category_id} not found")
            return CategoryResponse.model_validate(updated_category.model_dump())
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error updating category: {str(e)}")
            raise DatabaseError(f"Failed to update category: {str(e)}")
        
    async def delete_category(self, category_id: str) -> bool:
        """Delete category by ID."""
        try:
            result = await self.repository.delete_category(category_id)
            if not result:
                raise NotFoundError(f"Category with id {category_id} not found")
            return True
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error deleting category: {str(e)}")
            raise DatabaseError(f"Failed to delete category: {str(e)}")
        
    async def get_all_categories(self, limit: int = 100, offset: int = 0, 
                               status: Optional[str] = None) -> List[CategoryResponse]:
        """Get all categories with pagination and filtering."""
        try:
            categories = await self.repository.get_all_categories(limit, offset, status)
            return [CategoryResponse.model_validate(cat.model_dump()) for cat in categories]
        except Exception as e:
            self.logger.error(f"Error retrieving categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve categories: {str(e)}")
    
    async def search_categories(self, query: str, limit: int = 20) -> List[CategoryResponse]:
        """Search categories by name and description."""
        try:
            categories = await self.repository.search_categories(query, limit)
            return [CategoryResponse.model_validate(cat.model_dump()) for cat in categories]
        except Exception as e:
            self.logger.error(f"Error searching categories: {str(e)}")
            raise DatabaseError(f"Failed to search categories: {str(e)}")
    
    async def get_categories_by_parent(self, parent_id: str) -> List[CategoryResponse]:
        """Get child categories of a parent category."""
        try:
            categories = await self.repository.get_categories_by_parent(parent_id)
            return [CategoryResponse.model_validate(cat.model_dump()) for cat in categories]
        except Exception as e:
            self.logger.error(f"Error retrieving child categories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve child categories: {str(e)}")


class SubCategoryService:
    """Service class for SubCategory operations."""
    
    def __init__(self):
        self.repository = SubCategoryRepository()
        self.logger = logging.getLogger(__name__)

    async def create_sub_category(self, sub_category_data: SubCategoryCreateRequest) -> SubCategoryResponse:
        """Create a new sub-category."""
        try:
            subcategory_dict = sub_category_data.model_dump(exclude_unset=True)
            created_subcategory = await self.repository.create_subcategory(subcategory_dict)
            return SubCategoryResponse.model_validate(created_subcategory.model_dump())
        except DuplicateError as e:
            self.logger.warning(f"Duplicate sub-category creation attempt: {str(e)}")
            raise DuplicateError("Sub-category with this name already exists")
        except Exception as e:
            self.logger.error(f"Error creating sub-category: {str(e)}")
            raise DatabaseError(f"Failed to create sub-category: {str(e)}")

    async def get_sub_category_by_id(self, sub_category_id: str) -> SubCategoryResponse:
        """Get sub-category by ID."""
        try:
            subcategory = await self.repository.get_subcategory_by_id(sub_category_id)
            if not subcategory:
                raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
            return SubCategoryResponse.model_validate(subcategory.model_dump())
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving sub-category: {str(e)}")
            raise DatabaseError(f"Failed to retrieve sub-category: {str(e)}")

    async def update_sub_category(self, sub_category_id: str, 
                                sub_category_update_data: SubCategoryUpdateRequest) -> SubCategoryResponse:
        """Update sub-category by ID."""
        try:
            update_dict = sub_category_update_data.model_dump(exclude_unset=True)
            updated_subcategory = await self.repository.update_subcategory(sub_category_id, update_dict)
            if not updated_subcategory:
                raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
            return SubCategoryResponse.model_validate(updated_subcategory.model_dump())
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error updating sub-category: {str(e)}")
            raise DatabaseError(f"Failed to update sub-category: {str(e)}")
        
    async def delete_sub_category(self, sub_category_id: str) -> bool:
        """Delete sub-category by ID."""
        try:
            result = await self.repository.delete_subcategory(sub_category_id)
            if not result:
                raise NotFoundError(f"Sub-category with id {sub_category_id} not found")
            return True
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error deleting sub-category: {str(e)}")
            raise DatabaseError(f"Failed to delete sub-category: {str(e)}")
        
    async def get_all_subcategories(self, limit: int = 100, offset: int = 0) -> List[SubCategoryResponse]:
        """Get all subcategories with pagination."""
        try:
            subcategories = await self.repository.get_all_subcategories(limit, offset)
            return [SubCategoryResponse.model_validate(subcat.model_dump()) for subcat in subcategories]
        except Exception as e:
            self.logger.error(f"Error retrieving subcategories: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategories: {str(e)}")
    
    async def get_subcategories_by_category_id(self, category_id: str) -> List[SubCategoryResponse]:
        """Get all subcategories for a given category ID."""
        try:
            subcategories = await self.repository.get_subcategories_by_category_id(category_id)
            return [SubCategoryResponse.model_validate(subcat.model_dump()) for subcat in subcategories]
        except Exception as e:
            self.logger.error(f"Error retrieving subcategories by category ID: {str(e)}")
            raise DatabaseError(f"Failed to retrieve subcategories by category ID: {str(e)}")


class BrandService:
    """Service class for Brand operations."""
    
    def __init__(self):
        self.repository = BrandRepository()
        self.logger = logging.getLogger(__name__)

    async def create_brand(self, brand_data: BrandCreateRequest) -> BrandResponse:
        """Create a new brand."""
        try:
            brand_dict = brand_data.model_dump(exclude_unset=True)
            created_brand = await self.repository.create_brand(brand_dict)
            return BrandResponse.model_validate(created_brand.model_dump())
        except DuplicateError as e:
            self.logger.warning(f"Duplicate brand creation attempt: {str(e)}")
            raise DuplicateError("Brand with this name already exists")
        except Exception as e:
            self.logger.error(f"Error creating brand: {str(e)}")
            raise DatabaseError(f"Failed to create brand: {str(e)}")

    async def get_brand_by_id(self, brand_id: str) -> BrandResponse:
        """Get brand by ID."""
        try:
            brand = await self.repository.get_brand_by_id(brand_id)
            if not brand:
                raise NotFoundError(f"Brand with id {brand_id} not found")
            return BrandResponse.model_validate(brand.model_dump())
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error retrieving brand: {str(e)}")
            raise DatabaseError(f"Failed to retrieve brand: {str(e)}")
        
    async def update_brand(self, brand_id: str, brand_update_data: BrandUpdateRequest) -> BrandResponse:
        """Update brand by ID."""
        try:
            update_dict = brand_update_data.model_dump(exclude_unset=True)
            updated_brand = await self.repository.update_brand(brand_id, update_dict)
            if not updated_brand:
                raise NotFoundError(f"Brand with id {brand_id} not found")
            return BrandResponse.model_validate(updated_brand.model_dump())
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error updating brand: {str(e)}")
            raise DatabaseError(f"Failed to update brand: {str(e)}")
        
    async def delete_brand(self, brand_id: str) -> bool:
        """Delete brand by ID."""
        try:
            result = await self.repository.delete_brand(brand_id)
            if not result:
                raise NotFoundError(f"Brand with id {brand_id} not found")
            return True
        except NotFoundError:
            raise
        except Exception as e:
            self.logger.error(f"Error deleting brand: {str(e)}")
            raise DatabaseError(f"Failed to delete brand: {str(e)}")
        
    async def get_all_brands(self, limit: int = 100, offset: int = 0) -> List[BrandResponse]:
        """Get all brands with pagination."""
        try:
            brands = await self.repository.get_all_brands(limit, offset)
            return [BrandResponse.model_validate(brand.model_dump()) for brand in brands]
        except Exception as e:
            self.logger.error(f"Error retrieving brands: {str(e)}")
            raise DatabaseError(f"Failed to retrieve brands: {str(e)}")