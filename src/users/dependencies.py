from fastapi.security import HTTPBearer
from fastapi import status, Request
from fastapi.security.http import HTTPAuthorizationCredentials
from fastapi.exceptions import HTTPException
from .utils import decode_access_token
from src.db.redis import token_blacklist, token_in_blacklist
from typing import List, Any


class TokenBearer(HTTPBearer):
    def __init__(self, auto_error=True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        creds = await super().__call__(request)
        # print(creds.scheme)
        # print(creds.credentials)
        token = creds.credentials
        token_data = decode_access_token(token)
        print("token", token_data)
        if not self.token_valid(token):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "error": "this token is invalid ",
                    "resolution": "please get new token",
                },
            )
        if await token_in_blacklist(token_data["jti"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "error": "this token is invalid or has been revoked",
                    "resolution": "please get new token",
                },
            )
        self.verify_token_data(token_data)
        return token_data

    def token_valid(self, token: str) -> bool:
        token_data = decode_access_token(token)
        if not token_data:
            return False
        return True

    def verify_token_data(self, token: str) -> None:
        raise NotImplementedError("Please override it in child classes")


class AccessTokenBearer(TokenBearer):

    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data["refresh"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please Provide access token",
            )


class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please Provide refresh token",
            )
