import logging
from typing import List, Optional, Dict, Any
from bson import ObjectId
from datetime import datetime
from pymongo.errors import DuplicateKeyError
from motor.motor_asyncio import AsyncIOMotorCollection
from src.db.main import db
from src.users.models import User, Address
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
)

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

    async def create_user(self, user_data: Dict[str, Any]) -> User:
        """Create a new user"""
        try:
            now = datetime.utcnow()
            # user_data.update({"created_at": now, "updated_at": now})
            result = await self.collection.insert_one(user_data)
            user_data["_id"] = result.inserted_id
            logger.info(f"User created with ID: {result.inserted_id}")
            return User(**user_data)
        except DuplicateKeyError:
            logger.warning(
                f"Attempt to create duplicate user with email: {user_data.get('email')}"
            )
            raise DuplicateError("User with this email already exists")
        except Exception as e:
            logger.error(f"Error creating user: {str(e)}")
            raise DatabaseError(f"Failed to create user: {str(e)}")

    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by id"""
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
            print("user_Data",user_data)
            return User(**user_data) if user_data else None
        except Exception as e:
            logger.error(f"Error retrieving user by emil {email}: {str(e)}")
            raise DatabaseError(f"Failed to retrieve user: {str(e)}")

    async def get_many(
        self, skip: int = 0, limit: int = 100, filter: Optional[Dict[str, Any]] = None
    ) -> List[User]:
        """Get multiple users with pagination and filters"""
        try:
            query = filter or {}
            cursor = (
                self.collection.find(query)
                .skip(skip)
                .limit(limit)
                .sort("created_at", -1)
            )
            users_data = await cursor.to_list(length=limit)
            return [User(**user_data) for user_data in users_data]
        except Exception as e:
            logger.error(f"Error retrieving users: {str(e)}")
            raise DatabaseError(f"Failed to retrieve users: {str(e)}")

    async def update_user(self, user_id: str, user_data: Dict[str, Any]):
        """update user by id"""
        try:
            if not ObjectId.is_valid(user_id):
                return None
            user_data["updated_at"] = datetime.utcnow()
            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(user_id)}, {"$set": user_data}, return_document=True
            )
            if not result:
                return None
            logger.info(f"User {user_id} updated successfully")
            return User(**result)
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
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}},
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

    async def add_address(
        self, user_id: str, address_data: Dict[str, Any]
    ) -> Optional[User]:
        """Add address to user"""
        try:
            if not ObjectId.is_valid(user_id):
                return None

            # Handle default address logic
            if address_data.get("is_default", False):
                await self.collection.update_one(
                    {"_id": ObjectId(user_id)},
                    {"$set": {"address.$[].is_default": False}},
                )

            address_data["_id"] = ObjectId()

            result = await self.collection.find_one_and_update(
                {"_id": ObjectId(user_id)},
                {
                    "$push": {"address": address_data},
                    "$set": {"updated_at": datetime.utcnow()},
                },
                return_document=True,
            )

            return User(**result) if result else None

        except Exception as e:
            logger.error(f"Error adding address to user {user_id}: {str(e)}")
            raise DatabaseError(f"Failed to add address: {str(e)}")
