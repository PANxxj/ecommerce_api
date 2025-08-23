from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, List, Dict, Any
from src.helper import model_fuctions, base_models
from bson import ObjectId


class CategoryCreateSchema(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=500)


class SubCategoryCreateSchema(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    category: List =  Field(...)
    description: Optional[str] = Field(None, min_length=3, max_length=500)


class CategorySchema(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=500)
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    
    class Config:
        populate_by_name = True
        json_encoders = {
            ObjectId: str  # ✅ Convert ObjectId to str in the output
        }


class SubCategorySchema(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    name: str = Field(..., min_length=3, max_length=100)
    category: List[str] 
    description: Optional[str] = Field(None, min_length=3, max_length=500)
    created_at: datetime
    updated_at: datetime
    is_active: bool = True
    class Config:
        populate_by_name = True
        json_encoders = {
            ObjectId: str  # ✅ Convert ObjectId to str in the output
        }