from pydantic import BaseModel,Field
from typing import List,Optional,Dict,Any
from datetime import datetime
from bson import ObjectId
from src.helper.model_fuctions import PyObjectId
        
class ProductResponseSchema(BaseModel):
    id:str
    name : str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=500)
    category_ids: List[str] 
    sub_category_ids: List[str] 
    created_at: datetime 
    updated_at: datetime 
    
class ProductImageResponseSchema(BaseModel):
    id: str
    product_id: str 
    image_url: str = Field(..., min_length=3, max_length=500)
    is_primary: bool = True
    created_at: datetime 
    updated_at: datetime 
    
class ProductVariantResponseSchema(BaseModel):
    id : PyObjectId
    product_id: str = Field(..., alias="product_id")
    variant_name: str = Field(..., min_length=3, max_length=100)
    price: float = Field(..., gt=0)
    mrp : float = Field(..., gt=0)
    sku: Optional[str] = Field(None, min_length=3, max_length=100)
    stock: int = Field(default_factory=0)
    unit: Optional[str] = Field(None, min_length=3, max_length=100)
    discount: Optional[float] = Field(0.0, ge=0.0, le=100.0)
    dimension : Optional[str] = Field(None, min_length=3, max_length=100)
    attributes: Optional[Dict[str, Any]] = None  
    created_at: datetime 
    updated_at: datetime 
    
    class Config:
        populate_by_name = True
        json_encoders = {
            ObjectId: str  # ✅ Convert ObjectId to str in the output
        }
    
    
    
class ProductCreateSchema(BaseModel):
    name : str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=500)
    category_ids: List[str] 
    sub_category_ids: List[str] 
    
class ProductImageCreateSchema(BaseModel):
    product_id: str 
    image_url: str = Field(..., min_length=3, max_length=500)
    is_primary: bool = True
    
class ProductVariantCreateSchema(BaseModel):
    product_id: str 
    variant_name: str = Field(..., min_length=3, max_length=100)
    price: float = Field(..., gt=0)
    mrp : float = Field(..., gt=0)
    sku: Optional[str] = Field(None, min_length=3, max_length=100)
    stock: int = Field(default_factory=0)
    unit: Optional[str] = Field(None, min_length=3, max_length=100)
    discount: Optional[float] = Field(0.0, ge=0.0, le=100.0)
    dimension : Optional[str] = Field(None, min_length=3, max_length=100)
    attributes: Optional[Dict[str, Any]] = None  
    
