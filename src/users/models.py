from pydantic import Field, EmailStr, BaseModel, field_validator
from bson import ObjectId
from typing import Optional, List
from datetime import datetime
from src.helper import model_fuctions,base_models
from enum import Enum
from src.db.main import db


class User(base_models.CreationBaseModel):
    # id: model_fuctions.PyObjectId = Field(
        # default_factory=model_fuctions.PyObjectId, alias="_id"
    # )
    full_name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr = Field(..., index=True)
    hash_password: str = Field(..., min_length=8)
    # is_active: bool = True
    is_verified: bool = False
    is_admin: bool = False
    profile_image: Optional[str] = None
    address: List["Address"] = Field(default_factory=list, alias="address")
    # created_at: datetime = Field(default_factory=datetime.utcnow)
    # updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

    # @field_validator("email")
    # def check_email_unique(cls, v):
    #     existing_user = db.database.users.find_one({"email": v})
    #     if existing_user:
    #         raise ValueError("Email is already registered")
    #     return v

    class Config:
        populate_by_name = True
        json_encoders = {model_fuctions.PyObjectId: str}


class AddressType(str, Enum):
    HOME = "home"
    WORK = "work"
    BILLING = "billing"
    SHIPPING = "shipping"


class Address(base_models.CreationBaseModel):
    # id: model_fuctions.PyObjectId = Field(
    #     default_factory=model_fuctions.PyObjectId, alias="_id"
    # )
    type: AddressType = Field(default_factory=AddressType.HOME)
    address_line_1: str = Field(..., min_length=3, max_length=100)
    address_lin_2: Optional[str] = None
    city: str = Field(..., min_length=3, max_length=100)
    state: str = Field(..., min_length=3, max_length=100)
    pincode: str = Field(..., min_length=3, max_length=100)
    country: str = Field(..., min_length=3, max_length=100)
    is_default: bool = True
