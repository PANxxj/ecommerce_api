import logging
from fastapi import HTTPException, APIRouter, Depends, Query, status
from typing import List, Optional
from fastapi.responses import JSONResponse
from src.users.services import UserService
from src.exceptions.custom_exceptions import (
    DatabaseError,
    NotFoundError,
    DuplicateError,
    ValidationError,
)
from src.users.schemas import (
    UserCreationRequest,
    UserResponse,
    UserUpdateRequest,
    UserLoginRequest,
)
from .utils import create_access_token, decode_access_token


logger = logging.getLogger(__name__)
user_router = APIRouter()


def get_user_service() -> UserService:
    return UserService()


@user_router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user account with the provided information",
)
async def create_user(
    user_request: UserCreationRequest,
    user_service: UserService = Depends(get_user_service),
):
    return await user_service.create_user(user_request)
    # try:
    # except DuplicateError as e:
    #     raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    # except ValidationError as e:
    #     raise HTTPException(
    #         status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
    #     )
    # except Exception as e:
    #     logger.error(f"Unexpected error creating user: {str(e)}")
    #     raise HTTPException(
    #         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #         detail="Internal server error",
    #     )


@user_router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve a user by their unique identifier",
)
async def get_user(user_id: str, user_service: UserService = Depends(get_user_service)):
    try:
        return await user_service.get_user_by_id(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error retrieving user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@user_router.get(
    "/",
    response_model=List[UserResponse],
    summary="Get all users",
    description="Retrieve all users with optional pagination and filtering",
)
async def get_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(
        10, ge=1, le=100, description="Maximum number of records to return"
    ),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    user_service: UserService = Depends(get_user_service),
):
    try:
        return await user_service.get_many_users(skip=skip, limit=limit, filters={})
    except Exception as e:
        logger.error(f"Unexpected error retrieving users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@user_router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update user information",
)
async def update_user(
    user_id: str,
    updated_data: UserUpdateRequest,
    user_service: UserService = Depends(get_user_service),
):
    try:
        return await user_service.update_user(user_id, updated_data)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error updating user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@user_router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Soft delete a user (sets is_active to False)",
)
async def delete_user(
    user_id: str, user_service: UserService = Depends(get_user_service)
):
    try:
        await user_service.delete_user(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error deleting user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )


@user_router.post("/login")
async def login_user(
    user_login_request: UserLoginRequest,
    user_service: UserService = Depends(get_user_service),
):
    """User login endpoint"""
    user = await user_service.authenticate_user(
        email=user_login_request.email, password=user_login_request.password
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    access_token = create_access_token(
        user_data={"user_id": str(user.id), "email": user.email}
    )
    refresh_token = create_access_token(
        user_data={"user_id": str(user.id), "email": user.email}, refresh=True
    )
    return JSONResponse(
        content={
            "message": "login successfull",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {"id": str(user.id), "email": user.email},
        }
    )
