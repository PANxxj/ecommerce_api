from pydantic import Field, BaseModel
from src.helper import model_fuctions
from typing import Optional, List, Dict, Any
from datetime import datetime


class CartItemCreateSchema(BaseModel):
    product_id: model_fuctions.PyObjectId = Field(..., alias="product_id")
    quantity: int = Field(..., ge=1)
    product_variant_id: Optional[str] = Field(..., alias="product_variant_id")
    attributes: Optional[Dict[str, Any]] = None
    price: float = Field(default=0.0, ge=0.0)


class CartCreateSchema(BaseModel):
    user_id: Optional[model_fuctions.PyObjectId] = None
    items: List[CartItemCreateSchema] = Field(default_factory=list)


class CartUpdateSchema(BaseModel):
    items: Optional[List[CartItemCreateSchema]] = None
    total_price: Optional[float] = Field(default=0.0, ge=0.0)
    total_quantity: Optional[int] = Field(default=0.0, ge=0.0)


class CartItemUpdateSchema(BaseModel):
    quantity: Optional[int] = Field(None, ge=1)
    price:float = Field(default=0.0, ge=0.0)


class CartItemResponseSchema(BaseModel):
    # id: model_fuctions.PyObjectId = Field(..., alias="_id")
    id: model_fuctions.PyObjectId 
    product_id: model_fuctions.PyObjectId
    quantity: int
    product_variant_id: Optional[str]
    attributes: Optional[Dict[str, Any]] = None
    price: float


class CartResponseSchema(BaseModel):
    # id: model_fuctions.PyObjectId = Field(..., alias="_id")
    id: model_fuctions.PyObjectId 
    user_id: model_fuctions.PyObjectId
    items: List[CartItemResponseSchema]
    total_price: float = Field(default=0.0, ge=0.0)
    total_quantity: int = Field(default=0.0, ge=0.0)
