from src.config import Config
import jwt
from datetime import datetime, timedelta
from src.helper import model_fuctions
import uuid


def create_access_token(
    user_data: dict, expiry: timedelta = None, refresh: bool = False
) -> str:
    """Create JWT access token"""
    payload = {}
    payload["user"] = user_data
    payload["jti"] = str(uuid.uuid4())
    payload["exp"] = (
        datetime.now() + expiry if expiry else datetime.now() + timedelta(days=30)
    )
    payload["refresh"] = refresh

    token = jwt.encode(payload, key=Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)
    return token


def decode_access_token(token: str) -> dict:
    """Decode JWT access token"""
    try:
        token_data = jwt.decode(
            token, key=Config.JWT_SECRET, algorithms=[Config.JWT_ALGORITHM]
        )
        print(f"Decoded token data: {token_data}")  # Debugging line
        return token_data
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")


# src/core/logging_config.py - Professional Logging
# import logging
# import sys
# from pathlib import Path

# def setup_logging():
#     """Setup application logging"""

#     # Create logs directory
#     Path("logs").mkdir(exist_ok=True)

#     # Configure logging
#     logging.basicConfig(
#         level=logging.INFO,
#         format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
#         handlers=[
#             logging.FileHandler("logs/app.log"),
#             logging.StreamHandler(sys.stdout)
#         ]
#     )

#     # Set specific log levels
#     logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
#     logging.getLogger("motor").setLevel(logging.WARNING)


# requirements.txt additions for professional setup
"""
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
"""
