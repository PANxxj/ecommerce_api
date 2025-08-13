# src/models/user.py - Updated with professional validation
from pydantic import BaseModel, Field, EmailStr, validator
from bson import ObjectId
from typing import Optional, List
from datetime import datetime
from enum import Enum

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class AddressType(str, Enum):
    HOME = "home"
    WORK = "work"
    BILLING = "billing"
    SHIPPING = "shipping"

class Address(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    type: AddressType
    address_line_1: str = Field(..., min_length=1, max_length=200)
    address_line_2: Optional[str] = Field(None, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    pincode: str = Field(..., min_length=5, max_length=10)
    country: str = Field(..., min_length=2, max_length=100)
    is_default: bool = False

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class User(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    full_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr = Field(..., index=True)
    hash_password: str = Field(..., min_length=8)
    is_active: bool = True
    is_verified: bool = False
    is_admin: bool = False
    profile_image: Optional[str] = None
    addresses: List[Address] = Field(default_factory=list, alias="address")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

    @validator('full_name')
    def validate_full_name(cls, v):
        if not v.strip():
            raise ValueError('Full name cannot be empty')
        return v.strip()

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# src/schemas/user_schemas.py - Separate DTOs
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class UserCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)

class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    profile_image: Optional[str] = None

class UserResponse(BaseModel):
    id: str = Field(..., alias="_id")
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

class AddressCreateRequest(BaseModel):
    type: AddressType
    address_line_1: str = Field(..., min_length=1, max_length=200)
    address_line_2: Optional[str] = Field(None, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=1, max_length=100)
    pincode: str = Field(..., min_length=5, max_length=10)
    country: str = Field(..., min_length=2, max_length=100)
    is_default: bool = False


# src/exceptions/custom_exceptions.py - Custom Exception Handling
class DatabaseError(Exception):
    """Raised when database operations fail"""
    pass

class NotFoundError(Exception):
    """Raised when requested resource is not found"""
    pass

class ValidationError(Exception):
    """Raised when validation fails"""
    pass

class DuplicateError(Exception):
    """Raised when duplicate entry is attempted"""
    pass


# src/repositories/user_repository.py - Repository Pattern
import logging
from typing import Optional, List, Dict, Any
from bson import ObjectId
from datetime import datetime
from pymongo.errors import DuplicateKeyError
from motor.motor_asyncio import AsyncIOMotorCollection

from src.db.main import db
from src.models.user import User, Address
from src.exceptions.custom_exceptions import DatabaseError, NotFoundError, DuplicateError

logger = logging.getLogger(__name__)

class UserRepository:
    def __init__(self):
        self._collection: Optional[AsyncIOMotorCollection] = None

    @property
    def collection(self) -> AsyncIOMotorCollection:
        if self._collection is None:
            self._collection = db.database.users
        return self._collection

    async def create_indexes(self):
        """Create database indexes for optimal performance"""
        try:
            await self.collection.create_index("email", unique=True)
            await self.collection.create_index("is_active")
            await self.collection.create_index("created_at")
            logger.info("Database indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating indexes: {str(e)}")
            raise DatabaseError(f"Failed to create indexes: {str(e)}")

    async def create(self, user_data: Dict[str, Any]) -> User:
        """Create a new user"""
        try:
            now = datetime.utcnow()
            user_data.update({
                "created_at": now,
                "updated_at": now
            })
            
            result = await self.collection.insert_one(user_data)
            user_data["_id"] = result.inserted_id
            
            logger.info(f"User created with ID: {result.inserted_id}")
            return User(**user_data)
            
        except DuplicateKeyError:
            logger.warning(f"Attempt to create duplicate user with email: {user_data.get('email')}")
            raise DuplicateError("User with this email already exists")
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise DatabaseError(f"Failed to create user: {str(e)}")

    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        try:
            if not ObjectId.is_valid(user_id):
                return None
                
            user_data = await self.collection.find_one({"_id": ObjectId(user_id)})
            return User(**user_data) if user_data else None
            
        except Exception as e:
            logger.error(f"Error retrieving user by ID {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user: {str(e)}")

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            user_data = await self.collection.find_one({"email": email})
            return User(**user_data) if user_data else None
            
        except Exception as e:
            logger.error(f"Error retrieving user by email {email}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user: {str(e)}")

    async def get_many(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[User]:
        """Get multiple users with pagination and filters"""
        try:
            query = filters or {}
            cursor = self.collection.find(query).skip(skip).limit(limit).sort("created_at", -1)
            users_data = await cursor.to_list(length=limit)
            
            return [User(**user_data) for user_data in users_data]
            
        except Exception as e:
            logger.error(f"Error retrieving users: {str(e)}")
            raise DatabaseError(f"Failed to retrieve users: {str(e)}")

    async def update(self, user_id: str, update_data: Dict[str, Any]) -> Optional[User]:
        """Update user by ID"""
        try:
            if not ObjectId.is_valid(user_id):
                return None
            
            update_data["updated_at"] = datetime.utcnow()
            
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(user_id)},
                {"$set": update_data},
                return_document=True
            )
            
            if result:
                logger.info(f"User {user_id} updated successfully")
                return User(**result)
            return None
            
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to update user: {str(e)}")

    async def soft_delete(self, user_id: str) -> bool:
        """Soft delete user (set is_active = False)"""
        try:
            if not ObjectId.is_valid(user_id):
                return False
                
            result = await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
            )
            
            success = result.modified_count > 0
            if success:
                logger.info(f"User {user_id} soft deleted")
            return success
            
        except Exception as e:
            logger.error(f"Error soft deleting user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to delete user: {str(e)}")

    async def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count documents with optional filters"""
        try:
            query = filters or {}
            return await self.collection.count_documents(query)
        except Exception as e:
            logger.error(f"Error counting users: {str(e)}")
            raise DatabaseError(f"Failed to count users: {str(e)}")

    async def add_address(self, user_id: str, address_data: Dict[str, Any]) -> Optional[User]:
        """Add address to user"""
        try:
            if not ObjectId.is_valid(user_id):
                return None
            
            # Handle default address logic
            if address_data.get("is_default", False):
                await self.collection.update_one(
                    {"_id": ObjectId(user_id)},
                    {"$set": {"address.$[].is_default": False}}
                )
            
            address_data["_id"] = ObjectId()
            
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(user_id)},
                {
                    "$push": {"address": address_data},
                    "$set": {"updated_at": datetime.utcnow()}
                },
                return_document=True
            )
            
            return User(**result) if result else None
            
        except Exception as e:
            logger.error(f"Error adding address to user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to add address: {str(e)}")


# src/services/user_service.py - Business Logic Layer
import logging
from typing import Optional, List
from passlib.context import CryptContext

from src.repositories.user_repository import UserRepository
from src.schemas.user_schemas import UserCreateRequest, UserUpdateRequest, UserResponse, AddressCreateRequest
from src.exceptions.custom_exceptions import NotFoundError, ValidationError
from src.models.user import User, Address

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self):
        self.repository = UserRepository()
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    async def create_user(self, user_request: UserCreateRequest) -> UserResponse:
        """Create a new user with hashed password"""
        try:
            # Hash password
            hashed_password = self.pwd_context.hash(user_request.password)
            
            user_data = {
                "full_name": user_request.full_name,
                "email": user_request.email,
                "hash_password": hashed_password,
                "is_active": True,
                "is_verified": False,
                "is_admin": False,
                "addresses": []
            }
            
            user = await self.repository.create(user_data)
            return UserResponse(**user.model_dump())
            
        except Exception as e:
            logger.error(f"Error in create_user service: {str(e)}")
            raise

    async def get_user_by_id(self, user_id: str) -> UserResponse:
        """Get user by ID"""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")
        return UserResponse(**user.model_dump())

    async def get_users(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        is_active: Optional[bool] = None
    ) -> List[UserResponse]:
        """Get users with pagination"""
        filters = {}
        if is_active is not None:
            filters["is_active"] = is_active
            
        users = await self.repository.get_many(skip=skip, limit=limit, filters=filters)
        return [UserResponse(**user.model_dump()) for user in users]

    async def update_user(self, user_id: str, update_request: UserUpdateRequest) -> UserResponse:
        """Update user"""
        # Check if user exists
        existing_user = await self.repository.get_by_id(user_id)
        if not existing_user:
            raise NotFoundError("User not found")
        
        # Prepare update data (exclude None values)
        update_data = {k: v for k, v in update_request.model_dump().items() if v is not None}
        
        user = await self.repository.update(user_id, update_data)
        return UserResponse(**user.model_dump()) if user else None

    async def delete_user(self, user_id: str) -> bool:
        """Soft delete user"""
        success = await self.repository.soft_delete(user_id)
        if not success:
            raise NotFoundError("User not found")
        return success

    async def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        return self.pwd_context.verify(plain_password, hashed_password)

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user"""
        user = await self.repository.get_by_email(email)
        if not user or not self.verify_password(password, user.hash_password):
            return None
        return user


