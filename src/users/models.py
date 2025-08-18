from pydantic import Field, EmailStr, BaseModel, field_validator
from bson import ObjectId
from typing import Optional, List
from datetime import datetime
from src.helper import model_fuctions,base_models
from enum import Enum
from src.db.main import db


class User(base_models.CreationBaseModel):
    full_name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr = Field(..., index=True)
    hash_password: str = Field(..., min_length=8)
    is_verified: bool = False
    is_admin: bool = False
    profile_image: Optional[str] = None
    address: List["Address"] = Field(default_factory=list, alias="address")
    last_login: Optional[datetime] = None


    class Config:
        populate_by_name = True
        json_encoders = {model_fuctions.PyObjectId: str}


class AddressType(str, Enum):
    HOME = "home"
    WORK = "work"
    BILLING = "billing"
    SHIPPING = "shipping"


class Address(base_models.CreationBaseModel):
    type: AddressType = Field(default_factory=AddressType.HOME)
    address_line_1: str = Field(..., min_length=3, max_length=100)
    address_lin_2: Optional[str] = None
    city: str = Field(..., min_length=3, max_length=100)
    state: str = Field(..., min_length=3, max_length=100)
    pincode: str = Field(..., min_length=3, max_length=100)
    country: str = Field(..., min_length=3, max_length=100)
    is_default: bool = True
