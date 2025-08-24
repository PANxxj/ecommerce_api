from typing import Dict, Any, List, Optional, TypeVar, Generic
from pydantic import BaseModel, Field
from motor.motor_asyncio import AsyncIOMotorCollection
import math
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


class PaginationParams(BaseModel):
    """Standard pagination parameters"""
    page: int = Field(default=1, ge=1, description="Page number (starts from 1)")
    limit: int = Field(default=20, ge=1, le=100, description="Number of items per page")
    skip: Optional[int] = Field(None, description="Number of items to skip (auto-calculated if not provided)")
    
    def model_post_init(self, __context):
        """Calculate skip if not provided"""
        if self.skip is None:
            self.skip = (self.page - 1) * self.limit


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response"""
    items: List[T] = Field(description="List of items for current page")
    total_count: int = Field(description="Total number of items")
    page: int = Field(description="Current page number")
    per_page: int = Field(description="Items per page")
    total_pages: int = Field(description="Total number of pages")
    has_next: bool = Field(description="Whether there are more pages")
    has_prev: bool = Field(description="Whether there are previous pages")
    
    @classmethod
    def create(
        cls,
        items: List[T],
        total_count: int,
        page: int,
        per_page: int
    ) -> "PaginatedResponse[T]":
        """Create paginated response with calculated fields"""
        total_pages = math.ceil(total_count / per_page) if per_page > 0 else 0
        
        return cls(
            items=items,
            total_count=total_count,
            page=page,
            per_page=per_page,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )


class SearchParams(BaseModel):
    """Standard search parameters"""
    q: Optional[str] = Field(None, description="Search query")
    sort_by: Optional[str] = Field("created_at", description="Field to sort by")
    sort_order: Optional[str] = Field("desc", description="Sort order: asc or desc")
    
    def get_sort_direction(self) -> int:
        """Get MongoDB sort direction"""
        return -1 if self.sort_order.lower() == "desc" else 1


class FilterParams(BaseModel):
    """Base class for filter parameters"""
    created_from: Optional[str] = Field(None, description="Filter from date (ISO format)")
    created_to: Optional[str] = Field(None, description="Filter to date (ISO format)")
    is_active: Optional[bool] = Field(None, description="Filter by active status")


async def paginate_collection(
    collection: AsyncIOMotorCollection,
    filter_query: Dict[str, Any],
    pagination: PaginationParams,
    sort_fields: Optional[List[tuple]] = None,
    pipeline: Optional[List[Dict[str, Any]]] = None
) -> tuple[List[Dict[str, Any]], int]:
    """
    Generic pagination helper for MongoDB collections
    
    Args:
        collection: MongoDB collection
        filter_query: Query filter
        pagination: Pagination parameters
        sort_fields: List of (field, direction) tuples for sorting
        pipeline: Optional aggregation pipeline
    
    Returns:
        Tuple of (items, total_count)
    """
    try:
        # Get total count
        if pipeline:
            # Count with aggregation pipeline
            count_pipeline = pipeline.copy()
            count_pipeline.append({"$count": "total"})
            count_result = await collection.aggregate(count_pipeline).to_list(1)
            total_count = count_result[0]["total"] if count_result else 0
        else:
            # Simple count
            total_count = await collection.count_documents(filter_query)
        
        # Get paginated items
        if pipeline:
            # Add pagination stages to pipeline
            if sort_fields:
                pipeline.append({"$sort": dict(sort_fields)})
            pipeline.extend([
                {"$skip": pagination.skip},
                {"$limit": pagination.limit}
            ])
            cursor = collection.aggregate(pipeline)
        else:
            # Simple query with pagination
            cursor = collection.find(filter_query)
            if sort_fields:
                cursor = cursor.sort(sort_fields)
            cursor = cursor.skip(pagination.skip).limit(pagination.limit)
        
        items = await cursor.to_list(length=pagination.limit)
        
        return items, total_count
        
    except Exception as e:
        logger.error(f"Error in paginate_collection: {str(e)}")
        raise


def build_text_search_query(
    search_term: Optional[str],
    search_fields: List[str],
    base_filter: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Build MongoDB text search query
    
    Args:
        search_term: Search term
        search_fields: Fields to search in
        base_filter: Base filter to combine with search
    
    Returns:
        MongoDB query
    """
    query = base_filter or {}
    
    if search_term:
        # Try text search first (if text index exists)
        text_query = {"$text": {"$search": search_term}}
        
        # Fallback to regex search on specific fields
        regex_query = {
            "$or": [
                {field: {"$regex": search_term, "$options": "i"}}
                for field in search_fields
            ]
        }
        
        # Combine with base filter
        if base_filter:
            query = {
                "$and": [
                    base_filter,
                    {"$or": [text_query, regex_query]}
                ]
            }
        else:
            query = {"$or": [text_query, regex_query]}
    
    return query


def build_date_range_filter(
    date_from: Optional[str],
    date_to: Optional[str],
    date_field: str = "created_at"
) -> Dict[str, Any]:
    """
    Build date range filter
    
    Args:
        date_from: Start date (ISO format)
        date_to: End date (ISO format)  
        date_field: Field name for date filtering
    
    Returns:
        MongoDB date range query
    """
    filter_query = {}
    
    if date_from or date_to:
        date_filter = {}
        
        if date_from:
            from datetime import datetime
            try:
                start_date = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
                date_filter["$gte"] = start_date
            except ValueError:
                logger.warning(f"Invalid date format for date_from: {date_from}")
        
        if date_to:
            from datetime import datetime
            try:
                end_date = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
                date_filter["$lte"] = end_date
            except ValueError:
                logger.warning(f"Invalid date format for date_to: {date_to}")
        
        if date_filter:
            filter_query[date_field] = date_filter
    
    return filter_query


def combine_filters(*filters: Dict[str, Any]) -> Dict[str, Any]:
    """
    Combine multiple filter dictionaries
    
    Args:
        *filters: Variable number of filter dictionaries
    
    Returns:
        Combined filter dictionary
    """
    combined = {}
    
    for filter_dict in filters:
        if filter_dict:
            combined.update(filter_dict)
    
    return combined