# src/api/routes/users.py - Clean Controller Layer
import logging
from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import List, Optional

from src.services.user_service import UserService
from src.schemas.user_schemas import UserCreateRequest, UserUpdateRequest, UserResponse, AddressCreateRequest
from src.exceptions.custom_exceptions import NotFoundError, DuplicateError, ValidationError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/users", tags=["Users"])

# Dependency
def get_user_service() -> UserService:
    return UserService()

@router.post(
    "/", 
    response_model=UserResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user account with the provided information"
)
async def create_user(
    user_request: UserCreateRequest,
    user_service: UserService = Depends(get_user_service)
):
    try:
        return await user_service.create_user(user_request)
    except DuplicateError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error creating user: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get(
    "/{user_id}", 
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve a user by their unique identifier"
)
async def get_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service)
):
    try:
        return await user_service.get_user_by_id(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error retrieving user {user_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.get(
    "/", 
    response_model=List[UserResponse],
    summary="Get all users",
    description="Retrieve all users with optional pagination and filtering"
)
async def get_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    user_service: UserService = Depends(get_user_service)
):
    try:
        return await user_service.get_users(skip=skip, limit=limit, is_active=is_active)
    except Exception as e:
        logger.error(f"Unexpected error retrieving users: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.put(
    "/{user_id}", 
    response_model=UserResponse,
    summary="Update user",
    description="Update user information"
)
async def update_user(
    user_id: str,
    update_request: UserUpdateRequest,
    user_service: UserService = Depends(get_user_service)
):
    try:
        return await user_service.update_user(user_id, update_request)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error updating user {user_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Soft delete a user (sets is_active to False)"
)
async def delete_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service)
):
    try:
        await user_service.delete_user(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error deleting user {user_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")


# src/core/logging_config.py - Professional Logging
import logging
import sys
from pathlib import Path

def setup_logging():
    """Setup application logging"""
    
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler("logs/app.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Set specific log levels
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("motor").setLevel(logging.WARNING)


# requirements.txt additions for professional setup
"""
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
"""