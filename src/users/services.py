from src.users.repository import UserRepository
from src.users.models import User
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)
from typing import Dict, Any, Optional, List
import logging
from src.users.schemas import UserCreationRequest, UserUpdateRequest, UserResponse
from passlib.context import CryptContext
from fastapi.exceptions import HTTPException
from fastapi import status
from src.users.models import User

class UserService:
    def __init__(self):
        self.repository = UserRepository()
        self.logger = logging.getLogger(__name__)
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    async def create_user(self, user_request: UserCreationRequest) -> UserResponse:
        """Create a new user"""
        try:
            if await self.repository.get_by_email(user_request.email):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="User with this email already exists.",
                ) 
            hashed_password = self.pwd_context.hash(user_request.password)
            user_request = User(**user_request)
            user_data = user_request.model_dump()
            user_data["hash_password"] = hashed_password
            user = await self.repository.create_user(user_data)
            return UserResponse(**user.model_dump())
        except Exception as e:
            self.logger.error(f"Error in create_user service: {str(e)}")
            raise

    async def get_user_by_id(self, user_id: str) -> UserResponse:
        """get user by id"""
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"User with id {user_id} not found")
        return UserResponse(**user.model_dump())

    async def get_many_users(
        self, skip: int = 0, limit: int = 10, filters: Optional[Dict[str, Any]] = None
    ) -> List[UserResponse]:
        """get users with pagination"""
        try:
            users = await self.repository.get_many(
                skip=skip, limit=limit, filter=filters
            )
            return [UserResponse(**user.model_dump()) for user in users]
        except Exception as e:
            self.logger.error(f"Error retrieving users: {str(e)}")
            raise DatabaseError(f"Failed to retrieve users: {str(e)}")

    async def update_user(
        self, user_id: str, user_update_request: UserUpdateRequest
    ) -> Optional[UserResponse]:
        """Update user by id"""
        try:
            user_data = user_update_request.model_dump(exclude_unset=True)
            if "password" in user_data:
                user_data["hash_password"] = self.pwd_context.hash(
                    user_data.pop("password")
                )
            updated_user = await self.repository.update_user(user_id, user_data)
            if not updated_user:
                raise NotFoundError(f"User with id {user_id} not found")
            return UserResponse(**updated_user.model_dump())
        except Exception as e:
            self.logger.error(f"Error updating user: {str(e)}")
            raise DatabaseError(f"Failed to update user: {str(e)}")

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
        """authenticate user by email and password"""
        user = await self.repository.get_by_email(email)
        if not user or not self.verify_password(password, user.hash_password):
            return None
        return user
