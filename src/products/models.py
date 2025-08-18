from pydantic import BaseModel,Field,field_validator
from datetime import datetime
from typing import Optional, List,Dict, Any
from  src.helper import model_fuctions,base_models

            
        
class Product(base_models.CreationBaseModel):
    name : str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=500)
    # category: List[Category] = Field(default_factory=list, alias="category")
    # sub_category: List[SubCategory] = Field(default_factory=list, alias="sub_category")
    category_ids: List[model_fuctions.PyObjectId] = Field(..., alias="category_ids")
    sub_category_ids: List[model_fuctions.PyObjectId] = Field(..., alias="sub_category_ids")
    
    
class ProductImage(base_models.CreationBaseModel):
    product_id: model_fuctions.PyObjectId = Field(..., alias="product_id")
    image_url: str = Field(..., min_length=3, max_length=500)
    is_primary: bool = True
    
class ProductVariant(base_models.CreationBaseModel):
    product_id: model_fuctions.PyObjectId = Field(..., alias="product_id")
    variant_name: str = Field(..., min_length=3, max_length=100)
    price: float = Field(..., gt=0)
    mrp : float = Field(..., gt=0)
    sku: Optional[str] = Field(None, min_length=3, max_length=100)
    stock: int = Field(default_factory=0)
    unit: Optional[str] = Field(None, min_length=3, max_length=100)
    discount: Optional[float] = Field(0.0, ge=0.0, le=100.0)
    dimension : Optional[str] = Field(None, min_length=3, max_length=100)
    attributes: Optional[Dict[str, Any]] = None  
    
    