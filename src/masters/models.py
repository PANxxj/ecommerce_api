from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional, List, Dict, Any
from src.helper import model_fuctions, base_models


class Category(base_models.CreationBaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=3, max_length=500)


class SubCategory(base_models.CreationBaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    category: List[model_fuctions.PyObjectId] = Field(..., alias="category")
    description: Optional[str] = Field(None, min_length=3, max_length=500)
