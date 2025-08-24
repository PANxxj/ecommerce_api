import asyncio
from datetime import datetime
from src.db.main import db
from typing import Optional
import logging
import secrets
import string

logger = logging.getLogger(__name__)


class IDGenerator:
    """Generate sequential IDs with custom patterns"""
    
    @staticmethod
    async def get_next_sequence(collection_name: str, prefix: str = "", length: int = 4) -> str:
        """
        Generate next sequential ID with pattern
        Args:
            collection_name: Name of the collection for sequence tracking
            prefix: Prefix for the ID (e.g., "ORDR", "TRNX")
            length: Length of the numeric part (default 4)
        Returns:
            Formatted ID string (e.g., "ORDR0001", "TRNX0001")
        """
        try:
            # Use a separate collection to track sequences
            sequence_collection = db.database.id_sequences
            
            # Find and increment the sequence counter
            result = await sequence_collection.find_one_and_update(
                {"_id": collection_name},
                {"$inc": {"sequence": 1}},
                upsert=True,
                return_document=True
            )
            
            sequence_number = result.get("sequence", 1)
            
            # Format the ID with prefix and zero-padding
            formatted_id = f"{prefix}{sequence_number:0{length}d}"
            
            return formatted_id
            
        except Exception as e:
            logger.error(f"Error generating sequence ID: {str(e)}")
            # Fallback to timestamp-based ID
            timestamp = int(datetime.utcnow().timestamp())
            return f"{prefix}{timestamp}"


class OrderIDGenerator:
    """Generate order IDs with pattern ORDR0001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next order ID"""
        return await IDGenerator.get_next_sequence("orders", "ORDR", 4)


class PaymentIDGenerator:
    """Generate payment IDs with pattern TRNX0001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next payment transaction ID"""
        return await IDGenerator.get_next_sequence("payments", "TRNX", 4)


class RefundIDGenerator:
    """Generate refund IDs with pattern RFND0001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next refund ID"""
        return await IDGenerator.get_next_sequence("refunds", "RFND", 4)


# Utility functions for backward compatibility
async def generate_order_id() -> str:
    """Generate order ID - ORDR0001 format"""
    return await OrderIDGenerator.generate()


async def generate_payment_id() -> str:
    """Generate payment ID - TRNX0001 format"""
    return await PaymentIDGenerator.generate()


async def generate_refund_id() -> str:
    """Generate refund ID - RFND0001 format"""
    return await RefundIDGenerator.generate()


# Additional ID generators for other entities if needed
class OrderNumberGenerator:
    """Generate human-readable order numbers"""
    
    @staticmethod
    async def generate() -> str:
        """Generate order number with date pattern"""
        try:
            # Get sequence for today
            today = datetime.utcnow().strftime("%Y%m%d")
            collection_name = f"order_numbers_{today}"
            
            result = await db.database.id_sequences.find_one_and_update(
                {"_id": collection_name},
                {"$inc": {"sequence": 1}},
                upsert=True,
                return_document=True
            )
            
            sequence_number = result.get("sequence", 1)
            
            # Format: ORD-YYYYMMDD-XXXX
            return f"ORD-{today}-{sequence_number:04d}"
            
        except Exception as e:
            logger.error(f"Error generating order number: {str(e)}")
            # Fallback
            timestamp = int(datetime.utcnow().timestamp())
            return f"ORD-{timestamp}"


async def generate_order_number() -> str:
    """Generate human-readable order number"""
    return await OrderNumberGenerator.generate()


# User-related ID generators
class UserIDGenerator:
    """Generate user IDs with pattern USER000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next user ID"""
        return await IDGenerator.get_next_sequence("users", "USER", 6)


class VendorIDGenerator:
    """Generate vendor IDs with pattern VNDR00001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next vendor ID"""
        return await IDGenerator.get_next_sequence("vendors", "VNDR", 5)


async def generate_user_id() -> str:
    """Generate user ID - USER000001 format"""
    return await UserIDGenerator.generate()


async def generate_vendor_id() -> str:
    """Generate vendor ID - VNDR00001 format"""
    return await VendorIDGenerator.generate()


async def generate_referral_code() -> str:
    """Generate unique referral code"""
    # Use a combination of letters and numbers for referral codes
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(8))


async def generate_session_id() -> str:
    """Generate unique session ID"""
    # Generate secure session ID
    return secrets.token_urlsafe(32)


async def generate_verification_token() -> str:
    """Generate email/phone verification token"""
    return secrets.token_urlsafe(24)


async def generate_otp() -> str:
    """Generate 6-digit OTP for phone verification"""
    return ''.join(secrets.choice(string.digits) for _ in range(6))


# Cart-related ID generators
class CartIDGenerator:
    """Generate cart IDs with pattern CART000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next cart ID"""
        return await IDGenerator.get_next_sequence("carts", "CART", 6)


class CartItemIDGenerator:
    """Generate cart item IDs with pattern ITEM000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next cart item ID"""
        return await IDGenerator.get_next_sequence("cart_items", "ITEM", 6)


async def generate_cart_id() -> str:
    """Generate cart ID - CART000001 format"""
    return await CartIDGenerator.generate()


async def generate_cart_item_id() -> str:
    """Generate cart item ID - ITEM000001 format"""
    return await CartItemIDGenerator.generate()


# Product-related ID generators
class ProductIDGenerator:
    """Generate product IDs with pattern PROD000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next product ID"""
        return await IDGenerator.get_next_sequence("products", "PROD", 6)


class ProductVariantIDGenerator:
    """Generate product variant IDs with pattern VARI000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next product variant ID"""
        return await IDGenerator.get_next_sequence("product_variants", "VARI", 6)


class ProductImageIDGenerator:
    """Generate product image IDs with pattern PIMG000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next product image ID"""
        return await IDGenerator.get_next_sequence("product_images", "PIMG", 6)


class CategoryIDGenerator:
    """Generate category IDs with pattern CATG000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next category ID"""
        return await IDGenerator.get_next_sequence("categories", "CATG", 6)


class BrandIDGenerator:
    """Generate brand IDs with pattern BRND000001"""
    
    @staticmethod
    async def generate() -> str:
        """Generate next brand ID"""
        return await IDGenerator.get_next_sequence("brands", "BRND", 6)


async def generate_product_id() -> str:
    """Generate product ID - PROD000001 format"""
    return await ProductIDGenerator.generate()


async def generate_product_variant_id() -> str:
    """Generate product variant ID - VARI000001 format"""
    return await ProductVariantIDGenerator.generate()


async def generate_product_image_id() -> str:
    """Generate product image ID - PIMG000001 format"""
    return await ProductImageIDGenerator.generate()


async def generate_category_id() -> str:
    """Generate category ID - CATG000001 format"""
    return await CategoryIDGenerator.generate()


async def generate_brand_id() -> str:
    """Generate brand ID - BRND000001 format"""
    return await BrandIDGenerator.generate()