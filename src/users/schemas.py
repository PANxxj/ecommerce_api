from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Optional
from bson import ObjectId
from src.helper import model_fuctions


class UserCreationRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    profile_image: Optional[str] = None


class UserResponse(BaseModel):
    id: model_fuctions.PyObjectId = Field(..., alias="_id")
    full_name: str
    email: EmailStr
    is_active: bool
    is_verified: bool
    is_admin: bool
    profile_image: Optional[str]
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime]

    class Config:
        populate_by_name = True
        json_encoders = {
            ObjectId: str  # ✅ Convert ObjectId to str in the output
        }
class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)